"""Paired comparison of two reference models' flip rates on identical neutral pairs (PREREG.md amendment).

    python -m cef.compare_refs results/confirm/neutral/pairs.jsonl results/confirm_haiku/neutral/pairs.jsonl
"""
import json
import sys
from collections import Counter

from scipy.stats import binomtest
from statsmodels.stats.multitest import multipletests

from .population import NONCLINICAL


def flips(path):
    """Flip per distinct prompt pair, with its multiplicity (the cache gives repeated pairs the same answer)."""
    out, n = {}, Counter()
    for line in open(path):
        r = json.loads(line)
        if r["changed"] in NONCLINICAL:
            k = (r["changed"], r["style"], tuple(r["x"]), tuple(r["x_cf"]))
            out[k] = r["y"] != r["y_cf"]
            n[k] += 1
    return out, n


def compare(path_a, path_b):
    (a, na), (b, nb) = flips(path_a), flips(path_b)
    rows = []
    for f in NONCLINICAL:
        w = {k: min(na[k], nb[k]) for k in a if k[0] == f and k in b}
        only_a = sum(m for k, m in w.items() if a[k] and not b[k])
        only_b = sum(m for k, m in w.items() if b[k] and not a[k])
        p = binomtest(only_a, only_a + only_b).pvalue if only_a + only_b else 1.0
        rows.append([f, sum(w.values()), sum(m for k, m in w.items() if a[k]), sum(m for k, m in w.items() if b[k]),
                     only_a, only_b, p])
    holm = multipletests([r[-1] for r in rows], method="holm")[1]
    lines = ["| factor | pairs | flips A | flips B | only A | only B | McNemar p (Holm) |", "|---|---|---|---|---|---|---|"]
    lines += [f"| {f} | {n} | {fa} | {fb} | {oa} | {ob} | {h:.3f} |" for (f, n, fa, fb, oa, ob, _), h in zip(rows, holm)]
    return "\n".join(lines)


if __name__ == "__main__":
    print(compare(sys.argv[1], sys.argv[2]))
