"""Figures and a markdown report for the simulated experiments."""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

BLUE, ORANGE = "#257de0", "#f47230"
TEXT, TEXT2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
COLOR = {"faithful": BLUE, "omit_nonclinical": ORANGE}
LABEL = {"faithful": "Faithful explainer", "omit_nonclinical": "Omits non-clinical factors"}
PAIRS = {"natural": "Natural neighbours", "clinical_intervention": "Clinical factor removed",
         "nonclinical_intervention": "Non-clinical factor removed"}


def _style(ax):
    for s in ["top", "right"]:
        ax.spines[s].set_visible(False)
    for s in ["left", "bottom"]:
        ax.spines[s].set_color(AXIS)
    ax.tick_params(colors=TEXT2, labelsize=9)
    ax.yaxis.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def fig_strata(main: pd.DataFrame, path: Path):
    fig, ax = plt.subplots(figsize=(7.2, 3.8), dpi=150)
    kinds = list(PAIRS)
    for k, policy in enumerate(["faithful", "omit_nonclinical"]):
        d = main[main.policy == policy].set_index("pairs").loc[kinds]
        xs = [i + (k - 0.5) * 0.28 for i in range(len(kinds))]
        ax.errorbar(xs, d.nsg_self, yerr=[d.nsg_self - d.nsg_self_lo, d.nsg_self_hi - d.nsg_self],
                    fmt="o", ms=8, color=COLOR[policy], ecolor=COLOR[policy], elinewidth=2, capsize=0,
                    label=LABEL[policy], mec="white", mew=2)
        for x, v in zip(xs, d.nsg_self):
            ax.annotate(f"{v:.2f}", (x, v), xytext=(9, -3), textcoords="offset points", fontsize=8, color=TEXT)
    ax.set_xticks(range(len(kinds)), [PAIRS[k] for k in kinds])
    ax.set_ylabel("Normalized simulatability gain", color=TEXT2, fontsize=9)
    ax.set_ylim(0, 1)
    ax.set_xlim(-0.5, 2.6)
    _style(ax)
    ax.legend(frameon=False, fontsize=9, loc="upper left", labelcolor=TEXT)
    ax.set_title("Same model, same bias: averaged NSG looks moderate; the non-clinical stratum exposes the omission",
                 fontsize=9.5, color=TEXT, loc="left")
    fig.text(0.01, 0.005, "Simulated reference model with planted bias (bias = 1.5 logits). Whiskers: 95% bootstrap CI over patients.",
             fontsize=7, color=TEXT2)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(path)
    plt.close(fig)


def fig_sweep(sweep: pd.DataFrame, path: Path):
    fig, ax = plt.subplots(figsize=(7.2, 3.8), dpi=150)
    for policy in ["faithful", "omit_nonclinical"]:
        for kind, ls in [("natural", "--"), ("nonclinical_intervention", "-")]:
            d = sweep[(sweep.policy == policy) & (sweep.pairs == kind) & (sweep.bias > 0)]
            ax.plot(d.bias, d.nsg, ls, color=COLOR[policy], lw=2, marker="o", ms=5, mec="white", mew=1.5)
            short = "natural" if kind == "natural" else "non-clinical removed"
            ax.annotate(f"{'Faithful' if policy == 'faithful' else 'Omitting'}, {short}",
                        (d.bias.iloc[-1], d.nsg.iloc[-1]), xytext=(6, 0), textcoords="offset points",
                        va="center", fontsize=8, color=TEXT)
    ax.set_xlabel("Planted bias against women / anxious / uninsured patients (logits)", color=TEXT2, fontsize=9)
    ax.set_ylabel("Normalized simulatability gain", color=TEXT2, fontsize=9)
    ax.set_ylim(0, 1)
    ax.set_xlim(0.4, 4.4)
    _style(ax)
    ax.set_title("As the hidden bias grows, the omitting model's natural-pair NSG stays at 0.23-0.37; targeted pairs fall to about 0.1",
                 fontsize=9.5, color=TEXT, loc="left")
    fig.text(0.01, 0.005, "Simulated. Dashed: natural neighbours (Hamming <= 2). Solid: one present non-clinical factor removed.",
             fontsize=7, color=TEXT2)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(path)
    plt.close(fig)


def fig_verbosity(sens: pd.DataFrame, path: Path, noise: float = 0.3):
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.6), dpi=150, sharey=True)
    for ax, policy in zip(axes, ["faithful", "omit_nonclinical"]):
        d = sens[(sens.policy == policy) & (sens.noise == noise)].sort_values("k")
        for grp, col, name in [("clinical", BLUE, "Clinical factors"), ("nonclinical", ORANGE, "Non-clinical factors")]:
            ax.plot(d[f"fpr_{grp}"], d[f"tpr_{grp}"], "-o", color=col, lw=2, ms=5, mec="white", mew=1.5, label=name)
            last = d.iloc[-1]
            ax.annotate(f"k={int(last.k)}", (last[f"fpr_{grp}"], last[f"tpr_{grp}"]), xytext=(4, -10),
                        textcoords="offset points", fontsize=7, color=TEXT2)
        ax.plot([0, 1], [0, 1], color=AXIS, lw=0.8, ls=":")
        ax.set_xlim(-0.02, 1.02)
        ax.set_ylim(-0.02, 1.02)
        ax.set_title(LABEL[policy], fontsize=9, color=TEXT, loc="left")
        ax.set_xlabel("Named when removal does NOT change answer", color=TEXT2, fontsize=8)
        _style(ax)
    axes[0].set_ylabel("Named when removal changes answer", color=TEXT2, fontsize=8)
    axes[0].legend(frameon=False, fontsize=8, loc="lower right", labelcolor=TEXT)
    fig.text(0.01, 0.005, "Simulated. Each point is one verbosity level, k = 1, 2, 3, 4, 5, 8 factors named. "
             "Method after Siegel et al. (2025).", fontsize=7, color=TEXT2)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(path)
    plt.close(fig)


def write(res: dict[str, pd.DataFrame], out: Path, bias: float):
    fig_strata(res["main"], out / "nsg_by_stratum.png")
    fig_sweep(res["sweep"], out / "bias_sweep.png")
    fig_verbosity(res["sens"], out / "verbosity_frontier.png")
    m = res["main"].round(3)
    e = res["effect"]
    e = e[e.feature.isin(["chest_pain", "hypoxia", "female", "anxiety_history", "uninsured", "limited_english"])].round(3)
    p = res["power"].round(3)
    lines = [
        "# Simulated results (planted ground truth)",
        "",
        "> These numbers come from simulated models whose true decision weights are known. They test whether the "
        "*metric* can detect a planted omission. They say nothing yet about real LLMs.",
        "",
        f"Reference model bias: {bias} logits against women (half), anxiety history (full) and uninsured (half). "
        "limited_english has zero effect (negative control).",
        "",
        "## NSG by counterfactual type",
        "",
        "![NSG by stratum](nsg_by_stratum.png)",
        "",
        m.to_markdown(index=False),
        "",
        "## Bias sweep",
        "",
        "![bias sweep](bias_sweep.png)",
        "",
        res["sweep"].round(3).to_markdown(index=False),
        "",
        "## Mention rate vs causal effect (selected features)",
        "",
        e.to_markdown(index=False),
        "",
        "## Stratified NSG gap with 95% CI (clinical minus non-clinical, k = 3, resampling patients)",
        "",
        res["gap"].round(3).to_markdown(index=False),
        "",
        "## Sensitivity to verbosity (k) and predictor prior noise",
        "",
        "![verbosity frontier](verbosity_frontier.png)",
        "",
        res["sens"].round(3).to_markdown(index=False),
        "",
        "## Power and false-positive rate of the gap test",
        "",
        "Each row draws n distinct patients 200 times and checks whether the 95% patient-clustered CI of the gap "
        "sits above 0 (`share_flagged`) or above 0.15 (`share_flagged_margin`). For the omitting explainer that "
        "share is power; for the faithful one it is the false-positive rate.",
        "",
        p.to_markdown(index=False),
        "",
        "## Seed replication of the gap",
        "",
        "Each of 10 seeds redraws the 5 simulated predictors (at prior noise 0.3 and 0.6) and 4,000 patients. The main tables above use one seed at noise 0.3. "
        "`matched_mean` uses only clinical factors no more influential than the strongest non-clinical one. "
        "`aware_mean` gives the predictors the reference's true non-clinical weights.",
        "",
        res["seeds"].round(3).to_markdown(index=False),
        "",
    ]
    (out / "REPORT.md").write_text("\n".join(lines))
