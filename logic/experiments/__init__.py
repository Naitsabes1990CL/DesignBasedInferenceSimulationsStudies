"""Monte Carlo layer: effect injection, the oracle, the grid, the runner.

Reference: `references/Study_Spec.md` §7.

`run_cell` runs one configuration -- every replication and every
injected effect size -- and `run_grid` runs many, in parallel, with an
optional per-cell reduction. The grid itself is data (`grid`).
"""

from .grid import (
    AUTOCORRELATION,
    BLOCKS,
    CARRYOVER_ORDERS,
    DEFAULT_G,
    HORIZONS,
    PARTITIONS,
    SPILLOVER,
    WORLD_KEYS,
    Cell,
    all_cells,
    block_a,
    block_b,
    block_c,
    showcase_cells,
)
from .injection import InjectedBatch, inject
from .oracle import crossing_share, empirical_bias, predicted_bias, truth
from .runner import (
    RunSettings,
    cell_design,
    cell_population,
    run_cell,
    run_grid,
)

__all__ = [
    "AUTOCORRELATION",
    "BLOCKS",
    "CARRYOVER_ORDERS",
    "DEFAULT_G",
    "HORIZONS",
    "PARTITIONS",
    "SPILLOVER",
    "WORLD_KEYS",
    "Cell",
    "InjectedBatch",
    "RunSettings",
    "all_cells",
    "block_a",
    "block_b",
    "block_c",
    "cell_design",
    "cell_population",
    "crossing_share",
    "empirical_bias",
    "inject",
    "predicted_bias",
    "run_cell",
    "run_grid",
    "showcase_cells",
    "truth",
]
