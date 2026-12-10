"""Bojinov-optimal regular switchbacks: network-wide and per zone.

Reference: Bojinov, Simchi-Levi & Zhao, Thm 3; `references/Study_Spec.md`
§4.

A regular switchback flips a fair coin at each *randomization point*
and holds the result until the next one. For carryover order ``m``, the
minimax-optimal points are

    m = 0:          every day
    T = n·m, n>=4:  {1, 2m+1, 3m+1, ..., (n-2)m+1}       (1-indexed)

so interior blocks last ``m`` days and the first and last last ``2m``.

- **SB-N** runs one switchback for the whole network: the only design
  that captures every spillover, and the only one exposed to the
  network-wide daily shock.
- **SB-R(g)** runs an independent switchback in every zone of ``P_g``.
  ``g = R`` (one zone) reproduces SB-N exactly.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from ..dgp.network import Network
from ..dgp.partitions import Partition, make_partition
from .base import Design


def randomization_points(n_periods: int, m: int) -> np.ndarray:
    """Bojinov's optimal randomization points, 0-indexed.

    Args:
        n_periods: Horizon ``T``.
        m: Carryover order.

    Returns:
        Sorted days on which a new coin is flipped; always starts at 0.

    Raises:
        ValueError: If ``m >= 1`` and ``T`` is not ``n·m`` with
            ``n >= 4``, where Thm 3's closed form does not apply.
    """
    if m == 0:
        return np.arange(n_periods)
    n_epochs, remainder = divmod(n_periods, m)
    if remainder or n_epochs < 4:
        raise ValueError(
            f"T={n_periods} must be n*m with n >= 4 for m={m}"
        )
    return np.concatenate(([0], np.arange(2, n_epochs - 1) * m))


def segment_of_day(n_periods: int, points: np.ndarray) -> np.ndarray:
    """Index of the coin that governs each day, ``(T,)``."""
    return np.searchsorted(points, np.arange(n_periods), side="right") - 1


def window_probability(n_periods: int, m: int, points: np.ndarray
                       ) -> np.ndarray:
    """``Pr(W_{t-m:t} = 1_{m+1})`` for each day of a fair switchback.

    The window is governed by the coin of day ``t - m`` plus one coin
    for every randomization point in ``(t - m, t]``.

    Args:
        n_periods: Horizon ``T``.
        m: Carryover order.
        points: Randomization points, 0-indexed.

    Returns:
        ``(T,)`` probabilities; days ``t < m`` are filled with 1.
    """
    is_point = np.zeros(n_periods, dtype=int)
    is_point[points] = 1
    cumulative = np.concatenate(([0], np.cumsum(is_point)))
    days = np.arange(m, n_periods)
    inside = cumulative[days + 1] - cumulative[days - m + 1]
    probability = np.ones(n_periods)
    probability[m:] = 0.5 ** (1 + inside)
    return probability


@dataclass(frozen=True, eq=False)
class ZoneSwitchback(Design):
    """SB-R(g): an independent optimal switchback in every zone.

    Attributes:
        partition: The zones; ``None`` means the whole network (SB-N).
    """

    partition: Partition | None = None
    code = "SB-R"

    @classmethod
    def build(cls, network: Network, m: int, n_periods: int, g: int = 1
              ) -> ZoneSwitchback:
        """Build SB-R(g) with ``g`` contiguous routes per zone."""
        partition = make_partition(network, g)
        return cls(network, m, n_periods, partition.zone_of_flight,
                   partition)

    @property
    def name(self) -> str:
        """``SB-R(g2)`` etc."""
        return f"{self.code}({self.partition.label})"

    @property
    def points(self) -> np.ndarray:
        """Randomization points, 0-indexed."""
        return randomization_points(self.n_periods, self.m)

    @property
    def independent_draws(self) -> int:
        """One coin per zone per randomization point."""
        return self.n_blocks * len(self.points)

    def draw_blocks(self, rng: np.random.Generator, n_draws: int
                    ) -> np.ndarray:
        """Independent fair coins per block, held between points."""
        coins = rng.integers(0, 2, size=(n_draws, self.n_blocks,
                                         len(self.points)), dtype=np.int8)
        return coins[:, :, segment_of_day(self.n_periods, self.points)]

    def window_probabilities(self) -> tuple[np.ndarray, np.ndarray]:
        """Same for both arms: a fair coin is symmetric."""
        probability = window_probability(self.n_periods, self.m,
                                         self.points)
        tiled = np.tile(probability, (self.n_blocks, 1))
        return tiled, tiled.copy()


@dataclass(frozen=True, eq=False)
class NetworkSwitchback(ZoneSwitchback):
    """SB-N: one optimal switchback for every flight at once."""

    code = "SB-N"

    @classmethod
    def build(cls, network: Network, m: int, n_periods: int
              ) -> NetworkSwitchback:
        """Build SB-N; the whole network is a single block."""
        return cls(network, m, n_periods,
                   np.zeros(network.n_flights, dtype=int))

    @property
    def name(self) -> str:
        """``SB-N``."""
        return self.code
