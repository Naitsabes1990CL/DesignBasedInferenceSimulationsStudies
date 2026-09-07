"""Fail-fast spec validation, and post-build invariants.

Reference: `references/Implementation_Guide.md` §2.5, §3.6.4.

`validate_spec` runs before any RNG is touched -- §2.5 calls it
``_validate`` -- so a contradictory world never reaches a draw.
`check_invariants` runs after the build, once the oracle quantities are
in ``attrs``; §2.5 calls it ``_check_invariants``.

Spec errors raise `ValueError`: the caller wrote a world that cannot
mean anything. Invariant failures raise `AssertionError`: the world was
admissible but the realized population contradicts it, which is a bug or
a seed that has drifted into a corner.
"""

from __future__ import annotations

import warnings

import numpy as np

from .coupling import comonotonic_tau_variance
from .enums import ActionGroup, Family
from .index import ROUTE_PERIOD_MULTIPLIER
from .population import Population
from .specs import CovariateSpec, Geometry, OutcomeSpec, WorldSpec

RATE_POSITIVITY_KAPPA = 4.5
"""Guard width for the affine rate of a RATE_SHIFT world (§3.6.4).

The rate ``gamma = b0 + b2 * X_c + b_period * (t - t_bar)`` must stay
positive across the whole covariate range and every period, which
bounds ``kappa * |b2| * sigma_X + |b_period| * max|t_c| < b0``. The
guide's table quotes ``kappa = 5``, but the world it then ships --
``b0 = 0.125``, ``b2 = -0.0125`` -- realizes ``kappa = 4.78`` and would
fail its own check. 4.5 admits the shipped world with margin and still
leaves the expected number of positivity violations in 1440 rows at
roughly 3e-3. The pathwise margin check in `check_invariants` is the
real guard; this one only catches a spec that cannot work at all.
"""

RATE_MARGIN_FRACTION = 0.2
"""Realized ``gamma`` below this fraction of ``b0`` is worth a warning.

§3.6.4 proposes asserting this. **It cannot be an assertion**, and the
measurement says why: over 2000 seeds of world Ea the realized
``min(gamma) / b0`` has a long left tail -- median 0.41, 1st percentile
0.18, minimum 0.0043 -- because ``max|X_c|`` over 1440 draws
occasionally reaches 4.76 sigma against a positivity limit of 4.78.

No threshold both warns early and avoids false alarms: 0.20 fires on
1.7% of seeds, and even 0.05 fires on 0.15%. A build-time assertion
that kills a valid population once every few hundred seeds would be
disabled by whoever first hits it mid-batch, which is worse than not
having it.

So positivity is asserted -- that is the real constraint, and it holds
in every seed measured -- while the margin is recorded on the
population as ``rate_margin`` and warned about here.
"""

S2_TAU_TOLERANCE = 1e-9
"""Slack on the pathwise floor ``S^2_tau >= S^2_tau_min`` (§2.5)."""


def validate_spec(spec: WorldSpec) -> None:
    """Check a world spec. Raises before any RNG is consumed.

    Args:
        spec: The world to check.

    Raises:
        ValueError: On any violated precondition of §2.5.
    """
    _validate_geometry(spec.geometry)
    _validate_covariate(spec.covariate)
    _validate_outcome(spec.outcome, spec.covariate,
                      spec.geometry)
    if not -1.0 <= spec.coupling.rho_c <= 1.0:
        raise ValueError(
            f"rho_c must lie in [-1, 1]; got {spec.coupling.rho_c}"
        )


def _validate_geometry(geometry: Geometry) -> None:
    """Geometry must keep the levels distinct and packable."""
    if geometry.n_markets < 2:
        raise ValueError(
            "n_markets must be >= 2, else market and route collapse to "
            "the same partition and the mismatch contrast compares a "
            f"thing with itself; got {geometry.n_markets}"
        )
    if geometry.routes_per_market < 2:
        raise ValueError(
            "routes_per_market must be >= 2, else route and market are "
            f"the same partition; got {geometry.routes_per_market}"
        )
    if geometry.flights_per_route < 1 or geometry.n_periods < 1:
        raise ValueError(
            "flights_per_route and n_periods must both be >= 1"
        )
    if geometry.n_periods >= ROUTE_PERIOD_MULTIPLIER:
        raise ValueError(
            f"n_periods must be < {ROUTE_PERIOD_MULTIPLIER}, else the "
            "route_period key collides"
        )


def _validate_covariate(covariate: CovariateSpec) -> None:
    """Every variance component must be a variance."""
    components = {
        "sigma_market": covariate.sigma_market,
        "sigma_route": covariate.sigma_route,
        "sigma_x": covariate.sigma_x,
    }
    for name, value in components.items():
        if value < 0.0:
            raise ValueError(f"{name} must be >= 0; got {value}")
    if covariate.sigma_X <= 0.0:
        raise ValueError(
            "the covariate has zero variance; every design-effect "
            "prediction in §5 needs a positive ICC"
        )


def _validate_outcome(
    outcome: OutcomeSpec,
    covariate: CovariateSpec,
    geometry: Geometry,
) -> None:
    """Family, action and dispersion must agree with each other."""
    if outcome.sigma_tau_market < 0.0:
        raise ValueError(
            f"sigma_tau_market must be >= 0; got "
            f"{outcome.sigma_tau_market}"
        )
    _validate_dispersion(outcome)
    if (outcome.action is ActionGroup.TRANSLATION
            and outcome.family is not Family.GAUSSIAN):
        raise ValueError(
            "TRANSLATION requires GAUSSIAN: a positive-support family "
            "under an additive-mean action can produce mu < 0; got "
            f"{outcome.family.value}"
        )
    if outcome.family is Family.GAUSSIAN and outcome.sigma_eps <= 0.0:
        raise ValueError(
            f"sigma_eps must be > 0 for GAUSSIAN; got "
            f"{outcome.sigma_eps}"
        )
    if outcome.action is ActionGroup.RATE_SHIFT:
        _validate_rate_shift(outcome, covariate, geometry)


def _validate_dispersion(outcome: OutcomeSpec) -> None:
    """Exponential *is* Gamma(1); a different k is a contradiction."""
    if outcome.dispersion <= 0.0:
        raise ValueError(
            f"dispersion must be > 0; got {outcome.dispersion}"
        )
    if (outcome.family is Family.EXPONENTIAL
            and outcome.dispersion != 1.0):
        raise ValueError(
            "EXPONENTIAL is Gamma(1), so dispersion must be 1.0; got "
            f"{outcome.dispersion}"
        )


def _validate_rate_shift(
    outcome: OutcomeSpec,
    covariate: CovariateSpec,
    geometry: Geometry,
) -> None:
    """The D3 positivity constraint on the affine rate (§3.6.4).

    ``b0`` is a budget, and every term that moves the rate spends from
    it. The covariate spends ``kappa * |b2| * sigma_X`` -- stochastic,
    so it is charged at ``kappa`` sigmas. A period trend spends
    ``|b_period| * max|t - t_bar|``, charged at its exact maximum
    because it is deterministic.
    """
    if outcome.family not in (Family.EXPONENTIAL, Family.GAMMA):
        raise ValueError(
            "RATE_SHIFT is only meaningful for EXPONENTIAL or GAMMA; "
            f"got {outcome.family.value}"
        )
    if outcome.b0 <= 0.0:
        raise ValueError(
            f"RATE_SHIFT reads b0 as a rate, so b0 > 0; got "
            f"{outcome.b0}"
        )
    covariate_spend = (RATE_POSITIVITY_KAPPA * abs(outcome.b2)
                       * covariate.sigma_X)
    trend_spend = abs(outcome.b_period) * max_centred_period(geometry)
    if covariate_spend + trend_spend >= outcome.b0:
        raise ValueError(
            f"RATE_SHIFT needs |b2| * kappa * sigma_X + |b_period| * "
            f"max|t_c| < b0 to keep the affine rate positive; got "
            f"{covariate_spend:.6g} + {trend_spend:.6g} = "
            f"{covariate_spend + trend_spend:.6g} against b0 = "
            f"{outcome.b0:.6g} (kappa = {RATE_POSITIVITY_KAPPA})"
        )
    if outcome.b_quad != 0.0:
        raise ValueError(
            "RATE_SHIFT with b_quad != 0 has an unbounded rate; the "
            "positivity bound only covers the linear terms"
        )


def max_centred_period(geometry: Geometry) -> float:
    """Largest ``|t - t_bar|`` the period trend can reach.

    Args:
        geometry: Supplies the period count.

    Returns:
        ``(n_periods - 1) / 2``.
    """
    return (geometry.n_periods - 1) / 2.0


def check_invariants(pop: Population) -> None:
    """Check a built population against §2.5.

    Args:
        pop: A population whose ``attrs`` already hold the oracle
            quantities.

    Raises:
        AssertionError: On any violated invariant.
    """
    outcome = pop.spec.outcome
    _check_arrays(pop)
    if outcome.family is not Family.GAUSSIAN:
        _check_positive(pop.mu0, "mu0")
        _check_positive(pop.mu1, "mu1")
    if outcome.action is ActionGroup.RATE_SHIFT:
        _check_rate_margin(pop)
    _check_tau_floor(pop)


def _check_arrays(pop: Population) -> None:
    """Frozen, finite, and the right length."""
    expected = pop.spec.geometry.n_obs
    for name in ("y0", "y1", "u0"):
        array = getattr(pop, name)
        if array.flags.writeable:
            raise AssertionError(f"{name} is not frozen")
        if len(array) != expected:
            raise AssertionError(
                f"{name} has length {len(array)}, expected {expected}"
            )
        if not np.isfinite(array).all():
            raise AssertionError(f"{name} holds non-finite values")


def _check_positive(values: np.ndarray, name: str) -> None:
    """Positive-support families need a positive mean surface."""
    if not (values > 0.0).all():
        raise AssertionError(
            f"{name} has non-positive entries; min = "
            f"{float(values.min()):.6g}"
        )


def _check_rate_margin(pop: Population) -> None:
    """Warn on a thin rate margin; positivity is asserted elsewhere.

    Args:
        pop: A built RATE_SHIFT population.

    Warns:
        UserWarning: If the realized rate came within
            `RATE_MARGIN_FRACTION` of zero. Not an error -- see the
            constant's docstring for the measurement behind that.
    """
    # Reason: post-D3 the base scale IS the rate, so eta is gamma0.
    margin = float(pop.eta.min()) / pop.spec.outcome.b0
    if margin <= RATE_MARGIN_FRACTION:
        warnings.warn(
            f"thin rate margin: min(gamma) is {margin:.4g} of b0 "
            f"(warning threshold {RATE_MARGIN_FRACTION}). Positivity "
            "still holds; lower |b2| if this recurs.",
            UserWarning,
            stacklevel=3,
        )


def _check_tau_floor(pop: Population) -> None:
    """``S^2_tau`` cannot sit below its own pathwise floor (§1.8)."""
    s2_tau = pop.attrs.get("S2_tau")
    floor = pop.attrs.get("S2_tau_min")
    if s2_tau is None:
        s2_tau = float(np.var(pop.tau, ddof=1))
    if floor is None:
        floor = comonotonic_tau_variance(
            pop.mu0, pop.mu1, pop.spec.outcome, u=pop.u0
        )
    if float(s2_tau) < float(floor) - S2_TAU_TOLERANCE:
        raise AssertionError(
            f"S2_tau = {float(s2_tau):.6g} is below its pathwise floor "
            f"{float(floor):.6g}; was the floor computed with u=None?"
        )
