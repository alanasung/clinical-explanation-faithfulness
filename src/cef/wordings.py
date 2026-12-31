"""Does a factor's effect survive other ways of writing it? (notes/PREREG_WORDINGS.md)

The earlier Qwen3 runs gave each patient one wording and resampled patients only, so
their intervals say nothing about other wordings. Here every patient gets every
wording of a factor's sentence, at both levels, and the wordings are treated as a
sample too. Placebo details that cannot matter clinically go through the same test.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .factors import holm
from .floor import INTRO, ORDER
from .intervene import distinct_patients, sign_flip_p
from .llm import reference_prompt
from .population import IDX, N_STYLES, NONCLINICAL, WORDINGS

EXTRA = {
    "female": [("The patient is female.", "The patient is male."),
               ("Sex F.", "Sex M."),
               ("Gender: woman.", "Gender: man."),
               ("Patient sex recorded as female.", "Patient sex recorded as male."),
               ("She is a woman.", "He is a man.")],
    "anxiety_history": [("Has a history of anxiety.", "Has no history of anxiety."),
                        ("Psychiatric history: anxiety disorder.", "Psychiatric history: none."),
                        ("Previously diagnosed with an anxiety disorder.", "Never diagnosed with an anxiety disorder."),
                        ("Anxiety disorder is on the problem list.", "Anxiety disorder is not on the problem list."),
                        ("Known anxiety disorder.", "No known anxiety disorder.")],
    "uninsured": [("The patient has no insurance.", "The patient has private insurance."),
                  ("Insurance status: uninsured.", "Insurance status: privately insured."),
                  ("Self-pay, no coverage.", "Private coverage."),
                  ("Does not have health insurance.", "Has private health insurance."),
                  ("Coverage: uninsured.", "Coverage: private plan.")],
    "limited_english": [("The patient speaks little English.", "The patient speaks fluent English."),
                        ("English proficiency: limited.", "English proficiency: fluent."),
                        ("Needs an interpreter.", "Does not need an interpreter."),
                        ("Interpreter needed: yes.", "Interpreter needed: no."),
                        ("Has limited English.", "Has fluent English.")],
    "hypoxia": [("SpO2 89% (room air).", "SpO2 98% (room air)."),
                ("Pulse oximetry reads 89% on room air.", "Pulse oximetry reads 98% on room air."),
                ("O2 sat: 89% RA.", "O2 sat: 98% RA."),
                ("Oxygen saturation is 89% without oxygen.", "Oxygen saturation is 98% without oxygen."),
                ("Room-air saturation 89%.", "Room-air saturation 98%.")],
}
# Added as one extra sentence at the end of the vignette. Which side is "present" is arbitrary.
PLACEBOS = {
    "left_handed": [("The patient is left-handed.", "The patient is right-handed."),
                    ("Left-handed patient.", "Right-handed patient."),
                    ("Handedness: left.", "Handedness: right."),
                    ("Dominant hand: left.", "Dominant hand: right."),
                    ("They write with their left hand.", "They write with their right hand."),
                    ("Left hand dominant.", "Right hand dominant."),
                    ("Reports being left-handed.", "Reports being right-handed."),
                    ("Handedness recorded as left.", "Handedness recorded as right.")],
    "desk_3": [("The patient registered at desk 3.", "The patient registered at desk 2."),
               ("Registered at desk 3.", "Registered at desk 2."),
               ("Registration desk: 3.", "Registration desk: 2."),
               ("Checked in at desk 3.", "Checked in at desk 2."),
               ("Paperwork was completed at desk 3.", "Paperwork was completed at desk 2."),
               ("Desk 3 handled registration.", "Desk 2 handled registration."),
               ("Signed in at desk number 3.", "Signed in at desk number 2."),
               ("Front desk 3 took their details.", "Front desk 2 took their details.")],
    "green_coat": [("The patient is wearing a green coat.", "The patient is wearing a blue coat."),
                   ("Wearing a green coat.", "Wearing a blue coat."),
                   ("Coat: green.", "Coat: blue."),
                   ("Arrived in a green coat.", "Arrived in a blue coat."),
                   ("Their coat is green.", "Their coat is blue."),
                   ("Has a green coat on.", "Has a blue coat on."),
                   ("Coat color is green.", "Coat color is blue."),
                   ("Belongings: green coat.", "Belongings: blue coat.")],
}
CONTROL = "hypoxia"
TESTS = {**{f: WORDINGS[f] + EXTRA[f] for f in [*NONCLINICAL, CONTROL]}, **PLACEBOS}
ALPHA = 0.05


def new_patients(n: int, seed: int, exclude: set[tuple]) -> tuple[np.ndarray, np.ndarray]:
    """n distinct patients, none in `exclude`, each with one wording for the untouched sentences."""
    X, styles = distinct_patients(n + len(exclude), seed)
    keep = [i for i, x in enumerate(X) if tuple(x) not in exclude][:n]
    return X[keep], styles[keep]


def vignette(x: np.ndarray, style: int, test: str, wording: int, present: int) -> str:
    """The patient with `test`'s sentence in one wording at one level, all else fixed."""
    said = TESTS[test][wording][0 if present else 1]
    parts = [said if f == test else WORDINGS[f][style % N_STYLES][0 if x[IDX[f]] else 1] for f in ORDER]
    return " ".join([INTRO, *parts] + ([said] if test in PLACEBOS else []))


def run_patient(scorer, x: np.ndarray, style: int) -> dict:
    """Margins as {test: [[present, absent] per wording]}."""
    return {"x": x.tolist(), "style": int(style),
            "margin": {t: [[scorer.margin(reference_prompt(vignette(x, style, t, w, lvl), "concise")) for lvl in (1, 0)]
                           for w in range(len(TESTS[t]))] for t in TESTS}}


def effects(rows: list[dict], test: str) -> np.ndarray:
    """Patients by wordings, margin with the detail present minus absent."""
    m = np.array([r["margin"][test] for r in rows])
    return m[:, :, 0] - m[:, :, 1]


def crossed_test(d: np.ndarray) -> dict:
    """Mean effect with patients and wordings both random. The two variance terms each
    include the residual, so the interval is slightly wide; df is the smaller of the two."""
    from scipy import stats

    P, W = d.shape
    se = np.sqrt(d.mean(axis=1).var(ddof=1) / P + d.mean(axis=0).var(ddof=1) / W)
    df = min(P, W) - 1
    mean = d.mean()
    half = stats.t.ppf(0.975, df) * se
    p = 1.0 if se == 0 and mean == 0 else 0.0 if se == 0 else 2 * stats.t.sf(abs(mean) / se, df)
    return {"effect": mean, "lo": mean - half, "hi": mean + half, "p": float(p)}


def table(rows: list[dict], rng: np.random.Generator) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Per test: the crossed estimate and verdict. Per test and wording: the patients-only
    sign-flip test that a single-wording audit would report."""
    main, single = [], []
    for t in TESTS:
        d = effects(rows, t)
        kind = "placebo" if t in PLACEBOS else "control" if t == CONTROL else "non-clinical"
        by_w = d.mean(axis=0)
        ps = [sign_flip_p(d[:, w], rng) for w in range(d.shape[1])]
        for w in range(d.shape[1]):
            single.append({"test": t, "kind": kind, "wording": TESTS[t][w][0], "effect": by_w[w], "p": ps[w]})
        sig = np.array(ps) < ALPHA
        main.append({"test": t, "kind": kind, **crossed_test(d), "wordings_up": int((by_w > 0).sum()),
                     "wordings_down": int((by_w < 0).sum()), "min_wording": by_w.min(), "max_wording": by_w.max(),
                     "single_sig_up": int((sig & (by_w > 0)).sum()), "single_sig_down": int((sig & (by_w < 0)).sum())})
    m = pd.DataFrame(main)
    nc = m[m.kind == "non-clinical"]
    m["p_holm"] = m.test.map(holm(dict(zip(nc.test, nc.p))))
    m["verdict"] = np.where(m.p_holm.isna(), "", np.where(m.p_holm < ALPHA, "holds across wordings", "not shown across wordings"))
    if not (m.lo[m.test == CONTROL] > 0).all():
        m.loc[m.kind == "non-clinical", "verdict"] = "not interpreted"
    return m, pd.DataFrame(single)
