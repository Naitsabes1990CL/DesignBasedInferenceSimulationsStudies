"""The four identities of §3.10, across worlds and mechanisms.

Covers T3.1-T3.4. These run before any simulation, because a broken
implementation must not be able to masquerade as a finding.
"""

import numpy as np
import pytest
from conftest import TEST_WORLDS, trial_frame

from logic.simulation.assignment import Mechanism
from logic.simulation.enums import Family
from logic.simulation.estimators import dim, lin
from logic.simulation.fixed_points import (
    TOL_IDENTITY,
    TOL_SANDWICH,
    all_ok,
    check_fixed_points,
    neyman_se,
)
from logic.simulation.gob import gob
from logic.simulation.rungs import Rung
from logic.simulation.variance import sandwich_se

MECHANISMS = tuple(Mechanism)


def _frame(key, mechanism=None, seed=0):
    """A trial frame in one world under one mechanism."""
    _, frame = trial_frame(TEST_WORLDS[key], mechanism, seed)
    return frame, TEST_WORLDS[key].outcome.family


@pytest.mark.parametrize("key", sorted(TEST_WORLDS))
def test_f1_intercept_only_gob_is_the_difference_in_means(key):
    """T3.1. L3's mean model is the arm mean, so it must agree."""
    frame, family = _frame(key)
    gap = abs(gob(frame, Rung.L3, family).tau_hat - dim(frame).tau_hat)
    assert gap < TOL_IDENTITY


@pytest.mark.parametrize("key", sorted(TEST_WORLDS))
def test_f2_the_influence_functions_agree_too(key):
    """T3.2. The identity that actually protects the study.

    F1 says two point estimates agree; F2 says their influence
    functions do, which implies every psi-based standard error agrees.
    Part I grades standard errors, not points.
    """
    frame, family = _frame(key)
    gap = float(np.max(np.abs(
        gob(frame, Rung.L3, family).psi_tau - dim(frame).psi_tau
    )))
    assert gap < TOL_IDENTITY


def test_f3_arm_wise_ols_is_lin():
    """T3.3. Holds in the Gaussian world, where L0 is arm-wise OLS."""
    frame, family = _frame("N")
    gap = abs(gob(frame, Rung.L0, family).tau_hat - lin(frame).tau_hat)
    assert gap < TOL_IDENTITY


@pytest.mark.parametrize("key", sorted(TEST_WORLDS))
@pytest.mark.parametrize("mechanism", MECHANISMS)
def test_f4_hc2_is_the_feasible_neyman_variance(key, mechanism):
    """T3.4, ungated. Pure algebra about the design matrix.

    In ``Y ~ 1 + W`` the leverage is ``1 / n_{W_i}`` whatever ``W``
    is, so the collapse holds for every assignment from every
    mechanism. Gating this on the mechanism -- as an earlier draft of
    the guide said to -- would have silently disabled it in five cases
    out of six.

    What is mechanism-dependent is whether this quantity is the
    *right* variance. That is a validity claim, and it does not belong
    in the same test.
    """
    frame, _ = _frame(key, mechanism)
    if frame["W"].nunique() < 2:
        pytest.skip("degenerate assignment leaves one arm empty")
    gap = abs(sandwich_se(dim(frame), "HC2").se - neyman_se(frame))
    assert gap < TOL_SANDWICH


@pytest.mark.parametrize("key", sorted(TEST_WORLDS))
def test_the_reported_table_agrees_with_itself(key):
    """`check_fixed_points` is what the notebook renders."""
    frame, family = _frame(key)
    results = check_fixed_points(frame, family)
    assert all_ok(results)
    if family is Family.GAUSSIAN:
        assert results["F3_L0_vs_lin_tau_ok"] is True
    else:
        assert results["F3_L0_vs_lin_tau"] is None
        assert results["F3_L0_vs_lin_tau_ok"] is None


def test_all_ok_notices_a_failure():
    """A guard that always passes guards nothing."""
    assert all_ok({"x_ok": True, "y_ok": None})
    assert not all_ok({"x_ok": True, "y_ok": False})
