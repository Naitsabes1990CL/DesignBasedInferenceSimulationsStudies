"""One worked experiment, kept whole for figures.

Reference: `references/Study_Spec.md` §5-6.

The Monte Carlo keeps only summaries of each cell. A figure that shows
*how* a test reaches its verdict needs one experiment in full: the
observed estimate, its z-test standard error, and every redrawn
estimate of the randomization test. `frt_example` produces that.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from ..designs import ZONED_CODES, make_design
from ..dgp import build_world, global_effect, response
from ..estimators import (
    RandomizationBank,
    block_sums,
    frt_pvalue,
    ht_estimate,
    variance_bound,
    z_test,
)


@dataclass(frozen=True)
class FrtExample:
    """One experiment and its two tests.

    Attributes:
        design_name: The design.
        tau: True global effect.
        estimate: Observed Horvitz-Thompson estimate.
        se: Square root of the variance bound (z-test).
        p_z: z-test p-value.
        p_frt: Randomization p-value.
        redrawn: Estimates under the redrawn assignments.
    """

    design_name: str
    tau: float
    estimate: float
    se: float
    p_z: float
    p_frt: float
    redrawn: np.ndarray


def frt_example(code: str = "SB-P", world: str = "H", m: int = 1,
                n_periods: int = 56, theta: float = 0.3, g: int = 2,
                n_bank: int = 999, seed: int = 2026) -> FrtExample:
    """Run one experiment and both tests on it.

    Args:
        code: Design code.
        world: World key.
        m: Carryover order.
        n_periods: Horizon in days.
        theta: Injected direct effect.
        g: Zone size for zoned designs.
        n_bank: Randomization redraws.
        seed: Seed of the assignment and the redraws.

    Returns:
        The experiment, with every redrawn estimate.
    """
    population = build_world(world, m=m).truncate(n_periods)
    design = make_design(code, population.network, m, n_periods,
                         g if code in ZONED_CODES else 1)
    rng = np.random.default_rng(seed)
    paths = design.draw_blocks(rng, 1)
    flights = paths[:, design.block_of_flight, :]
    y = response(population, flights).outcome(population.baseline, theta)
    sums = block_sums(design, y)
    estimate = ht_estimate(design, paths, sums)
    variance = variance_bound(design, paths, sums)
    p_z, _, _ = z_test(estimate, variance)
    bank = RandomizationBank.draw(design, rng, n_bank, population.decay)
    redrawn = bank.redrawn_estimates(sums)
    return FrtExample(design.name, global_effect(population, theta),
                      float(estimate[0]), float(np.sqrt(variance[0])),
                      float(p_z[0]), float(frt_pvalue(estimate, redrawn)[0]),
                      redrawn[0])
