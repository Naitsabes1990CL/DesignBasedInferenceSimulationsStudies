"""What every assignment design provides.

Reference: `references/Study_Spec.md` §4-5.

A design randomizes *blocks*: groups of flights that always share one
treatment path (a flight under CR, a zone under CL / SB-P / SB-R, the
whole network under SB-N). Everything downstream works at block level,
which is what keeps the Monte Carlo fast: the Horvitz-Thompson
estimator only ever needs block sums of the outcome.

A design supplies three things:

- `draw_blocks`: random block paths, ``(B, n_blocks, T)``;
- `window_probabilities`: ``π¹_bt = Pr(W_{b,t-m:t} = 1)`` and ``π⁰_bt``
  in closed form, for the Horvitz-Thompson weights;
- `independent_draws`: how many independent random choices the design
  makes, which is what limits its power.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from ..dgp.network import Network


@dataclass(frozen=True, eq=False)
class Design:
    """Base class: a design over ``n_blocks`` blocks and ``T`` days.

    Attributes:
        network: The geometry.
        m: Carryover order the design is built for.
        n_periods: Horizon ``T``.
        block_of_flight: Block index of each flight, ``(n_flights,)``.
    """

    network: Network
    m: int
    n_periods: int
    block_of_flight: np.ndarray

    code = "design"
    """Short family name, e.g. ``"CR"``; subclasses override."""

    time_invariant = False
    """Whether every block keeps one arm for the whole horizon."""

    @property
    def n_blocks(self) -> int:
        """Number of randomization blocks."""
        return int(self.block_of_flight.max()) + 1

    @property
    def flights_per_block(self) -> np.ndarray:
        """Flights in each block, ``(n_blocks,)``."""
        return np.bincount(self.block_of_flight, minlength=self.n_blocks)

    @property
    def name(self) -> str:
        """Display name, e.g. ``"CL(g2)"``."""
        return self.code

    @property
    def independent_draws(self) -> int:
        """Number of independent random choices per assignment."""
        raise NotImplementedError

    def draw_blocks(self, rng: np.random.Generator, n_draws: int
                    ) -> np.ndarray:
        """Random block paths.

        Args:
            rng: Source of randomness.
            n_draws: Number of independent assignments.

        Returns:
            ``(n_draws, n_blocks, T)`` int8 array of 0/1.
        """
        raise NotImplementedError

    def window_probabilities(self) -> tuple[np.ndarray, np.ndarray]:
        """``(π¹, π⁰)`` per block and day, each ``(n_blocks, T)``.

        Only days ``t >= m`` (0-indexed) are used by the estimator;
        earlier days are filled with 1 so they can never divide by 0.
        """
        raise NotImplementedError

    def draw(self, rng: np.random.Generator, n_draws: int = 1
             ) -> np.ndarray:
        """Random flight-level paths, ``(n_draws, n_flights, T)``."""
        return self.draw_blocks(rng, n_draws)[:, self.block_of_flight, :]

    def _constant_probabilities(self, p_treated: float
                                ) -> tuple[np.ndarray, np.ndarray]:
        """Window probabilities of a design fixed over time."""
        shape = (self.n_blocks, self.n_periods)
        return (np.full(shape, p_treated), np.full(shape, 1 - p_treated))


def complete_assignment(rng: np.random.Generator, n_draws: int,
                        n_units: int, n_treated: int) -> np.ndarray:
    """Complete randomization, many times over.

    Args:
        rng: Source of randomness.
        n_draws: Number of independent draws.
        n_units: Units per draw.
        n_treated: Exactly this many units are treated in each draw.

    Returns:
        ``(n_draws, n_units)`` int8 array of 0/1.
    """
    keys = rng.random((n_draws, n_units))
    ranks = keys.argsort(axis=1).argsort(axis=1)
    return (ranks < n_treated).astype(np.int8)
