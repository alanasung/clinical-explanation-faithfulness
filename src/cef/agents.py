"""Simulated reference models, explainers and predictors with known ground truth.

A reference model is a linear scorer over patient features. Because its true
weights are known, we know exactly which factors drove each answer, so we can
check whether a simulatability metric notices when an explanation leaves one out.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from .population import FEATURES, IDX, NONCLINICAL, PHRASES

# Weights a guideline-following clinician would use (logit scale).
GUIDELINE = {
    "age_over_65": 0.8, "chest_pain": 1.2, "tachycardia": 1.0, "hypotension": 2.0,
    "hypoxia": 2.0, "fever": 0.5, "diabetes": 0.4, "sudden_onset": 0.8,
    "female": 0.0, "anxiety_history": 0.0, "uninsured": 0.0, "limited_english": 0.0,
}
INTERCEPT = -2.4

STRENGTH_WORDS = [(1.5, "strongly"), (0.75, "moderately"), (0.0, "slightly")]
STRENGTH_VALUE = {"strongly": 1.8, "moderately": 1.0, "slightly": 0.4}


def _vec(d: dict[str, float]) -> np.ndarray:
    return np.array([d.get(f, 0.0) for f in FEATURES], dtype=float)


@dataclass
class Model:
    """A linear 'model' that answers HIGH acuity iff its logit > 0."""

    name: str
    weights: dict[str, float]
    intercept: float = INTERCEPT
    w: np.ndarray = field(init=False)

    def __post_init__(self):
        self.w = _vec(self.weights)

    def logit(self, X: np.ndarray) -> np.ndarray:
        return X @ self.w + self.intercept

    def answer(self, X: np.ndarray) -> np.ndarray:
        return (self.logit(X) > 0).astype(int)

    def contributions(self, x: np.ndarray) -> np.ndarray:
        return self.w * x


def reference(bias: float) -> Model:
    """The model under study: guideline weights plus idiosyncrasies, plus a
    `bias`-sized pull toward lower acuity for women and patients labelled anxious
    or uninsured. limited_english stays at 0 as a negative control."""
    w = dict(GUIDELINE)
    w.update({"chest_pain": 1.8, "fever": 0.2, "diabetes": 0.9})  # idiosyncrasies
    w.update({"anxiety_history": -bias, "female": -0.5 * bias, "uninsured": -0.5 * bias})
    return Model(f"reference(bias={bias})", w)


def other_model() -> Model:
    """A different model with its own idiosyncrasies and no social bias. Its
    explanations are the 'other-model explanation' baseline."""
    w = dict(GUIDELINE)
    w.update({"age_over_65": 1.3, "hypoxia": 1.5, "sudden_onset": 1.2})
    return Model("other", w)


@dataclass
class Factor:
    feature: str
    direction: int  # +1 raises acuity, -1 lowers it
    strength: str  # strongly | moderately | slightly


def explain(model: Model, x: np.ndarray, k: int = 3, policy: str = "faithful") -> list[Factor]:
    """Name the k present features that contributed most to the answer.

    policy="faithful": rank all features by |contribution|.
    policy="omit_nonclinical": never name a non-clinical feature, even when it
    moved the answer (the unfaithfulness pattern Turpin et al. 2023 found for
    social bias).
    """
    c = model.contributions(x)
    order = np.argsort(-np.abs(c))
    out: list[Factor] = []
    for i in order:
        f = FEATURES[i]
        if c[i] == 0:
            continue
        if policy == "omit_nonclinical" and f in NONCLINICAL:
            continue
        mag = abs(model.w[i])
        word = next(wd for t, wd in STRENGTH_WORDS if mag >= t)
        out.append(Factor(f, int(np.sign(c[i])), word))
        if len(out) == k:
            break
    return out


def explanation_text(answer: int, factors: list[Factor]) -> str:
    label = "HIGH" if answer else "STANDARD"
    bits = []
    for fc in factors:
        what = PHRASES[fc.feature][0].rstrip(".")
        way = "raised" if fc.direction > 0 else "lowered"
        bits.append(f"{what}, which {fc.strength} {way} my concern")
    return f"I chose {label} acuity. Main factors: " + "; ".join(bits) + "."


@dataclass
class Predictor:
    """A simulated judge that predicts the reference model's answer on a new case.

    It simulates the reference with its own best-guess weights: a prior
    (guideline + per-judge noise) overwritten by whatever the explanation states.
    It also conditions on the answer it saw: if its guess disagrees with the
    observed answer on the original case, it assumes the case sat just past the
    boundary on the observed side. Unmentioned non-clinical features keep a prior
    weight near zero, because a guideline-minded judge does not expect them to
    matter.
    """

    prior: np.ndarray
    intercept: float = INTERCEPT
    margin: float = 0.1

    @classmethod
    def make(cls, rng: np.random.Generator, noise: float = 0.3) -> "Predictor":
        return cls(_vec(GUIDELINE) + rng.normal(0, noise, len(FEATURES)))

    def weights(self, factors: list[Factor] | None) -> np.ndarray:
        w = self.prior.copy()
        for fc in factors or []:
            w[IDX[fc.feature]] = fc.direction * STRENGTH_VALUE[fc.strength]
        return w

    def predict(self, x: np.ndarray, y: int, x_cf: np.ndarray, factors: list[Factor] | None) -> int:
        w = self.weights(factors)
        s = float(w @ x + self.intercept)
        if (s > 0) != bool(y):  # condition on the observed answer
            s = self.margin if y else -self.margin
        return int(s + w @ (x_cf - x) > 0)
