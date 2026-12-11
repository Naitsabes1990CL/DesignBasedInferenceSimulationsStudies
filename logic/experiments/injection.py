"""Monte Carlo effect injection: one assignment draw, every effect size.

Reference: `references/Study_Spec.md` §7.

Outcomes are linear in ``theta`` (`logic.dgp.outcomes`), and so are the
block sums the estimator reads. For each drawn assignment the runner
therefore computes two block-sum arrays once,

    base_sums  = Σ_b (baseline + H(w))        the theta = 0 outcome
    unit_sums  = Σ_b U(w)                     the response to theta = 1

and any effect size is ``base_sums + theta · unit_sums``. Every point on
a power curve sees the *same* noise and the *same* assignments (common
random numbers), so curves are smooth and differences between effect
sizes are never Monte Carlo noise.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from ..designs.base import Design
from ..dgp.builder import Population
from ..dgp.outcomes import response
from ..estimators.ht import block_sums


@dataclass(frozen=True, eq=False)
class InjectedBatch:
    """A batch of assignments with outcomes ready for any ``theta``.

    Attributes:
        paths: ``(B, n_blocks, T)`` block paths.
        base_sums: ``(B, n_blocks, T)`` block sums at ``theta = 0``.
        unit_sums: ``(B, n_blocks, T)`` block sums of ``U(w)``.
    """

    paths: np.ndarray
    base_sums: np.ndarray
    unit_sums: np.ndarray

    @property
    def size(self) -> int:
        """Number of assignments ``B``."""
        return self.paths.shape[0]

    def sums(self, theta: float) -> np.ndarray:
        """Block sums of the outcome at effect size ``theta``."""
        return self.base_sums + theta * self.unit_sums


def inject(population: Population, design: Design, paths: np.ndarray
           ) -> InjectedBatch:
    """Push drawn block paths through the outcome model.

    Args:
        population: The frozen world, at the design's horizon.
        design: The design that drew ``paths``.
        paths: ``(B, n_blocks, T)`` block paths.

    Returns:
        The batch, linear in ``theta``.

    Raises:
        ValueError: If the population and design horizons differ.
    """
    if population.n_periods != design.n_periods:
        raise ValueError(
            f"population has T={population.n_periods}, design "
            f"T={design.n_periods}"
        )
    parts = response(population, paths[:, design.block_of_flight, :])
    base = population.baseline + parts.heterogeneity
    return InjectedBatch(paths, block_sums(design, base),
                         block_sums(design, parts.effect_unit))
