"""Tests for §2.5: fail-fast spec checks and post-build invariants.

Covers T11 of `references/Implementation_Guide.md` §2.6.
"""

import numpy as np
import pytest
from conftest import TEST_WORLDS

from logic.simulation import (
    ActionGroup,
    CovariateSpec,
    Family,
    Geometry,
    OutcomeSpec,
    WorldSpec,
)
from logic.simulation.population import Population
from logic.simulation.validation import (
    RATE_MARGIN_FRACTION,
    RATE_POSITIVITY_KAPPA,
    check_invariants,
    max_centred_period,
    validate_spec,
)


@pytest.mark.parametrize("key", sorted(TEST_WORLDS))
def test_shipped_worlds_validate(key):
    """Every world must pass its own checks. Ea is the sharp one."""
    validate_spec(TEST_WORLDS[key])


@pytest.mark.parametrize("key", sorted(TEST_WORLDS))
def test_shipped_worlds_satisfy_invariants(key, make_population):
    """And every realized population must too."""
    check_invariants(make_population(TEST_WORLDS[key]))


def _world(**outcome_kw) -> WorldSpec:
    """A world differing from N only in its outcome spec."""
    return WorldSpec("T", "test", outcome=OutcomeSpec(**outcome_kw))


def test_single_market_is_rejected():
    """T11. market and route would be the same partition."""
    spec = WorldSpec("T", "test", geometry=Geometry(n_markets=1))
    with pytest.raises(ValueError, match="n_markets must be >= 2"):
        validate_spec(spec)


def test_single_route_per_market_is_rejected():
    """T11. The mismatch contrast would compare a thing with itself."""
    spec = WorldSpec("T", "test",
                     geometry=Geometry(routes_per_market=1))
    with pytest.raises(ValueError, match="routes_per_market"):
        validate_spec(spec)


def test_period_stride_collision_is_rejected():
    """route_period packing bounds n_periods."""
    spec = WorldSpec("T", "test", geometry=Geometry(n_periods=1000))
    with pytest.raises(ValueError, match="route_period key collides"):
        validate_spec(spec)


def test_rho_c_out_of_range_is_rejected():
    """The dial is a correlation."""
    spec = TEST_WORLDS["N"].with_(coupling__rho_c=1.5)
    with pytest.raises(ValueError, match=r"\[-1, 1\]"):
        validate_spec(spec)


def test_flat_covariate_is_rejected():
    """Positive ICC is a premise of every §5 prediction."""
    spec = WorldSpec("T", "test",
                     covariate=CovariateSpec(sigma_market=0.0,
                                             sigma_route=0.0,
                                             sigma_x=0.0))
    with pytest.raises(ValueError, match="zero variance"):
        validate_spec(spec)


def test_translation_outside_gaussian_is_rejected():
    """An additive-mean action on positive support can give mu < 0."""
    spec = _world(family=Family.GAMMA,
                  action=ActionGroup.TRANSLATION)
    with pytest.raises(ValueError, match="TRANSLATION requires"):
        validate_spec(spec)


def test_exponential_with_wrong_dispersion_is_rejected():
    """Exponential *is* Gamma(1); another k is a silent contradiction."""
    spec = _world(family=Family.EXPONENTIAL,
                  action=ActionGroup.SCALING, dispersion=2.0)
    with pytest.raises(ValueError, match="Gamma\\(1\\)"):
        validate_spec(spec)


def test_non_positive_dispersion_is_rejected():
    """A shape parameter is positive."""
    spec = _world(family=Family.GAMMA, action=ActionGroup.SCALING,
                  dispersion=0.0)
    with pytest.raises(ValueError, match="dispersion must be > 0"):
        validate_spec(spec)


def test_gaussian_needs_positive_sigma_eps():
    """A degenerate Gaussian arm is not a world."""
    spec = _world(family=Family.GAUSSIAN,
                  action=ActionGroup.TRANSLATION, sigma_eps=0.0)
    with pytest.raises(ValueError, match="sigma_eps must be > 0"):
        validate_spec(spec)


def test_rate_shift_outside_positive_families_is_rejected():
    """The rate parameterisation is only meaningful there."""
    spec = _world(family=Family.POISSON,
                  action=ActionGroup.RATE_SHIFT, b0=0.125, b2=-0.01)
    with pytest.raises(ValueError, match="RATE_SHIFT is only"):
        validate_spec(spec)


def test_rate_shift_needs_positive_intercept():
    """b0 is read directly as a rate under RATE_SHIFT (§1.9)."""
    spec = _world(family=Family.EXPONENTIAL,
                  action=ActionGroup.RATE_SHIFT, b0=-0.125,
                  b2=-0.0125, dispersion=1.0)
    with pytest.raises(ValueError, match="b0 > 0"):
        validate_spec(spec)


def test_rate_shift_bounds_b2():
    """D3's positivity constraint, §3.6.4."""
    spec = _world(family=Family.EXPONENTIAL,
                  action=ActionGroup.RATE_SHIFT, b0=0.125, b2=-0.35,
                  dispersion=1.0)
    with pytest.raises(ValueError, match=r"RATE_SHIFT needs \|b2\|"):
        validate_spec(spec)


def test_shipped_rate_world_sits_inside_the_bound():
    """The guide quotes kappa = 5 but ships kappa = 4.78.

    The constant here is 4.5 so the shipped world validates; this test
    pins both facts, so a later edit to either cannot pass unnoticed.
    """
    outcome = TEST_WORLDS["Ea"].outcome
    sigma_x = TEST_WORLDS["Ea"].covariate.sigma_X
    realized_kappa = outcome.b0 / (abs(outcome.b2) * sigma_x)
    assert realized_kappa == pytest.approx(4.78, abs=0.01)
    assert RATE_POSITIVITY_KAPPA < realized_kappa
    assert abs(outcome.b2) < outcome.b0 / (5.0 * sigma_x) * 1.05


def test_thin_rate_margin_warns_rather_than_raising(rate_pop):
    """§3.6.4 proposes an assertion; the measurement forbids one.

    Over 2000 seeds of Ea the realized ``min(gamma)/b0`` has a long
    left tail reaching 0.004, so any useful threshold fires on valid
    populations -- 1.7% of seeds at 0.20, still 0.15% at 0.05. A
    build-time crash at that rate would be disabled by whoever hit it
    mid-batch. Positivity is asserted; the margin warns.
    """
    eta = np.array(rate_pop.eta, copy=True)
    eta[0] = RATE_MARGIN_FRACTION * rate_pop.spec.outcome.b0 * 0.5
    thin = _replace_eta(rate_pop, eta)
    with pytest.warns(UserWarning, match="thin rate margin"):
        check_invariants(thin)


def test_a_non_positive_rate_still_raises(rate_pop):
    """The constraint that is real is still enforced."""
    eta = np.array(rate_pop.eta, copy=True)
    eta[0] = 1e-9
    with pytest.raises(ValueError, match="strictly positive rate"):
        _replace_eta(rate_pop, -eta)


def test_non_positive_mean_surface_is_caught(rate_pop):
    """Positivity is asserted at build time, not assumed."""
    mu0 = np.array(rate_pop.mu0, copy=True)
    mu0[0] = -1.0
    doctored = _replace(rate_pop, mu0=mu0)
    with pytest.raises(AssertionError, match="mu0 has non-positive"):
        check_invariants(doctored)


def test_unfrozen_array_is_caught(gaussian_pop):
    """A population whose arrays can be written is not frozen."""
    y0 = np.array(gaussian_pop.y0, copy=True)
    doctored = _replace(gaussian_pop, y0=y0)
    y0.flags.writeable = True
    with pytest.raises(AssertionError, match="y0 is not frozen"):
        check_invariants(doctored)


def test_floor_above_realized_variance_is_caught(gaussian_pop):
    """The §1.8 trap: an average-case floor asserted pathwise."""
    gaussian_pop.attrs["S2_tau_min"] = (
        float(gaussian_pop.attrs["S2_tau"]) + 1.0
    )
    with pytest.raises(AssertionError, match="below its pathwise"):
        check_invariants(gaussian_pop)


def _replace(pop: Population, **kw) -> Population:
    """Rebuild a population with some arrays swapped out."""
    fields = {
        "spec": pop.spec, "index": pop.index, "x": pop.x,
        "x_c": pop.x_c, "x_center": pop.x_center, "eta": pop.eta,
        "theta_i": pop.theta_i, "mu0": pop.mu0, "mu1": pop.mu1,
        "u0": pop.u0, "y0": pop.y0, "y1": pop.y1,
        "attrs": dict(pop.attrs),
    }
    fields.update(kw)
    return Population(**fields)


def _replace_eta(pop: Population, eta: np.ndarray) -> Population:
    """Swap eta and the mean surfaces it implies."""
    action = pop.spec.outcome.action
    mu0 = action.to_mean(eta)
    mu1 = action.to_mean(action.act(eta, pop.theta_i))
    return _replace(pop, eta=eta, mu0=mu0, mu1=mu1)


def test_period_trend_shares_the_rate_budget():
    """§3.6.4, extended: b0 is a budget and the trend spends from it.

    Ea's covariate already spends 0.1177 of its 0.125, so the trend it
    can carry is bounded by 0.00485 -- effectively nothing. That is a
    real consequence of the affine rate, not a tuning choice, and the
    switchback demonstration therefore cannot run in Ea.
    """
    spec = TEST_WORLDS["Ea"]
    headroom = (spec.outcome.b0
                - RATE_POSITIVITY_KAPPA * abs(spec.outcome.b2)
                * spec.covariate.sigma_X)
    limit = headroom / max_centred_period(spec.geometry)
    assert limit == pytest.approx(0.00485, abs=1e-5)

    validate_spec(spec.with_(outcome__b_period=limit * 0.9))
    with pytest.raises(ValueError, match=r"RATE_SHIFT needs \|b2\|"):
        validate_spec(spec.with_(outcome__b_period=limit * 1.1))


def test_other_worlds_carry_a_trend_freely():
    """Only RATE_SHIFT has a positivity budget to protect."""
    for key in ("N", "P", "G"):
        validate_spec(TEST_WORLDS[key].with_(outcome__b_period=0.6))
