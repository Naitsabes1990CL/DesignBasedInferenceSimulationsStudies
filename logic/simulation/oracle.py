"""Oracle quantities: the denominators everything is graded against.

Reference: `references/Implementation_Guide.md` §1.10.

Computed once per population and cached in ``Population.attrs``. None of
these are identified from a single design -- ``S^2_tau`` in particular
never is -- which is exactly why they live here and not in any
estimator.
"""

from __future__ import annotations

import numpy as np
from scipy.special import polygamma

from .coupling import comonotonic_tau_variance
from .enums import ActionGroup, Family
from .population import Population
from .specs import OutcomeSpec


def oracle_stats(pop: Population) -> dict[str, float | str]:
    """Compute the §1.10 table for one population.

    Args:
        pop: A built population.

    Returns:
        The oracle quantities, keyed as in §1.10. ``corr_Y0_Y1`` is a
        **diagnostic only**: whenever the covariate carries signal it is
        dominated by the shared mean surface and sits near 1 regardless
        of ``rho_c``. The honest readout of the dial is ``S_tau``
        against ``S2_tau_min`` (§1.8).
    """
    outcome = pop.spec.outcome
    tau = pop.tau
    s2_tau = float(np.var(tau, ddof=1))
    covariate = pop.spec.covariate
    return {
        "tau_fp": float(np.mean(tau)),
        "S2_0": float(np.var(pop.y0, ddof=1)),
        "S2_1": float(np.var(pop.y1, ddof=1)),
        "S2_tau": s2_tau,
        "S_tau": float(np.sqrt(s2_tau)),
        "S2_tau_min": comonotonic_tau_variance(
            pop.mu0, pop.mu1, outcome, u=pop.u0
        ),
        "corr_Y0_Y1": float(np.corrcoef(pop.y0, pop.y1)[0, 1]),
        "icc_x": covariate.icc_route,
        "icc_x_market": covariate.icc_market,
        "icc_x_route": covariate.icc_route,
        "link_r2": link_r2(outcome, covariate.sigma_X, pop.mu0),
        "link_r2_scale": outcome.action.theta_scale,
        "arm_r2_true": arm_r2_true(pop.mu0, pop.y0),
        "rate_margin": rate_margin(pop),
    }


def design_variance(
    pop: Population, share_treated: float = 0.5
) -> dict[str, float]:
    """Neyman decomposition of the design variance of the DiM.

    Under complete randomization at the **row** level (mechanism W1)::

        V_true   = S2_1/n1 + S2_0/n0 - S2_tau/N
        V_neyman = S2_1/n1 + S2_0/n0

    The feasible estimator targets the second, having dropped the term
    no design identifies, so their ratio is the conservatism the study
    is about: ``sqrt(1 + (S2_tau/N) / V_true)``.

    A clustered or switchback assignment has a different design
    variance -- that is §4-5's subject. These numbers are the
    row-randomization reference point, not a claim about every
    mechanism.

    Args:
        pop: A built population, with oracle quantities in ``attrs``.
        share_treated: Fraction of rows assigned to the treated arm.

    Returns:
        ``v_true``, ``v_neyman``, ``sd_true``, ``sd_neyman`` and
        ``conservatism`` (the ratio of the two SDs).

    Raises:
        ValueError: If ``share_treated`` is outside (0, 1), or if the
            inputs imply a non-positive true variance.
    """
    n_obs = pop.n_obs
    n_treated, n_control = _arm_sizes(n_obs, share_treated)
    attrs = pop.attrs
    v_neyman = (float(attrs["S2_1"]) / n_treated
                + float(attrs["S2_0"]) / n_control)
    v_true = v_neyman - float(attrs["S2_tau"]) / n_obs
    if v_true <= 0.0:
        raise ValueError(
            f"implied V_true = {v_true:.6g} is not positive; the arm "
            "variances and S2_tau are mutually inconsistent"
        )
    return {
        "v_true": v_true,
        "v_neyman": v_neyman,
        "sd_true": float(np.sqrt(v_true)),
        "sd_neyman": float(np.sqrt(v_neyman)),
        "conservatism": float(np.sqrt(v_neyman / v_true)),
    }


def _arm_sizes(n_obs: int, share_treated: float) -> tuple[int, int]:
    """Split the rows between arms.

    Args:
        n_obs: Total rows.
        share_treated: Fraction assigned to treatment.

    Returns:
        ``(n_treated, n_control)``, summing to ``n_obs``.

    Raises:
        ValueError: If either arm would be empty.
    """
    if not 0.0 < share_treated < 1.0:
        raise ValueError(
            f"share_treated must lie in (0, 1); got {share_treated}"
        )
    n_treated = round(n_obs * share_treated)
    if not 0 < n_treated < n_obs:
        raise ValueError(
            f"share_treated = {share_treated} leaves an empty arm at "
            f"n_obs = {n_obs}"
        )
    return n_treated, n_obs - n_treated


def rate_margin(pop: Population) -> float:
    """How close a RATE_SHIFT world came to losing positivity.

    ``min(gamma) / b0``, so 1.0 is a flat rate and 0.0 is a rate that
    touched zero. ``nan`` for the other action groups, which have no
    positivity constraint to measure.

    Recorded rather than asserted: the quantity has a long left tail
    across seeds, and `validation.RATE_MARGIN_FRACTION` explains why
    that makes an assertion unusable.

    Args:
        pop: A built population.

    Returns:
        The margin, or ``nan``.
    """
    if pop.spec.outcome.action is not ActionGroup.RATE_SHIFT:
        return float("nan")
    return float(pop.eta.min()) / pop.spec.outcome.b0


def link_r2(
    outcome: OutcomeSpec, sigma_x: float, mu0: np.ndarray
) -> float:
    """Share of link-scale variance explained by the covariate (§1.4).

    ``b2^2 sigma_X^2 / (b2^2 sigma_X^2 + v_link)``. This is a
    **link-scale** quantity, not an outcome-scale ``R^2``; the scale it
    is measured on is reported alongside it as ``link_r2_scale``.

    Args:
        outcome: Supplies ``b2`` and the family.
        sigma_x: Total SD of the covariate.
        mu0: Control-arm mean surface.

    Returns:
        A value in ``[0, 1]``.
    """
    signal = outcome.b2 ** 2 * sigma_x ** 2
    noise = link_noise_variance(outcome, mu0)
    return float(signal / (signal + noise))


def link_noise_variance(
    outcome: OutcomeSpec, mu0: np.ndarray
) -> float:
    """Residual variance on the link scale.

    Exact where an exact value exists, delta-method where it does not:

    - IDENTITY: ``sigma_eps^2``, exact.
    - LOG, Gamma or Exponential: ``trigamma(k)``, the exact
      ``Var(log Y)``; ``pi^2/6`` at ``k = 1``.
    - LOG, Poisson: ``mean(1/mu)``. ``log Y`` is undefined at ``Y = 0``,
      so no exact value exists; this is the delta-method value.
    - INVERSE: ``mean(1/mu^2)``. ``E[1/Y]`` diverges for an Exponential,
      so again delta-method.

    Because two of the four are approximations, ``link_r2`` is
    comparable across worlds only up to that -- read it as a rough
    signal-to-noise summary, not as a quantity worlds can be ranked on.

    Args:
        outcome: Supplies the family, action and dispersion.
        mu0: Control-arm mean surface.

    Returns:
        The link-scale noise variance.

    Raises:
        NotImplementedError: For families reserved to Part II.
    """
    family = outcome.family
    if family is Family.GAUSSIAN:
        return float(outcome.sigma_eps ** 2)
    if outcome.action is ActionGroup.RATE_SHIFT:
        return float(np.mean(mu0 ** -2.0))
    if family is Family.POISSON:
        return float(np.mean(1.0 / mu0))
    if family in (Family.GAMMA, Family.EXPONENTIAL):
        return float(polygamma(1, outcome.dispersion))
    raise NotImplementedError(
        f"family {family.value!r} is reserved for Part II"
    )


def arm_r2_true(mu: np.ndarray, y: np.ndarray) -> float:
    """Realized ``R^2`` of the true mean surface in one arm.

    Args:
        mu: The arm's mean surface.
        y: The arm's realized outcomes.

    Returns:
        ``Var(mu) / Var(y)``, and ``0.0`` when the surface is flat --
        the guard §1.10 asks for, so a world with no covariate signal
        reports zero rather than a ratio of two noise terms.
    """
    var_mu = float(np.var(mu, ddof=1))
    if var_mu == 0.0:
        return 0.0
    return var_mu / float(np.var(y, ddof=1))
