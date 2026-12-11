"""Assignment mechanisms: the five designs of the study.

Reference: `references/Study_Spec.md` §4.

| Code | Design | Blocks |
|---|---|---|
| CR | complete randomization of flights | flights |
| CL(g) | cluster randomization of zones | zones of ``P_g`` |
| SB-N | Bojinov switchback, network-wide | the network |
| SB-P(g) | two opposite-phase pods of zones | zones of ``P_g`` |
| SB-R(g) | independent switchback per zone | zones of ``P_g`` |

Build any of them with `make_design`.
"""

from __future__ import annotations

from ..dgp.network import Network
from .base import Design, complete_assignment
from .cross_sectional import ClusterRandomization, CompleteRandomization
from .pods import PodSwitchback, pod_membership
from .switchback import (
    NetworkSwitchback,
    ZoneSwitchback,
    randomization_points,
    segment_of_day,
    window_probability,
)

DESIGN_CODES: tuple[str, ...] = ("CR", "CL", "SB-N", "SB-P", "SB-R")
"""Catalogue order: cross-sectional first, then the switchbacks."""

ZONED_CODES: frozenset[str] = frozenset({"CL", "SB-P", "SB-R"})
"""Designs that take a partition ``g``."""


def make_design(code: str, network: Network, m: int, n_periods: int,
                g: int = 1) -> Design:
    """Build a design by its code.

    Args:
        code: One of `DESIGN_CODES`.
        network: The geometry.
        m: Carryover order the design is built for.
        n_periods: Horizon ``T``.
        g: Routes per zone; used only by CL, SB-P and SB-R.

    Returns:
        The design.

    Raises:
        KeyError: If ``code`` is unknown.
    """
    if code == "CR":
        return CompleteRandomization.build(network, m, n_periods)
    if code == "SB-N":
        return NetworkSwitchback.build(network, m, n_periods)
    zoned = {"CL": ClusterRandomization, "SB-P": PodSwitchback,
             "SB-R": ZoneSwitchback}
    if code not in zoned:
        raise KeyError(f"unknown design {code!r}; expected one of "
                       f"{list(DESIGN_CODES)}")
    return zoned[code].build(network, m, n_periods, g)


__all__ = [
    "DESIGN_CODES",
    "ZONED_CODES",
    "ClusterRandomization",
    "CompleteRandomization",
    "Design",
    "NetworkSwitchback",
    "PodSwitchback",
    "ZoneSwitchback",
    "complete_assignment",
    "make_design",
    "pod_membership",
    "randomization_points",
    "segment_of_day",
    "window_probability",
]
