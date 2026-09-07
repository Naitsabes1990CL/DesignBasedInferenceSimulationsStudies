"""Stages 2-5a: covariate, predictor, effects, mean surfaces.

Reference: `references/Implementation_Guide.md` §1.3-1.6.

Each function is pure in ``(rng, spec)`` and consumes randomness in the
fixed order of §1.1: covariate components first (draws 1-3), then the
effect heterogeneity (draw 4, and only when the knob is on). Reordering
these draws changes ``Y(0)`` without changing any declared parameter,
which is exactly the failure the golden fingerprint of §2.6 exists to
catch.
"""

from __future__ import annotations

import numpy as np

from .enums import ActionGroup
from .index import Index
from .specs import CovariateSpec, Geometry, OutcomeSpec


def draw_covariate(
    rng: np.random.Generator,
    geometry: Geometry,
    covariate: CovariateSpec,
    index: Index,
) -> np.ndarray:
    """Stage 2: draw ``X`` at the flight level, broadcast to rows.

    ``X_i = mu_x + a_m(i) + b_r(i) + eps_i``. Three draws, in this
    order: markets, routes, flights.

    ``X`` is pre-treatment by construction -- it is drawn before ``W``
    exists and never touched by it -- which is what makes Lin
    design-valid without any distributional assumption. It is constant
    within a flight across periods, which is what makes clustering at
    ``unit`` a real coarsening rather than a no-op.

    Args:
        rng: Generator; consumes draws 1-3.
        geometry: Supplies the component counts.
        covariate: Component means and SDs.
        index: Supplies the nesting lookups.

    Returns:
        ``X`` at row level, length ``geometry.n_obs``.
    """
    a_m = rng.normal(0.0, covariate.sigma_market, geometry.n_markets)
    b_r = rng.normal(0.0, covariate.sigma_route, geometry.n_routes)
    e_u = rng.normal(0.0, covariate.sigma_x, geometry.n_units)
    market_of_unit = index.market_of_route[index.route_of_unit]
    x_unit = (covariate.mu_x + a_m[market_of_unit]
              + b_r[index.route_of_unit] + e_u)
    return x_unit[index.unit]


def center_covariate(
    x: np.ndarray, x_center: float | None = None
) -> tuple[np.ndarray, float]:
    """Centre ``X``, returning the centre that was used.

    Centring is a model input, not a convenience (§1.3). At ``n/N = 1``
    the trial mean *is* the population mean, so Part I can centre
    naively; Part III cannot, which is why the centre is an explicit
    argument here rather than an implicit ``x.mean()`` inside
    `linear_predictor`.

    Args:
        x: Covariate at row level.
        x_center: Centre to subtract. ``None`` uses ``mean(x)``.

    Returns:
        ``(x_c, x_center)``.
    """
    center = float(np.mean(x)) if x_center is None else float(x_center)
    return x - center, center


def period_trend(index: Index, outcome: OutcomeSpec) -> np.ndarray:
    """A deterministic linear trend across periods.

    ``b_period * (t - t_bar)``, pre-centred so it cannot move the base
    level. Consumes no randomness, so adding it to a world leaves the
    RNG draw order -- and therefore every golden fingerprint of a world
    with ``b_period = 0`` -- exactly as it was.

    The trend exists for the switchback designs. A period-level
    assignment is collinear with calendar time, so in a world with no
    period effect it confounds with nothing and looks far safer than it
    is (§4.1).

    Args:
        index: Supplies the period of each row.
        outcome: Supplies ``b_period``.

    Returns:
        The trend at row level; all zeros when ``b_period == 0``.
    """
    if outcome.b_period == 0.0:
        return np.zeros(len(index.period))
    periods = index.period.astype(float)
    return outcome.b_period * (periods - periods.mean())


def linear_predictor(
    x_c: np.ndarray,
    outcome: OutcomeSpec,
    offset: np.ndarray | float = 0.0,
) -> np.ndarray:
    """Stage 3: the base-scale predictor. Deterministic given ``X``.

    ``eta = b0 + b2 * X_c + b_quad * (X_c^2 - Var X_c) + offset``. The
    quadratic term is pre-centred so it cannot move the base level;
    ``b_quad`` is zero in all five Part I worlds and exists for Part
    II's rung L2.

    ``eta`` **excludes** the treatment term -- the effect enters at
    stage 5a.

    Args:
        x_c: Centred covariate.
        outcome: Supplies ``b0``, ``b2`` and ``b_quad``.
        offset: Row-level term added to the predictor; `period_trend`
            is what the builder passes. Kept as an argument rather than
            read off the spec so the covariate part stays a pure
            function of ``x_c``.

    Returns:
        ``eta`` at row level.
    """
    quad = x_c ** 2 - float(np.var(x_c))
    return (outcome.b0 + outcome.b2 * x_c + outcome.b_quad * quad
            + offset)


def draw_effects(
    rng: np.random.Generator,
    geometry: Geometry,
    outcome: OutcomeSpec,
    index: Index,
) -> np.ndarray:
    """Stage 4: the per-unit effect ``theta_i = theta + delta_m(i)``.

    The effect is homogeneous on the *base* scale in all five Part I
    worlds. That is not homogeneity on the outcome scale: under a log
    link ``theta_i = theta`` still gives ``tau_i = mu_i0 (e^theta - 1)``,
    which is the whole reason ``S^2_tau > 0`` in P, G, Em and Ea even at
    ``rho_c = 1``.

    Args:
        rng: Generator; consumes draw 4 **only** when
            ``sigma_tau_market > 0``.
        geometry: Supplies the market count.
        outcome: Supplies ``theta`` and ``sigma_tau_market``.
        index: Supplies the market of each row.

    Returns:
        ``theta_i`` at row level.
    """
    # Reason: §1.5. Turning the knob on and off must not shift the RNG
    # stream, or Y(0) would change for reasons having nothing to do
    # with the effect. This branch is load-bearing; test T5 guards it.
    if outcome.sigma_tau_market > 0.0:
        delta_m = rng.normal(
            0.0, outcome.sigma_tau_market, geometry.n_markets
        )
    else:
        delta_m = np.zeros(geometry.n_markets)
    return outcome.theta + delta_m[index.market]


def mean_surfaces(
    eta: np.ndarray, theta_i: np.ndarray, action: ActionGroup
) -> tuple[np.ndarray, np.ndarray]:
    """Stage 5a: the two mean surfaces (§1.6).

    Two lines, post-D3: treatment always adds on ``eta``, so `to_mean`
    is the only place a world differs. If a future world needs a
    non-identity base map, that is the signal it is no longer a GLM --
    and that its GOB will be misspecified by construction.

    Args:
        eta: Base-scale predictor.
        theta_i: Per-unit effect on the base scale.
        action: How treatment acts.

    Returns:
        ``(mu0, mu1)``.
    """
    return action.to_mean(eta), action.to_mean(action.act(eta, theta_i))
