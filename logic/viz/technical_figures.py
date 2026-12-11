"""Publication figures 8-12: tests, robustness, and checks.

Figures 8-10 support the article's claims about honest tests and the
two robustness surprises; 11-12 are technical checks for the paper's
appendix. Each ``fig_*`` function draws one figure for a `Profile`.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from ..analysis.showcase import FrtExample
from .profiles import Profile, finish, new_figure
from .style import (
    BASELINE,
    MUTED,
    NEUTRAL,
    PRIMARY_INK,
    SECONDARY_INK,
    design_color,
    design_label,
    series_color,
)
from .story_figures import MAIN_DESIGNS


def fig_frt_example(example: FrtExample, profile: Profile):
    """Figure 8: one experiment, and how each test reaches its verdict.

    The histogram is the randomization distribution: the estimate under
    999 redrawn assignments, had the treatment done nothing. The curve
    is the normal distribution the z-test assumes instead.
    """
    fig, ax = new_figure(profile, height=4.2 if profile.framed else 2.8)
    redrawn, observed = example.redrawn, example.estimate
    edge = max(np.abs(redrawn).max(), observed) * 1.1
    bins = np.linspace(-edge, edge, 61)
    extreme = np.abs(redrawn) >= abs(observed)
    # Reason: one shared scale, so both parts are densities of the whole.
    scale = 1.0 / (len(redrawn) * (bins[1] - bins[0]))
    ax.hist([redrawn[~extreme], redrawn[extreme]], bins=bins,
            stacked=True, lw=0, color=[BASELINE, series_color(1)],
            weights=[np.full((~extreme).sum(), scale),
                     np.full(extreme.sum(), scale)],
            label=["redrawn assignments", "as extreme as observed"])
    grid = np.linspace(-edge, edge, 400)
    normal = np.exp(-0.5 * (grid / example.se) ** 2) / (
        example.se * np.sqrt(2 * np.pi))
    ax.plot(grid, normal, color=series_color(0), lw=1.6,
            label="normal curve of the z-test")
    ax.axvline(observed, color=PRIMARY_INK, lw=1.4)
    ax.set_ylim(0, ax.get_ylim()[1] * 1.55)
    ax.annotate(f"observed estimate {observed:.2f}\n"
                f"FRT p = {example.p_frt:.3f}, z-test p = {example.p_z:.3f}",
                (observed, ax.get_ylim()[1] * 0.97), xytext=(-8, 0),
                textcoords="offset points", ha="right", va="top",
                fontsize=profile.font_size - 1, color=PRIMARY_INK)
    ax.set_yticks([])
    ax.grid(False)
    ax.spines["left"].set_visible(False)
    ax.set_xlabel("estimate under a redrawn assignment")
    ax.legend(loc="upper left")
    name = design_label(example.design_name, profile.full_names)
    if profile.full_names:
        name = name[0].lower() + name[1:]
    finish(fig, profile, "The two tests can disagree on the same data",
           "Orange: redraws at least as extreme as the observed estimate; "
           "their share is the FRT p-value.",
           f"One {name} experiment, 56 days, world H, "
           r"$\theta = 0.3$; 999 redrawn assignments.")
    return fig


def fig_type_one_error(null: pd.DataFrame, band: tuple[float, float],
                       profile: Profile):
    """Figure 9: false-positive rate of both tests, per design."""
    names = [n for n in (*MAIN_DESIGNS, "CL(g5)")
             if n in set(null["design_name"])]
    rows = null.set_index("design_name").loc[names]
    fig, ax = new_figure(profile, height=4.0 if profile.framed else 2.8)
    y = np.arange(len(names))
    ax.axvspan(*band, color=NEUTRAL, lw=0)
    ax.axvline(0.05, color=MUTED, lw=0.9, ls=":")
    ax.scatter(rows["reject_z"], y, color=series_color(0), s=55,
               label="z-test", zorder=3)
    ax.scatter(rows["reject_frt"], y, facecolor="none", s=60, lw=1.5,
               edgecolor=series_color(1), marker="s",
               label="randomization test", zorder=3)
    ax.set_yticks(y, names)
    ax.invert_yaxis()
    ax.set_xlim(0, max(0.36, rows["reject_z"].max() * 1.08))
    ax.set_xlabel("share of true nulls rejected (target 5%)")
    ax.legend(loc="center right")
    finish(fig, profile, "The randomization test keeps its 5%; the "
           "z-test does not",
           "Rejection rate when there is no effect. Shaded: where an exact "
           "5% test lands 99% of the time.",
           "1,000 experiments per design; world C, 56 days, m = 1. "
           "CL(g5) has only 4 clusters.")
    return fig


def fig_autocorrelation(block_b: pd.DataFrame, profile: Profile):
    """Figure 10a: how autocorrelation changes each design's noise."""
    ref = block_b[np.isclose(block_b["theta"], 0.3)
                  & (block_b["world"] == "C") & (block_b["m"] == 1)
                  & (block_b["n_periods"] == 56)]
    sd = ref.pivot_table(index="design_name", columns="autocorrelation",
                         values="design_sd")
    ratio = sd.div(sd["none"], axis=0).loc[list(MAIN_DESIGNS)]
    fig, ax = new_figure(profile, height=4.0 if profile.framed else 2.8)
    y = np.arange(len(ratio))
    scenarios = {"flight": "persistent flight noise",
                 "network": "persistent network shock", "both": "both"}
    for slot, (key, label) in enumerate(scenarios.items()):
        ax.scatter(ratio[key], y, s=55, color=series_color(slot),
                   label=label, zorder=3, marker="osD"[slot])
    ax.axvline(1.0, color=PRIMARY_INK, lw=1)
    ax.set_yticks(y, ratio.index)
    ax.invert_yaxis()
    ax.set_xlabel("SD of the estimate, relative to no autocorrelation")
    ax.legend(loc="lower left", fontsize=profile.font_size - 2)
    finish(fig, profile, "A persistent network shock cuts the noise, "
           "most for SB-N",
           r"AR(1,7) noise with $\rho_1 = 0.5$, $\rho_7 = 0.3$; the "
           "variance of each series is held fixed.",
           "Left of the line: less noise than without autocorrelation; "
           "persistent flight noise adds some. "
           "World C, 56 days, m = 1.")
    return fig


def fig_truncation(block_c: pd.DataFrame, profile: Profile,
                   decay: float = 0.5):
    """Figure 10b: share of a never-ending effect each design sees."""
    rows = block_c[np.isclose(block_c["theta"], 0.3)].assign(
        captured=lambda d: 1 + d["bias"] / d["tau"])
    fig, ax = new_figure(profile, height=4.0 if profile.framed else 2.8)
    m = np.arange(0, 3)
    ax.plot(m, 1 - decay ** (m + 1), color=MUTED, lw=1.2, ls="--",
            label=r"theory: $1 - \varphi^{m+1}$", zorder=2)
    for offset, name in zip(np.linspace(-0.12, 0.12, 4),
                            ("SB-N", "SB-P(g2)", "SB-R(g2)", "CL(g2)")):
        cut = rows[rows["design_name"] == name].groupby("m")["captured"]
        ax.scatter(cut.mean().index + offset, cut.mean(), s=50,
                   color=design_color(name), zorder=3,
                   label=design_label(name, profile.full_names))
    ax.set_xticks(m)
    ax.set(xlabel="carryover order m the analyst assumes",
           ylabel=r"share of $\tau$ captured", ylim=(0.35, 1.05))
    ax.legend(loc="lower right", fontsize=profile.font_size - 2)
    finish(fig, profile, "When effects linger, switchbacks see only part "
           "of them",
           "Autoregressive carryover; each point averages four horizons.",
           "The fixed cluster design stays near 1 (its gap is neighbour "
           r"spillover). $\varphi = 0.5$.")
    return fig


def fig_se_check(summary: pd.DataFrame, profile: Profile):
    """Figure 11: estimated standard error against the true SD."""
    names = [n for n in (*MAIN_DESIGNS, "CL(g5)")
             if n in set(summary["design_name"])]
    rows = summary.set_index("design_name").loc[names]
    fig, ax = new_figure(profile, width="column",
                         height=4.4 if profile.framed else 3.0)
    offsets = {"SB-P(g2)": (-6, 4, "right"), "SB-R(g2)": (6, -6, "left"),
               "CR": (6, -4, "left"), "CL(g2)": (6, -6, "left"),
               "CL(g5)": (-6, 4, "right"), "SB-N": (6, 0, "left")}
    for name, row in rows.iterrows():
        ax.scatter(row["design_sd"], row["mean_se"], s=50,
                   color=design_color(name), zorder=3)
        dx, dy, ha = offsets.get(name, (6, 0, "left"))
        ax.annotate(name, (row["design_sd"], row["mean_se"]),
                    xytext=(dx, dy), textcoords="offset points", ha=ha,
                    va="center", fontsize=profile.font_size - 2,
                    color=SECONDARY_INK)
    top = max(rows["mean_se"].max(), rows["design_sd"].max()) * 1.1
    ax.plot([0, top], [0, top], color=MUTED, lw=0.9, ls="--")
    ax.set(xlim=(0, top), ylim=(0, top), xlabel="true SD of the estimate",
           ylabel="average estimated SE")
    finish(fig, profile, "Switchback SEs are conservative, SB-N's most",
           "Above the dashed line the z-test overstates the uncertainty; "
           "on it, the SE is about right.",
           "World C, 56 days, m = 1, spillover on.")
    return fig


def fig_coverage(summary: pd.DataFrame, profile: Profile):
    """Figure 12: coverage of the true effect by both intervals."""
    names = [n for n in (*MAIN_DESIGNS, "CL(g5)")
             if n in set(summary["design_name"])]
    rows = summary.set_index("design_name").loc[names]
    fig, ax = new_figure(profile, width="column",
                         height=4.0 if profile.framed else 2.8)
    y = np.arange(len(names))
    ax.axvline(0.95, color=MUTED, lw=0.9, ls=":")
    ax.scatter(rows["cover_z"], y, color=series_color(0), s=45,
               label="z interval", zorder=3)
    ax.scatter(rows["cover_frt"], y, facecolor="none", s=50, lw=1.4,
               edgecolor=series_color(1), marker="s", label="FRT interval",
               zorder=3)
    ax.set_yticks(y, names)
    ax.invert_yaxis()
    ax.set_xlabel(r"share of intervals containing $\tau$")
    ax.legend(loc="upper left", fontsize=profile.font_size - 2)
    finish(fig, profile, "Coverage fails for biased CR and 4-cluster CL(g5)",
           "Target 95% (dotted line).",
           "World C, 56 days, m = 1, spillover on. CR's intervals centre "
           "on the wrong value; CL(g5)'s z interval rests on 4 clusters.")
    return fig
