"""Publication figures 1-4: the setting, the designs, and the bias.

Each ``fig_*`` function draws one complete figure for a `Profile` and
returns it; `export.save_figure` writes it. The functions only draw:
every number comes from `logic.dgp`, `logic.designs` or
`logic.analysis`.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from matplotlib.patches import Patch

from ..designs import ZONED_CODES, make_design
from ..dgp.network import Network
from ..dgp.partitions import Partition
from .design_plots import plot_assignment
from .dgp_plots import plot_network
from .profiles import Profile, finish, new_figure
from .style import (
    MUTED,
    NEUTRAL,
    PRIMARY_INK,
    SECONDARY_INK,
    SEQUENTIAL,
    design_color,
    series_color,
)

MAIN_DESIGNS: tuple[str, ...] = ("SB-N", "SB-P(g2)", "SB-R(g2)", "CL(g2)",
                                 "CR")
"""The five designs the story follows, unbiased first."""

DESIGN_BLURBS: dict[str, str] = {
    "CR": "half the flights, fixed for the whole experiment",
    "CL": "half the zones of routes, fixed",
    "SB-N": "the whole network switches together",
    "SB-P": "two pods of zones in opposite phase",
    "SB-R": "each zone switches on its own coin",
}
"""One line per design family, for figure 2."""


def _note(ax, xy, text, xytext, profile, **kw) -> None:
    """A text callout with a thin leader line, in secondary ink."""
    ax.annotate(text, xy, xytext=xytext, textcoords="data",
                fontsize=profile.font_size - 1, color=SECONDARY_INK,
                arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.7,
                                shrinkA=2, shrinkB=2), **kw)


def fig_network(network: Network, partition: Partition, profile: Profile):
    """Figure 1: the hub-and-spoke network and its two spillovers."""
    fig, ax = new_figure(profile, height=5.6 if profile.framed else 4.2)
    plot_network(ax, network, partition, title="")
    rows = np.arange(network.n_routes)[::-1].astype(float)
    hub_y = rows.mean()
    busiest = int(np.argmax(network.flights_per_route))
    y = rows[busiest]
    _note(ax, (1.1, (y + hub_y) / 2),
          "same-route spillover:\nflights on one route are\nsubstitutes, "
          r"$\varphi_{\mathrm{route}} = 0.5$",
          (2.9, 15.0), profile, va="center")
    _note(ax, (-0.28, rows[10] - 0.5),
          "neighbour spillover:\nadjacent regions,\n"
          r"$\varphi_{\mathrm{nbr}} = 0.05$",
          (-3.1, 7.0), profile, va="center")
    ax.set_xlim(-3.2, 5.6)
    finish(fig, profile,
           "A domestic network where treatment leaks",
           "20 routes from one hub, ordered north to south. Line width is "
           "the number of daily flights; grey bands are zones of two "
           "routes.",
           "Modelled on the Chilean domestic market; 100 flights in total.")
    return fig


def fig_designs(network: Network, profile: Profile, m: int = 1,
                n_periods: int = 56, g: int = 2, seed: int = 7):
    """Figure 2: one drawn assignment of each of the five designs."""
    codes = ("CR", "CL", "SB-N", "SB-P", "SB-R")
    fig, axes = new_figure(profile, n_rows=len(codes), sharex=True,
                           height=9.0 if profile.framed else 7.6)
    rng = np.random.default_rng(seed)
    for ax, code in zip(axes, codes):
        design = make_design(code, network, m, n_periods,
                             g if code in ZONED_CODES else 1)
        path = design.draw(rng, 1)[0]
        plot_assignment(ax, design, path, getattr(design, "points", None))
        ax.set_title(f"{design.name}: {DESIGN_BLURBS[code]}",
                     fontsize=profile.font_size, loc="left")
        ax.set(ylabel="", xlabel="")
        ax.set_yticks([])
    axes[-1].set_xlabel("day")
    axes[0].set_ylabel("flights", labelpad=6)
    fig.legend(handles=[Patch(color=series_color(0), label="treated"),
                        Patch(color=NEUTRAL, label="control")],
               loc="lower right", bbox_to_anchor=(0.995, 0.0), ncol=2,
               fontsize=profile.font_size - 2)
    finish(fig, profile, "Five ways to flip the coin",
           "One random assignment per design over 56 days. Rows are the "
           "100 flights, north to south; dark lines mark zones.",
           "Triangles: days a switchback flips a new coin "
           r"(Bojinov et al., $m = 1$).")
    return fig


def _decomposition_row(ax, row: int, record: pd.Series) -> float:
    """Draw one design's three parts; return the bar's right end."""
    left = 0.0
    shades = (SEQUENTIAL[4], SEQUENTIAL[2], SEQUENTIAL[1])
    for part, shade in zip(("direct", "route", "neighbour"), shades):
        size, lost = record[f"size_{part}"], record[f"lost_{part}"]
        ax.barh(row, size - lost, left=left, color=shade, height=0.62,
                edgecolor="white", lw=1.5)
        if lost > 0:
            ax.barh(row, lost, left=left + size - lost, color="none",
                    height=0.62, edgecolor=MUTED, hatch="////", lw=0)
        left += size
    return left


def fig_effect_decomposition(decomposition: pd.DataFrame,
                             profile: Profile):
    """Figure 3: how much of the global effect each design recovers."""
    frame = decomposition.set_index("design_name").loc[list(MAIN_DESIGNS)]
    fig, ax = new_figure(profile, height=4.2 if profile.framed else 2.6)
    for row, (_, record) in enumerate(frame.iterrows()):
        end = _decomposition_row(ax, row, record)
        ax.annotate(f"{record['recovered']:.0%}",
                    (end + 0.03, row), va="center", color=PRIMARY_INK,
                    fontsize=profile.font_size)
    ax.set_yticks(range(len(frame)), frame.index)
    ax.invert_yaxis()
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    ax.grid(False)
    ax.set_xlim(0, 1.78)
    ax.set_xticks([0, 1, 1.55], ["0", r"$\theta$", r"$\tau$"])
    for x, text in ((0.5, "direct effect"), (1.25, "same-route"),
                    (1.53, "neighbour")):
        ax.annotate(text, (x, -0.62), ha="center", va="bottom",
                    fontsize=profile.font_size - 2, color=SECONDARY_INK,
                    annotation_clip=False)
    ax.set_xlabel(r"effect, in units of the direct effect $\theta$")
    finish(fig, profile, "Randomizing flights loses a third of the effect",
           "Share of the true global effect each design's estimate "
           "centres on. Hatched: lost to interference.",
           "Closed-form expectation (exact); the Monte Carlo agrees "
           "within 2 SE. Carryover m = 1.")
    return fig


def fig_sampling_distributions(showcase: pd.DataFrame, profile: Profile,
                               theta: float = 0.3):
    """Figure 4: 1,000 estimates per design against the true effect."""
    rows = showcase[np.isclose(showcase["theta"], theta)]
    tau = float(rows["tau"].iloc[0])
    bins = np.linspace(rows["estimate"].min(), rows["estimate"].max(), 60)
    fig, axes = new_figure(profile, n_rows=len(MAIN_DESIGNS), sharex=True,
                           height=6.6 if profile.framed else 5.0)
    for ax, name in zip(axes, MAIN_DESIGNS):
        estimates = rows.loc[rows["design_name"] == name, "estimate"]
        ax.hist(estimates, bins=bins, color=design_color(name), lw=0)
        ax.axvline(tau, color=PRIMARY_INK, lw=1.2, ls="--")
        bias = (estimates.mean() - tau) / tau
        label = f"{name}\nbias {bias:+.0%}, SD {estimates.std():.2f}"
        ax.text(0.99, 0.85, label, transform=ax.transAxes, ha="right",
                va="top", fontsize=profile.font_size - 1, color=PRIMARY_INK)
        ax.set_yticks([])
        ax.grid(False)
        ax.spines["left"].set_visible(False)
    axes[0].annotate(r"true effect $\tau$", (tau, 1.0),
                     xycoords=("data", "axes fraction"), xytext=(4, 0),
                     textcoords="offset points", va="top",
                     fontsize=profile.font_size - 1, color=PRIMARY_INK)
    axes[-1].set_xlabel("estimated global effect")
    finish(fig, profile, "Bias shifts the whole distribution; noise widens it",
           "1,000 simulated experiments per design, each 56 days long.",
           r"World C, $\theta = 0.3$ ($\tau = 0.47$), carryover m = 1.")
    return fig
