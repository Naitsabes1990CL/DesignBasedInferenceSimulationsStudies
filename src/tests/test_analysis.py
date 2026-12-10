"""Summaries, Type I error, power and sample size."""

import numpy as np
import pandas as pd
import pytest

from logic.analysis import (
    SCENARIO_KEYS,
    binomial_band,
    design_scorecard,
    minimum_detectable_effect,
    recommend,
    required_horizon,
    summarize,
    type_one_error,
)
from logic.data_io import load, save
from logic.experiments import Cell, RunSettings, run_cell


@pytest.fixture(scope="module")
def summary():
    settings = RunSettings(thetas=(0.0, 0.2, 0.6), n_reps=200, n_bank=99,
                           n_ci=20, batch_size=100)
    frames = [run_cell(Cell("A", world, 1, 28, "SB-R", 2), settings)
              for world in ("C", "H")]
    return summarize(pd.concat(frames, ignore_index=True))


def test_summary_has_one_row_per_cell_and_theta(summary):
    assert len(summary) == 6
    assert (summary["n_reps"] == 200).all()
    assert summary["se_ratio"].min() >= 0.9       # conservative bounds
    assert summary["cover_z"].min() >= 0.9


def test_power_rises_with_the_effect(summary):
    for _, group in summary.groupby("world"):
        assert group.sort_values("theta")["reject_z"].is_monotonic_increasing


def test_type_one_error_labels_the_null(summary):
    null = type_one_error(summary)
    assert set(null["world"]) == {"C", "H"}
    assert null.set_index("world").loc["H", "frt_null"] == "sharp (false)"
    low, high = binomial_band(0.05, 1000)
    assert low < 0.05 < high


def _synthetic(powers_by_t: dict[int, list[float]]) -> pd.DataFrame:
    """A summary with given power per horizon over thetas 0, .2, .4."""
    rows = []
    for n_periods, powers in powers_by_t.items():
        for theta, power in zip((0.0, 0.2, 0.4), powers):
            row = dict.fromkeys(SCENARIO_KEYS, "x")
            row.update(n_periods=n_periods, theta=theta, tau=2 * theta,
                       reject_z=power, reject_frt=power)
            rows.append(row)
    return pd.DataFrame(rows)


def test_required_horizon_interpolates_on_log_t():
    frame = _synthetic({28: [0.05, 0.6, 0.9], 56: [0.05, 1.0, 1.0]})
    result = required_horizon(frame).set_index("theta")
    assert result.loc[0.2, "t_required"] == pytest.approx(
        np.exp(np.log(28) + 0.5 * np.log(2)))
    assert result.loc[0.4, "censoring"] == "<="


def test_mde_interpolates_and_censors():
    frame = _synthetic({28: [0.05, 0.5, 0.9], 56: [0.05, 0.1, 0.2]})
    result = minimum_detectable_effect(frame).set_index("n_periods")
    assert result.loc[28, "mde_theta"] == pytest.approx(0.2 + 0.2 * 0.75)
    assert result.loc[28, "mde_tau"] == pytest.approx(
        2 * result.loc[28, "mde_theta"])
    assert result.loc[56, "censoring"] == ">"


def test_results_round_trip(tmp_path):
    frame = pd.DataFrame({"a": [1, 2]})
    save(frame, "t", folder=tmp_path)
    pd.testing.assert_frame_equal(load("t", folder=tmp_path), frame)
    with pytest.raises(FileNotFoundError, match="run_study"):
        load("missing", folder=tmp_path)


def _scorecard_summary() -> pd.DataFrame:
    """Two designs, two horizons, thetas 0 and .3; B is biased, slow."""
    rows = []
    for design, bias, power, size in (("A", 0.0, (0.5, 0.9), 0.05),
                                      ("B", -0.1, (0.1, 0.2), 0.04)):
        for n_periods, pw in zip((28, 56), power):
            for theta in (0.0, 0.3):
                row = dict.fromkeys(SCENARIO_KEYS, "x")
                row.update(world="C", m=1, spillover="on",
                           design_name=design, n_periods=n_periods,
                           theta=theta, tau=1.5 * theta,
                           bias=bias * theta, bias_mc_se=0.01,
                           predicted_bias=bias * theta,
                           reject_z=size if theta == 0 else pw,
                           cover_z=0.95, independent_draws=10)
                rows.append(row)
    return pd.DataFrame(rows)


def test_scorecard_ranks_admissible_designs_by_horizon():
    card = recommend(design_scorecard(_scorecard_summary(), "C", 1, 56,
                                      0.3)).set_index("design_name")
    assert card.loc["A", "rank"] == 1 and card.loc["A", "admissible"]
    assert card.loc["A", "t_required"] == pytest.approx(
        np.exp(np.log(28) + 0.75 * np.log(2)))
    assert not card.loc["B", "admissible"]          # 0.1/1.5 > 2 %
    assert np.isinf(card.loc["B", "t_required"])    # never 80 %
