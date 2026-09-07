"""Stage 5b: the copula, and the marginals it is pushed through.

Reference: `references/Implementation_Guide.md` §1.7-1.8; companion §2.

``S^2_tau = Var(Y_i(1) - Y_i(0))`` is never identified -- no design
reveals both arms for the same unit -- yet it enters the design variance
as ``-S^2_tau/N``. So the study needs a dial that moves it while holding
both marginals fixed. That is a copula, and this module is it.

The discipline the module exists to enforce: ``tau_i`` is **derived**,
never drawn. Drawing it directly would fix ``S^2_tau`` by fiat and
destroy the dial.
"""

from __future__ import annotations

from typing import NamedTuple

import numpy as np
from scipy import stats
from scipy.special import ndtr, ndtri

from .enums import Family
from .specs import OutcomeSpec, WorldSpec

_U_EPS = 1e-12
"""Clip uniforms off the closed endpoints so ``ppf`` never returns inf.

Matters most for the Exponential and Gamma worlds, whose upper tail is
unbounded (§1.7).
"""


class Outcomes(NamedTuple):
    """The realized potential outcomes and the uniforms behind them.

    Attributes:
        u0: Arm-0 uniforms. Kept because for a discrete family they
            cannot be recovered from ``y0`` -- the Poisson CDF is not
            invertible, so the information is destroyed the moment it
            leaves this module (§1.8).
        u1: Arm-1 uniforms.
        y0: ``Y_i(0)``, read-only.
        y1: ``Y_i(1)``, read-only.
    """

    u0: np.ndarray
    u1: np.ndarray
    y0: np.ndarray
    y1: np.ndarray


def draw_latent_pair(
    rng: np.random.Generator, n: int, rho_c: float
) -> tuple[np.ndarray, np.ndarray]:
    """Draw the correlated latent normal pair (§1.7).

    Uses the Cholesky form, so ``rho_c == 1.0`` gives *exactly*
    ``z1 = z0`` in floating point. Computing ``1.0 * z0 + 0.0 * xi``
    instead would be off by float noise and the pathwise assertion
    ``S^2_tau >= S^2_tau_min`` would fail by rounding.

    Args:
        rng: Generator; consumes draw 5, and draw 6 only when
            ``abs(rho_c) < 1``.
        n: Number of rows. The pair is drawn per *row*, not per unit.
        rho_c: Latent correlation in ``[-1, 1]``.

    Returns:
        ``(z0, z1)``, each of length ``n``.

    Raises:
        ValueError: If ``rho_c`` is outside ``[-1, 1]``.
    """
    if not -1.0 <= rho_c <= 1.0:
        raise ValueError(f"rho_c must lie in [-1, 1]; got {rho_c}")
    z0 = rng.standard_normal(n)
    # Reason: the exact branches also skip draw 6, so the stream
    # position differs at |rho_c| = 1. That is intended -- rho_c is part
    # of the population's identity, not a post-hoc knob (§1.7).
    if rho_c == 1.0:
        return z0, z0.copy()
    if rho_c == -1.0:
        return z0, -z0
    xi = rng.standard_normal(n)
    return z0, rho_c * z0 + np.sqrt(1.0 - rho_c ** 2) * xi


def to_uniform(z: np.ndarray) -> np.ndarray:
    """Push latent normals to uniforms, clipped off the endpoints.

    Args:
        z: Standard normal draws.

    Returns:
        ``Phi(z)`` clipped to ``[_U_EPS, 1 - _U_EPS]``.
    """
    return np.clip(ndtr(z), _U_EPS, 1.0 - _U_EPS)


def inverse_marginal_cdf(
    u: np.ndarray,
    mu: np.ndarray,
    outcome: OutcomeSpec,
    z: np.ndarray | None = None,
) -> np.ndarray:
    """Invert an arm's marginal at its own mean: ``F^-1_mu(u)``.

    Every family is mean-matched to ``mu`` (§1.7).

    Args:
        u: Uniforms in ``(0, 1)``.
        mu: Target mean per row.
        outcome: Supplies the family and its dispersion.
        z: Optional latent normals behind ``u``. The Gaussian branch
            takes them as an analytic shortcut, skipping the
            ``Phi``/``Phi^-1`` round trip; same law, no round-trip
            error. Ignored by every other family.

    Returns:
        Realized outcomes, same shape as ``u``.

    Raises:
        NotImplementedError: For families reserved to Part II.
    """
    mu = np.asarray(mu, dtype=float)
    family = outcome.family
    if family is Family.GAUSSIAN:
        latent = ndtri(u) if z is None else np.asarray(z, dtype=float)
        return mu + outcome.sigma_eps * latent
    if family is Family.POISSON:
        return stats.poisson.ppf(u, mu)
    if family is Family.GAMMA:
        shape = outcome.dispersion
        return stats.gamma.ppf(u, a=shape, scale=mu / shape)
    if family is Family.EXPONENTIAL:
        return stats.gamma.ppf(u, a=1.0, scale=mu)
    raise NotImplementedError(
        f"family {family.value!r} is reserved for Part II"
    )


def draw_outcomes(
    rng: np.random.Generator,
    mu0: np.ndarray,
    mu1: np.ndarray,
    spec: WorldSpec,
) -> Outcomes:
    """Stage 5b: couple the two arms and realize them.

    Args:
        rng: Generator, positioned after stage 4.
        mu0: Control-arm means.
        mu1: Treated-arm means.
        spec: Supplies ``coupling.rho_c`` and the outcome family.

    Returns:
        An `Outcomes` tuple whose arrays are read-only.
    """
    z0, z1 = draw_latent_pair(rng, len(mu0), spec.coupling.rho_c)
    u0, u1 = to_uniform(z0), to_uniform(z1)
    y0 = inverse_marginal_cdf(u0, mu0, spec.outcome, z=z0)
    y1 = inverse_marginal_cdf(u1, mu1, spec.outcome, z=z1)
    outcomes = Outcomes(u0=u0, u1=u1, y0=y0, y1=y1)
    for array in outcomes:
        array.flags.writeable = False
    return outcomes


def comonotonic_tau_variance(
    mu0: np.ndarray,
    mu1: np.ndarray,
    outcome: OutcomeSpec,
    u: np.ndarray | None = None,
    n_grid: int = 256,
) -> float:
    """Lower bound on ``S^2_tau``, attained under comonotonic coupling.

    **Pass ``u``.** With ``u=pop.u0`` this is the *pathwise* floor: the
    variance the realized population would have shown had both arms been
    read at the same uniforms. With ``u=None`` it instead integrates
    over hypothetical redraws and returns an *average-case* value, which
    the realized ``S^2_tau`` can legitimately sit below -- assert
    against that one and you will chase a bug that is not there (§1.8).

    Args:
        mu0: Control-arm means.
        mu1: Treated-arm means.
        outcome: Supplies the family and its dispersion.
        u: Uniforms to evaluate both arms at. ``None`` switches to the
            average-case quadrature.
        n_grid: Quadrature resolution; used only when ``u is None``.

    Returns:
        ``Var(Y(1) - Y(0))`` under the comonotonic coupling.
    """
    if u is not None:
        diff = _comonotonic_diff(u, mu0, mu1, outcome)
        return float(np.var(diff, ddof=1))
    grid = (np.arange(n_grid) + 0.5) / n_grid
    diff = _comonotonic_diff(
        grid[None, :], mu0[:, None], mu1[:, None], outcome
    )
    return float(np.var(diff, ddof=1))


def _comonotonic_diff(
    u: np.ndarray,
    mu0: np.ndarray,
    mu1: np.ndarray,
    outcome: OutcomeSpec,
) -> np.ndarray:
    """``F^-1_mu1(u) - F^-1_mu0(u)``: both arms at the same uniform."""
    z = ndtri(u) if outcome.family is Family.GAUSSIAN else None
    return (inverse_marginal_cdf(u, mu1, outcome, z=z)
            - inverse_marginal_cdf(u, mu0, outcome, z=z))
