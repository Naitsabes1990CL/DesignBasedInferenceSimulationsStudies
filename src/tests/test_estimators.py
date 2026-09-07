"""Tests for the three estimators and the influence function.

Covers T3.1-T3.5, T3.7-T3.9, T3.11, T3.12 and T3.14 of
`references/Implementation_Guide.md` §3.12. The Monte Carlo studies --
T3.6, T3.10, T3.15, T3.17 -- live in `test_estimators_slow.py`.
"""

import dataclasses

import numpy as np
import pytest
from conftest import TEST_WORLDS, trial_frame

from logic.simulation.assignment import Mechanism
from logic.simulation.enums import Family
from logic.simulation.estimators import EstimatorFit, dim, influence, lin
from logic.simulation.gob import gob
from logic.simulation.rungs import PART1_RUNG, Rung, is_admissible
from logic.simulation.variance import psi_se, sandwich_se

WORLD_FAMILY = {
    key: spec.outcome.family for key, spec in TEST_WORLDS.items()
}


def _fits(key, seed=0, mechanism=None):
    """Every estimator this world admits, on one trial."""
    pop, frame = trial_frame(TEST_WORLDS[key], mechanism, seed)
    family = WORLD_FAMILY[key]
    fits = {"dim": dim(frame), "lin": lin(frame)}
    for rung in PART1_RUNG[key]:
        if is_admissible(rung, family):
            fits[rung.value] = gob(frame, rung, family)
    return pop, frame, fits


@pytest.mark.parametrize("key", sorted(TEST_WORLDS))
def test_imputation_is_full_length(key):
    """T3.5. Predictions exist for every row, in both arms.

    Filling only the observed arm and averaging over n_w is a
    different -- and worse -- estimator (§3.1).
    """
    pop, _, fits = _fits(key)
    for name, fit in fits.items():
        assert fit.mu0_hat.shape == (pop.n_obs,), name
        assert fit.mu1_hat.shape == (pop.n_obs,), name
        assert np.isfinite(fit.mu0_hat).all(), name
        assert np.isfinite(fit.mu1_hat).all(), name


@pytest.mark.parametrize("key", sorted(TEST_WORLDS))
def test_tau_hat_is_the_imputation_average(key):
    """Every estimator computes the same functional."""
    _, _, fits = _fits(key)
    for name, fit in fits.items():
        expected = float(np.mean(fit.mu1_hat - fit.mu0_hat))
        assert fit.tau_hat == pytest.approx(expected, abs=1e-12), name


def test_dim_is_the_arm_mean_difference():
    """The simplest mean model: a constant per arm."""
    _, frame, _ = _fits("N")
    fit = dim(frame)
    y = frame["Y_obs"].to_numpy()
    w = frame["W"].to_numpy()
    assert fit.tau_hat == pytest.approx(
        y[w == 1].mean() - y[w == 0].mean()
    )
    assert len(np.unique(fit.mu0_hat)) == 1
    assert len(np.unique(fit.mu1_hat)) == 1


def test_dim_leverage_is_one_over_the_arm_size():
    """The fact the whole HC2 identity rests on (§3.3)."""
    _, frame, _ = _fits("N")
    fit = dim(frame)
    w = frame["W"].to_numpy()
    n_treated, n_control = int((w == 1).sum()), int((w == 0).sum())
    assert np.allclose(fit.leverage[w == 1], 1.0 / n_treated)
    assert np.allclose(fit.leverage[w == 0], 1.0 / n_control)


def test_lin_coefficient_is_the_imputation_average():
    """Centring makes beta[1] the estimate exactly (§3.4)."""
    _, frame, _ = _fits("N")
    fit = lin(frame)
    assert fit.tau_hat == pytest.approx(fit.meta["beta"][1], abs=1e-12)


def test_lin_needs_its_interaction():
    """Freedman's critique targets the model without WX_c.

    Dropping the interaction gives a different estimator -- the one
    Freedman warned about, not the one Lin proved a result for.
    """
    _, frame, _ = _fits("N")
    y = frame["Y_obs"].to_numpy()
    w = frame["W"].to_numpy()
    x_c = frame["X_c"].to_numpy()
    additive = np.column_stack([np.ones(len(y)), w, x_c])
    beta, *_ = np.linalg.lstsq(additive, y, rcond=None)
    assert not np.isclose(beta[1], lin(frame).tau_hat, atol=1e-6)


def test_centring_elsewhere_breaks_the_lin_identity():
    """§3.4: centre on anything else and beta[1] stops being tau_hat.

    It becomes the contrast evaluated at whatever point you centred
    on, silently. Part I centres at the population mean because n/N is
    one; Part III cannot, which is why the centre is explicit.
    """
    _, frame, _ = _fits("N")
    y = frame["Y_obs"].to_numpy()
    w = frame["W"].to_numpy()
    shifted = frame["X_c"].to_numpy() + 2.0
    design = np.column_stack(
        [np.ones(len(y)), w, shifted, w * shifted]
    )
    beta, *_ = np.linalg.lstsq(design, y, rcond=None)
    mu0 = beta[0] + beta[2] * shifted
    mu1 = beta[0] + beta[1] + (beta[2] + beta[3]) * shifted
    imputed = float(np.mean(mu1 - mu0))
    assert imputed == pytest.approx(lin(frame).tau_hat, abs=1e-10)
    assert not np.isclose(beta[1], imputed, atol=1e-6)


def test_psi_sums_to_the_prediction_bias():
    """The identity linking psi to prediction unbiasedness.

    The imputation term cancels by construction, so the whole of
    ``sum(psi_tau)`` is the residual term -- and that term is exactly
    ``n * (bias_1 - bias_0)``. So psi sums to zero **precisely** for a
    prediction-unbiased estimator, and the guide's "not zero in
    general" is really a statement about non-canonical rungs.
    """
    _, frame, _ = _fits("G")
    for fit in (dim(frame), lin(frame),
                gob(frame, Rung.L4, Family.GAMMA),
                gob(frame, Rung.L4C, Family.GAMMA)):
        bias0, bias1 = fit.prediction_bias
        expected = len(frame) * (bias1 - bias0)
        assert float(np.sum(fit.psi_tau)) == pytest.approx(
            expected, abs=1e-6
        ), fit.name


def test_only_the_uncalibrated_rung_has_a_nonzero_psi_sum():
    """The same fact, read as a diagnostic."""
    _, frame, _ = _fits("G")
    unbiased = (dim(frame), lin(frame),
                gob(frame, Rung.L4C, Family.GAMMA))
    for fit in unbiased:
        assert abs(float(np.sum(fit.psi_tau))) < 1e-6, fit.name
    l4 = gob(frame, Rung.L4, Family.GAMMA)
    assert abs(float(np.sum(l4.psi_tau))) > 1.0


def test_psi_se_matches_hc2_for_the_difference_in_means():
    """Relation R2 of §4.8, exactly.

    For DiM the influence-function variance is
    ``(n_w - 1) s_w^2 / n_w^2`` summed over arms, against HC2's
    ``s_w^2 / n_w`` -- so the ratio is a Bessel factor and nothing
    else.
    """
    _, frame, _ = _fits("G")
    fit = dim(frame)
    w = frame["W"].to_numpy()
    n_treated = int((w == 1).sum())
    ratio = psi_se(fit).se / sandwich_se(fit, "HC2").se
    assert ratio == pytest.approx(
        np.sqrt((n_treated - 1) / n_treated), rel=1e-3
    )


@pytest.mark.parametrize("key", sorted(TEST_WORLDS))
def test_gob_has_no_ols_payload(key):
    """T3.8. There is no hat matrix for a GLM imputation."""
    _, frame, _ = _fits(key)
    family = WORLD_FAMILY[key]
    fit = gob(frame, PART1_RUNG[key][0], family)
    assert fit.design is None
    assert fit.resid is None
    assert fit.leverage is None
    assert not fit.is_ols
    with pytest.raises(ValueError, match="no OLS representation"):
        sandwich_se(fit, "HC2")
    assert np.isfinite(psi_se(fit).se)


def test_sandwich_is_available_for_ols_estimators():
    """The mirror of T3.8: DiM and Lin keep the whole menu."""
    _, frame, _ = _fits("N")
    for fit in (dim(frame), lin(frame)):
        assert fit.is_ols
        for kind in ("HC0", "HC1", "HC2", "HC3"):
            assert np.isfinite(sandwich_se(fit, kind).se)


def test_gob_l3_reproduces_the_arm_means():
    """L3 is intercept-only, so its mean model is the arm mean."""
    _, frame, _ = _fits("G")
    fit = gob(frame, Rung.L3, Family.GAMMA)
    y = frame["Y_obs"].to_numpy()
    w = frame["W"].to_numpy()
    assert np.allclose(fit.mu1_hat, y[w == 1].mean())
    assert np.allclose(fit.mu0_hat, y[w == 0].mean())


def test_canonical_rungs_are_prediction_unbiased():
    """T3.7 and T3.14. Canonicity buys PU; calibration buys it back.

    Poisson-log (P) and Gamma-inverse (Ea) are canonical, so the score
    zeroes ``sum(y - mu)`` identically. Gamma-log (G) is not, so L4
    fails -- and that failure is the finding, so the inequality is
    asserted rather than the equality alone.
    """
    _, poisson_frame, _ = _fits("P")
    free = gob(poisson_frame, Rung.L0, Family.POISSON)
    assert free.prediction_bias_gap < 1e-8

    _, rate_frame, _ = _fits("Ea")
    canonical = gob(rate_frame, Rung.L4I, Family.EXPONENTIAL)
    assert canonical.prediction_bias_gap < 1e-6

    _, gamma_frame, _ = _fits("G")
    uncalibrated = gob(gamma_frame, Rung.L4, Family.GAMMA)
    calibrated = gob(gamma_frame, Rung.L4C, Family.GAMMA)
    assert uncalibrated.prediction_bias_gap > 1e-3
    assert calibrated.prediction_bias_gap < 1e-9


def test_calibration_keeps_means_positive():
    """Multiplicative, so the heavy-tailed worlds stay well defined."""
    for key in ("G", "Em", "Ea"):
        _, frame, _ = _fits(key)
        fit = gob(frame, Rung.L4C, WORLD_FAMILY[key])
        assert (fit.mu0_hat > 0).all()
        assert (fit.mu1_hat > 0).all()


def test_gob_runs_in_both_exponential_worlds():
    """T3.9. The C1 regression: Em and Ea must not silently vanish."""
    for key in ("Em", "Ea"):
        _, frame, _ = _fits(key)
        for rung in PART1_RUNG[key]:
            fit = gob(frame, rung, Family.EXPONENTIAL)
            assert np.isfinite(fit.tau_hat), (key, rung)


def test_inadmissible_rung_is_refused():
    """A rung with no admissible world must raise, not return."""
    _, frame, _ = _fits("N")
    with pytest.raises(ValueError, match="not admissible"):
        gob(frame, Rung.L4, Family.GAUSSIAN)


def test_psi_se_row_clusters_match_the_unclustered_form():
    """T3.11 / companion fixed point 3.

    D1 and row-level D2 are the same sum; the ratio is the small-G
    patch, ``sqrt(n / (n - 1))``.
    """
    _, frame, _ = _fits("G")
    fit = dim(frame)
    unclustered = psi_se(fit).se
    by_row = psi_se(fit, frame["row"].to_numpy(), "row").se
    n_obs = len(frame)
    assert by_row / unclustered == pytest.approx(
        np.sqrt(n_obs / (n_obs - 1)), rel=1e-12
    )


def test_psi_se_bincount_matches_a_naive_grouping():
    """T3.11. The fast path and the obvious path agree exactly."""
    _, frame, _ = _fits("G", seed=4)
    fit = dim(frame)
    clusters = frame["route"].to_numpy()
    fast = psi_se(fit, clusters, "route").se

    psi = fit.psi_tau
    sums = np.array([psi[clusters == g].sum()
                     for g in np.unique(clusters)])
    n_groups, n_obs = len(sums), len(psi)
    naive = np.sqrt(
        n_groups / (n_groups - 1) * np.sum(sums ** 2) / n_obs ** 2
    )
    assert fast == pytest.approx(naive, rel=1e-14)


def test_coarser_clustering_prices_more_here():
    """D2 at a coarser level sums more psi before squaring."""
    _, frame, _ = _fits("G", seed=1,
                        mechanism=Mechanism.CLUSTER_FULL)
    fit = dim(frame)
    levels = ["row", "unit", "route_period", "route", "market"]
    ses = [psi_se(fit, frame[level].to_numpy(), level).se
           for level in levels]
    assert ses[0] < ses[3]
    assert all(np.isfinite(ses))


def test_theta_hat_does_not_exist():
    """T3.12, enforced by absence rather than by convention.

    The log contrast is NaN in world N and meaningless in Ea. A field
    that must never be read is better not to exist.
    """
    fields = {f.name for f in dataclasses.fields(EstimatorFit)}
    assert "theta_hat" not in fields


def test_influence_is_pure():
    """`influence` reads its arguments and nothing else."""
    rng = np.random.default_rng(0)
    y, w = rng.normal(size=100), (rng.random(100) < 0.5).astype(float)
    mu0, mu1 = np.zeros(100), np.ones(100)
    first = influence(y, w, mu0, mu1)
    second = influence(y, w, mu0, mu1)
    assert np.array_equal(first[0], second[0])
    assert np.array_equal(first[1], second[1])
