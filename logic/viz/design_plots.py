"""Charts of the designs: who is treated when.

An assignment is a binary state, not a magnitude: treated is drawn in
slot-1 blue, control in the neutral gray that reads as "nothing".
"""

from __future__ import annotations

import numpy as np
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch

from ..designs.base import Design
from .style import MUTED, NEUTRAL, SECONDARY_INK, series_color

STATE_MAP = ListedColormap([NEUTRAL, series_color(0)])
"""Control -> neutral gray, treated -> blue."""


def plot_assignment(ax, design: Design, path: np.ndarray,
                    points: np.ndarray | None = None) -> None:
    """One drawn assignment as a flights x days grid.

    Args:
        ax: Axes to draw on.
        design: The design that drew ``path``.
        path: ``(n_flights, T)`` flight-level 0/1 path.
        points: Randomization points to tick on top, if any.
    """
    ax.imshow(path, aspect="auto", cmap=STATE_MAP, vmin=0, vmax=1,
              interpolation="nearest")
    starts = np.flatnonzero(np.diff(design.network.route_of_flight)) + 0.5
    for start in starts:
        ax.axhline(start, color="white", lw=0.4)
    zone_of_route = getattr(getattr(design, "partition", None),
                            "zone_of_route", None)
    if zone_of_route is not None:
        zones = zone_of_route[design.network.route_of_flight]
        for start in np.flatnonzero(np.diff(zones)) + 0.5:
            ax.axhline(start, color=SECONDARY_INK, lw=0.8)
    if points is not None and len(points) < path.shape[1]:
        ax.plot(points, np.full(len(points), -1.5), "v", color=MUTED,
                markersize=4, clip_on=False)
    ax.set(title=design.name, xlabel="day", ylabel="flight (north → south)")
    ax.grid(False)


def assignment_legend(ax) -> None:
    """Legend for the treated / control states."""
    ax.legend(handles=[Patch(color=series_color(0), label="treated"),
                       Patch(color=NEUTRAL, label="control")],
              loc="upper right", ncol=2, bbox_to_anchor=(1, 1.18))


def plot_window_probability(ax, design: Design) -> None:
    """``Pr(m+1 treated days)`` per day: 1/2 or 1/4 in a switchback."""
    pi_on, _ = design.window_probabilities()
    days = np.arange(design.m, design.n_periods)
    ax.step(days + 1, pi_on[0, design.m:], where="mid",
            color=series_color(0))
    ax.set(title=f"{design.name}: π¹ per day (m={design.m})",
           xlabel="day", ylabel="probability", ylim=(0, 0.6))
