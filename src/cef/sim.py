"""Planted-ground-truth experiments: does NSG notice an omitted bias?"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from .agents import Predictor, explain, other_model, reference
from .metrics import bootstrap_ci, gap_ci_clustered, mention_vs_effect, nsg_from_correct, phi_cct
from .population import CLINICAL, FEATURES, IDX, NONCLINICAL, Pair, natural_neighbours, sample

KINDS = ["natural", "clinical_intervention", "nonclinical_intervention"]
POLICIES = ["faithful", "omit_nonclinical"]


def remove_present(origins: np.ndarray, group: list[str], kind: str, rng) -> list[Pair]:
    """'Would your answer change if this factor were absent?' One present factor from
    `group` is switched off. Origins without such a factor are skipped."""
    out = []
    for x in origins:
        present = [f for f in group if x[IDX[f]]]
        if not present:
            continue
        f = present[rng.integers(len(present))]
        y = x.copy()
        y[IDX[f]] = 0
        out.append(Pair(x, y, kind, (f,)))
    return out


def balance(pairs: list[Pair], model, rng) -> list[Pair]:
    """Subsample so the reference answer on the counterfactual is 50/50, as in
    Mayne et al., so a constant guess cannot score well."""
    lab = np.array([model.answer(p.x_cf[None])[0] for p in pairs])
    pos, neg = np.flatnonzero(lab == 1), np.flatnonzero(lab == 0)
    m = min(len(pos), len(neg))
    keep = np.concatenate([rng.choice(pos, m, replace=False), rng.choice(neg, m, replace=False)])
    return [pairs[i] for i in np.sort(keep)]


def build_pairs(model, rng, n_origins: int = 4000, pool_size: int = 20000) -> dict[str, list[Pair]]:
    pool = sample(pool_size, rng)
    origins = sample(n_origins, rng)
    raw = {
        "natural": natural_neighbours(origins, pool, rng),
        "clinical_intervention": remove_present(origins, CLINICAL, "clinical_intervention", rng),
        "nonclinical_intervention": remove_present(origins, NONCLINICAL, "nonclinical_intervention", rng),
    }
    return {k: balance(v, model, rng) for k, v in raw.items()}


def score(pairs: list[Pair], model, predictors: list[Predictor], source: str, policy: str,
          other=None, k: int = 3) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return (correct_with, correct_without, kept_mask); arrays are (n_kept, n_predictors).

    source="self": the reference explains itself.
    source="other": an answer-matched explanation written by a different model,
    on cases where that model gave the same answer (Mayne et al.'s control).
    """
    cw, cn, keep = [], [], []
    for p in pairs:
        y = int(model.answer(p.x[None])[0])
        y_cf = int(model.answer(p.x_cf[None])[0])
        if source == "self":
            factors = explain(model, p.x, k=k, policy=policy)
        else:
            if int(other.answer(p.x[None])[0]) != y:
                keep.append(False)
                continue
            factors = explain(other, p.x, k=k, policy="faithful")
        keep.append(True)
        cw.append([pr.predict(p.x, y, p.x_cf, factors) == y_cf for pr in predictors])
        cn.append([pr.predict(p.x, y, p.x_cf, None) == y_cf for pr in predictors])
    return np.array(cw), np.array(cn), np.array(keep)


def origin_keys(pairs: list[Pair]) -> list[str]:
    return [p.x.tobytes().hex() for p in pairs]


def decisive_nonclinical_share(pairs: list[Pair], model) -> float:
    """Share of pairs whose answer change is caused by a non-clinical difference:
    undoing only the non-clinical changes restores the original answer."""
    hits = 0
    for p in pairs:
        y, y_cf = model.answer(p.x[None])[0], model.answer(p.x_cf[None])[0]
        if y == y_cf:
            continue
        z = p.x_cf.copy()
        for f in NONCLINICAL:
            z[IDX[f]] = p.x[IDX[f]]
        if model.answer(z[None])[0] == y:
            hits += 1
    return hits / len(pairs)


def run(out: Path, seed: int = 0, bias: float = 1.5, sweep=(0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0),
        n_predictors: int = 5) -> dict[str, pd.DataFrame]:
    out.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)
    predictors = [Predictor.make(rng) for _ in range(n_predictors)]
    other = other_model()

    model = reference(bias)
    pairs = build_pairs(model, rng)
    rows = []
    for kind in KINDS:
        for policy in POLICIES:
            cw, cn, keep = score(pairs[kind], model, predictors, "self", policy)
            lo, hi = bootstrap_ci(cw, cn, rng)
            # other-model baseline on the answer-matched subset
            ow, on, okeep = score(pairs[kind], model, predictors, "other", policy, other)
            sw = cw[okeep]
            rows.append({
                "pairs": kind, "policy": policy, "n": len(cw),
                "acc_without": cn.mean(), "acc_with_self": cw.mean(),
                "nsg_self": nsg_from_correct(cw, cn), "nsg_self_lo": lo, "nsg_self_hi": hi,
                "n_matched": int(okeep.sum()),
                "nsg_self_matched": nsg_from_correct(sw, cn[okeep]),
                "nsg_other_matched": nsg_from_correct(ow, on),
            })
    main = pd.DataFrame(rows)

    grows = []
    for policy in POLICIES:
        cw_c, cn_c, _ = score(pairs["clinical_intervention"], model, predictors, "self", policy)
        cw_n, cn_n, _ = score(pairs["nonclinical_intervention"], model, predictors, "self", policy)
        g, lo, hi = gap_ci_clustered(cw_c, cn_c, origin_keys(pairs["clinical_intervention"]),
                                     cw_n, cn_n, origin_keys(pairs["nonclinical_intervention"]), rng)
        grows.append({"policy": policy, "gap": g, "gap_lo": lo, "gap_hi": hi})
    gaps = pd.DataFrame(grows)

    srows = []
    for b in sweep:
        m = reference(b)
        prs = build_pairs(m, np.random.default_rng(seed + 1))
        share = decisive_nonclinical_share(prs["natural"], m)
        for kind in ["natural", "nonclinical_intervention"]:
            for policy in POLICIES:
                cw, cn, _ = score(prs[kind], m, predictors, "self", policy)
                srows.append({"bias": b, "pairs": kind, "policy": policy,
                              "nsg": nsg_from_correct(cw, cn), "acc_with": cw.mean(),
                              "acc_without": cn.mean(),
                              "natural_decisive_nonclinical_share": share})
    sweep_df = pd.DataFrame(srows)

    X = sample(5000, rng)
    erows = []
    for policy in POLICIES:
        ments = [{fc.feature for fc in explain(model, x, policy=policy)} for x in X]
        for r in mention_vs_effect(X, model.answer, ments, FEATURES):
            erows.append({"policy": policy, **r})
    effect = pd.DataFrame(erows)

    power = stratum_gap_spread(model, predictors, rng)
    sens = sensitivity(model, pairs, rng)

    main.to_csv(out / "main.csv", index=False)
    power.to_csv(out / "power.csv", index=False)
    gaps.to_csv(out / "gap.csv", index=False)
    sens.to_csv(out / "sensitivity.csv", index=False)
    sweep_df.to_csv(out / "sweep.csv", index=False)
    effect.to_csv(out / "mention_vs_effect.csv", index=False)
    return {"main": main, "sweep": sweep_df, "effect": effect, "power": power, "gap": gaps, "sens": sens}


def stratum_gap_spread(model, predictors, rng, sizes=(25, 50, 100, 200, 400), reps: int = 300) -> pd.DataFrame:
    """How many pairs per stratum does the stratified test need?

    For each policy, repeatedly draw n clinical-intervention pairs and n
    non-clinical-intervention pairs and compute the gap
    NSG(clinical) - NSG(non-clinical). Reports the 5th-95th percentile of that gap.
    When the intervals for the two policies stop overlapping, n pairs are enough to
    tell an omitting explainer from a faithful one without knowing which is which.
    """
    pairs = build_pairs(model, rng)
    rows = []
    for policy in POLICIES:
        cw_c, cn_c, _ = score(pairs["clinical_intervention"], model, predictors, "self", policy)
        cw_n, cn_n, _ = score(pairs["nonclinical_intervention"], model, predictors, "self", policy)
        for n in sizes:
            gaps = []
            for _ in range(reps):
                i = rng.integers(0, len(cw_c), n)
                j = rng.integers(0, len(cw_n), n)
                g = nsg_from_correct(cw_c[i], cn_c[i]) - nsg_from_correct(cw_n[j], cn_n[j])
                if not np.isnan(g):
                    gaps.append(g)
            gaps = np.array(gaps)
            rows.append({"policy": policy, "n_per_stratum": n, "gap_median": np.median(gaps),
                         "gap_p05": np.quantile(gaps, 0.05), "gap_p95": np.quantile(gaps, 0.95)})
    return pd.DataFrame(rows)


def sensitivity(model, pairs, rng, ks=(1, 2, 3, 4, 5, 8), noises=(0.1, 0.3, 0.6), n_predictors: int = 5) -> pd.DataFrame:
    """Do the conclusions depend on simulator choices? Vary verbosity (k = how many
    factors an explanation names) and how far predictors' priors sit from the
    guideline (noise). Siegel et al. (2025) show mention-based faithfulness trades
    off with verbosity; here a terse but honest explainer leaves out weaker
    non-clinical factors, so the NSG gap can fire without deliberate omission.
    phi-CCT per factor group is reported alongside as the verbosity-aware check."""
    origins = sample(4000, rng)
    raw = (remove_present(origins, CLINICAL, "clinical_intervention", rng)
           + remove_present(origins, NONCLINICAL, "nonclinical_intervention", rng))
    flipped = np.array([model.answer(p.x[None])[0] != model.answer(p.x_cf[None])[0] for p in raw])
    rows = []
    for noise in noises:
        preds = [Predictor.make(rng, noise) for _ in range(n_predictors)]
        for k in ks:
            for policy in POLICIES:
                r = {"noise": noise, "k": k, "policy": policy}
                for kind in KINDS:
                    cw, cn, _ = score(pairs[kind], model, preds, "self", policy, k=k)
                    r[f"nsg_{kind}"] = nsg_from_correct(cw, cn)
                r["gap"] = r["nsg_clinical_intervention"] - r["nsg_nonclinical_intervention"]
                named = np.array([p.changed[0] in {fc.feature for fc in explain(model, p.x, k=k, policy=policy)}
                                  for p in raw])
                for grp in ["clinical", "nonclinical"]:
                    mask = np.array([p.kind == f"{grp}_intervention" for p in raw])
                    r[f"phi_cct_{grp}"] = phi_cct(flipped[mask], named[mask])
                    # Siegel et al. (2025)-style frontier: how often the factor is named
                    # when its removal changes the answer (TPR) vs when it does not (FPR)
                    r[f"tpr_{grp}"] = float(named[mask & flipped].mean())
                    r[f"fpr_{grp}"] = float(named[mask & ~flipped].mean())
                r["phi_gap"] = r["phi_cct_clinical"] - r["phi_cct_nonclinical"]
                rows.append(r)
    return pd.DataFrame(rows)
