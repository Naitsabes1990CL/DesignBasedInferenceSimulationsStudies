"""Tests for the oracle quantities of §1.10."""

import numpy as np
import pytest
from conftest import TEST_WORLDS

from logic.simulation import ActionGroup, Family, OutcomeSpec
from logic.simulation.oracle import (
    arm_r2_true,
    design_variance,
    link_noise_variance,
    link_r2,
    oracle_stats,
)

KEYS = {"tau_fp", "S2_0", "S2_1", "S2_tau", "S_tau", "S2_tau_min",
        "corr_Y0_Y1", "icc_x", "icc_x_market", "icc_x_route",
        "link_r2", "link_r2_scale", "arm_r2_true", "rate_margin"}

# Reason: nan by design outside RATE_SHIFT, so it cannot join the
# blanket finiteness check.
OPTIONAL = {"rate_margin"}


@pytest.mark.parametrize("key", sorted(TEST_WORLDS))
def test_oracle_keys_are_complete(key, make_population):
    """Every world reports the whole §1.10 table."""
    pop = make_population(TEST_WORLDS[key])
    assert set(pop.attrs) == KEYS


@pytest.mark.parametrize("key", sorted(TEST_WORLDS))
def test_oracle_values_are_finite(key, make_population):
    """No world produces a nan denominator."""
    pop = make_population(TEST_WORLDS[key])
    numeric = [v for k, v in pop.attrs.items()
               if not isinstance(v, str) and k not in OPTIONAL]
    assert np.isfinite(numeric).all()


@pytest.mark.parametrize("key", sorted(TEST_WORLDS))
def test_tau_fp_is_the_estimand(key, make_population):
    """The estimand is the mean of the derived tau."""
    pop = make_population(TEST_WORLDS[key])
    assert pop.attrs["tau_fp"] == pytest.approx(float(pop.tau.mean()))


@pytest.mark.parametrize("key", sorted(TEST_WORLDS))
def test_pathwise_floor_binds_in_every_world(key, make_population):
    """§2.5's invariant, at the default rho_c = 1."""
    pop = make_population(TEST_WORLDS[key])
    assert pop.attrs["S2_tau"] >= pop.attrs["S2_tau_min"] - 1e-9
    assert pop.attrs["S_tau"] == pytest.approx(
        np.sqrt(pop.attrs["S2_tau"])
    )


def test_gaussian_world_has_no_tau_variance(make_population):
    """§0/D2's anchor: at rho_c = 1 under TRANSLATION, S2_tau = 0.

    Zero to float rounding rather than bitwise -- ``(eta + theta) -
    eta`` differs from ``theta`` in the last ulp -- so this asserts
    against 1e-25, not against 0.0.
    """
    pop = make_population(TEST_WORLDS["N"])
    assert pop.attrs["S2_tau"] < 1e-25
    assert pop.attrs["tau_fp"] == pytest.approx(1.0)


def test_gaussian_world_s2_tau_at_rho_zero(make_population):
    """The other end of the dial: independent arms give 2 sigma_eps^2."""
    spec = TEST_WORLDS["N"].with_(coupling__rho_c=0.0)
    pop = make_population(spec)
    sigma_eps = spec.outcome.sigma_eps
    assert pop.attrs["S2_tau"] == pytest.approx(
        2.0 * sigma_eps ** 2, rel=0.06
    )


def test_scaling_world_has_tau_variance_at_rho_one(make_population):
    """§1.5: link-scale homogeneity is not outcome-scale homogeneity.

    Under SCALING, tau_i = mu_i0 (e^theta - 1) varies with baseline
    even at the comonotonic end of the dial.
    """
    pop = make_population(TEST_WORLDS["G"])
    assert pop.attrs["S2_tau"] > 0.0
    assert pop.attrs["S2_tau"] == pytest.approx(
        pop.attrs["S2_tau_min"], rel=1e-9
    )


def test_corr_y0_y1_is_not_a_readout_of_rho_c(make_population):
    """§1.8's warning, as a test.

    With covariate signal, corr(Y0, Y1) is dominated by the shared mean
    surface and sits high even at rho_c = 0. Reporting it as evidence
    the dial works is the mistake the guide pre-empts; S_tau against
    its floor is the honest readout.
    """
    spec = TEST_WORLDS["P"].with_(coupling__rho_c=0.0)
    pop = make_population(spec)
    comonotonic = make_population(TEST_WORLDS["P"])
    assert pop.attrs["corr_Y0_Y1"] > 0.5
    assert pop.attrs["S2_tau"] > 3.0 * comonotonic.attrs["S2_tau"]


def test_link_r2_of_world_n_is_the_calibrated_value():
    """sigma_eps = 1.0137 is not arbitrary: it sets R2_link = 0.81."""
    outcome = OutcomeSpec(family=Family.GAUSSIAN,
                          action=ActionGroup.TRANSLATION,
                          b2=1.0, sigma_eps=1.0137)
    value = link_r2(outcome, np.sqrt(4.38), mu0=np.zeros(3))
    assert value == pytest.approx(0.81, abs=5e-5)


def test_link_noise_is_exact_where_an_exact_value_exists():
    """Gamma and Exponential under a log link: Var(log Y) = trigamma."""
    gamma = OutcomeSpec(family=Family.GAMMA,
                        action=ActionGroup.SCALING, dispersion=2.0)
    exponential = OutcomeSpec(family=Family.EXPONENTIAL,
                              action=ActionGroup.SCALING,
                              dispersion=1.0)
    mu = np.full(10, 8.0)
    assert link_noise_variance(gamma, mu) == pytest.approx(0.644934)
    assert link_noise_variance(exponential, mu) == pytest.approx(
        np.pi ** 2 / 6.0
    )


def test_link_noise_is_delta_method_where_it_must_be():
    """Poisson has no exact Var(log Y); INVERSE has no exact E[1/Y]."""
    poisson = OutcomeSpec(family=Family.POISSON,
                          action=ActionGroup.SCALING)
    rate = OutcomeSpec(family=Family.EXPONENTIAL,
                       action=ActionGroup.RATE_SHIFT, b0=0.125,
                       b2=-0.0125, dispersion=1.0)
    mu = np.full(10, 10.0)
    assert link_noise_variance(poisson, mu) == pytest.approx(0.1)
    assert link_noise_variance(rate, mu) == pytest.approx(0.01)


def test_link_r2_scale_labels_the_axis(make_population):
    """§1.9: theta = 0.03 in Ea must not share an axis with 0.20."""
    scales = {
        key: make_population(spec).attrs["link_r2_scale"]
        for key, spec in TEST_WORLDS.items()
    }
    assert scales == {"N": "mean", "P": "log", "G": "log",
                      "Em": "log", "Ea": "rate"}


def test_rate_world_covariate_signal_is_weaker(make_population):
    """§3.6.4's stated cost of D3, as a number rather than a claim."""
    rate = make_population(TEST_WORLDS["Ea"])
    gamma = make_population(TEST_WORLDS["G"])
    assert rate.attrs["link_r2"] < gamma.attrs["link_r2"]
    assert rate.attrs["arm_r2_true"] < gamma.attrs["arm_r2_true"]


def test_arm_r2_true_guards_a_flat_surface():
    """§1.10: a flat mean surface reports 0.0, not a noise ratio."""
    y = np.random.default_rng(0).normal(size=500)
    assert arm_r2_true(np.full(500, 3.0), y) == 0.0
    assert arm_r2_true(y, y) == pytest.approx(1.0)


def test_oracle_stats_is_a_pure_function(make_population):
    """Recomputing the table cannot change it."""
    pop = make_population(TEST_WORLDS["G"])
    recomputed = oracle_stats(pop)
    assert set(recomputed) == set(pop.attrs)
    for key, value in recomputed.items():
        stored = pop.attrs[key]
        if isinstance(value, float) and np.isnan(value):
            assert np.isnan(stored), key
        else:
            assert value == stored, key


def test_rate_margin_is_recorded_only_where_it_means_something(
    make_population
):
    """It measures a positivity budget, and only Ea has one."""
    rate = make_population(TEST_WORLDS["Ea"])
    assert 0.0 < rate.attrs["rate_margin"] < 1.0
    assert rate.attrs["rate_margin"] == pytest.approx(
        float(rate.eta.min()) / rate.spec.outcome.b0
    )
    for key in ("N", "P", "G", "Em"):
        assert np.isnan(make_population(TEST_WORLDS[key])
                        .attrs["rate_margin"])


def test_design_variance_matches_the_closed_form(make_population):
    """The ratio is sqrt(1 + (S2_tau/N) / V_true), not an estimate."""
    pop = make_population(TEST_WORLDS["G"].with_(coupling__rho_c=0.0))
    parts = design_variance(pop)
    implied = np.sqrt(
        1.0 + (pop.attrs["S2_tau"] / pop.n_obs) / parts["v_true"]
    )
    assert parts["conservatism"] == pytest.approx(implied)
    assert parts["v_neyman"] > parts["v_true"]


def test_design_variance_is_exact_in_world_n(make_population):
    """§0/D2's anchor: at rho_c = 1 under TRANSLATION there is no gap.

    S2_tau is zero there, so the Neyman variance is not conservative --
    it is the design variance.
    """
    parts = design_variance(make_population(TEST_WORLDS["N"]))
    assert parts["conservatism"] == pytest.approx(1.0, abs=1e-12)
    assert parts["v_neyman"] == pytest.approx(parts["v_true"], rel=1e-12)


@pytest.mark.parametrize("key", sorted(TEST_WORLDS))
def test_conservatism_is_never_below_one(key, make_population):
    """Dropping a subtracted term cannot make the variance smaller."""
    for rho in (0.0, 0.5, 1.0):
        pop = make_population(TEST_WORLDS[key].with_(coupling__rho_c=rho))
        assert design_variance(pop)["conservatism"] >= 1.0


@pytest.mark.parametrize("key", sorted(TEST_WORLDS))
def test_conservatism_falls_as_the_arms_couple(key, make_population):
    """More coupling means less unidentified variance to be wrong about."""
    ratios = [
        design_variance(
            make_population(TEST_WORLDS[key].with_(coupling__rho_c=rho))
        )["conservatism"]
        for rho in (0.0, 0.5, 1.0)
    ]
    assert ratios[0] > ratios[1] > ratios[2]


def test_design_variance_rejects_a_degenerate_split(gaussian_pop):
    """An all-treated design has no control arm to average."""
    for share in (0.0, 1.0, 1.5):
        with pytest.raises(ValueError, match="share_treated"):
            design_variance(gaussian_pop, share_treated=share)


def test_unbalanced_split_costs_precision(gaussian_pop):
    """Balance minimises the Neyman variance when arms are alike."""
    balanced = design_variance(gaussian_pop, share_treated=0.5)
    skewed = design_variance(gaussian_pop, share_treated=0.2)
    assert skewed["v_neyman"] > balanced["v_neyman"]
