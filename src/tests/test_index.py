"""Tests for stage 1, the deterministic row index.

Covers T10 of `references/Implementation_Guide.md` §2.6 -- the layout
assertion of §1.2 -- and the level lattice of companion §1.3.
"""

import numpy as np
import pytest

from logic.simulation import LEVELS, Geometry, build_index
from logic.simulation.index import ROUTE_PERIOD_MULTIPLIER


@pytest.fixture(name="index")
def index_fixture():
    """The default 15 x 4 x 6 x 4 index."""
    return build_index(Geometry())


def test_index_is_unit_major(index):
    """T10. ``unit`` cycles fast, ``period`` cycles slow (§1.2)."""
    n_units = index.geometry.n_units
    assert (index.unit[:n_units] == np.arange(n_units)).all()
    assert (index.period[:n_units] == 0).all()
    assert (index.period[n_units:2 * n_units] == 1).all()


def test_index_lengths(index):
    """Row arrays are row-length; lookups are level-length."""
    geo = index.geometry
    for name in LEVELS:
        assert index.level(name).shape == (geo.n_obs,)
    assert index.market_of_route.shape == (geo.n_routes,)
    assert index.route_of_unit.shape == (geo.n_units,)


def test_level_block_counts_match_geometry(index):
    """Each level realises exactly the block count §1.2 promises."""
    expected = index.geometry.block_counts()
    for name in LEVELS:
        assert len(np.unique(index.level(name))) == expected[name]


def test_level_block_sizes_are_balanced(index):
    """Every block at a level holds the same number of rows."""
    expected = index.geometry.block_sizes()
    for name in LEVELS:
        _, counts = np.unique(index.level(name), return_counts=True)
        assert (counts == expected[name]).all()


def test_nesting_is_consistent(index):
    """route determines market; unit determines route."""
    assert (index.market == index.market_of_route[index.route]).all()
    assert (index.route == index.route_of_unit[index.unit]).all()


def test_route_period_packing(index):
    """``route_period = route * 1000 + period``, and it is injective."""
    packed = index.route * ROUTE_PERIOD_MULTIPLIER + index.period
    assert (index.route_period == packed).all()
    pairs = np.unique(
        np.stack([index.route, index.period], axis=1), axis=0
    )
    assert len(pairs) == len(np.unique(index.route_period))


def test_unit_and_route_period_are_incomparable(index):
    """Companion §1.3: neither level refines the other.

    A flight spans all periods, a route-period spans all flights of one
    period, and they intersect in exactly one row. This is what gives
    §5 its fourth mismatch mode, ``crossed``.
    """
    pairs = np.stack([index.unit, index.route_period], axis=1)
    _, counts = np.unique(pairs, axis=0, return_counts=True)
    assert (counts == 1).all()


def test_index_arrays_are_read_only(index):
    """A frozen population needs a frozen index."""
    for name in LEVELS:
        assert not index.level(name).flags.writeable
    with pytest.raises(ValueError):
        index.unit[0] = 99


def test_level_rejects_unknown_name(index):
    """``se_lz("flight")`` should fail loudly, not silently."""
    with pytest.raises(KeyError, match="addressable level"):
        index.level("flight")


def test_index_is_deterministic():
    """Stage 1 consumes no randomness."""
    first, second = build_index(Geometry()), build_index(Geometry())
    for name in LEVELS:
        assert (first.level(name) == second.level(name)).all()


def test_period_stride_collision_rejected():
    """``n_periods >= 1000`` would collide in ``route_period``."""
    geo = Geometry(n_markets=2, routes_per_market=2,
                   flights_per_route=1, n_periods=1000)
    with pytest.raises(ValueError, match="route_period stride"):
        build_index(geo)


def test_geometry_variation_is_independent_of_outcomes():
    """A smaller world still satisfies every layout invariant."""
    geo = Geometry(n_markets=3, routes_per_market=2,
                   flights_per_route=2, n_periods=3)
    index = build_index(geo)
    assert index.geometry.n_obs == 3 * 2 * 2 * 3
    assert len(np.unique(index.route)) == 6
    assert (index.unit[:geo.n_units] == np.arange(geo.n_units)).all()


def test_period_is_addressable(index):
    """A period-level design assigns at `period`, so it must be named."""
    assert "period" in LEVELS
    assert np.array_equal(index.level("period"), index.period)
    assert len(np.unique(index.level("period"))) == index.geometry.n_periods


def test_route_period_is_the_meet_of_route_and_period(index):
    """The lattice fact that makes a switchback a cluster design.

    Every (route, period) pair is exactly one route_period block, so
    route_period is the coarsest level refining both.
    """
    pairs = np.stack([index.route, index.period], axis=1)
    distinct = np.unique(pairs, axis=0)
    assert len(distinct) == len(np.unique(index.route_period))
    for level in ("route", "period"):
        # route_period refines both parents: each of its blocks sits
        # inside exactly one block of each.
        frame = np.stack([index.route_period, index.level(level)], axis=1)
        assert (len(np.unique(frame, axis=0))
                == len(np.unique(index.route_period)))


def test_period_is_incomparable_with_the_cross_section(index):
    """A period spans every market; a market spans every period."""
    for level in ("unit", "route", "market"):
        pairs = np.unique(
            np.stack([index.level(level), index.period], axis=1), axis=0
        )
        # Neither refines the other: the crossing has strictly more
        # blocks than either side.
        assert len(pairs) > len(np.unique(index.level(level)))
        assert len(pairs) > len(np.unique(index.period))
