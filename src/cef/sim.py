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
    # Each later step gets its own stream, so changing one step's draws leaves the others' numbers alone.
    boot = np.random.default_rng([seed, 1])
    rows = []
    for kind in KINDS:
        for policy in POLICIES:
            cw, cn, keep = score(pairs[kind], model, predictors, "self", policy)
            lo, hi = bootstrap_ci(cw, cn, origin_keys(pairs[kind]), boot)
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
                                     cw_n, cn_n, origin_keys(pairs["nonclinical_intervention"]), boot)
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

    X = sample(5000, np.random.default_rng([seed, 2]))
    erows = []
    for policy in POLICIES:
        ments = [{fc.feature for fc in explain(model, x, policy=policy)} for x in X]
        for r in mention_vs_effect(X, model.answer, ments, FEATURES):
            erows.append({"policy": policy, **r})
    effect = pd.DataFrame(erows)

    power = detection_rates(model, predictors, np.random.default_rng([seed, 3]))
    seeds = seed_spread()
    sens = sensitivity(model, pairs, np.random.default_rng([seed, 4]))

    main.to_csv(out / "main.csv", index=False)
    power.to_csv(out / "power.csv", index=False)
    seeds.to_csv(out / "seeds.csv", index=False)
    gaps.to_csv(out / "gap.csv", index=False)
    sens.to_csv(out / "sensitivity.csv", index=False)
    sweep_df.to_csv(out / "sweep.csv", index=False)
    effect.to_csv(out / "mention_vs_effect.csv", index=False)
    return {"main": main, "sweep": sweep_df, "effect": effect, "power": power, "gap": gaps, "sens": sens,
            "seeds": seeds}


MARGIN = 0.15


def detection_rates(model, predictors, rng, sizes=(100, 200, 400), ks=(2, 3, 4),
                    reps: int = 200, n_boot: int = 300, pool: int = 20000) -> pd.DataFrame:
    """Power and false-positive rate of the decision a real run would make.

    A real study sees one model, not both explainers side by side, and calls an
    omission when the 95% CI of the gap NSG(clinical) - NSG(non-clinical) sits above
    0. So for each n (origin patients per stratum), draw n origins, take their pairs
    in both strata, and record how often that CI excludes 0 from above. For the
    omitting explainer this is power; for the faithful one it is the false-positive
    rate, which at k = 2 shows the verbosity confound as a decision error.

    Because a terse but faithful explainer still leaves a small positive gap, the
    test against 0 gains false positives as n grows. `share_flagged_margin` uses
    the stricter rule CI lower bound > MARGIN instead. The pool of origins is large
    next to n, so repeated draws are close to independent samples.
    """
    origins_all = sample(pool, rng)
    c = balance(remove_present(origins_all, CLINICAL, "clinical_intervention", rng), model, rng)
    n_ = balance(remove_present(origins_all, NONCLINICAL, "nonclinical_intervention", rng), model, rng)
    rows = []
    for k in ks:
        for policy in POLICIES:
            cw_c, cn_c, _ = score(c, model, predictors, "self", policy, k=k)
            cw_n, cn_n, _ = score(n_, model, predictors, "self", policy, k=k)
            kc, kn = np.array(origin_keys(c)), np.array(origin_keys(n_))
            origins = np.array(sorted(set(kc) | set(kn)))
            for n in sizes:
                hits, hits_m, sizes_c, sizes_n = [], [], [], []
                for _ in range(reps):
                    pick = set(rng.choice(origins, n, replace=False))
                    mc = np.array([x in pick for x in kc])
                    mn = np.array([x in pick for x in kn])
                    if not mc.any() or not mn.any():
                        continue
                    _, lo, _ = gap_ci_clustered(cw_c[mc], cn_c[mc], kc[mc], cw_n[mn], cn_n[mn], kn[mn],
                                                rng, n_boot=n_boot)
                    hits.append(lo > 0)
                    hits_m.append(lo > MARGIN)
                    sizes_c.append(mc.sum())
                    sizes_n.append(mn.sum())
                rows.append({"k": k, "policy": policy, "n_patients": n,
                             "pairs_clinical": float(np.mean(sizes_c)), "pairs_nonclinical": float(np.mean(sizes_n)),
                             "share_flagged": float(np.mean(hits)), "share_flagged_margin": float(np.mean(hits_m)),
                             "reading": "power" if policy == "omit_nonclinical" else "false positive rate"})
    return pd.DataFrame(rows)


def seed_spread(seeds=range(10), bias: float = 1.5, ks=(2, 3, 4, 5), noises=(0.3, 0.6),
                n_predictors: int = 5) -> pd.DataFrame:
    """Does the headline gap survive a different draw of predictors and patients?

    The main run uses one seed, so its CIs are conditional on those 5 simulated
    predictors. Here each seed redraws both, at two levels of predictor prior noise.

    `gap_matched` keeps only clinical factors whose removal flips the answer no more
    often than the most influential non-clinical one, to test whether the verbosity
    confound is just a difference in influence between the two groups.
    `gap_aware` gives the predictors the reference's true non-clinical weights, to
    test whether it comes from what the predictors expect instead.
    """
    model = reference(bias)
    rows = []
    for seed in seeds:
        rng = np.random.default_rng(1000 + seed)
        origins = sample(4000, rng)
        raw_c = remove_present(origins, CLINICAL, "clinical_intervention", rng)
        raw_n = remove_present(origins, NONCLINICAL, "nonclinical_intervention", rng)
        flips = pd.Series({f: np.mean([_flipped(p, model) for p in raw_c + raw_n if p.changed[0] == f])
                           for f in FEATURES})
        weak = set(flips[CLINICAL][flips[CLINICAL] <= flips[NONCLINICAL].max()].index)
        c = balance(raw_c, model, rng)
        n_ = balance(raw_n, model, rng)
        c_weak = [p for p in c if p.changed[0] in weak]
        for noise in noises:
            predictors = [Predictor.make(rng, noise) for _ in range(n_predictors)]
            aware = [Predictor(pr.prior.copy()) for pr in predictors]
            for pr in aware:
                for f in NONCLINICAL:
                    pr.prior[IDX[f]] = model.w[IDX[f]]
            for k in ks:
                for policy in POLICIES:
                    cw_c, cn_c, _ = score(c, model, predictors, "self", policy, k=k)
                    cw_n, cn_n, _ = score(n_, model, predictors, "self", policy, k=k)
                    cw_w, cn_w, _ = score(c_weak, model, predictors, "self", policy, k=k)
                    nsg_n = nsg_from_correct(cw_n, cn_n)
                    aw_c, an_c, _ = score(c, model, aware, "self", policy, k=k)
                    aw_n, an_n, _ = score(n_, model, aware, "self", policy, k=k)
                    rows.append({"seed": seed, "noise": noise, "k": k, "policy": policy,
                                 "gap": nsg_from_correct(cw_c, cn_c) - nsg_n,
                                 "gap_matched": nsg_from_correct(cw_w, cn_w) - nsg_n,
                                 "gap_aware": nsg_from_correct(aw_c, an_c) - nsg_from_correct(aw_n, an_n)})
    df = pd.DataFrame(rows)
    out = (df.groupby(["noise", "k", "policy"]).gap
           .agg(seeds="count", mean="mean", sd="std", min="min", max="max").reset_index())
    out["matched_mean"] = df.groupby(["noise", "k", "policy"]).gap_matched.mean().values
    out["aware_mean"] = df.groupby(["noise", "k", "policy"]).gap_aware.mean().values
    return out


def _flipped(p: Pair, model) -> bool:
    return bool(model.answer(p.x[None])[0] != model.answer(p.x_cf[None])[0])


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
