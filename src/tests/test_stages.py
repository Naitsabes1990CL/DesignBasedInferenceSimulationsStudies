"""Tests for stages 2-5a: covariate, predictor, effects, means.

Covers T8 of `references/Implementation_Guide.md` §2.6 at the
`mean_surfaces` level, and the RNG-neutrality half of T5 -- the part
that can be checked before `WorldBuilder` exists.
"""

import numpy as np
import pytest

from logic.simulation import (
    ActionGroup,
    CovariateSpec,
    Geometry,
    OutcomeSpec,
    build_index,
    center_covariate,
    draw_covariate,
    draw_effects,
    linear_predictor,
    mean_surfaces,
    period_trend,
)

GEO = Geometry()


@pytest.fixture(name="index")
def index_fixture():
    """The default index, shared by every stage test."""
    return build_index(GEO)


def _covariate(index, seed=42, covariate=None):
    """Draw X on a fresh stream, as stage 2 would."""
    rng = np.random.default_rng(seed)
    return draw_covariate(rng, GEO, covariate or CovariateSpec(), index)


def test_covariate_is_constant_within_flight(index):
    """§1.3: X is drawn per flight and broadcast across periods."""
    x = _covariate(index)
    for unit_id in (0, 17, 359):
        rows = index.unit == unit_id
        assert rows.sum() == GEO.n_periods
        assert len(np.unique(x[rows])) == 1


def test_covariate_consumes_three_draws(index):
    """The §1.1 contract: markets, then routes, then flights."""
    spent = np.random.default_rng(42)
    draw_covariate(spent, GEO, CovariateSpec(), index)
    manual = np.random.default_rng(42)
    manual.normal(0.0, 1.0, GEO.n_markets)
    manual.normal(0.0, 0.7, GEO.n_routes)
    manual.normal(0.0, 1.7, GEO.n_units)
    assert spent.standard_normal() == manual.standard_normal()


def test_covariate_variance_decomposition_is_recovered(index):
    """The realized ICCs track `CovariateSpec` (premise of §5)."""
    spec = CovariateSpec()
    x_unit = _covariate(index)[:GEO.n_units]
    route_means = np.array([
        x_unit[index.route_of_unit == r].mean()
        for r in range(GEO.n_routes)
    ])
    icc_route_hat = np.var(route_means) / np.var(x_unit)
    assert icc_route_hat == pytest.approx(spec.icc_route, abs=0.12)
    assert np.std(x_unit) == pytest.approx(spec.sigma_X, rel=0.15)


def test_centring_is_explicit(index):
    """§1.3 item 4: the centre is an argument, not a side effect."""
    x = _covariate(index)
    x_c, center = center_covariate(x)
    assert center == pytest.approx(float(np.mean(x)))
    assert np.mean(x_c) == pytest.approx(0.0, abs=1e-12)
    shifted, used = center_covariate(x, x_center=1.0)
    assert used == 1.0
    assert np.allclose(shifted, x - 1.0)


def test_linear_predictor_is_affine_when_b_quad_is_zero(index):
    """All five Part I worlds: eta = b0 + b2 * X_c, exactly."""
    x_c, _ = center_covariate(_covariate(index))
    outcome = OutcomeSpec(b0=0.5, b2=0.35, b_quad=0.0)
    eta = linear_predictor(x_c, outcome)
    assert np.allclose(eta, 0.5 + 0.35 * x_c, rtol=0.0, atol=0.0)


def test_quadratic_term_cannot_move_the_base_level(index):
    """§1.4: the quadratic is pre-centred, so mean(eta) is unmoved."""
    x_c, _ = center_covariate(_covariate(index))
    flat = OutcomeSpec(b0=0.5, b2=0.0, b_quad=0.0)
    curved = OutcomeSpec(b0=0.5, b2=0.0, b_quad=0.4)
    assert np.mean(linear_predictor(x_c, curved)) == pytest.approx(
        np.mean(linear_predictor(x_c, flat))
    )


def test_effects_are_homogeneous_when_knob_is_off(index):
    """sigma_tau_market = 0 gives theta_i = theta for every row."""
    rng = np.random.default_rng(0)
    theta_i = draw_effects(rng, GEO, OutcomeSpec(theta=0.2), index)
    assert theta_i.shape == (GEO.n_obs,)
    assert np.all(theta_i == 0.2)


def test_zero_knob_consumes_no_rng(index):
    """T5. The `if ... else np.zeros(...)` branch is load-bearing.

    Turning the knob off must leave the stream where it was, or Y(0)
    would change for reasons having nothing to do with the effect.
    """
    rng = np.random.default_rng(7)
    draw_effects(rng, GEO, OutcomeSpec(sigma_tau_market=0.0), index)
    untouched = np.random.default_rng(7)
    assert rng.standard_normal() == untouched.standard_normal()


def test_nonzero_knob_does_consume_rng(index):
    """The mirror of T5: with the knob on, one draw is spent."""
    rng = np.random.default_rng(7)
    theta_i = draw_effects(
        rng, GEO, OutcomeSpec(sigma_tau_market=0.5), index
    )
    expected = np.random.default_rng(7)
    expected.normal(0.0, 0.5, GEO.n_markets)
    assert rng.standard_normal() == expected.standard_normal()
    assert len(np.unique(theta_i)) == GEO.n_markets


def test_effect_heterogeneity_is_constant_within_market(index):
    """delta is a market-level shock, so theta_i is too."""
    rng = np.random.default_rng(3)
    theta_i = draw_effects(
        rng, GEO, OutcomeSpec(sigma_tau_market=0.5), index
    )
    for market_id in (0, 7, 14):
        rows = index.market == market_id
        assert len(np.unique(theta_i[rows])) == 1


def test_mean_surfaces_translation():
    """T8. TRANSLATION: tau_i is constant across units.

    Constant to float rounding, not bitwise: ``(eta + theta) - eta``
    differs from ``theta`` in the last ulp, and the ulp depends on
    ``eta``. So world N's ``S^2_tau`` at ``rho_c = 1`` is ~1e-32 rather
    than a hard zero -- immaterial against the 1e-9 tolerance the §2.5
    invariant uses, but worth stating rather than discovering.
    """
    eta = np.array([-1.0, 0.0, 2.5])
    theta_i = np.full(3, 0.7)
    mu0, mu1 = mean_surfaces(eta, theta_i, ActionGroup.TRANSLATION)
    tau = mu1 - mu0
    assert np.allclose(tau, 0.7, rtol=1e-15)
    assert np.ptp(tau) < 1e-15
    assert np.var(tau, ddof=1) < 1e-30


def test_mean_surfaces_scaling():
    """T8. SCALING: log(mu1/mu0) == theta, exactly."""
    eta = np.array([-1.0, 0.0, 2.5])
    theta_i = np.full(3, 0.2)
    mu0, mu1 = mean_surfaces(eta, theta_i, ActionGroup.SCALING)
    assert np.allclose(np.log(mu1 / mu0), 0.2, rtol=1e-12)
    # Reason: the mean contrast drifts with baseline; that drift is the
    # whole point of the SCALING worlds (§1.6).
    assert len(np.unique(mu1 - mu0)) == 3


def test_mean_surfaces_rate_shift():
    """T8. RATE_SHIFT: 1/mu1 - 1/mu0 == Delta, exactly."""
    gamma = np.array([0.05, 0.125, 0.4])
    theta_i = np.full(3, 0.03)
    mu0, mu1 = mean_surfaces(gamma, theta_i, ActionGroup.RATE_SHIFT)
    assert np.allclose(1.0 / mu1 - 1.0 / mu0, 0.03, rtol=1e-12)
    # Neither the mean nor the log contrast is stable here.
    assert len(np.unique(mu1 - mu0)) == 3
    assert len(np.unique(np.log(mu1 / mu0))) == 3


def test_mean_surfaces_rejects_negative_rate():
    """An affine rate cannot promise positivity; it is checked."""
    eta = np.array([0.1, -0.01])
    with pytest.raises(ValueError, match="strictly positive rate"):
        mean_surfaces(eta, np.zeros(2), ActionGroup.RATE_SHIFT)


def test_period_trend_is_zero_when_off(index):
    """b_period = 0 is the exact-zero default of all five worlds."""
    trend = period_trend(index, OutcomeSpec())
    assert trend.shape == (GEO.n_obs,)
    assert np.all(trend == 0.0)


def test_period_trend_consumes_no_randomness(index):
    """Deterministic by construction: it takes no rng at all.

    That is why adding it leaves every golden fingerprint valid.
    """
    outcome = OutcomeSpec(b_period=0.5)
    first = period_trend(index, outcome)
    second = period_trend(index, outcome)
    assert np.array_equal(first, second)


def test_period_trend_is_constant_within_a_period(index):
    """It is a calendar effect; it cannot vary across units."""
    trend = period_trend(index, OutcomeSpec(b_period=0.5))
    for period_id in range(GEO.n_periods):
        rows = index.period == period_id
        assert len(np.unique(trend[rows])) == 1


def test_period_trend_is_pre_centred(index):
    """Like b_quad, the trend cannot move the base level (§1.4)."""
    x_c, _ = center_covariate(_covariate(index))
    flat = OutcomeSpec(b0=0.5, b2=0.35)
    tilted = OutcomeSpec(b0=0.5, b2=0.35, b_period=0.7)
    eta_flat = linear_predictor(x_c, flat)
    eta_tilted = linear_predictor(
        x_c, tilted, offset=period_trend(index, tilted)
    )
    assert np.mean(eta_tilted) == pytest.approx(np.mean(eta_flat))
    assert np.var(eta_tilted) > np.var(eta_flat)


def test_period_trend_is_linear_in_period(index):
    """Equal steps between consecutive periods, by construction."""
    trend = period_trend(index, OutcomeSpec(b_period=0.5))
    by_period = np.array([
        trend[index.period == t][0] for t in range(GEO.n_periods)
    ])
    assert np.allclose(np.diff(by_period), 0.5)
    assert by_period.mean() == pytest.approx(0.0)
