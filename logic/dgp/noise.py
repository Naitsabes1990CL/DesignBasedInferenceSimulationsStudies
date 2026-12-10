"""Stationary AR(1,7) noise: day-to-day persistence plus a weekly echo.

Reference: `references/Study_Spec.md` §2.

    x_t = ρ1 · x_{t-1} + ρ7 · x_{t-7} + u_t,     u_t ~ N(0, σ_u²)

The innovation SD ``σ_u`` is scaled so the *stationary* SD equals the
requested one. Changing ``ρ`` then moves only the persistence, never
the noise level, which is what keeps the autocorrelation scenarios
comparable to each other.
"""

from __future__ import annotations

import numpy as np
from scipy.signal import lfilter

_PSI_TERMS = 4000
"""Impulse-response terms used for the stationary moments.

With ``ρ1 + ρ7 <= 0.95`` the weights fall below 1e-12 well before this.
"""


def _ar_denominator(rho: tuple[float, float]) -> np.ndarray:
    """Filter denominator ``1 - ρ1 L - ρ7 L^7`` as coefficients."""
    rho_1, rho_7 = rho
    denominator = np.zeros(8)
    denominator[0] = 1.0
    denominator[1] -= rho_1
    denominator[7] -= rho_7
    return denominator


def impulse_response(rho: tuple[float, float], n_terms: int = _PSI_TERMS
                     ) -> np.ndarray:
    """MA(∞) weights ``ψ_j`` of the AR(1,7) process.

    Args:
        rho: ``(ρ1, ρ7)``.
        n_terms: Number of weights returned.

    Returns:
        ``ψ_0 .. ψ_{n_terms-1}``, with ``ψ_0 = 1``.
    """
    impulse = np.zeros(n_terms)
    impulse[0] = 1.0
    return lfilter([1.0], _ar_denominator(rho), impulse)


def stationary_variance(rho: tuple[float, float]) -> float:
    """Stationary variance per unit innovation variance, ``Σ ψ_j²``."""
    psi = impulse_response(rho)
    return float(psi @ psi)


def autocorrelation(rho: tuple[float, float], lags: np.ndarray
                    ) -> np.ndarray:
    """Theoretical autocorrelation at the given lags.

    Args:
        rho: ``(ρ1, ρ7)``.
        lags: Non-negative integer lags.

    Returns:
        ``corr(x_t, x_{t-h})`` for each lag ``h``.
    """
    psi = impulse_response(rho)
    variance = psi @ psi
    lags = np.atleast_1d(lags)
    return np.array([psi[: len(psi) - h] @ psi[h:] / variance
                     for h in lags])


def simulate(
    rng: np.random.Generator, n_series: int, n_periods: int,
    rho: tuple[float, float], sd: float, burn_in: int = 70,
) -> np.ndarray:
    """Draw independent stationary AR(1,7) series.

    Args:
        rng: Source of the innovations.
        n_series: Number of independent series (rows).
        n_periods: Days kept per series.
        rho: ``(ρ1, ρ7)``.
        sd: Target stationary standard deviation.
        burn_in: Days simulated and discarded first, so day 1 is
            already close to the stationary distribution.

    Returns:
        ``(n_series, n_periods)`` array.
    """
    sigma_u = sd / np.sqrt(stationary_variance(rho))
    shocks = rng.normal(0.0, sigma_u, size=(n_series, burn_in + n_periods))
    series = lfilter([1.0], _ar_denominator(rho), shocks, axis=-1)
    return series[:, burn_in:]
