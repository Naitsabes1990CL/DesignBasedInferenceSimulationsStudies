"""HT estimator, variance bounds and inference (fixed points F2, F3)."""

import itertools

import numpy as np
import pytest

from logic.designs import make_design, randomization_points, segment_of_day
from logic.dgp import NetworkSpec, build_network, build_world, response
from logic.estimators import (
    RandomizationBank,
    block_sums,
    frt_interval,
    frt_pvalue,
    ht_estimate,
    own_exposure_sums,
    variance_bound,
    window_indicators,
    z_test,
)


def test_window_indicators_on_a_known_path():
    path = np.array([1, 1, 1, 0, 0, 0, 1])
    on, off = window_indicators(path, 2)
    np.testing.assert_array_equal(on, [0, 0, 1, 0, 0, 0, 0])
    np.testing.assert_array_equal(off, [0, 0, 0, 0, 0, 1, 0])


@pytest.fixture(scope="module")
def tiny_enumeration():
    """Every path of SB-N with T = 12, m = 2, and window-only outcomes."""
    m, n_periods = 2, 12
    network = build_network(NetworkSpec(flights_per_route=(2, 2),
                                        n_periods=n_periods))
    design = make_design("SB-N", network, m, n_periods)
    points = randomization_points(n_periods, m)
    coins = np.array(list(itertools.product([0, 1], repeat=len(points))))
    paths = coins[:, segment_of_day(n_periods, points)][:, None, :]
    rng = np.random.default_rng(11)
    table = rng.normal(3.0, 2.0, size=(4, n_periods, 2 ** (m + 1)))
    padded = np.concatenate([np.zeros((len(coins), 1, m), int), paths], -1)
    code = sum(padded[..., k: k + n_periods] << (m - k)
               for k in range(m + 1))[:, 0, :]
    y = table[np.arange(4)[None, :, None], np.arange(n_periods), code[:, None]]
    tau = (table[:, m:, -1] - table[:, m:, 0]).mean()
    sums = block_sums(design, y)
    return design, paths, sums, tau


def test_ht_is_exactly_unbiased_under_network_switchback(tiny_enumeration):
    """F2: the mean over all 16 equally likely paths equals τ."""
    design, paths, sums, tau = tiny_enumeration
    assert ht_estimate(design, paths, sums).mean() == pytest.approx(tau)


def test_bojinov_bound_is_conservative_exactly(tiny_enumeration):
    """F3: E[σ̂²_U2] >= Var(τ̂) over the full randomization distribution."""
    design, paths, sums, _ = tiny_enumeration
    estimates = ht_estimate(design, paths, sums)
    assert variance_bound(design, paths, sums).mean() >= estimates.var()


@pytest.fixture(scope="module")
def world_no_spillover():
    return build_world("H", m=1, phi_route=0.0, phi_nbr=0.0).truncate(28)


@pytest.mark.parametrize("code, g", [("CR", 1), ("CL", 2), ("SB-N", 1),
                                     ("SB-P", 2), ("SB-R", 2)])
def test_unbiased_and_conservative_without_spillover(
        world_no_spillover, code, g):
    world = world_no_spillover
    design = make_design(code, world.network, 1, 28, g)
    paths = design.draw_blocks(np.random.default_rng(2), 6000)
    y = response(world, paths[:, design.block_of_flight, :]).outcome(
        world.baseline, 0.4)
    sums = block_sums(design, y)
    estimates = ht_estimate(design, paths, sums)
    se_mc = estimates.std() / np.sqrt(len(estimates))
    assert abs(estimates.mean() - 0.4) < 4 * se_mc
    assert variance_bound(design, paths, sums).mean() >= 0.97 * estimates.var()


def test_z_test_p_value_and_interval():
    p, lo, hi = z_test(np.array([1.96]), np.array([1.0]))
    assert p[0] == pytest.approx(0.05, abs=1e-3)
    assert lo[0] == pytest.approx(0.0, abs=1e-3)
    assert hi[0] == pytest.approx(3.92, abs=1e-3)


@pytest.mark.parametrize("code", ["CL", "SB-R"])
def test_frt_holds_its_size_under_the_sharp_null(code):
    world = build_world("C", m=1).truncate(28)
    design = make_design(code, world.network, 1, 28, 2)
    rng = np.random.default_rng(5)
    bank = RandomizationBank.draw(design, rng, 199, world.decay)
    paths = design.draw_blocks(rng, 600)
    sums = block_sums(design, np.broadcast_to(world.baseline,
                                              (600,) + world.baseline.shape))
    p = frt_pvalue(ht_estimate(design, paths, sums),
                   bank.redrawn_estimates(sums))
    assert np.mean(p <= 0.05) == pytest.approx(0.05, abs=0.03)


def test_frt_interval_covers_an_own_exposure_effect():
    world = build_world("C", m=1, phi_route=0.0, phi_nbr=0.0).truncate(28)
    design = make_design("SB-R", world.network, 1, 28, 2)
    rng = np.random.default_rng(8)
    bank = RandomizationBank.draw(design, rng, 199, world.decay)
    paths = design.draw_blocks(rng, 60)
    y = response(world, paths[:, design.block_of_flight, :]).outcome(
        world.baseline, 0.8)
    sums = block_sums(design, y)
    observed = ht_estimate(design, paths, sums)
    exposure = own_exposure_sums(design, paths, world.decay)
    shift = bank.self_exposure[None, :] - bank.redrawn_estimates(exposure)
    grid = observed[:, None] + np.linspace(-3, 3, 241)[None, :]
    lower, upper = frt_interval(observed, bank.redrawn_estimates(sums),
                                shift, grid)
    covered = np.mean((lower <= 0.8) & (0.8 <= upper))
    assert covered >= 0.85
    assert np.nanmean(upper - lower) < 2.0      # informative, not the grid
