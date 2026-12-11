"""Population building, outcomes and the estimand."""

import numpy as np
import pytest

from logic.dgp import (
    CarryoverRegime,
    build_world,
    carryover_weights,
    global_effect,
    observed_outcome,
    response,
    visible_effect,
)


@pytest.fixture(scope="module")
def world_c():
    return build_world("C").truncate(56)


def test_build_is_deterministic_and_seed_sensitive():
    first, again = build_world("C"), build_world("C")
    assert first.fingerprint == again.fingerprint
    assert build_world("C", seed=1).fingerprint != first.fingerprint


def test_worlds_c_and_h_share_untreated_outcomes():
    c, h = build_world("C"), build_world("H")
    np.testing.assert_array_equal(c.baseline, h.baseline)
    assert not c.eta.any()
    assert h.eta.std() > 0
    assert h.eta.mean() == pytest.approx(0.0, abs=1e-12)


def test_truncation_keeps_a_prefix():
    full = build_world("C")
    short = full.truncate(28)
    np.testing.assert_array_equal(short.baseline, full.baseline[:, :28])
    with pytest.raises(ValueError):
        full.truncate(full.n_periods + 1)


def test_carryover_weights_sum_to_one_and_decay():
    weights = carryover_weights(2, 0.5)
    assert weights.sum() == pytest.approx(1.0)
    assert np.all(np.diff(weights) < 0)


def test_untreated_path_gives_the_baseline(world_c):
    w = np.zeros((100, world_c.n_periods), dtype=np.int8)
    np.testing.assert_allclose(observed_outcome(world_c, w, 1.0),
                               world_c.baseline)


@pytest.mark.parametrize("key", ["C", "H"])
@pytest.mark.parametrize("m", [0, 1, 2])
def test_global_contrast_equals_estimand_after_m_days(key, m):
    world = build_world(key, m=m).truncate(28)
    ones = np.ones((100, 28), dtype=np.int8)
    zeros = np.zeros_like(ones)
    theta = 0.7
    gap = (observed_outcome(world, ones, theta)
           - observed_outcome(world, zeros, theta))[:, m:]
    assert gap.mean() == pytest.approx(global_effect(world, theta))


def test_one_treated_flight_spills_onto_its_route_mates(world_c):
    w = np.zeros((100, world_c.n_periods), dtype=np.int8)
    w[0, 10] = 1                       # flight 0 sits on route 0 (4 flights)
    unit = response(world_c, w).effect_unit
    weight_0 = carryover_weights(1, 0.5)[0]
    assert unit[0, 10] == pytest.approx(weight_0)
    assert unit[1, 10] == pytest.approx(0.5 * weight_0 / 3)
    neighbour_flight = 4               # first flight on route 1
    assert unit[neighbour_flight, 10] == pytest.approx(
        0.05 * weight_0 * (1 / 4) * 0.5)   # route 1 has two neighbours
    assert unit[50:, 10].max() == 0.0


def test_autoregressive_regime_never_ends_but_converges():
    world = build_world("C", regime=CarryoverRegime.AUTOREGRESSIVE, m=1)
    ones = np.ones((100, world.n_periods), dtype=np.int8)
    unit = response(world, ones).effect_unit
    assert unit[:, -1].mean() == pytest.approx(global_effect(world, 1.0))
    assert unit[:, 1].mean() == pytest.approx(visible_effect(world, 1.0))
    assert visible_effect(world, 1.0) < global_effect(world, 1.0)
