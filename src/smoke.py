"""Smoke test: run every layer once, end to end, on a small world.

Run from the repo root:

    python -m src.smoke

It exits non-zero on the first failure and prints one line per layer.
Each feature branch extends it with the layer it adds, so on any branch
it exercises everything built so far.
"""

from __future__ import annotations

import sys
import time

import numpy as np
import pandas as pd

from logic.designs import DESIGN_CODES, ZONED_CODES, make_design
from logic.dgp import build_world, global_effect, response
from logic.estimators import (
    RandomizationBank,
    block_sums,
    frt_pvalue,
    ht_estimate,
    variance_bound,
    z_test,
)
from logic.analysis import (
    minimum_detectable_effect,
    required_horizon,
    summarize,
    type_one_error,
)
from logic.experiments import Cell, RunSettings, all_cells, run_cell

T, M, G, THETA = 28, 1, 2, 0.5


def smoke_dgp() -> dict:
    """Build both worlds and check the global contrast equals τ."""
    worlds = {key: build_world(key, m=M).truncate(T) for key in "CH"}
    for world in worlds.values():
        ones = np.ones((world.network.n_flights, T), dtype=np.int8)
        unit = response(world, ones).effect_unit[:, M:].mean()
        assert np.isclose(THETA * unit, global_effect(world, THETA))
    return worlds


def smoke_designs(worlds: dict) -> list:
    """Draw every design once and push it through the outcome model."""
    network = worlds["C"].network
    rng = np.random.default_rng(0)
    designs = []
    for code in DESIGN_CODES:
        g = G if code in ZONED_CODES else 1
        design = make_design(code, network, M, T, g)
        w = design.draw(rng, 2)
        assert w.shape == (2, network.n_flights, T)
        assert np.isfinite(response(worlds["H"], w).effect_unit).all()
        designs.append(design)
    return designs


def smoke_estimators(worlds: dict, designs: list) -> dict:
    """HT, variance bound, z-test and FRT for every design, once each."""
    world = worlds["H"]
    rng = np.random.default_rng(1)
    p_values = {}
    for design in designs:
        paths = design.draw_blocks(rng, 3)
        y = response(world, paths[:, design.block_of_flight, :]).outcome(
            world.baseline, THETA)
        sums = block_sums(design, y)
        estimate = ht_estimate(design, paths, sums)
        variance = variance_bound(design, paths, sums)
        assert np.all(np.isfinite(estimate)) and np.all(variance > 0)
        p_z, _, _ = z_test(estimate, variance)
        bank = RandomizationBank.draw(design, rng, 49, world.decay)
        p_frt = frt_pvalue(estimate, bank.redrawn_estimates(sums))
        assert np.all((0 < p_frt) & (p_frt <= 1)) and np.all(p_z <= 1)
        p_values[design.name] = round(float(p_z[0]), 3)
    return p_values


def smoke_experiments() -> list:
    """Run one small cell of every design through the runner."""
    settings = RunSettings(thetas=(0.0, 0.3), n_reps=20, n_bank=49,
                           n_ci=4, batch_size=10)
    assert len(all_cells()) == 1128
    frames = []
    for code in DESIGN_CODES:
        g = G if code in ZONED_CODES else 1
        for n_periods in (T, 2 * T):
            frame = run_cell(Cell("A", "H", M, n_periods, code, g),
                             settings)
            assert len(frame) == 40 and frame["estimate"].notna().all()
            frames.append(frame)
    return frames


def smoke_analysis(frames: list) -> tuple:
    """Summarize, then read sizes, horizons and MDEs off the summary."""
    summary = summarize(pd.concat(frames, ignore_index=True))
    assert len(summary) == 2 * len(frames)
    assert len(type_one_error(summary)) == len(frames)
    horizons = required_horizon(summary)
    mde = minimum_detectable_effect(summary)
    assert len(mde) == len(frames)
    return summary, horizons, mde


def smoke_viz(worlds: dict, designs: list, analysis: tuple) -> int:
    """Draw every chart once, off-screen; return the panel count."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    from logic import viz

    summary, horizons, mde = analysis
    viz.use_workshop_style()
    fig, axes = plt.subplots(2, 4)
    axes = axes.ravel()
    world = worlds["C"]
    viz.plot_network(axes[0], world.network)
    viz.plot_autocorrelation(axes[1], {"flight": (0.5, 0.3)})
    path = designs[-1].draw(np.random.default_rng(0), 1)[0]
    viz.plot_assignment(axes[2], designs[-1], path)
    viz.plot_power_curves(axes[3], summary[summary["n_periods"] == T])
    viz.plot_type_one_error(axes[4], type_one_error(summary).query(
        "n_periods == @T"), (0.0, 0.1))
    viz.plot_required_horizon(axes[5], horizons, 2 * T)
    viz.plot_mde_by_horizon(axes[6], mde)
    viz.plot_carryover(axes[7], np.array([0.6, 0.4]), "ω")
    plt.close(fig)
    return len(axes)


def main() -> int:
    """Run each layer in order; report and stop at the first failure."""
    start = time.perf_counter()
    worlds = smoke_dgp()
    print(f"[ok] dgp: worlds {list(worlds)}, T={T}, m={M}")
    designs = smoke_designs(worlds)
    print(f"[ok] designs: {[d.name for d in designs]}")
    p_values = smoke_estimators(worlds, designs)
    print(f"[ok] estimators: z-test p-values {p_values}")
    frames = smoke_experiments()
    print(f"[ok] experiments: {len(frames)} cells run")
    analysis = smoke_analysis(frames)
    print(f"[ok] analysis: {', '.join(str(len(t)) for t in analysis)} "
          "summary / horizon / MDE rows")
    print(f"[ok] viz: {smoke_viz(worlds, designs, analysis)} panels drawn")
    print(f"smoke test passed in {time.perf_counter() - start:.1f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
