"""Every chart draws without error on real objects and summaries."""

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import pytest  # noqa: E402

from logic.analysis import (  # noqa: E402
    binomial_band,
    minimum_detectable_effect,
    required_horizon,
    summarize,
    type_one_error,
)
from logic.designs import DESIGN_CODES, ZONED_CODES, make_design  # noqa: E402
from logic.dgp import (  # noqa: E402
    build_world,
    carryover_weights,
    make_partition,
)
from logic.experiments import Cell, RunSettings, run_cell  # noqa: E402
from logic import viz  # noqa: E402


@pytest.fixture(scope="module")
def summary():
    settings = RunSettings(thetas=(0.0, 0.3, 1.0), n_reps=40, n_bank=49,
                           n_ci=5)
    frames = [run_cell(Cell("A", "C", 1, t, code,
                            2 if code in ZONED_CODES else 1), settings)
              for code in DESIGN_CODES for t in (28, 56)]
    return summarize(pd.concat(frames, ignore_index=True))


@pytest.fixture
def ax():
    viz.use_workshop_style()
    fig, axes = plt.subplots()
    yield axes
    plt.close(fig)


def test_design_hues_follow_the_family():
    assert viz.design_color("CL(g2)") == viz.design_color("CL(g5)")
    assert len({viz.design_color(c) for c in DESIGN_CODES}) == 5


def test_dgp_charts(ax):
    world = build_world("C")
    viz.plot_network(ax, world.network, make_partition(world.network, 2))
    viz.plot_flights_per_route(ax, world.network)
    viz.plot_autocorrelation(ax, {"flight": (0.5, 0.3)})
    viz.plot_series(ax, world, (0, 50))
    viz.plot_carryover(ax, carryover_weights(2, 0.5), "ω")


@pytest.mark.parametrize("code", DESIGN_CODES)
def test_assignment_charts(ax, code):
    world = build_world("C")
    design = make_design(code, world.network, 1, 28, 2)
    path = design.draw(np.random.default_rng(0), 1)[0]
    viz.plot_assignment(ax, design, path, getattr(design, "points", None))
    viz.assignment_legend(ax)
    viz.plot_window_probability(ax, design)


def test_benchmark_charts(ax, summary):
    viz.plot_power_curves(ax, summary[summary["n_periods"] == 56])
    viz.plot_bias_vs_crossing(ax, summary[(summary["n_periods"] == 56)
                                          & (summary["theta"] == 1.0)])
    viz.plot_type_one_error(ax, type_one_error(summary).query(
        "n_periods == 56"), binomial_band(0.05, 40))
    horizons = required_horizon(summary)
    viz.plot_required_horizon(ax, horizons[horizons["theta"] == 1.0], 56)
    viz.plot_mde_by_horizon(ax, minimum_detectable_effect(summary))
