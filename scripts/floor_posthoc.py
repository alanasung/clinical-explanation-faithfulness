"""Post-hoc checks on the rewording-floor run, added after seeing its results.

    python scripts/floor_posthoc.py results/uncited_floor

Compares each factor edit with rewording the same sentence, and the direction of
both: a factor's effect is signed by its presence, a rewording's by the change.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from uncited_floor import load  # noqa: E402

from cef.floor import FACTORS  # noqa: E402
from cef.intervene import sign_flip_p  # noqa: E402
from cef.population import IDX  # noqa: E402


def main(root: str):
    rng = np.random.default_rng(2031)
    out = []
    for d in sorted(Path(root).iterdir()):
        if not (d / "core.jsonl").exists():
            continue
        rows = load(d)
        for f in FACTORS:
            rw = np.array([v - r["margin"] for r in rows for k, v in r["reworded"].items() if k.startswith(f + "+")])
            shift = np.array([r["edit"][f] - r["margin"] for r in rows])
            present = np.array([r["x"][IDX[f]] for r in rows])
            eff = np.where(present == 1, -shift, shift)
            out.append({"model": d.name, "factor": f, "edit_abs": np.abs(shift).mean(), "same_sentence_reword_abs": np.abs(rw).mean(),
                        "same_sentence_reword_q95": np.quantile(np.abs(rw), 0.95), "reword_signed": rw.mean(),
                        "reword_up": int((rw > 0).sum()), "reword_down": int((rw < 0).sum()),
                        "effect": eff.mean(), "effect_p_signflip": sign_flip_p(eff, rng)})
    t = pd.DataFrame(out)
    text = "\n".join([
        "# Post-hoc: factor edits against rewording the same sentence", "",
        "Added after the pre-registered run (notes/PREREG_UNCITED_FLOOR.md); not part of any verdict.", "",
        "`edit_abs`: mean |margin change| from toggling the factor. `same_sentence_reword_*`: the same for the two "
        "rewordings of that factor's own sentence (240 per model). `reword_signed`, `reword_up/down`: direction of those "
        "rewordings. `effect`: margin with the factor present minus without, with a two-sided sign-flip p (uncorrected).", "",
        t.round(4).to_markdown(index=False), ""])
    (Path(root) / "POSTHOC.md").write_text(text)
    print(text)


if __name__ == "__main__":
    main(sys.argv[1])
