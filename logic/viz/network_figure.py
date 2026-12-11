"""Figure 1 as a graph: the hub, its spokes, routes and neighbour links.

`network_graph` turns the geometry of `logic.dgp` into a `networkx`
graph with two kinds of edge: a *route* joins the hub to a spoke, and
a *neighbour* link joins two adjacent spokes. `fig_network` draws it
with the spokes on a fan from north (top) to south (bottom), each
cluster of routes shaded behind its spokes, and the neighbour links
that cross a cluster border drawn darker, because those links carry
the spillover a cluster design loses.
"""

from __future__ import annotations

import networkx as nx
import numpy as np
from matplotlib.lines import Line2D

from ..dgp.network import Network
from ..dgp.partitions import Partition
from .profiles import Profile, finish, new_figure
from .style import (
    BASELINE,
    MUTED,
    NEUTRAL,
    PRIMARY_INK,
    SECONDARY_INK,
    SURFACE,
    series_color,
)

HUB = "hub"
"""Node key of the hub; spokes are keyed by their route index."""


def network_graph(network: Network, partition: Partition) -> nx.Graph:
    """The network as a graph of hub, spokes, routes and neighbours.

    Args:
        network: The geometry.
        partition: The clusters of routes.

    Returns:
        A graph whose spoke nodes carry ``flights`` and ``cluster`` and
        whose edges carry ``kind`` (``"route"`` or ``"neighbour"``);
        neighbour edges also carry ``crossing``.
    """
    graph = nx.Graph()
    graph.add_node(HUB)
    cluster = partition.zone_of_route
    for r, flights in enumerate(network.flights_per_route):
        graph.add_node(r, flights=int(flights), cluster=int(cluster[r]))
        graph.add_edge(HUB, r, kind="route", flights=int(flights))
    for a, b in zip(*np.nonzero(np.triu(network.neighbour_weights))):
        graph.add_edge(int(a), int(b), kind="neighbour",
                       crossing=bool(cluster[a] != cluster[b]))
    return graph


def fan_layout(n_routes: int, spread: float = 150.0
               ) -> dict[object, tuple[float, float]]:
    """Hub at the origin, spokes on a unit arc to its left, north on top.

    Args:
        n_routes: Number of spokes.
        spread: Angle the arc covers, in degrees.

    Returns:
        Node key -> ``(x, y)``.
    """
    start = 180.0 - spread / 2
    angles = np.radians(start + spread * np.arange(n_routes)
                        / (n_routes - 1))
    pos: dict[object, tuple[float, float]] = {HUB: (0.0, 0.0)}
    for r, a in enumerate(angles):
        # Reason: the arc starts above the hub (angle < 180 degrees), so
        # the first, northernmost spoke is drawn at the top.
        pos[r] = (float(np.cos(a)), float(np.sin(a)))
    return pos


def _edges(graph: nx.Graph, kind: str, **match) -> list[tuple]:
    """Edges of one kind whose attributes equal ``match``."""
    return [(u, v) for u, v, d in graph.edges(data=True)
            if d["kind"] == kind
            and all(d.get(k) == want for k, want in match.items())]


def _draw_clusters(ax, graph: nx.Graph, pos) -> None:
    """A rounded grey band behind the spokes of each cluster."""
    clusters: dict[int, list[int]] = {}
    for node, data in graph.nodes(data=True):
        if node != HUB:
            clusters.setdefault(data["cluster"], []).append(node)
    for members in clusters.values():
        xy = np.array([pos[r] for r in sorted(members)])
        ax.plot(xy[:, 0], xy[:, 1], color=NEUTRAL, lw=24,
                solid_capstyle="round", zorder=0)


def _draw_edges(ax, graph: nx.Graph, pos) -> None:
    """Routes as straight lines, neighbour links as outward arcs."""
    routes = _edges(graph, "route")
    widths = [0.5 + 0.35 * graph.edges[e]["flights"] for e in routes]
    nx.draw_networkx_edges(graph, pos, edgelist=routes, ax=ax,
                           width=widths, edge_color=series_color(0),
                           alpha=0.5)
    for crossing, colour, style in ((False, BASELINE, "solid"),
                                    (True, PRIMARY_INK, "solid")):
        nx.draw_networkx_edges(
            graph, pos, edgelist=_edges(graph, "neighbour",
                                        crossing=crossing),
            ax=ax, edge_color=colour, style=style,
            width=1.6 if crossing else 1.2, arrows=True, arrowstyle="-",
            connectionstyle="arc3,rad=-0.9", node_size=0)


def _draw_nodes(ax, graph: nx.Graph, pos, profile: Profile) -> None:
    """Spokes sized by daily flights, each with its flight count."""
    spokes = [n for n in graph.nodes if n != HUB]
    sizes = [30 + 14 * graph.nodes[r]["flights"] for r in spokes]
    nx.draw_networkx_nodes(graph, pos, nodelist=spokes, ax=ax,
                           node_size=sizes, node_color=series_color(0),
                           edgecolors=SURFACE, linewidths=1.2)
    nx.draw_networkx_nodes(graph, pos, nodelist=[HUB], ax=ax,
                           node_size=260, node_color=SECONDARY_INK,
                           edgecolors=SURFACE, linewidths=2)
    for r in spokes:
        x, y = pos[r]
        ax.text(x * 1.2, y * 1.2, str(graph.nodes[r]["flights"]),
                ha="center", va="center", color=MUTED,
                fontsize=profile.font_size - 4)
    ax.text(0.09, 0.0, "hub", va="center", color=SECONDARY_INK,
            fontsize=profile.font_size - 1)
    for r, text in ((spokes[0], "north"), (spokes[-1], "south")):
        x, y = pos[r]
        ax.text(x * 1.2 + 0.28, y * 1.2, text, va="center",
                color=SECONDARY_INK, fontsize=profile.font_size - 2)


def _callouts(ax, graph: nx.Graph, pos, profile: Profile) -> None:
    """Name the two spillover channels next to an example of each."""
    style = dict(fontsize=profile.font_size - 1, color=SECONDARY_INK,
                 va="center", arrowprops=dict(arrowstyle="-", color=MUTED,
                                              lw=0.7, shrinkB=3))
    busiest = max((n for n in graph.nodes if n != HUB),
                  key=lambda r: graph.nodes[r]["flights"])
    x, y = pos[busiest]
    ax.annotate("same-route spillover:\nflights on one route\nare "
                r"substitutes, $\varphi_{\mathrm{route}} = 0.5$",
                (x * 0.5, y * 0.5), xytext=(0.3, 0.72), **style)
    a, b = _edges(graph, "neighbour", crossing=True)[-1]
    mid = np.add(pos[a], pos[b]) / 2 * 1.06
    ax.annotate("neighbour spillover:\nadjacent regions,\n"
                r"$\varphi_{\mathrm{nbr}} = 0.05$", tuple(mid),
                xytext=(0.3, -0.62), **style)


def fig_network(network: Network, partition: Partition, profile: Profile):
    """Figure 1: the network as a graph, with its two spillovers.

    Args:
        network: The geometry.
        partition: The clusters to shade (two routes each in the post).
        profile: Output profile.
    """
    graph = network_graph(network, partition)
    pos = fan_layout(network.n_routes)
    fig, ax = new_figure(profile, height=6.2 if profile.framed else 4.4)
    _draw_clusters(ax, graph, pos)
    _draw_edges(ax, graph, pos)
    _draw_nodes(ax, graph, pos, profile)
    _callouts(ax, graph, pos, profile)
    ax.legend(handles=[
        Line2D([], [], color=BASELINE, lw=1.2,
               label="neighbour link inside a cluster"),
        Line2D([], [], color=PRIMARY_INK, lw=1.6,
               label="neighbour link crossing a border")],
        loc="lower right", fontsize=profile.font_size - 3,
        frameon=False)
    ax.set_aspect("equal")
    ax.set(xlim=(-1.45, 1.45), ylim=(-1.22, 1.16))
    ax.axis("off")
    finish(fig, profile, "A domestic network where treatment leaks",
           f"{network.n_routes} routes from one hub, north to south. Node "
           "size and the number beside it: daily flights. Grey bands: "
           f"clusters of {partition.g} routes.",
           f"{network.n_flights} flights in total. "
           f"{partition.crossing_share:.0%} of the neighbour links "
           "(weighted by flights) cross a cluster border.")
    return fig
