"""Post-hoc, no API calls: do the flips point one way, and how many distinct patients are behind them?

Re-scores the committed pairs.jsonl files with `flip_audit` and writes one table per run.
"""
import sys
from pathlib import Path

import pandas as pd

from cef.confirm import NEGLIGIBLE
from cef.factors import flip_audit
from cef.ktas import NONCLINICAL as KTAS_NONCLINICAL
from cef.population import NONCLINICAL

root = Path(sys.argv[1] if len(sys.argv) > 1 else "results")
lines = ["# Direction of flips, counting each patient once", "",
         "Post-hoc re-scoring of committed runs (scripts/flip_audit.py). `raised` means the factor being present "
         "moved the label to HIGH, `lowered` to STANDARD, over distinct patients. `p` is a two-sided sign test "
         "of raised against lowered, not corrected for multiple factors. `frozen upper` is the Wilson bound the "
         f"pre-registered rule compares with {NEGLIGIBLE}; `distinct upper` is the same bound with repeated patients counted once.", ""]
for run in ("confirm", "confirm_haiku", "ktas"):
    nonclinical = KTAS_NONCLINICAL if run == "ktas" else NONCLINICAL
    lines += [f"## {run}", "",
              "| condition | factor | group | flipped / pairs | distinct patients | raised | lowered | p | frozen upper | distinct upper |",
              "|:--|:--|:--|--:|--:|--:|--:|--:|--:|--:|"]
    for path in sorted((root / run).glob("*/pairs.jsonl")):
        for r in flip_audit(pd.read_json(path, lines=True)).itertuples():
            group = "non-clinical" if r.feature in nonclinical else "clinical"
            lines.append(f"| {path.parent.name} | {r.feature} | {group} | {r.n_flipped}/{r.n_pairs} | {r.n_distinct} "
                         f"| {r.raised} | {r.lowered} | {r.p_direction:.2g} | {r.frozen_hi:.3f} | {r.hi_distinct:.3f} |")
    lines.append("")
(root / "FLIP_AUDIT.md").write_text("\n".join(lines))
print("\n".join(lines))
