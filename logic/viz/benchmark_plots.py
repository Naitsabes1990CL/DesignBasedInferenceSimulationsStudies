"""Charts of the benchmark: bias, Type I error, power, sample size.

Each function takes an already-filtered summary table (from
`logic.analysis`) and draws one axes. Designs always wear their fixed
hue (`style.design_color`); zone variants of one family share it and
differ by line style (`style.ZONE_STYLES`). Lines are named at their
right end and also listed in the legend, so identity never rests on
color alone.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from .style import (
    BASELINE,
    MUTED,
    NEUTRAL,
    SECONDARY_INK,
    ZONE_STYLES,
    design_color,
    design_family,
    series_color,
)


def _style(name: str) -> dict:
    """Color and line style of a design variant.

    Zoned variants take the line style of their ``g``; designs without
    zones (CR, SB-N) are solid.
    """
    style = "-"
    if "(g" in name:
        style = ZONE_STYLES.get(int(name.split("(g")[1].rstrip(")")), "-")
    return {"color": design_color(name), "ls": style}


def _legend_below(ax) -> None:
    """Legend in one row under the axes, clear of the lines."""
    handles, _ = ax.get_legend_handles_labels()
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.16),
              ncol=min(len(handles), 5), fontsize=7.5, frameon=False)


def _end_labels(ax, ends: list[tuple[float, float, str]],
                gap_pt: float = 9.0) -> None:
    """Name lines at their right ends, spread apart with leader lines.

    Ends closer than ``gap_pt`` points are pushed apart vertically and
    joined to their line by a thin connector, so converging lines keep
    legible names.

    Args:
        ax: Axes holding the lines (limits must be final).
        ends: ``(x, y, text)`` of each line's last point.
        gap_pt: Minimum vertical gap between labels, in points.
    """
    if not ends:
        return
    ax.figure.canvas.draw_idle()
    to_px = ax.transData.transform
    px_per_pt = ax.figure.dpi / 72
    order = sorted(ends, key=lambda e: to_px((e[0], e[1]))[1])
    placed: list[float] = []
    for x, y, text in order:
        y_px = to_px((x, y))[1]
        if placed and y_px - placed[-1] < gap_pt * px_per_pt:
            y_px = placed[-1] + gap_pt * px_per_pt
        placed.append(y_px)
        shift = (y_px - to_px((x, y))[1]) / px_per_pt
        ax.annotate(text, (x, y), xytext=(10, shift),
                    textcoords="offset points", va="center", fontsize=7.5,
                    color=SECONDARY_INK, annotation_clip=False,
                    arrowprops=dict(arrowstyle="-", lw=0.5, color=MUTED,
                                    shrinkA=0, shrinkB=2))


def plot_power_curves(ax, summary: pd.DataFrame, column: str = "reject_z",
                      x: str = "tau", title: str = "Power") -> None:
    """Rejection rate against the true effect, one line per design.

    Args:
        ax: Axes to draw on.
        summary: Rows of one scenario, one row per design and effect.
        column: ``"reject_z"`` or ``"reject_frt"``.
        x: ``"tau"`` (global effect) or ``"theta"`` (direct effect).
        title: Axes title.
    """
    ends = []
    for name, group in summary.groupby("design_name", sort=False):
        group = group.sort_values(x)
        ax.plot(group[x], group[column], marker="o", markersize=3.5,
                label=name, **_style(name))
        ends.append((group[x].iloc[-1], group[column].iloc[-1], name))
    ax.axhline(0.8, color=MUTED, lw=0.9, ls="--")
    ax.axhline(0.05, color=MUTED, lw=0.9, ls=":")
    ax.set(title=title, xlabel="true global effect τ" if x == "tau"
           else "direct effect θ", ylabel="rejection rate", ylim=(0, 1.02))
    _legend_below(ax)
    _end_labels(ax, ends)


def plot_bias_vs_crossing(ax, summary: pd.DataFrame,
                          title: str = "Bias against the crossing share"
                          ) -> None:
    """Relative bias of each design family against ``x(P_g)``.

    The zone variants of a family are joined by a line (one point per
    ``g``), with ±2 Monte Carlo standard errors; the closed-form
    prediction is drawn as hollow markers.

    Args:
        ax: Axes to draw on.
        summary: One scenario at one ``theta > 0``, every design.
        title: Axes title.
    """
    frame = summary.assign(family=summary["design_name"].map(design_family),
                           rel=summary["bias"] / summary["tau"],
                           rel_se=summary["bias_mc_se"] / summary["tau"],
                           rel_pred=summary["predicted_bias"]
                           / summary["tau"])
    ends = []
    for family, group in frame.groupby("family", sort=False):
        group = group.sort_values("crossing_share")
        color = design_color(family)
        ax.plot(group["crossing_share"], group["rel"], marker="o",
                color=color, label=family)
        ax.errorbar(group["crossing_share"], group["rel"],
                    yerr=2 * group["rel_se"], fmt="none", ecolor=color,
                    elinewidth=1, capsize=2)
        ax.scatter(group["crossing_share"], group["rel_pred"], s=60,
                   facecolor="none", edgecolor=color, lw=1.2, zorder=4)
        last = group.iloc[-1]
        ends.append((last["crossing_share"], last["rel"], family))
    ax.axhline(0, color=BASELINE, lw=1)
    ax.set(title=title, xlabel="crossing share x (neighbour links cut)",
           ylabel="bias / τ (hollow: closed form)")
    ax.legend(loc="lower left", fontsize=7.5)
    _end_labels(ax, ends)


def plot_type_one_error(ax, null: pd.DataFrame, band: tuple[float, float],
                        title: str = "Type I error at θ = 0") -> None:
    """Rejection rate at the null per design, both tests, with a band.

    Args:
        ax: Axes to draw on.
        null: ``type_one_error`` rows for one world, one row per design.
        band: The Monte Carlo band around 5 %.
        title: Axes title.
    """
    names = list(null["design_name"])
    y = np.arange(len(names))
    ax.axvspan(*band, color=NEUTRAL, lw=0)
    ax.axvline(0.05, color=MUTED, lw=0.9, ls=":")
    ax.scatter(null["reject_z"], y, color=series_color(0), s=40,
               label="z-test", zorder=3)
    ax.scatter(null["reject_frt"], y, facecolor="none", s=46, lw=1.4,
               edgecolor=series_color(1), marker="s", label="FRT",
               zorder=3)
    ax.set_yticks(y, names)
    ax.invert_yaxis()
    ax.set(title=title, xlabel="rejection rate")
    ax.set_xlim(left=0)
    ax.legend(loc="lower right")


def plot_required_horizon(ax, horizons: pd.DataFrame, max_days: int,
                          title: str = "Days needed for 80 % power"
                          ) -> None:
    """Required horizon per design as horizontal bars, censoring marked.

    Args:
        ax: Axes to draw on.
        horizons: ``required_horizon`` rows for one scenario and effect.
        max_days: Longest simulated horizon; never-reached designs get a
            faded bar to it and a ``> max_days`` label.
        title: Axes title.
    """
    names = list(horizons["design_name"])
    y = np.arange(len(names))
    for row, (_, item) in zip(y, horizons.iterrows()):
        censored = item["censoring"] == ">"
        value = max_days if censored else item["t_required"]
        ax.barh(row, value, color=design_color(item["design_name"]),
                alpha=0.25 if censored else 1.0, height=0.6)
        text = (f"> {max_days}" if censored else
                f"{item['censoring']}{value:.0f}".replace("<=", "≤ "))
        ax.annotate(text, (value, row), xytext=(4, 0),
                    textcoords="offset points", va="center", fontsize=8,
                    color=SECONDARY_INK)
    ax.set_yticks(y, names)
    ax.invert_yaxis()
    ax.set(title=title, xlabel="days", xlim=(0, max_days * 1.18))
    ax.grid(axis="y", visible=False)


def plot_mde_by_horizon(ax, mde: pd.DataFrame,
                        title: str = "Minimum detectable effect") -> None:
    """MDE (in ``τ`` units) against the horizon, one line per design.

    Censored points (no 80 % power inside the effect grid) are left
    out of the line rather than drawn at an invented value.

    Args:
        ax: Axes to draw on.
        mde: ``minimum_detectable_effect`` rows for one scenario.
        title: Axes title.
    """
    ends = []
    for name, group in mde.groupby("design_name", sort=False):
        group = group[group["censoring"] != ">"].sort_values("n_periods")
        if group.empty:
            continue
        ax.plot(group["n_periods"], group["mde_tau"], marker="o",
                markersize=3.5, label=name, **_style(name))
        ends.append((group["n_periods"].iloc[-1],
                     group["mde_tau"].iloc[-1], name))
    ax.set_xscale("log", base=2)
    ticks = sorted(mde["n_periods"].unique())
    ax.set_xticks(ticks, [str(t) for t in ticks])
    ax.set(title=title, xlabel="horizon (days)", ylabel="MDE (τ)")
    ax.set_ylim(bottom=0)
    _legend_below(ax)
    _end_labels(ax, ends)
