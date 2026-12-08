"""SB-P(g): two opposite-phase pods of zones.

Reference: `references/Study_Spec.md` §4.

The zones of ``P_g`` are split at random, half into pod A and half into
pod B. At each of Bojinov's randomization points one fair coin sets pod
A's arm, and pod B takes the opposite. Every day therefore has both
arms, which protects the contrast against the network-wide shock, while
every flight still switches over time.

Each flight's marginal path is a fair switchback, so the window
probabilities are those of SB-N. Conditional on the pod split the
design *is* a single switchback on the contrast series
``Z_t = share_A · Ā_t - share_B · B̄_t`` -- which is how its variance
bound is obtained (`logic.estimators.variance`).
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from ..dgp.network import Network
from ..dgp.partitions import make_partition
from .base import complete_assignment
from .switchback import ZoneSwitchback, segment_of_day


@dataclass(frozen=True, eq=False)
class PodSwitchback(ZoneSwitchback):
    """SB-P(g): zones split into two pods with opposite phases."""

    code = "SB-P"

    @classmethod
    def build(cls, network: Network, m: int, n_periods: int, g: int = 1
              ) -> PodSwitchback:
        """Build SB-P(g).

        Raises:
            ValueError: If the number of zones is odd, so the pods
                cannot be equal.
        """
        partition = make_partition(network, g)
        if partition.n_zones % 2:
            raise ValueError(
                f"SB-P needs an even number of zones; g={g} gives "
                f"{partition.n_zones}"
            )
        return cls(network, m, n_periods, partition.zone_of_flight,
                   partition)

    @property
    def independent_draws(self) -> int:
        """One coin per randomization point (the split comes on top)."""
        return len(self.points)

    def draw_blocks(self, rng: np.random.Generator, n_draws: int
                    ) -> np.ndarray:
        """Split zones into pods, then one coin per point for pod A."""
        in_pod_a = complete_assignment(rng, n_draws, self.n_blocks,
                                       self.n_blocks // 2)
        coins = rng.integers(0, 2, size=(n_draws, len(self.points)),
                             dtype=np.int8)
        pod_a_path = coins[:, segment_of_day(self.n_periods, self.points)]
        return np.where(in_pod_a[:, :, None] == 1,
                        pod_a_path[:, None, :],
                        1 - pod_a_path[:, None, :]).astype(np.int8)


def pod_membership(block_paths: np.ndarray) -> np.ndarray:
    """Recover the pods from drawn paths: same path as block 0 is pod A.

    Args:
        block_paths: ``(..., n_blocks, T)`` paths of an SB-P draw.

    Returns:
        ``(..., n_blocks)`` boolean, True for pod A.
    """
    reference = block_paths[..., :1, :]
    return np.all(block_paths == reference, axis=-1)
