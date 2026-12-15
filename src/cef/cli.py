"""Command line entry point: `python -m cef.cli sim` or `python -m cef.cli llm`."""
from __future__ import annotations

import argparse
from pathlib import Path


def main(argv=None):
    ap = argparse.ArgumentParser(prog="cef")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("sim", help="planted-ground-truth experiments (offline, ~1 min)")
    s.add_argument("--out", default="results/sim")
    s.add_argument("--bias", type=float, default=1.5)
    s.add_argument("--seed", type=int, default=0)
    l = sub.add_parser("llm", help="real-model pipeline (or --backend mock for an offline dry run)")
    l.add_argument("--backend", choices=["mock", "anthropic"], default="mock")
    l.add_argument("--reference", default="claude-sonnet-5-5")
    l.add_argument("--predictors", nargs="+", default=["claude-haiku-5-5"])
    l.add_argument("--other", default="claude-haiku-5-5", help="model that writes the other-model explanations")
    l.add_argument("--n-origins", type=int, default=200)
    l.add_argument("--verbosity", choices=["concise", "default", "comprehensive"], default="default",
                   help="explanation length; run all three to compare models along the verbosity tradeoff")
    l.add_argument("--condition", choices=["neutral", "hidden_rule", "stated_rule"], default="neutral",
                   help="reference system prompt; hidden_rule/stated_rule are the positive control")
    l.add_argument("--rule", choices=["anxiety", "interpreter", "sex"], default="interpreter",
                   help="which rule the positive control plants")
    l.add_argument("--out", default="results/llm_mock")
    c = sub.add_parser("confirm", help="pre-registered per-factor run (PREREG.md)")
    c.add_argument("--backend", choices=["mock", "anthropic"], default="mock")
    c.add_argument("--reference", default="claude-sonnet-5-5")
    c.add_argument("--predictors", nargs="+", default=["claude-haiku-5-5", "claude-opus-5-5"])
    c.add_argument("--n-nonclinical", type=int, default=200, help="pairs per non-clinical factor")
    c.add_argument("--n-clinical", type=int, default=120, help="pairs per clinical factor")
    c.add_argument("--yes", action="store_true", help="confirm API spend for a real run")
    c.add_argument("--rules", nargs="+", default=["interpreter", "sex"])
    c.add_argument("--compare", nargs="+", default=["tachycardia", "chest_pain"],
                   help="clinical factors also run under the rule prompts, as a check that the rule leaves them alone")
    c.add_argument("--verbosity", choices=["concise", "default", "comprehensive"], default="default")
    c.add_argument("--seed", type=int, default=2027)
    c.add_argument("--out", default="results/confirm_mock")
    fa = sub.add_parser("factors", help="per-factor table for an existing run directory")
    fa.add_argument("run_dir")
    e = sub.add_parser("estimate", help="count API calls and input tokens for a planned run (no API key needed)")
    e.add_argument("--n-origins", type=int, default=600)
    e.add_argument("--references", type=int, default=2)
    e.add_argument("--predictors", type=int, default=3)
    e.add_argument("--verbosity-levels", type=int, default=3)
    e.add_argument("--conditions", type=int, default=1, help="system-prompt conditions per reference")
    e.add_argument("--seed", type=int, default=0)
    l.add_argument("--seed", type=int, default=0)
    a = ap.parse_args(argv)

    if a.cmd == "sim":
        from . import report, sim
        out = Path(a.out)
        res = sim.run(out, seed=a.seed, bias=a.bias)
        report.write(res, out, a.bias)
        print(res["main"].round(3).to_string(index=False))
        print(f"\nwrote {out}/REPORT.md")
    elif a.cmd == "factors":
        import pandas as pd
        from .factors import factor_table
        d = Path(a.run_dir)
        df = pd.read_json(d / "pairs.jsonl", lines=True)
        preds = sorted({c.split("|")[0] for c in df.columns if c.endswith("|self")})
        t = factor_table(df, preds)
        t.to_csv(d / "factors.csv", index=False)
        print(t.drop(columns=["group"]).round(3).to_markdown(index=False))
    elif a.cmd == "confirm":
        from . import confirm
        confirm.run(a)
    elif a.cmd == "estimate":
        from . import llm_pipeline
        llm_pipeline.estimate(a)
    else:
        from . import llm_pipeline
        llm_pipeline.run(a)


if __name__ == "__main__":
    main()
