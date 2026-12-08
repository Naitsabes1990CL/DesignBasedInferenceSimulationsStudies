"""Monte Carlo layer: predicted biases (F4-F6), grid, runner."""

import numpy as np
import pytest

from logic.experiments import (
    Cell,
    RunSettings,
    all_cells,
    block_a,
    block_b,
    block_c,
    cell_design,
    cell_population,
    empirical_bias,
    inject,
    predicted_bias,
    run_cell,
    truth,
)
from logic.estimators import ht_estimate

DESIGNS = [("CR", 1), ("SB-N", 1), ("CL", 1), ("CL", 2), ("CL", 5),
           ("SB-P", 1), ("SB-P", 2), ("SB-R", 1), ("SB-R", 2), ("SB-R", 5)]


@pytest.mark.parametrize("spillover", ["off", "on"])
@pytest.mark.parametrize("code, g", DESIGNS)
def test_monte_carlo_bias_matches_the_closed_form(spillover, code, g):
    """F4 (no spillover: unbiased), F5 (CR), F6 (zoned designs)."""
    cell = Cell("A", "C", 1, 28, code, g, spillover=spillover)
    population = cell_population(cell)
    design = cell_design(cell, population)
    paths = design.draw_blocks(np.random.default_rng(13), 4000)
    batch = inject(population, design, paths)
    theta = 1.0
    estimates = ht_estimate(design, paths, batch.sums(theta))
    bias, se = empirical_bias(estimates, truth(population, theta)["tau"])
    expected = predicted_bias(population, design, theta)
    assert abs(bias - expected) < 4 * se + 1e-9
    if spillover == "off":
        assert expected == 0.0


def test_only_the_network_switchback_is_unbiased_under_spillover():
    population = cell_population(Cell("A", "C", 1, 28, "CR"))
    biases = {}
    for code, g in DESIGNS:
        design = cell_design(Cell("A", "C", 1, 28, code, g), population)
        biases[design.name] = predicted_bias(population, design, 1.0)
    assert biases.pop("SB-N") == 0.0
    assert all(value < 0 for value in biases.values())
    assert min(biases, key=biases.get) == "CR"


def test_grid_sizes():
    assert (len(block_a()), len(block_b()), len(block_c())) == (528, 480,
                                                               120)
    assert len(all_cells()) == 1128


def test_run_cell_returns_every_rep_and_theta():
    settings = RunSettings(thetas=(0.0, 0.3), n_reps=30, n_bank=49,
                           n_ci=5, batch_size=10)
    frame = run_cell(Cell("B", "H", 2, 56, "SB-P", 2,
                          autocorrelation="both"), settings)
    assert len(frame) == 60
    assert frame["ci_frt_lo"].notna().sum() == 10
    assert frame["p_frt"].between(0, 1).all()
    assert (frame["n_rows"] == 100 * 54).all()


def test_worlds_c_and_h_see_the_same_assignments():
    settings = RunSettings(thetas=(0.0,), n_reps=20, n_bank=19, n_ci=0)
    c = run_cell(Cell("A", "C", 1, 28, "SB-R", 2), settings)
    h = run_cell(Cell("A", "H", 1, 28, "SB-R", 2), settings)
    # Same assignments and baseline: they differ only through η.
    assert not np.allclose(c["estimate"], h["estimate"])
    assert np.corrcoef(c["estimate"], h["estimate"])[0, 1] > 0.9
