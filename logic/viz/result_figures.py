"""Publication figures 5-7: the trade-off, planning, and decisions.

Headline numbers use the Fisher randomization test, the test the study
recommends. Each ``fig_*`` function draws one figure for a `Profile`.
"""

from __future__ import annotations

import textwrap

import numpy as np
import pandas as pd

from .profiles import Profile, finish, new_figure
from .style import (
    BASELINE,
    MUTED,
    NEUTRAL,
    PRIMARY_INK,
    SECONDARY_INK,
    design_color,
)
from .story_figures import MAIN_DESIGNS

CEILING = 300.0
"""Where designs that never reach 80 % power are drawn (days)."""

TOLERANCE = 2.0
"""Bias tolerance drawn on the trade-off chart, % of τ."""

DECISIONS: list[tuple[str, str, str]] = [
    ("Treatment spills over within routes and you can switch prices "
     "daily", "SB-P(g2)", "bias under 2% of the effect; about 4 weeks to "
     "detect it"),
    ("Same, but zones cannot be run in opposite phase", "SB-R(g2)",
     "bias under 2%; about 6 weeks"),
    ("The whole network must be on or off together", "SB-N",
     "no spillover bias; about 13 weeks, and less precise"),
    ("Prices must stay fixed for the whole test", "CL(g2) + FRT",
     "under 2% bias, but no reliable detection within 32 weeks"),
    ("You plan to randomize individual flights", "avoid (CR)",
     "a third of the effect is lost to same-route spillover"),
    ("Effects may outlast the carryover you assume", "a larger m",
     "a slowly fading effect is seen about 75% at m = 1, 88% at m = 2"),
]
"""Rows of figure 7; days from the FRT scorecard at m = 1."""

_LABEL_OFFSETS: dict[str, tuple[float, float]] = {
    "SB-N": (9, 0), "SB-P(g2)": (9, -2), "SB-R(g2)": (9, 2),
    "CL(g2)": (0, -15), "CR": (0, -15),
}

BREAK = (4.2, 33.0, 0.15)
"""Broken x-axis: up to 4.2 % linear, then from 33 % at 0.15 scale."""


def _squeeze(bias: float) -> float:
    """Map a bias (% of τ) onto the broken x-axis."""
    cut, restart, scale = BREAK
    return bias if bias <= cut else cut + 0.3 + (bias - restart) * scale


def _tradeoff_points(ax, card: pd.DataFrame, profile: Profile) -> None:
    """Draw every design; label the main five fully, the rest by g."""
    for _, row in card.iterrows():
        name = row["design_name"]
        x = _squeeze(abs(row["rel_bias_closed"]) * 100)
        days = min(row["t_required"], CEILING)
        main = name in MAIN_DESIGNS
        marker = "v" if row["t_censoring"] == "<=" else "o"
        ax.scatter(x, days, s=90 if main else 40, marker=marker,
                   color=design_color(name), alpha=1 if main else 0.45,
                   edgecolor="white", lw=1.2, zorder=3)
        dx, dy = _LABEL_OFFSETS.get(name, (6, 0))
        text = name if main else name.split("(")[-1].rstrip(")")
        ax.annotate(text, (x, days), xytext=(dx, dy),
                    textcoords="offset points", va="center",
                    ha="left" if dx > 0 else "center",
                    fontsize=profile.font_size - (0 if main else 3),
                    color=PRIMARY_INK if main else MUTED)


def _broken_x_axis(ax, profile: Profile) -> None:
    """Ticks on both sides of the break, and the break mark itself."""
    ticks = [0, 1, 2, 3, 4, 35, 38]
    ax.set_xticks([_squeeze(t) for t in ticks], [str(t) for t in ticks])
    gap = BREAK[0] + 0.15
    ax.axvspan(gap - 0.08, gap + 0.08, color="white", zorder=2)
    for dx in (-0.08, 0.08):
        ax.plot([gap + dx - 0.04, gap + dx + 0.04], [0, 0.03],
                transform=ax.get_xaxis_transform(), color=BASELINE,
                lw=1.2, clip_on=False, zorder=4)
    ax.set_xlim(-0.3, _squeeze(39.5))


def fig_tradeoff(card: pd.DataFrame, profile: Profile):
    """Figure 5: bias against days to 80 % power, one dot per design.

    The x-axis is broken between 4.2 % and 33 % so CR fits on it.

    Args:
        card: `design_scorecard` rows (FRT) for one scenario.
        profile: Output profile.
    """
    fig, ax = new_figure(profile, height=5.0 if profile.framed else 3.4)
    ax.set_yscale("log")
    ax.axhspan(CEILING * 0.86, 440, color=NEUTRAL, lw=0, zorder=0)
    ax.minorticks_off()
    ax.set_ylim(22, 440)
    ax.set_yticks([28, 56, 112, 224], ["28", "56", "112", "224"])
    ax.axvline(TOLERANCE, color=MUTED, lw=0.9, ls=":", zorder=1)
    ax.text(TOLERANCE + 0.06, 150, "2% bias\ntolerance", color=MUTED,
            fontsize=profile.font_size - 3, va="center")
    _tradeoff_points(ax, card, profile)
    ax.text(-0.2, CEILING * 1.2, "never reaches 80% power in 224 days",
            fontsize=profile.font_size - 2, color=SECONDARY_INK,
            va="center")
    _broken_x_axis(ax, profile)
    ax.set_xlabel(r"bias, % of the true effect $\tau$")
    ax.set_ylabel("days to 80% power (log scale)")
    finish(fig, profile,
           "Zoned switchbacks: small bias, a fraction of the time",
           "Each dot is a design; small grey labels are other zone sizes "
           "(g). Down-triangle: 28 days or fewer.",
           r"Randomization test, $\tau = 0.47$, carryover m = 1, world C. "
           "Bias is the exact closed form.")
    return fig


def fig_power_by_horizon(summary: pd.DataFrame, profile: Profile):
    """Figure 6: power against the length of the experiment.

    Args:
        summary: `summarize` rows of one scenario at one ``theta``, the
            main designs, every horizon.
        profile: Output profile.
    """
    fig, ax = new_figure(profile, height=4.4 if profile.framed else 3.0)
    ends = []
    for name in MAIN_DESIGNS:
        rows = summary[summary["design_name"] == name].sort_values(
            "n_periods")
        ax.plot(rows["n_periods"], rows["reject_frt"], marker="o",
                color=design_color(name), markersize=5)
        ends.append((rows["n_periods"].iloc[-1],
                     rows["reject_frt"].iloc[-1], name))
    ax.axhline(0.8, color=MUTED, lw=0.9, ls="--")
    ax.text(160, 0.76, "80% power", color=MUTED, va="top",
            fontsize=profile.font_size - 2)
    ax.set_xscale("log", base=2)
    ax.set_xticks([28, 56, 112, 224], ["28", "56", "112", "224"])
    ax.minorticks_off()
    ax.set(ylim=(0, 1.03), xlim=(26, 400),
           xlabel="length of the experiment (days, log scale)",
           ylabel="power")
    _stack_end_labels(ax, ends, profile)
    finish(fig, profile,
           "How long to run? Zoned switchbacks need about a month",
           r"Probability of detecting $\tau = 0.47$ with the randomization "
           "test at 5%.",
           "1,000 simulated experiments per point; world C, carryover "
           "m = 1.")
    return fig


def _stack_end_labels(ax, ends, profile: Profile, gap: float = 0.085
                      ) -> None:
    """Name lines at their right end, stacked downward when crowded."""
    floor = np.inf
    for x, y, name in sorted(ends, key=lambda e: -e[1]):
        y_text = min(y, floor - gap)
        floor = y_text
        ax.annotate(name, (x, y), xytext=(x * 1.15, y_text),
                    va="center", fontsize=profile.font_size - 1,
                    color=PRIMARY_INK,
                    arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.6))


def fig_decision_table(rows: list[tuple[str, str, str]], profile: Profile):
    """Figure 7: which design for which situation, as a table image.

    Medium has no tables, so the recommendations ship as an image. Each
    cell is wrapped to its column; rows grow with their longest cell.

    Args:
        rows: ``(situation, design, what to expect)`` triples.
        profile: Output profile.
    """
    header = ("If your situation is", "use", "and expect")
    widths = (0.40, 0.17, 0.43)
    size = profile.font_size - 2
    chars = [int(w * profile.width * 72 / (0.62 * size)) - 2
             for w in widths]
    cells = [[textwrap.fill(text, n) for text, n in zip(row, chars)]
             for row in rows]
    heights = [max(c.count("\n") + 1 for c in row) + 0.8 for row in cells]
    total = 1.6 + sum(heights)
    fig, ax = new_figure(profile, height=0.9 + total * size / 72 * 1.25)
    ax.axis("off")
    ax.set(xlim=(0, 1), ylim=(total, 0))
    xs = np.concatenate([[0], np.cumsum(widths)[:-1]])
    for x, text in zip(xs, header):
        ax.text(x, 0, text, fontweight="bold", va="top", fontsize=size,
                color=PRIMARY_INK)
    y = 1.6
    for row, height in zip(cells, heights):
        ax.axhline(y - 0.4, color=BASELINE, lw=0.8)
        for col, (x, text) in enumerate(zip(xs, row)):
            ax.text(x, y, text, va="top", fontsize=size,
                    color=PRIMARY_INK if col == 1 else SECONDARY_INK,
                    linespacing=1.25)
        y += height
    finish(fig, profile, "Choosing a design",
           "Recommendations from the simulation, for a network like this "
           "one.",
           r"Days for $\tau = 0.47$ at carryover m = 1, randomization test.")
    return fig
