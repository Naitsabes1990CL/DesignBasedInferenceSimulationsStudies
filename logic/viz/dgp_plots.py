"""Charts of the data-generating process: network, noise, carryover.

Every function draws on a given ``ax`` and computes nothing beyond
reading the objects it is handed; numbers come from `logic.dgp`.
"""

from __future__ import annotations

import numpy as np

from ..dgp.builder import Population
from ..dgp.network import Network
from ..dgp.noise import autocorrelation
from ..dgp.partitions import Partition
from .style import (
    BASELINE,
    MUTED,
    NEUTRAL,
    SECONDARY_INK,
    SURFACE,
    series_color,
)


def plot_network(ax, network: Network, partition: Partition | None = None,
                 title: str = "Hub and spokes, north to south") -> None:
    """The hub, the spokes on a north-south line, zones shaded.

    Route lines are as thick as the route has flights; dotted arcs join
    neighbouring spokes (the channel of neighbour spillover).

    Args:
        ax: Axes to draw on.
        network: The geometry.
        partition: Zones to shade; ``None`` draws no zones.
        title: Axes title.
    """
    n_routes = network.n_routes
    y = np.arange(n_routes)[::-1].astype(float)
    hub = (2.2, y.mean())
    sizes = network.flights_per_route
    if partition is not None:
        for zone in range(partition.n_zones):
            rows = y[partition.zone_of_route == zone]
            if zone % 2 == 0:
                ax.axhspan(rows.min() - 0.5, rows.max() + 0.5,
                           color=NEUTRAL, zorder=0, lw=0)
    for r in range(n_routes):
        ax.plot([0, hub[0]], [y[r], hub[1]], color=series_color(0),
                lw=0.4 + 0.35 * sizes[r], alpha=0.55, zorder=1,
                solid_capstyle="round")
    for r in range(n_routes - 1):
        ax.annotate("", (0, y[r + 1]), (0, y[r]), arrowprops=dict(
            arrowstyle="-", ls=":", color=MUTED,
            connectionstyle="arc3,rad=0.6"))
    ax.scatter(np.zeros(n_routes), y, s=18 + 6 * sizes,
               color=series_color(0), edgecolor=SURFACE, lw=1.5, zorder=3)
    ax.scatter(*hub, s=220, color=SECONDARY_INK, edgecolor=SURFACE,
               lw=2, zorder=3)
    ax.annotate("hub", hub, xytext=(10, 0), textcoords="offset points",
                va="center", color=SECONDARY_INK)
    for r in (0, n_routes - 1):
        ax.annotate(f"spoke {r + 1}: {sizes[r]} flights", (0, y[r]),
                    xytext=(-10, 0), textcoords="offset points",
                    ha="right", va="center", color=SECONDARY_INK)
    ax.set(title=title, xlim=(-2.4, 3.2), ylim=(-1, n_routes))
    ax.set_xticks([]), ax.set_yticks([])
    ax.grid(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_visible(False)


def plot_flights_per_route(ax, network: Network) -> None:
    """Flights per route, spokes north (left) to south (right)."""
    routes = np.arange(1, network.n_routes + 1)
    ax.bar(routes, network.flights_per_route, color=series_color(0),
           width=0.7)
    ax.set(title="Flights per route", xlabel="spoke (north to south)",
           ylabel="flights")
    ax.set_xticks(routes[::2])
    ax.axhline(0, color=BASELINE, lw=1)


def plot_autocorrelation(ax, scenarios: dict[str, tuple[float, float]],
                         max_lag: int = 21) -> None:
    """Theoretical ACF of each AR(1,7) scenario, one line per scenario.

    Args:
        ax: Axes to draw on.
        scenarios: Name to ``(ρ1, ρ7)``; at most five.
        max_lag: Last lag shown.
    """
    lags = np.arange(0, max_lag + 1)
    for slot, (name, rho) in enumerate(scenarios.items()):
        acf = autocorrelation(rho, lags)
        ax.plot(lags, acf, color=series_color(slot), marker="o",
                markersize=4, label=f"{name}  ρ1={rho[0]}, ρ7={rho[1]}")
    ax.axhline(0, color=BASELINE, lw=1)
    for week in range(7, max_lag + 1, 7):
        ax.axvline(week, color=MUTED, lw=0.8, ls=":")
    ax.set(title="Autocorrelation of the noise", xlabel="lag (days)",
           ylabel="correlation")
    ax.legend(loc="upper right")


def plot_series(ax, population: Population, flights: tuple[int, ...],
                days: int = 56) -> None:
    """Untreated outcome of a few flights, plus the network shock.

    Args:
        ax: Axes to draw on.
        population: The frozen world.
        flights: Flight indices to draw (at most four).
        days: Days shown.
    """
    baseline = population.baseline[:, :days]
    t = np.arange(1, days + 1)
    for slot, flight in enumerate(flights):
        ax.plot(t, baseline[flight], color=series_color(slot), lw=1.4,
                label=f"flight {flight}")
    ax.plot(t, population.period_shock[:days], color=SECONDARY_INK,
            lw=1.4, ls="--", label="network shock λ_t")
    ax.set(title="Untreated outcomes", xlabel="day", ylabel="outcome")
    ax.legend(loc="upper right", ncol=2)


def plot_carryover(ax, weights: np.ndarray, title: str) -> None:
    """Carryover weights ``ω_k`` as columns over the lag ``k``."""
    lags = np.arange(len(weights))
    ax.bar(lags, weights, color=series_color(0), width=0.6)
    for lag, weight in zip(lags, weights):
        ax.annotate(f"{weight:.2f}", (lag, weight), xytext=(0, 3),
                    textcoords="offset points", ha="center",
                    color=SECONDARY_INK)
    ax.set(title=title, xlabel="lag k (days)", ylabel="ω_k")
    ax.set_xticks(lags)
    ax.axhline(0, color=BASELINE, lw=1)
