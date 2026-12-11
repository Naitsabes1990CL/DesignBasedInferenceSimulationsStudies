"""How treatment acts: carryover weights and effect heterogeneity.

Reference: `references/Study_Spec.md` §2.

The direct effect of sustained treatment is ``theta`` (injected later).
Under the FINITE regime it is spread over the current day and ``m``
lags with weights ``ω_k ∝ φ^k`` that sum to one. Under the
AUTOREGRESSIVE regime the weights are ``(1 - φ) φ^k`` for every
``k >= 0``: the effect never ends, but the permanent effect is still
``theta``.
"""

from __future__ import annotations

import numpy as np

from .specs import CarryoverRegime, EffectSpec, NoiseSpec

FALLBACK_DECAY = 0.5
"""Carryover decay used when neither the spec nor ``ρ_ε1`` sets one."""


def resolve_decay(effects: EffectSpec, noise: NoiseSpec) -> float:
    """The decay ``φ`` actually used by a world.

    Args:
        effects: The effect spec; an explicit ``decay`` wins.
        noise: Supplies ``ρ_ε1`` when ``decay`` is ``None``.

    Returns:
        ``φ`` in ``[0, 1)``.
    """
    if effects.decay is not None:
        return effects.decay
    rho_1 = noise.rho_eps[0]
    return rho_1 if rho_1 > 0 else FALLBACK_DECAY


def carryover_weights(m: int, decay: float) -> np.ndarray:
    """FINITE-regime weights ``ω_0 .. ω_m``, summing to one.

    Args:
        m: Carryover order.
        decay: Geometric decay ``φ``; zero puts all weight on day 0.

    Returns:
        ``(m + 1,)`` weights.
    """
    raw = decay ** np.arange(m + 1, dtype=float)
    return raw / raw.sum()


def truncation_factor(effects: EffectSpec, decay: float) -> float:
    """Share of the permanent effect visible within ``m + 1`` days.

    One under FINITE. Under AUTOREGRESSIVE it is ``1 - φ^{m+1}``: the
    part of the effect a lag-``m`` contrast can see at all.

    Args:
        effects: The effect spec.
        decay: The resolved ``φ``.

    Returns:
        A factor in ``(0, 1]``.
    """
    if effects.regime is CarryoverRegime.FINITE:
        return 1.0
    return 1.0 - decay ** (effects.m + 1)


def draw_heterogeneity(
    rng: np.random.Generator, n_flights: int, sigma_eta: float,
) -> np.ndarray:
    """Flight-level effect deviations ``η_i`` with mean exactly zero.

    Centring makes the average effect equal ``theta`` exactly, so at
    ``theta = 0`` the weak null holds exactly while the sharp null
    fails whenever ``sigma_eta > 0``.

    Args:
        rng: Source of the draws.
        n_flights: Number of flights.
        sigma_eta: SD of the deviations; zero returns zeros.

    Returns:
        ``(n_flights,)`` deviations.
    """
    eta = rng.normal(0.0, sigma_eta, size=n_flights)
    return eta - eta.mean()
