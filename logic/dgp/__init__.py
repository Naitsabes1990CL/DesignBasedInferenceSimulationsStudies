"""Data-generating process: network geometry, noise, effects, outcomes.

Reference: `references/Study_Spec.md` §1-3.

Build a world once with `build_world` (or `build_population` for a
custom `WorldSpec`); after that, outcomes depend only on the assignment
path, through `response`.
"""

from .builder import Population, build_population
from .effects import carryover_weights, resolve_decay, truncation_factor
from .network import Network, build_network, group_sums, neighbour_matrix
from .outcomes import (
    Response,
    global_effect,
    observed_outcome,
    propagate,
    response,
    spillover_shares,
    visible_effect,
)
from .partitions import Partition, crossing_share, make_partition
from .specs import (
    DEFAULT_FLIGHTS_PER_ROUTE,
    CarryoverRegime,
    EffectSpec,
    NetworkSpec,
    NoiseSpec,
    WorldSpec,
)
from .worlds import SIGMA_ETA_H, WORLD_KEYS, WORLDS, build_world

__all__ = [
    "DEFAULT_FLIGHTS_PER_ROUTE",
    "SIGMA_ETA_H",
    "WORLDS",
    "WORLD_KEYS",
    "CarryoverRegime",
    "EffectSpec",
    "Network",
    "NetworkSpec",
    "NoiseSpec",
    "Partition",
    "Population",
    "Response",
    "WorldSpec",
    "build_network",
    "build_population",
    "build_world",
    "carryover_weights",
    "crossing_share",
    "global_effect",
    "group_sums",
    "make_partition",
    "neighbour_matrix",
    "observed_outcome",
    "propagate",
    "resolve_decay",
    "response",
    "spillover_shares",
    "truncation_factor",
    "visible_effect",
]
