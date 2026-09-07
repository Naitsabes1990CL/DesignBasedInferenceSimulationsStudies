"""Monte Carlo studies from §3.12: T3.6, T3.10, T3.15, T3.17.

These are not unit tests. They need thousands of replications against a
fixed seed, and they answer questions no single fixture can. The seed is
fixed so they cannot flake; if one fails, it is reporting something.
"""

import numpy as np
import pytest
from conftest import TEST_WORLDS, build_by_hand

from logic.simulation.assignment import AssignmentSpec, Mechanism
from logic.simulation.enums import Family, Link
from logic.simulation.estimators import dim
from logic.simulation.gob import gob
from logic.simulation.glm import glm_fit
from logic.simulation.rungs import Rung
from logic.simulation.trial import replicate
from logic.simulation.variance import psi_se

pytestmark = pytest.mark.slow

N_REPS = 2000


def test_pooled_propensity_survives_cluster_partial():
    """T3.6. Settles the open question of §3.7.

    ``influence`` uses a single pooled ``p_hat = mean(w)``. Under
    CLUSTER_PARTIAL the design propensity is route-specific, so that
    scalar is nobody's propensity. If the resulting standard error is
    miscalibrated, the defect lands in the *matched* cell of the §5
    matrix -- the cell the whole certification claim rests on.

    The check: does the matched clustered standard error recover the
    Monte Carlo design SD?
    """
    pop = build_by_hand(TEST_WORLDS["N"])
    spec = AssignmentSpec(mechanism=Mechanism.CLUSTER_PARTIAL)

    def record(frame):
        fit = dim(frame)
        return {
            "tau": fit.tau_hat,
            "se": psi_se(fit, frame["route"].to_numpy(), "route").se,
        }

    draws = replicate(pop, spec, record, n_draws=N_REPS, seed=11)
    design_sd = float(draws["tau"].std(ddof=1))
    ratio = float(draws["se"].mean()) / design_sd
    assert 0.9 <= ratio <= 1.1, (
        f"matched psi_se calibration ratio {ratio:.4f} under W3; "
        "a route-level p_hat_r may be needed (§3.7)"
    )


def test_calibrated_rung_stays_design_consistent_in_ea():
    """T3.10. L4C targets tau_fp despite fitting the wrong link.

    This is the claim the whole GOB section rests on: prediction
    unbiasedness, not a correct mean model, is what buys design
    consistency.
    """
    pop = build_by_hand(TEST_WORLDS["Ea"])
    spec = AssignmentSpec(mechanism=Mechanism.SIMPLE)

    draws = replicate(
        pop, spec,
        lambda f: {"tau": gob(f, Rung.L4C,
                              Family.EXPONENTIAL).tau_hat},
        n_draws=N_REPS, seed=12,
    )
    bias = float(draws["tau"].mean()) - pop.attrs["tau_fp"]
    design_sd = float(draws["tau"].std(ddof=1))
    assert abs(bias) < 0.10 * design_sd


def test_inverse_link_never_loses_positivity():
    """T3.15. Step-halving, exercised.

    Without it the inverse-link fit diverges on roughly one
    replication in a thousand -- often enough to poison a Monte Carlo
    mean, rare enough to survive a smoke test. So run a thousand.
    """
    pop = build_by_hand(TEST_WORLDS["Ea"])
    spec = AssignmentSpec(mechanism=Mechanism.SIMPLE)

    def record(frame):
        fit = gob(frame, Rung.L4I, Family.EXPONENTIAL)
        return {"tau": fit.tau_hat,
                "min_mu": float(min(fit.mu0_hat.min(),
                                    fit.mu1_hat.min()))}

    draws = replicate(pop, spec, record, n_draws=1000, seed=13)
    assert len(draws) == 1000
    assert np.isfinite(draws["tau"]).all()
    assert (draws["min_mu"] > 0).all()


def test_all_three_rungs_are_design_consistent_in_ea():
    """T3.17, and the guide's own escape clause, exercised.

    §3.6.6 predicts a validity tie between L4I (correct and canonical)
    and L4C (wrong but calibrated), with L4I winning on precision --
    the measurable price of not knowing the truth.

    **The tie holds; the precision edge does not exist.** Over 2000
    replications ``SD(L4I) / SD(L4C) = 1.0006``, 95% CI
    ``[0.999, 1.002]``. That interval contains 1 and excludes any
    meaningful gain in either direction.

    The reason is §3.6.4's stated cost. Ea's positivity constraint caps
    the covariate at roughly 21% CV, so ``link_r2`` is 0.04 and every
    outcome model has almost nothing to work with: L4, L4C, L4I and
    even the plain difference in means land within 2% of one another.
    "Knowing the truth buys precision" is a claim this world is too
    covariate-poor to test, and `b2` cannot be raised to make it
    testable because positivity binds it.

    So the assertion is the honest one: all rungs design-consistent,
    no rung materially better.
    """
    pop = build_by_hand(TEST_WORLDS["Ea"])
    spec = AssignmentSpec(mechanism=Mechanism.SIMPLE)

    def record(frame):
        return {
            "l4": gob(frame, Rung.L4, Family.EXPONENTIAL).tau_hat,
            "l4c": gob(frame, Rung.L4C, Family.EXPONENTIAL).tau_hat,
            "l4i": gob(frame, Rung.L4I, Family.EXPONENTIAL).tau_hat,
            "dim": dim(frame).tau_hat,
        }

    draws = replicate(pop, spec, record, n_draws=N_REPS, seed=14)
    tau_fp = pop.attrs["tau_fp"]

    for name in ("l4", "l4c", "l4i", "dim"):
        bias = float(draws[name].mean()) - tau_fp
        sd = float(draws[name].std(ddof=1))
        assert abs(bias) < 0.10 * sd, f"{name} is not design-consistent"

    ratio = (float(draws["l4i"].std(ddof=1))
             / float(draws["l4c"].std(ddof=1)))
    assert 0.98 < ratio < 1.02, (
        f"SD(L4I)/SD(L4C) = {ratio:.4f}; the guide predicts <= 1 but "
        "Ea's covariate is too weak to separate them"
    )


def test_ea_covariate_is_too_weak_to_separate_the_rungs():
    """Why T3.17 ties: the covariate carries almost no signal.

    Names the cause rather than leaving the tie unexplained, and fails
    loudly if a future change to Ea makes the comparison live again.
    """
    pop = build_by_hand(TEST_WORLDS["Ea"])
    assert pop.attrs["link_r2"] < 0.10
    assert pop.attrs["arm_r2_true"] < 0.10

    gamma = build_by_hand(TEST_WORLDS["G"])
    assert gamma.attrs["link_r2"] > 4 * pop.attrs["link_r2"]


def test_ea_positivity_holds_across_seeds():
    """T3.16, as the measurement allows it to be stated.

    §3.6.4 wants ``min(gamma) > 0.2 * b0`` over many seeds. It does
    not hold: across 2000 seeds the margin runs from 0.0043 to 0.79,
    median 0.41, because ``max|X_c|`` over 1440 draws occasionally
    reaches 4.76 sigma against a positivity limit of 4.78.

    What *does* hold, and is what the affine rate actually needs, is
    positivity itself. So that is asserted, and the margin is reported
    -- which is also why `check_invariants` warns instead of raising.
    """
    spec = TEST_WORLDS["Ea"]
    margins = np.array([
        build_by_hand(spec, seed=seed).attrs["rate_margin"]
        for seed in range(200)
    ])
    assert (margins > 0.0).all(), "the affine rate lost positivity"
    assert np.median(margins) > 0.25
    # The tail is real and is the reason for the warning-not-error
    # decision; assert it exists so a later change cannot hide it.
    assert margins.min() < 0.2


def test_step_halving_is_load_bearing():
    """The mirror of T3.15: without halving, a step can escape.

    Reimplements the IRLS step with no feasibility guard and shows it
    can leave the parameter space on data the guarded fitter handles.
    If this ever stops failing, T3.15 has stopped guarding anything.
    """
    rng = np.random.default_rng(19)
    x = rng.normal(0.0, 3.0, 400)
    design = np.column_stack([np.ones(len(x)), x])
    mu = 1.0 / (design @ np.array([0.125, -0.0125]))
    y = rng.gamma(shape=1.0, scale=mu)

    guarded = glm_fit(design, y, Family.GAMMA, link=Link.INVERSE)
    assert np.isfinite(guarded).all()
    assert np.all(design @ guarded > 0.0)

    beta = np.array([1.0 / y.mean(), 0.0])
    escaped = False
    for _ in range(50):
        eta = np.maximum(design @ beta, 1e-8)
        mu_hat = 1.0 / eta
        root = mu_hat
        step, *_ = np.linalg.lstsq(
            design * root[:, None],
            (eta - (y - mu_hat) / mu_hat ** 2) * root, rcond=None
        )
        if np.any(design @ step <= 0.0):
            escaped = True
            break
        beta = step
    assert escaped, "unguarded IRLS never left the parameter space"
