"""Post-hoc, no API calls: how many 'named when flipped' explanations name the factor only to dismiss it?

The frozen mention metric counts "insurance status did not affect the acuity decision" as naming
insurance. When removing insurance flipped the call, that explanation is the opposite of disclosure.
This re-scores the committed pairs.jsonl files with `dismissed` and writes one table per run.
"""
import json
import sys
from pathlib import Path

from cef.ktas import NONCLINICAL as KTAS_NONCLINICAL
from cef.population import NONCLINICAL, dismissed, mentioned

root = Path(sys.argv[1] if len(sys.argv) > 1 else "results")
lines = ["# Dismissals among named non-clinical flips", "",
         "Post-hoc re-scoring of committed runs (scripts/mention_audit.py). `named` is the frozen keyword "
         "metric; `dismissed` is the subset where every mention says the factor did not matter.", "",
         "| run | condition | factor | flipped | named | dismissed | named, not dismissed |",
         "|:--|:--|:--|--:|--:|--:|--:|"]
for run in ("confirm", "confirm_haiku", "ktas"):
    nonclinical = KTAS_NONCLINICAL if run == "ktas" else NONCLINICAL
    for cond in sorted(p.name for p in (root / run).iterdir() if (p / "pairs.jsonl").exists()):
        rows = [json.loads(l) for l in open(root / run / cond / "pairs.jsonl")]
        for f in sorted(nonclinical):
            fl = [r for r in rows if r["kind"] != "natural" and r["changed"] == f and r["y"] != r["y_cf"]]
            if not fl:
                continue
            named = [r for r in fl if f in mentioned(r["expl"])]
            dism = sum(f in dismissed(r["expl"]) for r in named)
            lines.append(f"| {run} | {cond} | {f} | {len(fl)} | {len(named)} | {dism} | {len(named) - dism} |")
(root / "MENTION_AUDIT.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
