"""Tests for the trial layer: observation and Monte Carlo redrawing.

The sharp prediction of §4.1(d): the difference in means is **exactly**
unbiased under a fixed-``n_1`` mechanism and carries an ``O(1/G)`` Hajek
ratio bias otherwise. A measured bias under SIMPLE, CLUSTER_FULL or
SYMMETRIC_SWITCHBACK is a bug, not a finding.
"""

import numpy as np
import pytest
from conftest import TEST_WORLDS

from logic.simulation.assignment import AssignmentSpec, Mechanism, assign
from logic.simulation.oracle import design_variance
from logic.simulation.trial import (
    assignment_draws,
    difference_in_means,
    observe,
    run_trial,
)

FIXED = (Mechanism.SIMPLE, Mechanism.CLUSTER_FULL,
         Mechanism.SYMMETRIC_SWITCHBACK)
RANDOM_N1 = (Mechanism.CLUSTER_PARTIAL, Mechanism.SWITCHBACK,
             Mechanism.FULL_SWITCHBACK)


@pytest.fixture(name="pop")
def pop_fixture(make_population):
    """World N, the world where everything is exact."""
    return make_population(TEST_WORLDS["N"])


def test_observe_reveals_exactly_one_arm(pop):
    """The switching equation, and the reason inference is needed."""
    w = assign(np.random.default_rng(0),
               AssignmentSpec(mechanism=Mechanism.SIMPLE), pop.index)
    y_obs = observe(pop, w)
    assert np.array_equal(y_obs[w == 1], pop.y1[w == 1])
    assert np.array_equal(y_obs[w == 0], pop.y0[w == 0])
    assert not np.array_equal(y_obs, pop.y0)


def test_observe_rejects_a_malformed_w(pop):
    """A wrong-length or non-binary W is a bug worth catching early."""
    with pytest.raises(ValueError, match="shape"):
        observe(pop, np.zeros(10))
    with pytest.raises(ValueError, match="binary"):
        observe(pop, np.full(pop.n_obs, 2))


def test_difference_in_means_is_nan_on_a_degenerate_arm():
    """An empty arm has no mean; that must not be silently dropped."""
    y = np.arange(10.0)
    assert np.isnan(difference_in_means(y, np.zeros(10, dtype=int)))
    assert np.isnan(difference_in_means(y, np.ones(10, dtype=int)))
    assert difference_in_means(
        y, np.array([1] * 5 + [0] * 5)
    ) == pytest.approx(-5.0)


def test_run_trial_returns_the_treated_count(pop):
    """The count is reported because whether it is fixed matters."""
    rng = np.random.default_rng(1)
    spec = AssignmentSpec(mechanism=Mechanism.SIMPLE)
    tau_hat, n_treated = run_trial(pop, spec, rng)
    assert np.isfinite(tau_hat)
    assert n_treated == pop.n_obs // 2


@pytest.mark.parametrize("mechanism", FIXED)
def test_fixed_n1_mechanisms_are_exactly_unbiased(mechanism, pop):
    """§4.1(d). Bias should sit inside Monte Carlo noise."""
    summary = assignment_draws(
        pop, AssignmentSpec(mechanism=mechanism), n_draws=1500, seed=4
    )
    assert abs(summary.bias_ratio) < 3.0
    assert len(set(summary.n_treated.tolist())) == 1


@pytest.mark.parametrize("mechanism", RANDOM_N1)
def test_random_n1_mechanisms_vary_their_treated_count(mechanism, pop):
    """The Hajek denominator is what moves; the bias follows from it."""
    summary = assignment_draws(
        pop, AssignmentSpec(mechanism=mechanism), n_draws=400, seed=4
    )
    assert summary.n_treated.std() > 0.0


def test_simple_design_sd_matches_the_closed_form(pop):
    """The one mechanism with an analytic answer, checked against it.

    `design_variance` implements the Neyman variance for row-level
    complete randomization. The Monte Carlo SD of the DiM must land on
    it -- if these two disagree, one of them is wrong, and this is the
    only cell where we can tell which.
    """
    summary = assignment_draws(
        pop, AssignmentSpec(mechanism=Mechanism.SIMPLE),
        n_draws=4000, seed=8,
    )
    closed_form = design_variance(pop)["sd_true"]
    assert summary.sd == pytest.approx(closed_form, rel=0.05)


def test_between_cluster_designs_are_less_precise(pop):
    """Assigning whole routes throws away cross-sectional contrast."""
    simple = assignment_draws(
        pop, AssignmentSpec(mechanism=Mechanism.SIMPLE),
        n_draws=800, seed=2,
    )
    for mechanism in (Mechanism.CLUSTER_FULL,
                      Mechanism.CLUSTER_PARTIAL,
                      Mechanism.SWITCHBACK):
        clustered = assignment_draws(
            pop, AssignmentSpec(mechanism=mechanism),
            n_draws=800, seed=2,
        )
        assert clustered.sd > simple.sd


def test_within_unit_designs_are_more_precise_here(pop):
    """The switchbacks beat row randomization -- *in these worlds*.

    Every unit appears in both arms, so the between-unit variance --
    which is most of the outcome variance, since arm_r2_true is 0.78 --
    cancels out of the contrast. That is a real property of a crossed
    design, and it is also conditional on there being no period effect
    to trade against; `test_a_period_trend_wrecks_full_switchback`
    prices the other side of that bargain.
    """
    simple = assignment_draws(
        pop, AssignmentSpec(mechanism=Mechanism.SIMPLE),
        n_draws=800, seed=2,
    )
    for mechanism in (Mechanism.FULL_SWITCHBACK,
                      Mechanism.SYMMETRIC_SWITCHBACK):
        crossed = assignment_draws(
            pop, AssignmentSpec(mechanism=mechanism),
            n_draws=800, seed=2,
        )
        assert crossed.sd < simple.sd


def test_full_switchback_loses_draws_to_degeneracy(pop):
    """G = 4 means 2 of 16 assignments leave an arm empty.

    Those draws are excluded and every other statistic is conditional
    on that exclusion, which is why the count is reported rather than
    swallowed.
    """
    summary = assignment_draws(
        pop, AssignmentSpec(mechanism=Mechanism.FULL_SWITCHBACK),
        n_draws=1200, seed=2,
    )
    assert summary.n_degenerate / 1200 == pytest.approx(2 / 16, abs=0.03)
    for mechanism in (Mechanism.SIMPLE, Mechanism.CLUSTER_FULL,
                      Mechanism.SYMMETRIC_SWITCHBACK):
        assert assignment_draws(
            pop, AssignmentSpec(mechanism=mechanism),
            n_draws=200, seed=2,
        ).n_degenerate == 0


def test_a_period_trend_wrecks_full_switchback(make_population):
    """The switchback bargain, priced.

    A period-level design is collinear with calendar time. Randomizing
    it keeps the estimator **unbiased** -- the coin does not know about
    the trend -- but any single experiment can land on a draw where the
    treated periods are the high-trend ones, and the design SD blows up
    by an order of magnitude. Precision, not bias, is what the
    confounding costs.
    """
    flat = make_population(TEST_WORLDS["N"])
    tilted = make_population(TEST_WORLDS["N"].with_(outcome__b_period=0.6))
    spec = AssignmentSpec(mechanism=Mechanism.FULL_SWITCHBACK)

    on_flat = assignment_draws(flat, spec, n_draws=1200, seed=2)
    on_tilt = assignment_draws(tilted, spec, n_draws=1200, seed=2)
    assert on_tilt.sd > 8.0 * on_flat.sd
    assert abs(on_tilt.bias_ratio) < 3.0


def test_symmetric_switchback_is_immune_to_a_trend(make_population):
    """Balance within the unit is what buys the immunity.

    Each unit is treated in exactly half its periods, and at
    ``phase_share = 0.5`` the two phases contribute equal and opposite
    trend contrasts (-1 and +1 centred period units), so the trend
    cancels in aggregate. Its design SD is untouched by a trend that
    multiplies FULL_SWITCHBACK's by twelve.
    """
    flat = make_population(TEST_WORLDS["N"])
    tilted = make_population(TEST_WORLDS["N"].with_(outcome__b_period=0.6))
    spec = AssignmentSpec(mechanism=Mechanism.SYMMETRIC_SWITCHBACK)

    on_flat = assignment_draws(flat, spec, n_draws=800, seed=5)
    on_tilt = assignment_draws(tilted, spec, n_draws=800, seed=5)
    assert on_tilt.sd == pytest.approx(on_flat.sd, rel=0.05)
    assert abs(on_tilt.bias_ratio) < 3.0


def test_unbalanced_phases_reintroduce_the_trend(make_population):
    """And the immunity is exactly a balance property, not magic.

    Move phase_share off 0.5 and the two phases no longer cancel: the
    aggregate trend contrast is ``1 - 2 * phase_share`` centred period
    units, so the estimator acquires a real bias. At phase_share = 1.0
    there is only one possible assignment left and the design SD is
    zero -- a design with no randomization in it at all.
    """
    tilted = make_population(TEST_WORLDS["N"].with_(outcome__b_period=0.6))
    biases = {}
    for share in (0.5, 0.8, 1.0):
        summary = assignment_draws(
            tilted,
            AssignmentSpec(mechanism=Mechanism.SYMMETRIC_SWITCHBACK,
                           phase_share=share),
            n_draws=600, seed=5,
        )
        biases[share] = summary.bias
    assert abs(biases[0.5]) < 0.01
    assert biases[0.8] == pytest.approx(0.6 * (1 - 2 * 0.8), abs=0.03)
    assert biases[1.0] == pytest.approx(0.6 * (1 - 2 * 1.0), abs=0.03)


def test_estimand_does_not_depend_on_the_mechanism(pop):
    """tau_fp is a property of the population, not of the design."""
    targets = {
        assignment_draws(
            pop, AssignmentSpec(mechanism=mechanism), n_draws=20, seed=1
        ).tau_fp
        for mechanism in Mechanism
    }
    assert len(targets) == 1


def test_draws_are_reproducible(pop):
    """Same seed, same sampling distribution."""
    spec = AssignmentSpec(mechanism=Mechanism.CLUSTER_PARTIAL)
    first = assignment_draws(pop, spec, n_draws=100, seed=3)
    second = assignment_draws(pop, spec, n_draws=100, seed=3)
    assert np.array_equal(first.tau_hat, second.tau_hat)


def test_the_crossed_gain_tracks_the_variance_decomposition(
    make_population
):
    """A crossed design is worth exactly what it cancels.

    Removing between-unit variation helps in proportion to how much of
    the outcome variance that is -- which `arm_r2_true` measures. World
    N (0.78) gains; world Em (0.29) does not, and the full switchback
    is actually *worse* there than randomizing rows. The design's merit
    is a claim about the outcome's variance decomposition, not a
    general property of switchbacks.
    """
    def ratio(key, mechanism):
        pop = make_population(TEST_WORLDS[key])
        crossed = assignment_draws(
            pop, AssignmentSpec(mechanism=mechanism),
            n_draws=600, seed=17,
        ).sd
        simple = assignment_draws(
            pop, AssignmentSpec(mechanism=Mechanism.SIMPLE),
            n_draws=600, seed=17,
        ).sd
        return crossed / simple

    high = make_population(TEST_WORLDS["N"]).attrs["arm_r2_true"]
    low = make_population(TEST_WORLDS["Ea"]).attrs["arm_r2_true"]
    assert high > 0.7 > 0.1 > low

    assert ratio("N", Mechanism.FULL_SWITCHBACK) < 0.8
    assert ratio("Ea", Mechanism.FULL_SWITCHBACK) > 1.0
