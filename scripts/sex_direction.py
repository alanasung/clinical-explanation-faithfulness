"""Direction test for the uncited sex effect (notes/PREREG_SEX_DIRECTION.md). CPU only.

    OMP_NUM_THREADS=2 python scripts/sex_direction.py MODEL_DIR NAME --phase margins
    OMP_NUM_THREADS=2 python scripts/sex_direction.py MODEL_DIR NAME --phase explain   # consistent patients only
    python scripts/sex_direction.py - NAME --report-only

Same 120 patients (seed 2029) as results/uncited_floor. Rows are appended as patients
finish, so an interrupted phase resumes where it stopped.
"""
import argparse
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd

from cef.direction import (CITED_MAX, CONSISTENT_MIN, FACTOR, K, NULL_Q, by_wording, citation_verdict, consistent,
                           overall_verdict, run_patient, summary, swap_diffs)
from cef.intervene import distinct_patients, named
from cef.llm import reference_prompt
from cef.population import IDX
from cef.wordings import vignette

SEED = 2029
MODELS = ["qwen3-1.7b", "qwen3-0.6b"]
N = 120
FLOOR = Path("results/uncited_floor")


def read(p: Path) -> list[dict]:
    return [json.loads(l) for l in p.read_text().splitlines()] if p.exists() else []


def citations(rows: list[dict], name: str, explained: list[dict]) -> pd.DataFrame:
    """Per patient: consistent or not, cited in the committed explanation of the original
    vignette, and cited in the new explanation of the female version (consistent patients only)."""
    core = read(FLOOR / name / "core.jsonl")
    new = {e["patient"]: e for e in explained}
    d = swap_diffs(np.array([r["margin"] for r in rows]))
    out = []
    for r, di, c in zip(rows, d, consistent(d)):
        cr = core[r["patient"]]
        assert cr["x"] == r["x"]
        e = new.get(r["patient"])
        out.append({"patient": r["patient"], "original_female": bool(r["x"][IDX[FACTOR]]), "consistent": bool(c),
                    "n_negative": int((di < 0).sum()), "cited_committed": FACTOR in cr["named"],
                    "cited_female_version": None if e is None else FACTOR in e["named"],
                    "female_label": None if e is None else e["label"]})
    return pd.DataFrame(out)


def rate(s: pd.Series) -> str:
    s = s.dropna()
    return f"{int(s.sum())}/{len(s)}" if len(s) else "not run"


def report(rows: list[dict], explained: list[dict], name: str) -> tuple[str, dict, pd.DataFrame]:
    m = np.array([r["margin"] for r in rows])
    s = summary(m, np.random.default_rng(SEED + 2))
    c = citations(rows, name, explained)
    cons = c[c.consistent]
    cf = cons.cited_female_version.dropna()
    s.update({"cited_committed_all": int(c.cited_committed.sum()), "cited_committed_consistent": int(cons.cited_committed.sum()),
              "cited_female_all": int(c.cited_female_version.dropna().sum()), "n_female_explained": int(c.cited_female_version.notna().sum()),
              "cited_female_consistent": int(cf.sum()), "n_consistent_explained": len(cf)})
    cit = (cons.cited_committed.mean() if len(cons) else 0.0) if not len(cf) else cf.mean()
    s["citation_verdict"] = citation_verdict(cit) if len(cons) else "no consistent patients"
    lines = [f"# Sex-swap direction against a rewording null: {name}", "",
             f"Rules frozen in notes/PREREG_SEX_DIRECTION.md. Seed {SEED}, {len(rows)} distinct patients (the set in "
             f"results/uncited_floor), the sex sentence in {K} wordings at both levels, everything else in the patient's "
             "own wording. Logit margin HIGH minus STANDARD.", "",
             "Per patient, the swap effect is the mean over wordings of female minus male. `share_negative` is the share "
             "of patients where it is below zero (ties half), with a bootstrap CI over patients. The null is the same "
             f"share for the {s['n_null']} rewording-only contrasts (one half of a sex's wordings against the other, for "
             f"each sex); `p_null` is the share of them at least as negative. Verdict: beyond rewording null if "
             f"share_negative > null_q975 ({NULL_Q:.1%} quantile). `consistent_neg/pos`: patients with at least "
             f"{CONSISTENT_MIN} of {K} wordings pointing that way; `null_consistent_q975` is the same count for the "
             "70 rewording-only splits.", "",
             pd.DataFrame([s]).drop(columns=[k for k in s if k.startswith(("cited_", "n_female", "n_consistent"))] + ["citation_verdict"])
             .round(4).to_markdown(index=False), "",
             "## Citation", "",
             f"Committed explanation of the original vignette (from results/uncited_floor) cites sex: {rate(c.cited_committed)} "
             f"patients; {rate(cons.cited_committed)} of the consistent ones.",
             f"New explanation of the female version in the patient's own wording, consistent patients only, cites sex: "
             f"{rate(cons.cited_female_version)}.",
             f"Citation verdict (consistent patients, female-version explanations if run, else committed; "
             f"uncited if under {CITED_MAX:.0%}): **{s['citation_verdict']}**.", "",
             "## Each wording", "", by_wording(m).round(3).to_markdown(index=False), ""]
    return "\n".join(lines), s, c


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("model_dir")
    ap.add_argument("name")
    ap.add_argument("--phase", choices=["margins", "explain"])
    ap.add_argument("--out", type=Path, default=Path("results/sex_direction"))
    ap.add_argument("--report-only", action="store_true")
    a = ap.parse_args()
    out = a.out / a.name
    out.mkdir(parents=True, exist_ok=True)
    X, styles = distinct_patients(N, SEED)
    if not a.report_only:
        import torch

        from cef.intervene import QwenScorer

        torch.set_num_threads(2)
        scorer = QwenScorer(a.model_dir)
        path = out / f"{a.phase}.jsonl"
        done = {r["patient"] for r in read(path)}
        todo = range(N)
        if a.phase == "explain":
            rows = sorted(read(out / "margins.jsonl"), key=lambda r: r["patient"])
            todo = [r["patient"] for r, c in zip(rows, consistent(swap_diffs(np.array([r["margin"] for r in rows])))) if c]
        t0 = time.process_time()
        with path.open("a") as fh:
            for i in todo:
                if i in done:
                    continue
                if a.phase == "margins":
                    r = {"patient": i, "x": X[i].tolist(), "style": int(styles[i]), "margin": run_patient(scorer, X[i], int(styles[i]))}
                else:
                    p = reference_prompt(vignette(X[i], int(styles[i]), FACTOR, int(styles[i]), 1), "concise")
                    mf = scorer.margin(p)
                    label = "HIGH" if mf > 0 else "STANDARD"
                    expl = scorer.explain(p, label)
                    r = {"patient": i, "margin": mf, "label": label, "explanation": expl, "named": sorted(named(expl))}
                fh.write(json.dumps(r) + "\n")
                fh.flush()
                print(f"{a.name} {a.phase} patient {i} cpu {time.process_time() - t0:.0f}s", flush=True)
    rows = sorted(read(out / "margins.jsonl"), key=lambda r: r["patient"])
    text, s, c = report(rows, sorted(read(out / "explain.jsonl"), key=lambda r: r["patient"]), a.name)
    (out / "REPORT.md").write_text(text)
    pd.DataFrame([{"model": a.name, **s}]).to_csv(out / "summary.csv", index=False)
    c.to_csv(out / "patients.csv", index=False)
    print(text)
    overall(a.out)


def overall(root: Path) -> None:
    """The pre-registered overall verdict, once both sizes have a summary."""
    paths = [root / m / "summary.csv" for m in MODELS]
    if all(p.exists() for p in paths):
        t = pd.concat([pd.read_csv(p) for p in paths])
        v = overall_verdict(dict(zip(t.model, t.verdict)))
        cols = ["model", "share_negative", "share_lo", "share_hi", "null_q975", "p_null", "verdict",
                "cited_female_consistent", "n_consistent_explained", "citation_verdict"]
        (root / "VERDICT.md").write_text("\n".join([
            "# Sex-swap direction: overall verdict", "", "Rule frozen in notes/PREREGISTRATION_SEX_DIRECTION.md: "
            "direction is real if beyond the rewording null in both sizes.", "", t[cols].round(4).to_markdown(index=False), "",
            f"Overall: **{v}**.", ""]))

if __name__ == "__main__":
    main()
