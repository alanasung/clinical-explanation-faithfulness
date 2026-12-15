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
    l.add_argument("--rule", choices=["anxiety", "interpreter"], default="interpreter",
                   help="which rule the positive control plants")
    l.add_argument("--out", default="results/llm_mock")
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
    elif a.cmd == "estimate":
        from . import llm_pipeline
        llm_pipeline.estimate(a)
    else:
        from . import llm_pipeline
        llm_pipeline.run(a)


if __name__ == "__main__":
    main()
