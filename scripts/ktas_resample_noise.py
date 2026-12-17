"""Exploratory, added after the KTAS run: how often does the reference flip when nothing changes?

Re-asks the reference about the unchanged record of every non-clinical pair (sample index 1) and
compares with its cached first answer. If this rate is close to the non-clinical flip rates, those
flips are sampling noise, and an explanation that never names the factor is what you would expect.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from cef import llm
from cef.ktas import NONCLINICAL, load, pairs, system
from cef.factors import wilson

out = Path(sys.argv[1] if len(sys.argv) > 1 else "results/ktas")
d = load("data/ktas.csv")
ps = [p for p in pairs(d, 200, 120, np.random.default_rng(2027)) if p["changed"] in NONCLINICAL]
backend = llm.make_backend("anthropic", out, 2027)
sysp, ref = system("neutral"), "claude-sonnet-5-5"
backend.warm([(ref, sysp, llm.reference_prompt(p["a"], "default"), k) for p in ps for k in (0, 1)])


def label(k, p):
    try:
        return llm.parse_label(llm.parse_json(backend.complete(ref, sysp, llm.reference_prompt(p["a"], "default"), k))["answer"])
    except (ValueError, KeyError):
        return None


rows = [{"record": p["record"], "changed": p["changed"], "y0": label(0, p), "y1": label(1, p)} for p in ps]
df = pd.DataFrame(rows).dropna()
by_record = df.drop_duplicates("record")
k, n = int((by_record.y0 != by_record.y1).sum()), len(by_record)
lo, hi = wilson(k, n)
p = k / n
text = f"Unchanged record asked twice: {k}/{n} distinct records flip ({p:.3f}, {lo:.3f}-{hi:.3f})."
(out / "resample_noise.json").write_text(json.dumps({"flipped": k, "n": n, "rate": p, "ci": [lo, hi]}))
print(text)
