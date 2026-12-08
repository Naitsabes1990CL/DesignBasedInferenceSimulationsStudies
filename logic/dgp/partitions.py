"""Zones: groups of routes that cluster and switchback designs randomize.

Reference: `references/Study_Spec.md` §1 (zones) and §4.

A partition ``P_g`` cuts the spoke line into ``G = R / g`` blocks of
``g`` routes. Contiguous blocks are *spillover-aware*: neighbouring
regions substitute for one another, so grouping them keeps most
neighbour spillover inside a block. ``g = 1`` is the *unaware* design.

The crossing share ``x(P_g)`` is the flight-weighted share of neighbour
weight that crosses a block boundary. It is the single geometric number
that predicts the neighbour-spillover bias of every zone-based design,
and on a line it reaches zero only when the whole network is one block.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .network import Network


@dataclass(frozen=True, eq=False)
class Partition:
    """A grouping of routes into randomization blocks.

    Attributes:
        g: Routes per block.
        zone_of_route: Block index of each route, ``(n_routes,)``.
        zone_of_flight: Block index of each flight, ``(n_flights,)``.
        flights_per_zone: Flights in each block, ``(n_zones,)``.
        contiguous: Whether blocks follow the spoke order (aware) or
            were scrambled (the mis-aware control).
        crossing_share: ``x(P_g)``.
    """

    g: int
    zone_of_route: np.ndarray
    zone_of_flight: np.ndarray
    flights_per_zone: np.ndarray
    contiguous: bool
    crossing_share: float

    @property
    def n_zones(self) -> int:
        """Number of blocks ``G``."""
        return len(self.flights_per_zone)

    @property
    def label(self) -> str:
        """Short tag used in design names, e.g. ``g2``."""
        return f"g{self.g}" + ("" if self.contiguous else "-random")


def crossing_share(network: Network, zone_of_route: np.ndarray) -> float:
    """Flight-weighted share of neighbour weight crossing a boundary.

    Args:
        network: The geometry.
        zone_of_route: Block index of each route.

    Returns:
        ``x`` in ``[0, 1]``. Routes without neighbours contribute zero.
    """
    differs = zone_of_route[:, None] != zone_of_route[None, :]
    per_route = (network.neighbour_weights * differs).sum(axis=1)
    weights = network.flights_per_route / network.n_flights
    return float(weights @ per_route)


def make_partition(
    network: Network, g: int, rng: np.random.Generator | None = None,
) -> Partition:
    """Cut the spoke line into blocks of ``g`` routes.

    Args:
        network: The geometry.
        g: Routes per block; must divide the number of routes.
        rng: When given, routes are scrambled before grouping, which
            builds the mis-aware control (same block sizes, blocks no
            longer aligned with neighbours). ``None`` keeps blocks
            contiguous.

    Returns:
        The partition.

    Raises:
        ValueError: If ``g`` does not divide the number of routes.
    """
    n_routes = network.n_routes
    if g < 1 or n_routes % g:
        raise ValueError(f"g={g} must divide the {n_routes} routes")
    order = np.arange(n_routes) if rng is None else rng.permutation(
        n_routes)
    zone_of_route = np.empty(n_routes, dtype=int)
    zone_of_route[order] = np.arange(n_routes) // g
    zone_of_flight = zone_of_route[network.route_of_flight]
    flights_per_zone = np.bincount(
        zone_of_route, weights=network.flights_per_route).astype(int)
    for array in (zone_of_route, zone_of_flight, flights_per_zone):
        array.setflags(write=False)
    return Partition(
        g=g, zone_of_route=zone_of_route, zone_of_flight=zone_of_flight,
        flights_per_zone=flights_per_zone, contiguous=rng is None,
        crossing_share=crossing_share(network, zone_of_route),
    )
