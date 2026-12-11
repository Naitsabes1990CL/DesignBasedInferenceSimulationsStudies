"""Figures N1-N2: what carryover costs a switchback.

N1 draws one switchback and marks which days the Horvitz-Thompson
estimator can use. N2 shows how the days needed for 80 % power grow
with the carryover order ``m``.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from matplotlib.patches import Patch, Rectangle

from ..designs import Design
from ..estimators.ht import window_indicators
from .profiles import Profile, finish, new_figure
from .style import (
    BASELINE,
    MUTED,
    NEUTRAL,
    PRIMARY_INK,
    SECONDARY_INK,
    SURFACE,
    design_color,
    design_label,
    series_color,
)

CEILING = 300.0
"""Where designs that never reach 80 % power are drawn (days)."""


def _cells(ax, y: float, colours: list[str], hatch: list[bool]) -> None:
    """One row of day cells at height ``y``."""
    for t, (colour, hatched) in enumerate(zip(colours, hatch)):
        ax.add_patch(Rectangle((t + 0.06, y), 0.88, 0.8, facecolor=colour,
                               edgecolor=MUTED if hatched else "none",
                               hatch="////" if hatched else None, lw=0))


def fig_carryover_window(design: Design, path: np.ndarray,
                         profile: Profile):
    """N1: a switchback's days, and the ones the estimator keeps.

    Args:
        design: A one-block switchback (SB-N).
        path: Its ``(T,)`` assignment.
        profile: Output profile.
    """
    m, days = design.m, len(path)
    on, off = window_indicators(path[None, :], m)
    pi_on, pi_off = (p[0] for p in design.window_probabilities())
    treated, control = series_color(0), BASELINE
    fig, ax = new_figure(profile, height=3.9 if profile.framed else 1.9)
    _cells(ax, 1.2, [treated if w else NEUTRAL for w in path],
           [False] * days)
    used = [treated if a else control if b else SURFACE
            for a, b in zip(on[0], off[0])]
    _cells(ax, 0.0, used, [not (a or b) for a, b in zip(on[0], off[0])])
    for t in range(days):
        if on[0, t] or off[0, t]:
            weight = 1 / (pi_on[t] if on[0, t] else pi_off[t])
            ax.text(t + 0.5, 0.4, f"{weight:.0f}", ha="center",
                    va="center", fontsize=profile.font_size - 4,
                    color=SURFACE if on[0, t] else PRIMARY_INK)
    ax.scatter(np.asarray(design.points) + 0.5,
               np.full(len(design.points), 2.25), marker="v", s=28,
               color=MUTED, clip_on=False)
    for y, text in ((1.6, "assignment"), (0.4, "used by the\nestimator")):
        ax.text(-0.4, y, text, ha="right", va="center",
                fontsize=profile.font_size - 2, color=SECONDARY_INK)
    ax.set(xlim=(0, days), ylim=(-0.2, 2.45))
    ax.set_yticks([])
    ax.set_xticks(np.arange(0, days + 1, 7))
    ax.grid(False)
    ax.spines["left"].set_visible(False)
    ax.legend(handles=[Patch(color=treated, label="treated window"),
                       Patch(color=control, label="control window"),
                       Patch(facecolor=SURFACE, edgecolor=MUTED,
                             hatch="////", label="mixed: dropped")],
              loc="upper center", bbox_to_anchor=(0.5, -0.18), ncol=3,
              fontsize=profile.font_size - 2)
    finish(fig, profile, "After every switch, the next m days are lost",
           f"One whole-network switchback over {days} days, carryover "
           f"m = {m}. A day "
           f"counts only if the last {m + 1} days were all treated or all "
           "control; the number is its weight 1/π.",
           "Triangles: switch points (Bojinov et al.'s schedule). π is "
           "the probability that a day's window comes out all one way.")
    return fig


def _stack(ends: list[tuple[float, str]], gap: float) -> dict[str, float]:
    """Label heights on a log axis, pushed apart from the top down."""
    placed, floor = {}, np.inf
    for y, name in sorted(ends, key=lambda e: -e[0]):
        y_text = min(np.log(y), floor - gap)
        placed[name], floor = float(np.exp(y_text)), y_text
    return placed


def fig_days_by_carryover(days: pd.DataFrame, profile: Profile):
    """N2: days to 80 % power against the carryover order.

    Args:
        days: `post_tables.days_by_carryover` output for one world.
        profile: Output profile.
    """
    fig, ax = new_figure(profile, height=4.6 if profile.framed else 3.0)
    ax.set_yscale("log")
    ax.axhspan(CEILING * 0.86, 440, color=NEUTRAL, lw=0, zorder=0)
    ends = []
    for name, rows in days.groupby("design_name", sort=False):
        rows = rows.sort_values("m")
        y = np.minimum(rows["t_required"].to_numpy(), CEILING)
        jitter = {"CR": -0.04, "CL(g2)": 0.04, "SB-P(g2)": -0.03,
                  "SB-R(g2)": 0.03}.get(name, 0.0)
        ax.plot(rows["m"] + jitter, y, color=design_color(name),
                zorder=2)
        for x, value, flag in zip(rows["m"] + jitter, y,
                                  rows["t_censoring"]):
            ax.scatter(x, value, marker="v" if flag == "<=" else "o",
                       s=60, color=design_color(name), zorder=3,
                       edgecolor=SURFACE, lw=1)
        ends.append((float(y[-1]), name))
    gap = 0.5 if profile.full_names else 0.16
    for name, y_text in _stack(ends, gap).items():
        y_end = min(days.loc[(days["design_name"] == name)
                             & (days["m"] == 2), "t_required"].iloc[0],
                    CEILING)
        ax.annotate(design_label(name, profile.full_names, wrap=True),
                    (2.05, y_end), xytext=(2.18, y_text),
                    va="center", fontsize=profile.font_size - 1,
                    color=PRIMARY_INK,
                    arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.6))
    ax.text(-0.15, CEILING * 1.2, "never reaches 80% power in 224 days",
            fontsize=profile.font_size - 2, color=SECONDARY_INK,
            va="center")
    ax.minorticks_off()
    ax.set_yticks([28, 56, 112, 224], ["28", "56", "112", "224"])
    ax.set_xticks([0, 1, 2])
    ax.set(xlim=(-0.2, 3.0 if profile.full_names else 2.75),
           ylim=(22, 440),
           xlabel="carryover order m (days an effect lingers)",
           ylabel="days to 80% power (log scale)")
    finish(fig, profile, "Carryover slows every switchback; clustered ones "
           "lead",
           r"Days for the randomization test to detect $\tau = 0.47$ "
           "with 80% power. Down-triangle: 28 days or fewer.",
           "World C; world H is within 4 days. With m set correctly, "
           "switchback bias stays under 2% at every m.")
    return fig
