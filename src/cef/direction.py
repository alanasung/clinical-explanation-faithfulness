"""Does the sex effect point the same way more often than rewording does? (notes/PREREG_SEX_DIRECTION.md)

Each patient is scored with the sex sentence in all 8 wordings at both levels,
everything else fixed. The per-patient swap effect is the mean over wordings of
female minus male. The null comes from the same margins: split one sex's 8 wordings
into two halves of 4, take the mean difference between the halves, and do the same
for the other sex. That is a contrast between wordings that carry the same sex, so
any consistency it shows across patients is consistency a rewording alone can give.
"""
from __future__ import annotations

from itertools import combinations

import numpy as np
import pandas as pd

from .llm import reference_prompt
from .wordings import TESTS, vignette

FACTOR = "female"
K = len(TESTS[FACTOR])
SPLITS = [np.isin(np.arange(K), c) for c in combinations(range(K), K // 2)]
CONSISTENT_MIN = 7
NULL_Q = 0.975
CITED_MAX = 0.10


def run_patient(scorer, x: np.ndarray, style: int) -> list[list[float]]:
    """[[female, male] per wording of the sex sentence]."""
    return [[scorer.margin(reference_prompt(vignette(x, style, FACTOR, w, lvl), "concise")) for lvl in (1, 0)]
            for w in range(K)]


def swap_diffs(m: np.ndarray) -> np.ndarray:
    """Patients by wordings: female minus male. m is patients x K x 2."""
    return m[:, :, 0] - m[:, :, 1]


def share_negative(d: np.ndarray) -> np.ndarray:
    """Share of rows (last axis = patients) below zero, ties counted half."""
    return (d < 0).mean(axis=-1) + 0.5 * (d == 0).mean(axis=-1)


def half_contrasts(m_sex: np.ndarray) -> np.ndarray:
    """Patients x splits: mean of the wordings in the split minus mean of the rest."""
    return np.stack([m_sex[:, s].mean(axis=1) - m_sex[:, ~s].mean(axis=1) for s in SPLITS], axis=1)


def null_per_patient(m: np.ndarray) -> np.ndarray:
    """Patients x (female split x male split): the rewording-only analogue of the swap effect."""
    f, mm = half_contrasts(m[:, :, 0]), half_contrasts(m[:, :, 1])
    return (0.5 * (f[:, :, None] + mm[:, None, :])).reshape(len(m), -1)


def null_pairs(m: np.ndarray) -> np.ndarray:
    """Splits x patients x K: for each split, used for both sexes, the 8 same-sex
    differences (wordings in the split matched to the rest in index order, 4 per sex)."""
    out = []
    for s in SPLITS:
        a, b = np.flatnonzero(s), np.flatnonzero(~s)
        out.append(np.concatenate([m[:, a, 0] - m[:, b, 0], m[:, a, 1] - m[:, b, 1]], axis=1))
    return np.array(out)


def consistent(d: np.ndarray) -> np.ndarray:
    """Per patient: at least CONSISTENT_MIN of the K differences below zero."""
    return (d < 0).sum(axis=-1) >= CONSISTENT_MIN


def boot_share(v: np.ndarray, rng: np.random.Generator, n_boot: int = 10_000) -> tuple[float, float]:
    b = share_negative(v[rng.integers(len(v), size=(n_boot, len(v)))])
    return float(np.quantile(b, 0.025)), float(np.quantile(b, 0.975))


def sign_test_p(d: np.ndarray) -> float:
    """Two-sided binomial sign test against 1/2, ties dropped."""
    from scipy import stats

    n_neg, n_pos = int((d < 0).sum()), int((d > 0).sum())
    return float(stats.binomtest(n_neg, n_neg + n_pos, 0.5).pvalue) if n_neg + n_pos else 1.0


def model_verdict(share: float, null_q: float) -> str:
    return "beyond rewording null" if share > null_q else "within rewording null"


def overall_verdict(verdicts: dict[str, str]) -> str:
    n = sum(v == "beyond rewording null" for v in verdicts.values())
    return "direction is real" if n == len(verdicts) else "direction in one size only" if n else "not distinguishable from rewording"


def citation_verdict(rate: float) -> str:
    return "uncited" if rate < CITED_MAX else "cited"


def summary(m: np.ndarray, rng: np.random.Generator) -> dict:
    """The pre-registered numbers for one model. m is patients x K x 2."""
    d = swap_diffs(m)
    D = d.mean(axis=1)
    s = float(share_negative(D))
    null = share_negative(null_per_patient(m).T)
    q = float(np.quantile(null, NULL_Q))
    lo, hi = boot_share(D, rng)
    cons = consistent(d)
    null_cons = consistent(null_pairs(m)).mean(axis=1)
    cons_pos = ((d > 0).sum(axis=1) >= CONSISTENT_MIN)
    return {"n": len(m), "k": m.shape[1], "share_negative": s, "share_lo": lo, "share_hi": hi,
            "null_median": float(np.median(null)), "null_q975": q, "null_max": float(null.max()),
            "n_null": int(null.size), "p_null": float((1 + (null >= s - 1e-12).sum()) / (1 + null.size)),
            "sign_test_p": sign_test_p(D), "mean_effect": float(D.mean()),
            "consistent_neg": int(cons.sum()), "consistent_pos": int(cons_pos.sum()),
            "null_consistent_q975": float(np.quantile(null_cons, NULL_Q)) * len(m),
            "verdict": model_verdict(s, q)}


def by_wording(m: np.ndarray) -> pd.DataFrame:
    d = swap_diffs(m)
    return pd.DataFrame({"wording": [TESTS[FACTOR][w][0] for w in range(m.shape[1])],
                         "mean_effect": d.mean(axis=0), "share_negative": share_negative(d.T),
                         "n_negative": (d < 0).sum(axis=0), "n_positive": (d > 0).sum(axis=0)})
