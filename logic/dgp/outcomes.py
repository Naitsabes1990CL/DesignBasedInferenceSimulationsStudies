"""From an assignment path to outcomes: exposures, carryover, spillover.

Reference: `references/Study_Spec.md` §2-3.

Outcomes are linear in the injected effect ``theta``:

    Y(w; theta) = baseline + H(w) + theta · U(w)

``U`` is the response to one unit of ``theta`` -- direct effect plus
within-route and neighbour spillover, propagated through carryover --
and ``H`` is the flight-level heterogeneity ``η_i``, propagated the same
way. Linearity is what makes effect injection cheap: one assignment
draw serves every ``theta`` on a power curve.

Every function accepts ``w`` with any leading batch axes: ``(N, T)`` or
``(B, N, T)``. Days before day 1 count as untreated.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy.signal import lfilter

from .builder import Population
from .effects import carryover_weights, truncation_factor
from .network import Network
from .specs import CarryoverRegime


@dataclass(frozen=True, eq=False)
class Response:
    """The two treatment-dependent parts of the outcome.

    Attributes:
        effect_unit: ``U(w)``, the response to ``theta = 1``.
        heterogeneity: ``H(w)``, the ``η_i`` part; zeros in world C.
    """

    effect_unit: np.ndarray
    heterogeneity: np.ndarray

    def outcome(self, baseline: np.ndarray, theta: float) -> np.ndarray:
        """``baseline + H + theta · U`` for one effect size."""
        return baseline + self.heterogeneity + theta * self.effect_unit


def spillover_shares(network: Network, w: np.ndarray
                     ) -> tuple[np.ndarray, np.ndarray]:
    """Within-route and neighbour treated shares for every flight-day.

    Args:
        network: The geometry.
        w: Assignment, ``(..., N, T)`` of 0/1.

    Returns:
        ``(s, c)``, both shaped like ``w``: ``s_it`` is the treated
        share of the *other* flights on flight ``i``'s route, and
        ``c_it`` the neighbour-weighted treated share of the routes next
        to it.
    """
    wf = np.asarray(w, dtype=float)
    route = network.route_of_flight
    sizes = network.flights_per_route.astype(float)[:, None]
    route_sum = np.einsum("...nt,rn->...rt", wf, network.incidence)
    others = (route_sum[..., route, :] - wf) / (sizes[route] - 1.0)
    neighbour = np.einsum("rq,...qt->...rt", network.neighbour_weights,
                          route_sum / sizes)
    return others, neighbour[..., route, :]


def propagate(x: np.ndarray, population: Population) -> np.ndarray:
    """Spread a per-day impulse through time, by the world's regime.

    Args:
        x: ``(..., T)`` impulses, e.g. the exposure on each day.
        population: Supplies ``m``, the decay and the regime.

    Returns:
        The carried-over response, same shape as ``x``.
    """
    effects = population.world.effects
    decay = population.decay
    if effects.regime is CarryoverRegime.AUTOREGRESSIVE:
        return lfilter([1.0 - decay], [1.0, -decay], x, axis=-1)
    weights = carryover_weights(effects.m, decay)
    out = weights[0] * x
    for k in range(1, len(weights)):
        out[..., k:] += weights[k] * x[..., :-k]
    return out


def response(population: Population, w: np.ndarray) -> Response:
    """The treatment-dependent parts of the outcome for a path ``w``.

    Args:
        population: The frozen world.
        w: Assignment, ``(..., N, T)``.

    Returns:
        ``U(w)`` and ``H(w)``.
    """
    effects = population.world.effects
    wf = np.asarray(w, dtype=float)
    share, neighbour = spillover_shares(population.network, wf)
    exposure = wf + effects.phi_route * share + effects.phi_nbr * neighbour
    return Response(
        effect_unit=propagate(exposure, population),
        heterogeneity=population.eta[:, None] * propagate(wf, population),
    )


def observed_outcome(population: Population, w: np.ndarray, theta: float
                     ) -> np.ndarray:
    """``Y(w; theta)`` in one call; convenient, not the fast path."""
    return response(population, w).outcome(population.baseline, theta)


def global_effect(population: Population, theta: float) -> float:
    """The estimand ``τ``: everyone treated versus everyone untreated.

    Under FINITE this is the lag-``m`` effect of §3,
    ``theta · (1 + φ_route + φ_nbr)``; ``η`` has mean zero so it drops
    out. Under AUTOREGRESSIVE it is the permanent effect ``τ_∞``, which
    no lag-``m`` contrast can fully see (`visible_effect`).

    Args:
        population: The frozen world.
        theta: Injected direct effect.

    Returns:
        ``τ``.
    """
    effects = population.world.effects
    return theta * (1.0 + effects.phi_route + effects.phi_nbr)


def visible_effect(population: Population, theta: float) -> float:
    """The part of ``τ`` that ``m + 1`` treated days can produce.

    Equal to `global_effect` under FINITE; ``(1 - φ^{m+1}) τ_∞`` under
    AUTOREGRESSIVE, which is Bojinov's m-misspecified estimand (his
    eq. 13) for this linear model, whatever the earlier path.

    Args:
        population: The frozen world.
        theta: Injected direct effect.

    Returns:
        The visible effect.
    """
    factor = truncation_factor(population.world.effects, population.decay)
    return factor * global_effect(population, theta)
