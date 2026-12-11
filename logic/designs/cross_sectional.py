"""Designs that hold each unit in one arm for the whole horizon.

Reference: `references/Study_Spec.md` §4.

- **CR**: complete randomization of flights. Half the flights are
  treated; treated and control flights share routes, so within-route
  spillover contaminates the comparison.
- **CL(g)**: cluster randomization of the zones of ``P_g``. Half the
  zones are treated with all their flights. Within-route spillover is
  captured; neighbour spillover is lost on the crossing share.

Both are time-invariant: carryover never mixes arms within a unit, and
after day ``m`` every window is "all treated" or "all control".
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from ..dgp.network import Network
from ..dgp.partitions import Partition, make_partition
from .base import Design, complete_assignment


@dataclass(frozen=True, eq=False)
class CompleteRandomization(Design):
    """CR: exactly half the flights treated, fixed over time."""

    code = "CR"
    time_invariant = True

    @classmethod
    def build(cls, network: Network, m: int, n_periods: int
              ) -> CompleteRandomization:
        """Build CR on a network; every flight is its own block."""
        return cls(network, m, n_periods,
                   np.arange(network.n_flights))

    @property
    def n_treated(self) -> int:
        """Treated blocks per draw."""
        return self.n_blocks // 2

    @property
    def independent_draws(self) -> int:
        """The flights: one random choice each, fixed thereafter."""
        return self.n_blocks

    def draw_blocks(self, rng: np.random.Generator, n_draws: int
                    ) -> np.ndarray:
        """Complete randomization of blocks, repeated over every day."""
        arms = complete_assignment(rng, n_draws, self.n_blocks,
                                   self.n_treated)
        return np.repeat(arms[:, :, None], self.n_periods, axis=2)

    def window_probabilities(self) -> tuple[np.ndarray, np.ndarray]:
        """``n_treated / n_blocks`` for every block and day."""
        return self._constant_probabilities(self.n_treated / self.n_blocks)


@dataclass(frozen=True, eq=False)
class ClusterRandomization(CompleteRandomization):
    """CL(g): half the zones of ``P_g`` treated, fixed over time.

    Attributes:
        partition: The zones being randomized.
    """

    partition: Partition | None = None
    code = "CL"

    @classmethod
    def build(cls, network: Network, m: int, n_periods: int, g: int = 1
              ) -> ClusterRandomization:
        """Build CL(g); ``g`` routes per zone, contiguous.

        Raises:
            ValueError: If the number of zones is odd, so half the
                zones cannot be treated exactly. This rules out
                ``G = 1``: a cluster design cannot coarsen to the whole
                network, because there would be no control arm.
        """
        partition = make_partition(network, g)
        if partition.n_zones % 2:
            raise ValueError(
                f"CL needs an even number of zones; g={g} gives "
                f"{partition.n_zones}"
            )
        return cls(network, m, n_periods, partition.zone_of_flight,
                   partition)

    @property
    def name(self) -> str:
        """``CL(g2)`` etc."""
        return f"{self.code}({self.partition.label})"
