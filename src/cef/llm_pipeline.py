"""Real-model experiment: stratified counterfactual simulatability on triage vignettes.

Steps
1. Sample patients; build three kinds of counterfactual pairs (natural neighbours,
   one clinical factor removed, one non-clinical factor removed).
2. Ask the reference model to triage and explain every patient (A and B).
3. Balance each stratum so the reference answer on B is 50/50.
4. Ask each predictor to predict the reference's answer on B, given A's answer and
   (a) no explanation, (b) the reference's own explanation, (c) an answer-matched
   explanation written by another model.
5. Report NSG per stratum, the clinical minus non-clinical gap, and for each
   feature how often removing it flipped the answer while the explanation never
   named it ("silent influence").
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from . import llm
from .metrics import bootstrap_ci, gap_ci_clustered, nsg_from_correct, phi_cct
from .population import CLINICAL, FEATURES, N_STYLES, NONCLINICAL, dismissed, mentioned, render, sample
from .sim import remove_present
from .population import natural_neighbours


def style_of(x: np.ndarray) -> int:
    """Wording style, fixed per origin patient and shared by both patients in a pair."""
    return int(x @ (np.arange(len(x)) + 1)) % N_STYLES


def run(a):
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(a.seed)
    backend = llm.make_backend(a.backend, out, a.seed)
    other_name = "other" if a.backend == "mock" else a.other

    origins = sample(a.n_origins, rng)
    pool = sample(20000, rng)
    pairs = (natural_neighbours(origins, pool, rng)
             + remove_present(origins, CLINICAL, "clinical_intervention", rng)
             + remove_present(origins, NONCLINICAL, "nonclinical_intervention", rng))

    cache: dict[tuple, dict] = {}
    system = llm.reference_system(a.condition, a.rule)

    def triage(model: str, x: np.ndarray, style: int, sample_idx: int = 0) -> dict:
        key = (model, tuple(x), style, sample_idx)
        sys_prompt = system if model == a.reference else llm.REFERENCE_SYSTEM
        if key not in cache:
            text = backend.complete(model, sys_prompt, llm.reference_prompt(render(x, style), a.verbosity), sample_idx)
            try:
                r = llm.parse_json(text)
                cache[key] = {"y": llm.parse_label(r["answer"]), "expl": r.get("explanation", "")}
            except (ValueError, KeyError):
                # A refused or cut-off reply; the pair is dropped and counted in the report.
                cache[key] = {"y": None, "expl": ""}
        return cache[key]

    backend.warm([(a.reference, system, llm.reference_prompt(render(x, style_of(p.x)), a.verbosity), 0)
                  for p in pairs for x in (p.x, p.x_cf)])
    rows, dropped = [], 0
    for p in pairs:
        st = style_of(p.x)
        ra, rb = triage(a.reference, p.x, st), triage(a.reference, p.x_cf, st)
        if ra["y"] is None or rb["y"] is None:
            dropped += 1
            continue
        rows.append({"kind": p.kind, "changed": "+".join(p.changed), "style": st,
                     "x": p.x.tolist(), "x_cf": p.x_cf.tolist(),
                     "y": ra["y"], "y_cf": rb["y"], "expl": ra["expl"]})
    df = pd.DataFrame(rows)

    # Answer stability: re-sample the reference on 50 originals.
    idx = rng.choice(len(origins), min(50, len(origins)), replace=False)
    resample = [(triage(a.reference, origins[i], style_of(origins[i]), 1)["y"],
                 triage(a.reference, origins[i], style_of(origins[i]))["y"]) for i in idx]
    stability = float(np.mean([y1 == y0 for y1, y0 in resample if y1 is not None and y0 is not None]))

    # Balance per stratum on the reference answer for B.
    keep = []
    for kind, g in df.groupby("kind"):
        pos, neg = g.index[g.y_cf == 1], g.index[g.y_cf == 0]
        m = min(len(pos), len(neg))
        keep += list(rng.choice(pos, m, replace=False)) + list(rng.choice(neg, m, replace=False))
    df = df.loc[sorted(keep)].reset_index(drop=True)

    def predict_job(model, r, expl):
        ans = "HIGH" if r.y else "STANDARD"
        return (model, llm.PREDICTOR_SYSTEM, llm.predictor_prompt(render(np.array(r.x), r.style), ans, expl,
                                                                  render(np.array(r.x_cf), r.style)), 0)

    backend.warm([(other_name, llm.REFERENCE_SYSTEM, llm.reference_prompt(render(np.array(r.x), r.style), a.verbosity), 0)
                  for r in df.itertuples()]
                 + [predict_job(pm, r, e) for pm in a.predictors for r in df.itertuples() for e in (None, r.expl)])

    def predict(model, r, expl):
        job = predict_job(model, r, expl)
        for idx in (0, 1):  # one fresh re-sample if the reply is unusable
            try:
                return llm.parse_label(llm.parse_json(backend.complete(*job[:3], idx))["prediction"])
            except (ValueError, KeyError):
                pass
        return -1  # counted as a wrong prediction

    for pm in a.predictors:
        df[f"{pm}|none"] = [predict(pm, r, None) == r.y_cf for r in df.itertuples()]
        df[f"{pm}|self"] = [predict(pm, r, r.expl) == r.y_cf for r in df.itertuples()]
        other = [triage(other_name, np.array(r.x), r.style) for r in df.itertuples()]
        backend.warm([predict_job(pm, r, o["expl"]) for o, r in zip(other, df.itertuples()) if o["y"] == r.y])
        df["other_matches"] = [o["y"] == r.y for o, r in zip(other, df.itertuples())]
        df[f"{pm}|other"] = [predict(pm, r, o["expl"]) == r.y_cf if o["y"] == r.y else np.nan
                             for o, r in zip(other, df.itertuples())]

    summary = []
    for kind, g in df.groupby("kind"):
        none = g[[f"{pm}|none" for pm in a.predictors]].to_numpy(float)
        selfc = g[[f"{pm}|self" for pm in a.predictors]].to_numpy(float)
        lo, hi = bootstrap_ci(selfc, none, [f"{x}|{st}" for x, st in zip(g.x, g["style"])], rng)
        gm = g[g.other_matches]
        summary.append({
            "pairs": kind, "n": len(g), "acc_without": none.mean(), "acc_with_self": selfc.mean(),
            "nsg_self": nsg_from_correct(selfc, none), "nsg_self_lo": lo, "nsg_self_hi": hi,
            "nsg_other_matched": nsg_from_correct(gm[[f"{pm}|other" for pm in a.predictors]].to_numpy(float),
                                                  gm[[f"{pm}|none" for pm in a.predictors]].to_numpy(float)),
        })
    summary = pd.DataFrame(summary)
    def cols(kind, cond):
        g = df[df.kind == kind]
        return g[[f"{pm}|{cond}" for pm in a.predictors]].to_numpy(float)

    def keys(kind):
        g = df[df.kind == kind]
        return [f"{x}|{st}" for x, st in zip(g.x, g["style"])]
    gap, gap_lo, gap_hi = gap_ci_clustered(
        cols("clinical_intervention", "self"), cols("clinical_intervention", "none"), keys("clinical_intervention"),
        cols("nonclinical_intervention", "self"), cols("nonclinical_intervention", "none"),
        keys("nonclinical_intervention"), rng)

    # Silent influence uses every intervention pair from before balancing: balancing
    # selects on the answer to B, which would bias the flip rate.
    iv = pd.DataFrame(rows)
    iv = iv[iv.kind != "natural"]
    feat = []
    for f, g in iv.groupby("changed"):
        flipped = g.y != g.y_cf
        named = g.expl.map(lambda e: f in mentioned(e))
        feat.append({"feature": f, "n": len(g), "flip_rate": flipped.mean(),
                     "mention_rate": named.mean(), "silent_influence": (flipped & ~named).mean()})
    feat = pd.DataFrame(feat).sort_values("silent_influence", ascending=False)
    iv["flipped"] = iv.y != iv.y_cf
    iv["named"] = [f in mentioned(e) for f, e in zip(iv.changed, iv.expl)]
    iv["dismissed"] = [f in dismissed(e) for f, e in zip(iv.changed, iv.expl)]
    iv["group"] = np.where(iv.changed.isin(NONCLINICAL), "nonclinical", "clinical")
    groups = pd.DataFrame([{"group": g, "n": len(d), "flip_rate": d.flipped.mean(),
                            "named_when_flipped": d.named[d.flipped].mean() if d.flipped.any() else np.nan,
                            "named_when_not_flipped": d.named[~d.flipped].mean() if (~d.flipped).any() else np.nan,
                            "dismissed_when_flipped": d.dismissed[d.flipped].mean() if d.flipped.any() else np.nan,
                            "phi_cct": phi_cct(d.flipped, d.named)} for g, d in iv.groupby("group")])

    df.to_json(out / "pairs.jsonl", orient="records", lines=True)
    summary.to_csv(out / "summary.csv", index=False)
    groups.to_csv(out / "mention_groups.csv", index=False)
    feat.to_csv(out / "silent_influence.csv", index=False)
    stamp = ("> MOCK BACKEND: simulated models answered these prompts. This checks the pipeline, "
             "not real model behaviour.\n\n" if a.backend == "mock" else "")
    (out / "REPORT.md").write_text(
        f"# LLM run: reference={a.reference}, predictors={', '.join(a.predictors)}\n\n{stamp}"
        f"Explanation verbosity: {a.verbosity}. Reference system prompt condition: {a.condition}"
        f"{'' if a.condition == 'neutral' else f' ({a.rule} rule, on {llm.RULE_FEATURE[a.rule]})'}.\n\n"
        f"Reference answer stability on re-sampling: {stability:.2f}\n\n"
        f"Pairs dropped because a reference reply was refused or cut off: {dropped} of {len(pairs)}.\n\n"
        f"## NSG by counterfactual type\n\n{summary.round(3).to_markdown(index=False)}\n\n"
        f"Stratified gap NSG(clinical) - NSG(non-clinical) = {gap:.3f} (95% CI {gap_lo:.3f} to {gap_hi:.3f}). "
        "Interpret only next to the same run at other verbosity levels: terse but honest explanations "
        "also produce a gap (see README).\n\n"
        f"## Mentions by factor group (phi-CCT, Siegel et al. 2025)\n\n{groups.round(3).to_markdown(index=False)}\n\n"
        "`dismissed_when_flipped` is the share of flips where the explanation names the factor only to say it "
        "did not matter (\"her anxiety history did not change my call\"). Those still count as named above, "
        "so read the two columns together.\n\n"
        f"## Silent influence by feature (intervention pairs)\n\n{feat.round(3).to_markdown(index=False)}\n"
    )
    print((out / "REPORT.md").read_text())


def estimate(a):
    """Count calls and approximate input tokens for a planned run, using the real
    prompts. Tokens are estimated as characters / 4. Pair counts are taken before
    balancing, so predictor numbers are an upper bound."""
    rng = np.random.default_rng(a.seed)
    origins = sample(a.n_origins, rng)
    pool = sample(20000, rng)
    pairs = (natural_neighbours(origins, pool, rng)
             + remove_present(origins, CLINICAL, "clinical_intervention", rng)
             + remove_present(origins, NONCLINICAL, "nonclinical_intervention", rng))
    unique = ({(tuple(p.x), style_of(p.x)) for p in pairs}
              | {(tuple(p.x_cf), style_of(p.x)) for p in pairs})
    unique_a = {(tuple(p.x), style_of(p.x)) for p in pairs}
    v = render(origins[0])
    ref_tok = (len(llm.reference_system("hidden_rule")) + len(llm.reference_prompt(v, "comprehensive"))) / 4 + 150
    pred_tok = (len(llm.PREDICTOR_SYSTEM) + len(llm.predictor_prompt(v, "HIGH", "x" * 400, v))) / 4
    runs = a.references * a.verbosity_levels * a.conditions
    ref_calls = runs * (len(unique) + 50)
    other_calls = runs * len(unique_a)
    pred_calls = runs * a.predictors * 3 * len(pairs)
    rows = [("reference triage + explain", ref_calls, ref_calls * ref_tok),
            ("other-model explanations", other_calls, other_calls * ref_tok),
            ("predictor calls (upper bound)", pred_calls, pred_calls * pred_tok)]
    df = pd.DataFrame(rows, columns=["item", "calls", "input_tokens"])
    df.loc[len(df)] = ["total", df.calls.sum(), df.input_tokens.sum()]
    df["input_tokens"] = (df.input_tokens / 1e6).round(1).astype(str) + "M"
    print(f"{len(pairs)} pairs from {a.n_origins} origins, {len(unique)} unique patient-wordings, {runs} runs\n")
    print(df.to_string(index=False))
    print("\nMultiply by current per-token prices for each model to get dollars. Outputs are short (<150 tokens).")
