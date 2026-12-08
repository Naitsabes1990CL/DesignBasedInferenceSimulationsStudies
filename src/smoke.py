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


def main() -> int:
    """Run each layer in order; report and stop at the first failure."""
    start = time.perf_counter()
    worlds = smoke_dgp()
    print(f"[ok] dgp: worlds {list(worlds)}, T={T}, m={M}")
    designs = smoke_designs(worlds)
    print(f"[ok] designs: {[d.name for d in designs]}")
    print(f"smoke test passed in {time.perf_counter() - start:.1f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
