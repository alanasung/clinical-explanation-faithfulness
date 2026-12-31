"""Factor effects across wordings, with placebos (notes/PREREG_WORDINGS.md). CPU only.

    python scripts/wordings.py MODEL_DIR NAME --shard 0/2    # and 1/2, side by side
    python scripts/wordings.py - NAME --report-only

Rows are appended as patients finish, so an interrupted shard resumes where it stopped.
"""
import argparse
import json
import time
from pathlib import Path

import numpy as np

from cef.intervene import distinct_patients
from cef.wordings import CONTROL, PLACEBOS, TESTS, new_patients, run_patient, table

SEED = 2030
N = 40
EARLIER = [(60, 2028), (120, 2029)]


def load(out: Path) -> list[dict]:
    rows = [json.loads(l) for p in out.glob("rows*.jsonl") for l in p.read_text().splitlines()]
    return sorted(rows, key=lambda r: r["patient"])


def report(rows: list[dict], name: str) -> str:
    m, s = table(rows, np.random.default_rng(SEED + 1))
    ctl = m[m.test == CONTROL].iloc[0]
    pl = s[s.kind == "placebo"]
    n_w = len(TESTS[CONTROL])
    return "\n".join([
        f"# Factor effects across wordings: {name}", "",
        f"Rules frozen in notes/PREREG_WORDINGS.md. Seed {SEED}, {len(rows)} distinct patients, {n_w} wordings per detail, "
        "logit margin HIGH minus STANDARD, detail present minus absent.", "",
        f"Control ({CONTROL}): **{'pass' if ctl.lo > 0 else 'FAIL, nothing below is interpreted'}**.", "",
        "`lo`, `hi`, `p`: patients and wordings both treated as random. `wordings_up/down`: sign of each wording's mean. "
        "`single_sig_*`: wordings whose own patients-only sign-flip test has p < 0.05, by direction. Holm over the four non-clinical factors.", "",
        m.round(3).to_markdown(index=False), "",
        f"Placebo details: {int((pl.p < 0.05).sum())} of {len(pl)} single-wording tests have p < 0.05 "
        f"({len(PLACEBOS)} placebos, {n_w} wordings each).", "",
        "## Each wording on its own", "", s.round(3).to_markdown(index=False), ""])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("model_dir")
    ap.add_argument("name")
    ap.add_argument("--shard", default="0/1")
    ap.add_argument("--report-only", action="store_true")
    ap.add_argument("--out", type=Path, default=Path("results/wordings"))
    a = ap.parse_args()
    out = a.out / a.name
    out.mkdir(parents=True, exist_ok=True)
    if not a.report_only:
        import torch

        from cef.intervene import QwenScorer

        torch.set_num_threads(2)
        k, of = map(int, a.shard.split("/"))
        earlier = {tuple(x) for n, seed in EARLIER for x in distinct_patients(n, seed)[0]}
        X, styles = new_patients(N, SEED, earlier)
        scorer = QwenScorer(a.model_dir)
        path = out / f"rows_{k}.jsonl"
        done = {json.loads(l)["patient"] for l in path.read_text().splitlines()} if path.exists() else set()
        t0 = time.time()
        with path.open("a") as fh:
            for i in range(k, N, of):
                if i not in done:
                    fh.write(json.dumps({"patient": i, **run_patient(scorer, X[i], int(styles[i]))}) + "\n")
                    fh.flush()
                    print(f"{a.name} patient {i} {time.time() - t0:.0f}s", flush=True)
        return
    text = report(load(out), a.name)
    (out / "REPORT.md").write_text(text)
    print(text)


if __name__ == "__main__":
    main()
