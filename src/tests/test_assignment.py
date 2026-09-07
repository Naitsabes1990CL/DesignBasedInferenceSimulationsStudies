"""Tests for the assignment mechanisms of §4.1.

The properties that matter are structural: what block is independently
randomized, whether ``n_1`` is fixed, and whether every row keeps the
same marginal treatment probability. Those three decide, respectively,
the matched clustering level, whether the DiM is exactly unbiased, and
whether it targets ``tau_fp`` at all.
"""

import numpy as np
import pytest

from logic.simulation import Geometry, build_index
from logic.simulation.assignment import (
    MATCHED,
    AssignmentSpec,
    Mechanism,
    assign,
    n_blocks,
    validate_assignment,
)

GEO = Geometry()
MECHANISMS = tuple(Mechanism)


@pytest.fixture(name="index")
def index_fixture():
    """The default index."""
    return build_index(GEO)


def _draw(mechanism, index, seed=0, **kw):
    """One assignment from a fresh stream."""
    spec = AssignmentSpec(mechanism=mechanism, **kw)
    return assign(np.random.default_rng(seed), spec, index)


@pytest.mark.parametrize("mechanism", MECHANISMS)
def test_shape_and_dtype(mechanism, index):
    """W is a binary row-level vector, whatever drew it."""
    w = _draw(mechanism, index)
    assert w.shape == (GEO.n_obs,)
    assert w.dtype == np.int8
    assert set(np.unique(w)) <= {0, 1}


@pytest.mark.parametrize("mechanism", MECHANISMS)
def test_determinism(mechanism, index):
    """Same seed, same assignment."""
    assert np.array_equal(_draw(mechanism, index, seed=3),
                          _draw(mechanism, index, seed=3))
    assert not np.array_equal(_draw(mechanism, index, seed=3),
                              _draw(mechanism, index, seed=4))


WHOLESALE = (Mechanism.CLUSTER_FULL, Mechanism.SWITCHBACK,
             Mechanism.FULL_SWITCHBACK)


@pytest.mark.parametrize("mechanism", WHOLESALE)
def test_wholesale_designs_flip_whole_blocks(mechanism, index):
    """Three of the six assign their matched block as one unit.

    The other three do not, and that is the point rather than an
    exception: ``matched_level`` names the level whose randomness is
    independent, **not** the level below which treatment is constant.
    CLUSTER_PARTIAL splits routes internally while keeping the route's
    propensity as the independent draw, and SYMMETRIC_SWITCHBACK
    alternates inside a unit while randomizing only its phase. Confusing
    the two is exactly the mistake that puts a clustered SE at the wrong
    level.
    """
    level = index.level(MATCHED[mechanism])
    w = _draw(mechanism, index)
    for block in np.unique(level):
        assert len(np.unique(w[level == block])) == 1


@pytest.mark.parametrize("mechanism", MECHANISMS)
def test_block_count_matches_the_matched_level(mechanism, index):
    """G is the number of blocks at the matched level."""
    level = index.level(MATCHED[mechanism])
    assert len(np.unique(level)) == n_blocks(
        AssignmentSpec(mechanism=mechanism), GEO
    )


def test_cluster_partial_randomness_lives_at_the_route(index):
    """W3 varies within a route, yet the route is the block.

    The route-level propensity is drawn once per route, so route
    treated-shares are far more dispersed than row-level complete
    randomization could produce. That overdispersion *is* the
    cluster-level randomness a matched SE has to price.
    """
    partial = _draw(Mechanism.CLUSTER_PARTIAL, index, seed=7)
    simple = _draw(Mechanism.SIMPLE, index, seed=7)
    shares = {
        name: np.array([w[index.route == r].mean()
                        for r in range(GEO.n_routes)])
        for name, w in (("partial", partial), ("simple", simple))
    }
    assert shares["partial"].var() > 5.0 * shares["simple"].var()


@pytest.mark.parametrize("mechanism", MECHANISMS)
def test_marginal_probability_is_p(mechanism, index):
    """Every row must have P(W=1) = p, or the DiM misses tau_fp.

    This is the property that makes the estimand mechanism-free. It
    survives CLUSTER_PARTIAL's varying p_r because E[p_r] = p.
    """
    spec = AssignmentSpec(mechanism=mechanism)
    rng = np.random.default_rng(11)
    total = np.zeros(GEO.n_obs)
    draws = 400
    for _ in range(draws):
        total += assign(rng, spec, index)
    assert total.mean() / draws == pytest.approx(0.5, abs=0.02)


@pytest.mark.parametrize("mechanism", MECHANISMS)
def test_n1_is_fixed_exactly_when_advertised(mechanism, index):
    """`has_fixed_n1` is a promise the harness relies on (§4.1d)."""
    spec = AssignmentSpec(mechanism=mechanism)
    rng = np.random.default_rng(5)
    counts = {int(assign(rng, spec, index).sum()) for _ in range(60)}
    if mechanism.has_fixed_n1:
        assert counts == {GEO.n_obs // 2}
    else:
        assert len(counts) > 1


def test_simple_is_complete_randomization(index):
    """W1 fixes the treated count exactly, and flips at row level."""
    w = _draw(Mechanism.SIMPLE, index)
    assert w.sum() == GEO.n_obs // 2
    # No coarser structure: some route has both arms in it.
    assert any(len(np.unique(w[index.route == r])) == 2
               for r in range(GEO.n_routes))


def test_cluster_full_has_no_within_route_variation(index):
    """W2's degeneracy is the reason some SEs are undefined there."""
    w = _draw(Mechanism.CLUSTER_FULL, index)
    for route in range(GEO.n_routes):
        assert len(np.unique(w[index.route == route])) == 1
    assert w.sum() == GEO.n_obs // 2


def test_cluster_partial_splits_some_routes(index):
    """W3: some routes are internally split, the rest wholesale."""
    w = _draw(Mechanism.CLUSTER_PARTIAL, index)
    split = sum(len(np.unique(w[index.route == r])) == 2
                for r in range(GEO.n_routes))
    assert 0 < split < GEO.n_routes
    assert split == pytest.approx(GEO.n_routes * 0.5, abs=12)


def test_cluster_partial_clip_is_inert_at_the_defaults(index):
    """The clip is a guard, not part of the design (§4.1e).

    At the default spread the uniform never reaches the bounds, so
    widening the clip cannot change a draw.
    """
    tight = _draw(Mechanism.CLUSTER_PARTIAL, index, seed=2)
    loose = _draw(Mechanism.CLUSTER_PARTIAL, index, seed=2,
                  prob_clip=(0.001, 0.999))
    assert np.array_equal(tight, loose)


def test_switchback_flips_whole_route_periods(index):
    """W4 is a cluster design one level down, not a finer design."""
    w = _draw(Mechanism.SWITCHBACK, index)
    for block in np.unique(index.route_period):
        assert len(np.unique(w[index.route_period == block])) == 1
    # But it does vary within a route, unlike W2.
    assert any(len(np.unique(w[index.route == r])) == 2
               for r in range(GEO.n_routes))


def test_full_switchback_is_collinear_with_period(index):
    """W5: treatment is a function of calendar time alone."""
    w = _draw(Mechanism.FULL_SWITCHBACK, index)
    for period in range(GEO.n_periods):
        assert len(np.unique(w[index.period == period])) == 1
    assert n_blocks(
        AssignmentSpec(mechanism=Mechanism.FULL_SWITCHBACK), GEO
    ) == GEO.n_periods


def test_symmetric_switchback_balances_every_unit(index):
    """W6: each unit is treated in exactly half its periods."""
    w = _draw(Mechanism.SYMMETRIC_SWITCHBACK, index)
    for unit in (0, 123, 359):
        rows = index.unit == unit
        assert w[rows].sum() == GEO.n_periods // 2
    assert w.sum() == GEO.n_obs // 2


def test_symmetric_switchback_alternates(index):
    """Only the phase is random; the sequence after it is not."""
    w = _draw(Mechanism.SYMMETRIC_SWITCHBACK, index)
    for unit in (0, 200, 359):
        order = np.argsort(index.period[index.unit == unit])
        sequence = w[index.unit == unit][order]
        assert np.all(np.diff(sequence) != 0), "must alternate"


@pytest.mark.parametrize("phase_share", (0.2, 0.5, 0.8))
def test_symmetric_switchback_n1_is_free_of_phase_share(
    phase_share, index
):
    """phase_share moves per-period balance, never the total.

    Each unit is treated in half its periods regardless of when it
    starts, so n_1 stays exactly N/2 -- which is why this design has no
    Hajek ratio bias even though it looks like a switchback.
    """
    w = _draw(Mechanism.SYMMETRIC_SWITCHBACK, index,
              phase_share=phase_share)
    assert w.sum() == GEO.n_obs // 2
    treated_share = np.array([
        w[index.period == t].mean() for t in range(GEO.n_periods)
    ])
    assert treated_share[0] == pytest.approx(phase_share, abs=0.01)
    assert treated_share[1] == pytest.approx(1 - phase_share, abs=0.01)


def test_symmetric_switchback_randomization_block_is_the_unit(index):
    """The point of the design, as a test.

    Treatment varies inside every route-period, so route_period looks
    like the assignment level -- but two draws differ only in which
    units carry which phase, and a unit's four rows move together.
    """
    first = _draw(Mechanism.SYMMETRIC_SWITCHBACK, index, seed=1)
    second = _draw(Mechanism.SYMMETRIC_SWITCHBACK, index, seed=2)
    changed = first != second
    for unit in np.unique(index.unit):
        rows = index.unit == unit
        assert len(np.unique(changed[rows])) == 1, (
            "a unit's rows must change together across draws"
        )
    assert any(len(np.unique(first[index.route_period == b])) == 2
               for b in np.unique(index.route_period))


def test_matched_levels_are_the_four_the_study_needs():
    """Six mechanisms, four distinct matched levels."""
    assert set(MATCHED.values()) == {
        "row", "route", "route_period", "period", "unit"
    }
    assert len(MATCHED) == len(Mechanism)


def test_block_counts_match_the_geometry():
    """G is read off the geometry, not hard-coded."""
    expected = {
        Mechanism.SIMPLE: 1440,
        Mechanism.CLUSTER_FULL: 60,
        Mechanism.CLUSTER_PARTIAL: 60,
        Mechanism.SWITCHBACK: 240,
        Mechanism.FULL_SWITCHBACK: 4,
        Mechanism.SYMMETRIC_SWITCHBACK: 360,
    }
    for mechanism, count in expected.items():
        assert n_blocks(AssignmentSpec(mechanism=mechanism), GEO) == count


@pytest.mark.parametrize("bad", [
    {"p_treat": 0.0}, {"p_treat": 1.0}, {"within_fraction": 1.5},
    {"prob_spread": -0.1}, {"prob_clip": (0.9, 0.1)},
    {"phase_share": 2.0},
])
def test_inadmissible_specs_are_rejected(bad):
    """A parameter outside its range is an error, not a clamp."""
    spec = AssignmentSpec(mechanism=Mechanism.SIMPLE, **bad)
    with pytest.raises(ValueError):
        validate_assignment(spec, GEO)


def test_symmetric_switchback_needs_two_periods():
    """There is nothing to alternate in a single period."""
    geometry = Geometry(n_periods=1)
    spec = AssignmentSpec(mechanism=Mechanism.SYMMETRIC_SWITCHBACK)
    with pytest.raises(ValueError, match="at least 2 periods"):
        validate_assignment(spec, geometry)
