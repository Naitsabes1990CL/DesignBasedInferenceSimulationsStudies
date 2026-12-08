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


def smoke_experiments() -> dict:
    """Run one small cell of every design through the runner."""
    settings = RunSettings(thetas=(0.0, 0.3), n_reps=20, n_bank=49,
                           n_ci=4, batch_size=10)
    assert len(all_cells()) == 1128
    sizes = {}
    for code in DESIGN_CODES:
        g = G if code in ZONED_CODES else 1
        frame = run_cell(Cell("A", "H", M, T, code, g), settings)
        assert len(frame) == 40 and frame["estimate"].notna().all()
        sizes[frame["design_name"].iloc[0]] = len(frame)
    return sizes


def main() -> int:
    """Run each layer in order; report and stop at the first failure."""
    start = time.perf_counter()
    worlds = smoke_dgp()
    print(f"[ok] dgp: worlds {list(worlds)}, T={T}, m={M}")
    designs = smoke_designs(worlds)
    print(f"[ok] designs: {[d.name for d in designs]}")
    p_values = smoke_estimators(worlds, designs)
    print(f"[ok] estimators: z-test p-values {p_values}")
    sizes = smoke_experiments()
    print(f"[ok] experiments: rows per cell {sizes}")
    print(f"smoke test passed in {time.perf_counter() - start:.1f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
