"""The five assignment designs (fixed point F1 and window probabilities)."""

import numpy as np
import pytest

from logic.designs import (
    DESIGN_CODES,
    make_design,
    pod_membership,
    randomization_points,
)
from logic.dgp import NetworkSpec, build_network

T = 28


@pytest.fixture(scope="module")
def network():
    return build_network(NetworkSpec(n_periods=T))


def all_designs(network, m):
    yield make_design("CR", network, m, T)
    yield make_design("SB-N", network, m, T)
    for code in ("CL", "SB-P", "SB-R"):
        for g in (1, 2, 5):
            yield make_design(code, network, m, T, g)


def test_bojinov_example_9_optimal_points():
    """F1: T = 12, m = 2 gives T* = {1, 5, 7, 9} (1-indexed)."""
    np.testing.assert_array_equal(randomization_points(12, 2) + 1,
                                  [1, 5, 7, 9])


def test_m_zero_randomizes_every_day():
    np.testing.assert_array_equal(randomization_points(5, 0), range(5))


@pytest.mark.parametrize("n_periods, m", [(13, 2), (6, 2)])
def test_points_need_t_multiple_of_m_with_four_epochs(n_periods, m):
    with pytest.raises(ValueError):
        randomization_points(n_periods, m)


@pytest.mark.parametrize("m", [0, 1, 2])
def test_window_probabilities_match_empirical_frequencies(network, m):
    rng = np.random.default_rng(7)
    for design in all_designs(network, m):
        paths = design.draw_blocks(rng, 4000).astype(float)
        pi_1, pi_0 = design.window_probabilities()
        for t in range(m, T):
            window = paths[:, :, t - m: t + 1]
            all_on = (window.min(axis=2) == 1).mean(axis=0)
            all_off = (window.max(axis=2) == 0).mean(axis=0)
            np.testing.assert_allclose(all_on, pi_1[:, t], atol=0.04,
                                       err_msg=design.name)
            np.testing.assert_allclose(all_off, pi_0[:, t], atol=0.04,
                                       err_msg=design.name)


def test_cross_sectional_designs_are_fixed_and_balanced(network):
    rng = np.random.default_rng(3)
    cr = make_design("CR", network, 1, T).draw(rng, 20)
    assert np.all(cr.sum(axis=1) == 50)
    assert np.all(cr == cr[:, :, :1])
    cl = make_design("CL", network, 1, T, g=2)
    zone_paths = cl.draw_blocks(rng, 20)
    assert np.all(zone_paths.sum(axis=1) == cl.n_blocks // 2)


def test_network_switchback_moves_every_flight_together(network):
    paths = make_design("SB-N", network, 2, T).draw(
        np.random.default_rng(4), 10)
    assert np.all(paths == paths[:, :1, :])


def test_pods_are_opposite_every_day(network):
    design = make_design("SB-P", network, 1, T, g=2)
    paths = design.draw_blocks(np.random.default_rng(5), 50)
    in_a = pod_membership(paths)
    assert np.all(in_a.sum(axis=1) == design.n_blocks // 2)
    first_a = paths[np.arange(50), in_a.argmax(axis=1)]
    first_b = paths[np.arange(50), (~in_a).argmax(axis=1)]
    np.testing.assert_array_equal(first_a, 1 - first_b)


def test_zone_switchback_with_one_zone_is_the_network_switchback(network):
    one_zone = make_design("SB-R", network, 2, T, g=20)
    sb_n = make_design("SB-N", network, 2, T)
    rng_a, rng_b = np.random.default_rng(9), np.random.default_rng(9)
    np.testing.assert_array_equal(one_zone.draw(rng_a, 5),
                                  sb_n.draw(rng_b, 5))
    np.testing.assert_array_equal(one_zone.window_probabilities()[0],
                                  sb_n.window_probabilities()[0])


def test_cluster_designs_cannot_coarsen_to_one_zone(network):
    for code in ("CL", "SB-P"):
        with pytest.raises(ValueError, match="even"):
            make_design(code, network, 1, T, g=20)


def test_independent_draws_per_design(network):
    m, points = 2, len(randomization_points(T, 2))
    expected = {"CR": 100, "CL(g2)": 10, "SB-N": points,
                "SB-P(g2)": points, "SB-R(g2)": 10 * points}
    for code in DESIGN_CODES:
        design = make_design(code, network, m, T, g=2)
        assert design.independent_draws == expected[design.name]
