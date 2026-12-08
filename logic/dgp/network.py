"""The hub-and-spoke network: flights, routes and neighbouring spokes.

Reference: `references/Study_Spec.md` §1.

Spokes sit on a line, north to south, because the Chilean mainland is
close to one-dimensional: "nearby region" means "close in that order".
A route is the non-directional hub-spoke pair, so routes and spokes are
the same index. Arrays are laid out flight-major, ``(n_flights,
n_periods)``, everywhere downstream.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .specs import NetworkSpec


# Reason: eq=False because a generated __eq__ would compare ndarrays
# elementwise and return an array, which is not a truth value.
@dataclass(frozen=True, eq=False)
class Network:
    """The built geometry. All arrays are read-only.

    Attributes:
        spec: The spec this network was built from.
        route_of_flight: Route index of each flight, ``(n_flights,)``.
        flights_per_route: ``n_r`` per route, ``(n_routes,)``.
        incidence: ``(n_routes, n_flights)`` 0/1 membership matrix.
        neighbour_weights: ``(n_routes, n_routes)`` row-normalized
            weights ``a_{rr'}``; a row of zeros means no neighbours.
    """

    spec: NetworkSpec
    route_of_flight: np.ndarray
    flights_per_route: np.ndarray
    incidence: np.ndarray
    neighbour_weights: np.ndarray

    @property
    def n_routes(self) -> int:
        """Number of routes (spokes)."""
        return self.spec.n_routes

    @property
    def n_flights(self) -> int:
        """Number of flights."""
        return self.spec.n_flights

    @property
    def n_periods(self) -> int:
        """Horizon in days."""
        return self.spec.n_periods


def neighbour_matrix(n_routes: int, radius: int) -> np.ndarray:
    """Row-normalized weights between spokes within ``radius``.

    Args:
        n_routes: Number of spokes on the line.
        radius: Spokes at most this far apart are neighbours; a spoke
            is never its own neighbour.

    Returns:
        ``(n_routes, n_routes)`` weights. Each row sums to one, or to
        zero when the spoke has no neighbour (``radius == 0``).
    """
    position = np.arange(n_routes)
    distance = np.abs(position[:, None] - position[None, :])
    adjacent = ((distance > 0) & (distance <= radius)).astype(float)
    row_sum = adjacent.sum(axis=1, keepdims=True)
    return np.divide(adjacent, row_sum, out=np.zeros_like(adjacent),
                     where=row_sum > 0)


def build_network(spec: NetworkSpec) -> Network:
    """Build the geometry. Consumes no randomness.

    Args:
        spec: The network spec.

    Returns:
        The frozen network.
    """
    sizes = np.asarray(spec.flights_per_route, dtype=int)
    route_of_flight = np.repeat(np.arange(spec.n_routes), sizes)
    incidence = (route_of_flight[None, :]
                 == np.arange(spec.n_routes)[:, None]).astype(float)
    weights = neighbour_matrix(spec.n_routes, spec.neighbour_radius)
    for array in (route_of_flight, sizes, incidence, weights):
        array.setflags(write=False)
    return Network(spec, route_of_flight, sizes, incidence, weights)
