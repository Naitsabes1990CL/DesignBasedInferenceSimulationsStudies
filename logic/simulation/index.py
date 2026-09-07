"""Stage 1 of the build: the deterministic row index.

Reference: `references/Implementation_Guide.md` §1.2; companion §1.3.

Consumes no randomness. Produces the five addressable partitions of the
rows -- ``row``, ``unit``, ``route_period``, ``route``, ``market`` --
which are *not* a chain: ``unit`` and ``route_period`` are incomparable,
and that is what gives §5 a fourth mismatch mode beyond matched,
too-fine and too-coarse.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .specs import Geometry

ROUTE_PERIOD_MULTIPLIER = 1000
"""Stride used to pack ``(route, period)`` into one integer key.

Safe only while ``n_periods < ROUTE_PERIOD_MULTIPLIER``; `build_index`
checks rather than assumes.
"""

LEVELS: tuple[str, ...] = ("row", "unit", "route_period", "route",
                           "market", "period")
"""The addressable levels, ordered by block size.

By block size, **not** by refinement: these form a lattice, not a chain.
``period`` is incomparable with ``unit``, ``route`` and ``market`` -- a
period spans every market, and a market spans every period -- while
``route_period`` is exactly the meet of ``route`` and ``period``. Sorting
them into a single list is a convenience for iteration, and any code
that reads the order as "coarsens in this direction" is wrong.
"""


# Reason: eq=False because the generated __eq__ would compare ndarrays
# elementwise and return an array, which is not a truth value.
@dataclass(frozen=True, eq=False)
class Index:
    """The row index of a population (§1.2).

    All row-level arrays have length ``geometry.n_obs`` and are frozen
    read-only. ``unit`` cycles fast and ``period`` cycles slow, so rows
    ``0..n_units-1`` are period 0. Any code assuming the opposite layout
    silently mis-aligns ``route_period``.

    Attributes:
        geometry: The geometry these arrays were built from.
        row: ``0..n_obs-1``; the singleton level.
        market: Market id per row.
        route: Route id per row.
        unit: Flight id per row.
        period: Period id per row.
        route_period: ``route * 1000 + period`` per row.
        market_of_route: Market id per route; length ``n_routes``.
        route_of_unit: Route id per flight; length ``n_units``.
    """

    geometry: Geometry
    row: np.ndarray
    market: np.ndarray
    route: np.ndarray
    unit: np.ndarray
    period: np.ndarray
    route_period: np.ndarray
    market_of_route: np.ndarray
    route_of_unit: np.ndarray

    def level(self, name: str) -> np.ndarray:
        """Return the block-id array for a named level.

        Args:
            name: One of `LEVELS`.

        Returns:
            The row-level array of block ids for that level.

        Raises:
            KeyError: If ``name`` is not an addressable level.
        """
        if name not in LEVELS:
            raise KeyError(
                f"{name!r} is not an addressable level; "
                f"expected one of {list(LEVELS)}"
            )
        return getattr(self, name)


def build_index(geometry: Geometry) -> Index:
    """Build the row index. Stage 1 of §1.1; consumes no RNG.

    Args:
        geometry: The nesting to lay out.

    Returns:
        An `Index` whose arrays are read-only.

    Raises:
        ValueError: If ``n_periods`` would collide with the
            ``route_period`` packing stride.
    """
    if geometry.n_periods >= ROUTE_PERIOD_MULTIPLIER:
        raise ValueError(
            f"n_periods = {geometry.n_periods} collides with the "
            f"route_period stride {ROUTE_PERIOD_MULTIPLIER}"
        )
    n_units, n_periods = geometry.n_units, geometry.n_periods
    market_of_route = np.repeat(
        np.arange(geometry.n_markets, dtype=np.int64),
        geometry.routes_per_market,
    )
    route_of_unit = np.repeat(
        np.arange(geometry.n_routes, dtype=np.int64),
        geometry.flights_per_route,
    )
    unit = np.tile(np.arange(n_units, dtype=np.int64), n_periods)
    period = np.repeat(np.arange(n_periods, dtype=np.int64), n_units)
    route = route_of_unit[unit]
    market = market_of_route[route]
    _assert_unit_major(unit, period, n_units)

    index = Index(
        geometry=geometry,
        row=np.arange(geometry.n_obs, dtype=np.int64),
        market=market,
        route=route,
        unit=unit,
        period=period,
        route_period=route * ROUTE_PERIOD_MULTIPLIER + period,
        market_of_route=market_of_route,
        route_of_unit=route_of_unit,
    )
    _freeze(index)
    return index


def _assert_unit_major(
    unit: np.ndarray, period: np.ndarray, n_units: int
) -> None:
    """Check the §1.2 layout: ``unit`` fast, ``period`` slow."""
    if not (unit[:n_units] == np.arange(n_units)).all():
        raise AssertionError("unit does not cycle fastest (§1.2)")
    if not (period[:n_units] == 0).all():
        raise AssertionError("period is not the slow axis (§1.2)")


def _freeze(index: Index) -> None:
    """Make every array on ``index`` read-only.

    Reason: the index is part of a frozen population. An index that can
    be mutated in place is not frozen, whatever the dataclass says.
    """
    for name in ("row", "market", "route", "unit", "period",
                 "route_period", "market_of_route", "route_of_unit"):
        getattr(index, name).flags.writeable = False
