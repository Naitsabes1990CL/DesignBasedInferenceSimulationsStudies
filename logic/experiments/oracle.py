"""The truth, and the bias each design should show.

Reference: `references/Study_Spec.md` §3-4.

Because the world is built, the estimand is known exactly
(`logic.dgp.outcomes.global_effect`). Under the FINITE regime the HT
estimator is linear and every design's exposure law is known, so its
*expected* estimate has a closed form too. These predictions are fixed
points F4-F6: the Monte Carlo must reproduce them before any result is
read.

With ``γ̄ = φ_route θ`` (within-route) and ``κ̄ = φ_nbr θ``
(neighbour) spillover, and ``x`` the crossing share of the design's
zones:

| Design | Expected bias |
|---|---|
| CR | ``-(γ̄ + κ̄) · N/(N-1)`` |
| CL(g), SB-P(g) | ``-κ̄ · x · G/(G-1)`` |
| SB-R(g) | ``-κ̄ · x`` |
| SB-N | ``0`` |

CR's route-mates and neighbours are a random half, slightly less likely
to share its arm (``N/(N-1)``). CL's and SB-P's other zones are slightly
more likely to be in the opposite arm or pod (``G/(G-1)``). SB-R's zones
are independent.
"""

from __future__ import annotations

import numpy as np

from ..designs.base import Design
from ..designs.cross_sectional import ClusterRandomization
from ..designs.pods import PodSwitchback
from ..designs.switchback import NetworkSwitchback, ZoneSwitchback
from ..dgp.builder import Population
from ..dgp.outcomes import global_effect, visible_effect
from ..dgp.specs import CarryoverRegime


def truth(population: Population, theta: float) -> dict[str, float]:
    """The estimand and the part of it a lag-``m`` contrast can see.

    Args:
        population: The frozen world.
        theta: Injected direct effect.

    Returns:
        ``{"tau": τ, "tau_visible": visible τ}``.
    """
    return {"tau": global_effect(population, theta),
            "tau_visible": visible_effect(population, theta)}


def predicted_bias(population: Population, design: Design, theta: float
                   ) -> float:
    """Closed-form expected bias of the HT estimate against ``τ``.

    Args:
        population: The frozen world.
        design: The design.
        theta: Injected direct effect.

    Returns:
        The bias, or NaN under the AUTOREGRESSIVE regime, where the
        truncation bias depends on the whole path law.
    """
    effects = population.world.effects
    if effects.regime is CarryoverRegime.AUTOREGRESSIVE:
        return float("nan")
    route, neighbour = effects.phi_route * theta, effects.phi_nbr * theta
    if isinstance(design, NetworkSwitchback):
        return 0.0
    if isinstance(design, (ClusterRandomization, PodSwitchback)):
        zones = design.partition.n_zones
        share = design.partition.crossing_share
        return -neighbour * share * zones / (zones - 1)
    if isinstance(design, ZoneSwitchback):
        return -neighbour * design.partition.crossing_share
    n_flights = design.network.n_flights
    return -(route + neighbour) * n_flights / (n_flights - 1)


def crossing_share(design: Design) -> float:
    """``x`` of a design's zones: 1 for CR, 0 for SB-N."""
    if isinstance(design, NetworkSwitchback):
        return 0.0
    partition = getattr(design, "partition", None)
    return 1.0 if partition is None else float(partition.crossing_share)


def empirical_bias(estimates: np.ndarray, tau: float
                   ) -> tuple[float, float]:
    """Monte Carlo bias and its standard error.

    Args:
        estimates: Estimates across assignments.
        tau: The truth.

    Returns:
        ``(bias, se_of_bias)``.
    """
    return (float(estimates.mean() - tau),
            float(estimates.std(ddof=1) / np.sqrt(len(estimates))))
