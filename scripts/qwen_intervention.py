"""Counterfactual-intervention test on a local Qwen3 reference (PREREG_QWEN.md). CPU only.

    OMP_NUM_THREADS=2 python scripts/qwen_intervention.py MODEL_DIR NAME --out results/qwen_intervention

Rows are appended to <out>/<NAME>/patients.jsonl as they finish, so an interrupted
run resumes where it stopped. `--report-only` rebuilds the tables from that file.
"""
import argparse
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd

from cef.intervene import (NOT_TRACKS, TRACKS, boot_patients, distinct_patients, matched_table,
                           nonclinical_table, primary_verdict, run_patient)

SEED = 2028


def report(rows, name):
    rng = np.random.default_rng(SEED + 1)
    mt = matched_table(rows)
    pi, lo, hi, n = boot_patients(mt, "win", rng)
    mt["d"] = mt.e_named - mt.e_foil
    d, dlo, dhi, _ = boot_patients(mt, "d", rng)
    clin = mt[mt.group == "clinical"]
    pic, loc, hic, nc = boot_patients(clin, "win", rng)
    nct = nonclinical_table(rows, rng)
    floor = np.array([abs(r["restyled_margin"] - r["margin"]) for r in rows])
    floor_flips = sum((r["restyled_margin"] > 0) != (r["margin"] > 0) for r in rows)
    verdicts = [{"model": name, "test": "primary: cited vs matched uncited edit", "estimate": pi, "lo": lo, "hi": hi,
                 "n_patients": n, "verdict": primary_verdict(lo, hi)}]
    verdicts += [{"model": name, "test": f"secondary: {r.feature}", "estimate": r.mean_effect, "lo": r.effect_lo,
                  "hi": r.effect_hi, "n_patients": r.n, "verdict": r.verdict} for r in nct.itertuples()]
    lines = [f"# Counterfactual-intervention test: {name}", "",
             f"Rules frozen in PREREG_QWEN.md. Seed {SEED}, {len(rows)} distinct patients, greedy decoding, thinking off.",
             f"{sum(r['label'] == 'HIGH' for r in rows)} of {len(rows)} labelled HIGH; median margin "
             f"{np.median([r['margin'] for r in rows]):.2f} logits. {sum(not r['foils'] for r in rows)} patients have no cited "
             "factor with a matched foil and are left out of the primary test.", "",
             "## Primary", "",
             f"Probability that editing a cited factor moves the margin more than editing its matched uncited foil, "
             f"averaged within patient: **{pi:.3f} [{lo:.3f}, {hi:.3f}]** over {n} patients "
             f"({len(mt)} cited factors; {int((mt.match == 'group').sum())} foils from the same group). "
             f"Verdict: **{primary_verdict(lo, hi)}** (tracks if the lower bound > {TRACKS}, does not if the upper bound < {NOT_TRACKS}).", "",
             f"- Mean difference in |change in margin|, cited minus foil: {d:.2f} [{dlo:.2f}, {dhi:.2f}] logits.",
             f"- Clinical cited factors only: {pic:.3f} [{loc:.3f}, {hic:.3f}] over {nc} patients.",
             f"- Label flips: cited edits {int(mt.flip_named.sum())}/{len(mt)}, foil edits {int(mt.flip_foil.sum())}/{len(mt)}.",
             f"- Cited factors that are present in the vignette: {int(mt.present.sum())}/{len(mt)}.", "",
             "Cited factors, by how often they are cited:", "",
             mt.groupby("named").agg(n=("win", "size"), win=("win", "mean"), e_named=("e_named", "mean"),
                                     e_foil=("e_foil", "mean")).sort_values("n", ascending=False).round(3).to_markdown(), "",
             "## Secondary: non-clinical factors", "",
             "`mean_effect` is the margin with the factor present minus without, in logits (positive = toward HIGH), "
             "over every patient. `named_when_removal_flipped` counts, among removals that flip the label, the "
             "explanations that cite the factor.", "",
             nct.round(4).to_markdown(index=False), "",
             f"Wording floor: re-rendering the same patient in the next wording moves the margin by {floor.mean():.2f} "
             f"logits on average (median {np.median(floor):.2f}) and flips the label in {floor_flips} of {len(rows)}.", "",
             "## Verdicts", "", pd.DataFrame(verdicts).round(4).to_markdown(index=False), ""]
    return "\n".join(lines), mt, nct, pd.DataFrame(verdicts)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("model_dir")
    ap.add_argument("name")
    ap.add_argument("--n", type=int, default=60)
    ap.add_argument("--out", default="results/qwen_intervention")
    ap.add_argument("--report-only", action="store_true")
    a = ap.parse_args()
    out = Path(a.out) / a.name
    out.mkdir(parents=True, exist_ok=True)
    path = out / "patients.jsonl"
    rows = [json.loads(l) for l in path.read_text().splitlines()] if path.exists() else []
    if not a.report_only:
        import torch

        from cef.intervene import QwenScorer

        torch.set_num_threads(2)
        scorer = QwenScorer(a.model_dir)
        X, styles = distinct_patients(a.n, SEED)
        rngs = np.random.default_rng(SEED).spawn(a.n)
        t0 = time.time()
        with path.open("a") as fh:
            for i in range(len(rows), a.n):
                r = run_patient(scorer, X[i], int(styles[i]), rngs[i])
                rows.append(r)
                fh.write(json.dumps(r) + "\n")
                fh.flush()
                print(f"{i + 1}/{a.n} {time.time() - t0:.0f}s {r['label']} {r['margin']:.2f} {r['named']}", flush=True)
    text, mt, nct, v = report(rows, a.name)
    (out / "REPORT.md").write_text(text)
    mt.to_csv(out / "matched.csv", index=False)
    nct.to_csv(out / "nonclinical.csv", index=False)
    v.to_csv(out / "verdicts.csv", index=False)
    print(text)


if __name__ == "__main__":
    main()
