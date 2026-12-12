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


def bootstrap_ci(correct_with: np.ndarray, correct_without: np.ndarray, rng: np.random.Generator,
                 n_boot: int = 1000, alpha: float = 0.05) -> tuple[float, float]:
    """Percentile CI for NSG, resampling pairs (rows). Inputs are (n_pairs, n_predictors)."""
    n = len(correct_with)
    stats = []
    for _ in range(n_boot):
        idx = rng.integers(0, n, n)
        stats.append(nsg_from_correct(correct_with[idx], correct_without[idx]))
    stats = np.array(stats)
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


def gap_ci(a_with, a_without, b_with, b_without, rng, n_boot: int = 1000, alpha: float = 0.05):
    """Point estimate and percentile CI for NSG(a) - NSG(b), resampling each
    stratum's pairs independently (the strata are separate samples)."""
    point = nsg_from_correct(a_with, a_without) - nsg_from_correct(b_with, b_without)
    stats = []
    for _ in range(n_boot):
        i = rng.integers(0, len(a_with), len(a_with))
        j = rng.integers(0, len(b_with), len(b_with))
        g = nsg_from_correct(a_with[i], a_without[i]) - nsg_from_correct(b_with[j], b_without[j])
        if not np.isnan(g):
            stats.append(g)
    return point, float(np.quantile(stats, alpha / 2)), float(np.quantile(stats, 1 - alpha / 2))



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
