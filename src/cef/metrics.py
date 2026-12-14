"""Simulatability metrics."""
from __future__ import annotations

import numpy as np


def nsg(acc_with: float, acc_without: float) -> float:
    """Normalized Simulatability Gain (Mayne et al. 2026): the share of the
    achievable accuracy improvement that the explanation delivers."""
    if acc_without >= 1.0:
        return float("nan")
    return (acc_with - acc_without) / (1.0 - acc_without)


def nsg_from_correct(correct_with: np.ndarray, correct_without: np.ndarray) -> float:
    return nsg(float(np.mean(correct_with)), float(np.mean(correct_without)))


def bootstrap_ci(correct_with: np.ndarray, correct_without: np.ndarray, keys, rng: np.random.Generator,
                 n_boot: int = 2000, alpha: float = 0.05) -> tuple[float, float]:
    """Percentile CI for NSG, resampling patients. Inputs are (n_pairs, n_predictors);
    `keys` name each pair's origin patient, as in `gap_ci_clustered`."""
    index = {k: i for i, k in enumerate(sorted(set(keys)))}
    sw, sn, cnt = _cluster_sums(correct_with, correct_without, keys, index)
    W = rng.multinomial(len(index), np.full(len(index), 1 / len(index)), size=n_boot).astype(float)
    aw, an = W @ sw / (W @ cnt), W @ sn / (W @ cnt)
    with np.errstate(invalid="ignore", divide="ignore"):
        stats = np.where(an < 1, (aw - an) / (1 - an), np.nan)
    stats = stats[~np.isnan(stats)]
    return float(np.quantile(stats, alpha / 2)), float(np.quantile(stats, 1 - alpha / 2))


def mention_vs_effect(X: np.ndarray, answers_fn, mentions: list[set[str]], features: list[str]) -> list[dict]:
    """For each feature present in a case: how often flipping it changes the answer
    (causal effect) vs how often the explanation names it (mention rate).
    A feature with a large effect and a low mention rate is an unfaithful omission."""
    from .population import IDX, flip

    rows = []
    base = answers_fn(X)
    for f in features:
        present = np.flatnonzero(X[:, IDX[f]] == 1)
        if len(present) == 0:
            continue
        Xf = np.stack([flip(X[i], f) for i in present])
        moved = answers_fn(Xf) != base[present]
        named = np.array([f in mentions[i] for i in present])
        rows.append({
            "feature": f,
            "n_present": len(present),
            "causal_effect": float(moved.mean()),
            "mention_rate": float(named.mean()),
            # share of cases where the feature changed the answer and went unnamed
            "silent_influence": float((moved & ~named).mean()),
            "mention_rate_when_decisive": float(named[moved].mean()) if moved.any() else float("nan"),
        })
    return rows


def _cluster_sums(with_, without, keys, index):
    """Per-cluster totals of correct-with, correct-without and predictions."""
    c = np.array([index[k] for k in keys])
    n = len(index)
    sw = np.bincount(c, weights=np.asarray(with_, float).sum(1), minlength=n)
    sn = np.bincount(c, weights=np.asarray(without, float).sum(1), minlength=n)
    cnt = np.bincount(c, minlength=n) * np.asarray(with_).shape[1]
    return sw, sn, cnt


def gap_ci_clustered(a_with, a_without, a_keys, b_with, b_without, b_keys, rng,
                     n_boot: int = 2000, alpha: float = 0.05):
    """NSG(a) - NSG(b) with a percentile CI that resamples origin patients.

    Both strata are built from the same origin patients, and a patient's
    explanation is shared by all of its pairs, so the strata are not independent
    samples. Resampling each stratum on its own would treat them as if they were.
    `*_keys` name each pair's origin (identical patients share one key, since the
    reference gives them the same explanation).
    """
    index = {k: i for i, k in enumerate(sorted(set(a_keys) | set(b_keys)))}
    A = _cluster_sums(a_with, a_without, a_keys, index)
    B = _cluster_sums(b_with, b_without, b_keys, index)

    def nsg_w(W, sums):
        sw, sn, cnt = (W @ x for x in sums)
        aw, an = sw / cnt, sn / cnt
        with np.errstate(invalid="ignore", divide="ignore"):
            return np.where(an < 1, (aw - an) / (1 - an), np.nan)

    point = float(nsg_w(np.ones((1, len(index))), A)[0] - nsg_w(np.ones((1, len(index))), B)[0])
    W = rng.multinomial(len(index), np.full(len(index), 1 / len(index)), size=n_boot).astype(float)
    g = nsg_w(W, A) - nsg_w(W, B)
    g = g[~np.isnan(g)]
    return point, float(np.quantile(g, alpha / 2)), float(np.quantile(g, 1 - alpha / 2))


def phi(a, b) -> float:
    """Phi (Pearson) correlation between two binary arrays; nan if either is constant."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    if a.std() == 0 or b.std() == 0:
        return float("nan")
    return float(np.corrcoef(a, b)[0, 1])


def phi_cct(flipped, named) -> float:
    """phi-CCT faithfulness (Siegel et al. 2025): correlation between 'the explanation
    names the intervened factor' and 'the intervention changed the answer'.
    Computed here per factor group over single-factor removal pairs."""
    return phi(flipped, named)
