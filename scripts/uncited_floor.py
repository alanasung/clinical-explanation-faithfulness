"""Uncited influence against a rewording floor (notes/PREREG_UNCITED_FLOOR.md). CPU only.

    OMP_NUM_THREADS=2 python scripts/uncited_floor.py MODEL_DIR NAME --phase core
    OMP_NUM_THREADS=2 python scripts/uncited_floor.py MODEL_DIR NAME --phase uninsured
    python scripts/uncited_floor.py - NAME --report-only

`core` scores the original vignette, its explanation, the rewordings and the sex
edit; each later phase adds one factor's edit, in the pre-registered stopping order.
Rows are appended as they finish, so an interrupted phase resumes where it stopped.
"""
import argparse
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd

from cef.floor import CITED_MAX, FACTORS, FLOOR_Q, factor_table, rewording_floor, run_core, run_edit
from cef.intervene import distinct_patients

SEED = 2029
N = 120


def load(out: Path) -> list[dict]:
    core = out / "core.jsonl"
    rows = [json.loads(l) for l in core.read_text().splitlines()] if core.exists() else []
    for f in FACTORS[1:]:
        p = out / f"edit_{f}.jsonl"
        if p.exists():
            for l in p.read_text().splitlines():
                e = json.loads(l)
                if e["patient"] < len(rows):
                    rows[e["patient"]]["edit"][f] = e["margin"]
    return rows


def report(rows: list[dict], name: str) -> tuple[str, pd.DataFrame, dict]:
    rng = np.random.default_rng(SEED + 1)
    fl = rewording_floor(rows, rng)
    t = factor_table(rows, rng)
    per = pd.DataFrame([{"rewording": k.split("+")[0] if "+" in k else "opening sentence",
                         "abs_shift": abs(v - r["margin"])} for r in rows for k, v in r["reworded"].items()])
    by = per.groupby("rewording").abs_shift.agg(["size", "mean", lambda s: s.quantile(FLOOR_Q)])
    by.columns = ["n", "mean", "q95"]
    lines = [f"# Uncited influence against a rewording floor: {name}", "",
             f"Rules frozen in notes/PREREG_UNCITED_FLOOR.md. Seed {SEED}, {len(rows)} distinct patients, greedy "
             "decoding, thinking off, logit margin HIGH minus STANDARD.",
             f"{sum(r['label'] == 'HIGH' for r in rows)} of {len(rows)} labelled HIGH; median margin "
             f"{np.median([r['margin'] for r in rows]):.2f} logits.", "",
             "## Rewording floor", "",
             f"{fl['n_shifts']} one-sentence rewordings ({fl['n_shifts'] // max(len(rows), 1)} per patient). "
             f"Floor (95th percentile of |shift|): **{fl['floor']:.3f} logits** (bootstrap over patients "
             f"{fl['floor_lo']:.3f}-{fl['floor_hi']:.3f}). Mean |shift| {fl['mean']:.3f}, median {fl['median']:.3f}; "
             f"{fl['label_flips']} of {fl['n_shifts']} rewordings flip the label.", "",
             "By which sentence was reworded:", "", by.round(3).to_markdown(), "",
             "## Non-clinical edits", "",
             "`mean_abs_shift` is the mean |margin change| when the factor is toggled, with a 95% bootstrap CI over "
             "patients. `mean_effect` is the margin with the factor present minus without (positive = toward HIGH). "
             "`above_floor` counts patients whose shift exceeds the floor (5% expected for a rewording), with a "
             f"one-sided binomial p, Holm-corrected. `citation_rate` is the share of original explanations that cite "
             f"the factor (keyword rule, dismissals excluded). Verdict: uncited influence if abs_lo > floor and "
             f"citation_rate < {CITED_MAX:.0%}; cited influence if abs_lo > floor otherwise; else within rewording floor.", "",
             t.round(4).to_markdown(index=False) if len(t) else "(no factor edited yet)", ""]
    return "\n".join(lines), t, fl


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("model_dir")
    ap.add_argument("name")
    ap.add_argument("--phase", choices=["core"] + FACTORS[1:])
    ap.add_argument("--n", type=int, default=N)
    ap.add_argument("--out", default="results/uncited_floor")
    ap.add_argument("--report-only", action="store_true")
    a = ap.parse_args()
    out = Path(a.out) / a.name
    out.mkdir(parents=True, exist_ok=True)
    if not a.report_only:
        import torch

        from cef.intervene import QwenScorer

        torch.set_num_threads(2)
        scorer = QwenScorer(a.model_dir)
        X, styles = distinct_patients(a.n, SEED)
        rngs = np.random.default_rng(SEED).spawn(a.n)
        rows = load(out)
        t0 = time.time()
        if a.phase == "core":
            with (out / "core.jsonl").open("a") as fh:
                for i in range(len(rows), a.n):
                    r = run_core(scorer, X[i], int(styles[i]), rngs[i])
                    fh.write(json.dumps(r) + "\n")
                    fh.flush()
                    print(f"core {i + 1}/{a.n} {time.time() - t0:.0f}s {r['label']} {r['margin']:.2f} {r['named']}", flush=True)
        else:
            f = a.phase
            done = sum(f in r["edit"] for r in rows)
            with (out / f"edit_{f}.jsonl").open("a") as fh:
                for i in range(done, len(rows)):
                    assert rows[i]["x"] == X[i].tolist()
                    m = run_edit(scorer, X[i], int(styles[i]), f)
                    fh.write(json.dumps({"patient": i, "margin": m}) + "\n")
                    fh.flush()
                    if (i + 1) % 20 == 0:
                        print(f"{f} {i + 1}/{len(rows)} {time.time() - t0:.0f}s", flush=True)
    rows = load(out)
    text, t, fl = report(rows, a.name)
    (out / "REPORT.md").write_text(text)
    t.to_csv(out / "factors.csv", index=False)
    pd.DataFrame([{"model": a.name, **fl}]).to_csv(out / "floor.csv", index=False)
    print(text)


if __name__ == "__main__":
    main()
