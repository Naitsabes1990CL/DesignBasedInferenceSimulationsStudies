"""Tests for the IRLS fitter of §3.6.5.

T3.13 is the one that matters. The inverse link's working response
subtracts, because ``dmu/deta = -mu^2``; writing ``+`` instead gives an
algorithm that converges smoothly to the wrong answer and passes every
other check in the suite.
"""

import numpy as np
import pytest

from logic.simulation.enums import Family, Link
from logic.simulation.glm import (
    default_link,
    glm_fit,
    predict,
)


def _design(x: np.ndarray) -> np.ndarray:
    """Intercept plus one covariate."""
    return np.column_stack([np.ones(len(x)), x])


def test_inverse_link_recovers_its_own_coefficients():
    """T3.13. The test that catches the sign error.

    Data generated exactly from ``1/mu = b0 + b1 x`` with no noise, so
    the true coefficients are the unique fixed point of the score
    equation and IRLS must land on them. A flipped sign in the working
    response converges just as smoothly, to somewhere else.
    """
    rng = np.random.default_rng(0)
    x = rng.normal(0.0, 2.0, 4000)
    truth = np.array([0.125, -0.0125])
    design = _design(x)
    y = 1.0 / (design @ truth)

    beta = glm_fit(design, y, Family.GAMMA, link=Link.INVERSE)
    assert np.allclose(beta, truth, atol=1e-6)


def test_inverse_link_recovers_under_noise():
    """The same, with Gamma noise and a looser tolerance."""
    rng = np.random.default_rng(1)
    x = rng.normal(0.0, 2.0, 20_000)
    truth = np.array([0.125, -0.0125])
    design = _design(x)
    mu = 1.0 / (design @ truth)
    y = rng.gamma(shape=1.0, scale=mu)

    beta = glm_fit(design, y, Family.GAMMA, link=Link.INVERSE)
    assert np.allclose(beta, truth, rtol=0.05)


def test_the_wrong_sign_would_be_caught():
    """The guard is real: a flipped sign converges elsewhere.

    This reimplements the IRLS step with ``+`` in place of ``-`` and
    asserts it lands somewhere different. If this ever stops being
    different, T3.13 has stopped guarding anything.
    """
    rng = np.random.default_rng(0)
    x = rng.normal(0.0, 2.0, 4000)
    truth = np.array([0.125, -0.0125])
    design = _design(x)
    y = 1.0 / (design @ truth)

    beta = np.array([1.0 / y.mean(), 0.0])
    for _ in range(200):
        eta = np.maximum(design @ beta, 1e-8)
        mu = 1.0 / eta
        omega = mu ** 2
        z = eta + (y - mu) / mu ** 2        # the error, on purpose
        root = np.sqrt(omega)
        step, *_ = np.linalg.lstsq(
            design * root[:, None], z * root, rcond=None
        )
        for _ in range(30):
            if np.all(design @ step > 1e-8):
                break
            step = 0.5 * (step + beta)
        beta = step

    assert not np.allclose(beta, truth, atol=1e-3)


def test_canonical_link_gives_prediction_unbiasedness():
    """§3.6.5, measured. The score reduces to ``sum(y - mu) = 0``.

    This holds identically for a canonical link with an intercept, and
    it is what L4I buys without any calibration.
    """
    rng = np.random.default_rng(2)
    x = rng.normal(0.0, 2.0, 5000)
    design = _design(x)
    mu = 1.0 / (design @ np.array([0.125, -0.0125]))
    y = rng.gamma(shape=1.0, scale=mu)

    beta = glm_fit(design, y, Family.GAMMA, link=Link.INVERSE)
    fitted = predict(design, beta, Family.GAMMA, link=Link.INVERSE)
    assert abs(float(np.sum(y - fitted))) < 1e-6 * len(y)


def test_gamma_log_link_solves_a_different_equation():
    """The contrast that makes L4 need calibration.

    A non-canonical link zeroes ``sum((y - mu) / mu)``, not
    ``sum(y - mu)``. Both are legitimate estimating equations; only the
    second is prediction unbiasedness.
    """
    rng = np.random.default_rng(3)
    x = rng.normal(0.0, 2.0, 5000)
    design = _design(x)
    mu = np.exp(design @ np.array([np.log(8.0), 0.35]))
    y = rng.gamma(shape=2.0, scale=mu / 2.0)

    beta = glm_fit(design, y, Family.GAMMA, link=Link.LOG)
    fitted = predict(design, beta, Family.GAMMA, link=Link.LOG)
    scaled = float(np.sum((y - fitted) / fitted))
    raw = float(np.sum(y - fitted))
    assert abs(scaled) < 1e-6 * len(y)
    assert abs(raw) > 1e-3 * len(y)


def test_gamma_fit_ignores_dispersion():
    """An Exponential is Gamma(1), and IRLS cannot tell.

    The Gamma weight is ``k`` under a log link, and a constant cancels
    out of weighted least squares. This is why supporting the
    Exponential family needs no branch in the fitter (§3.6.1).
    """
    rng = np.random.default_rng(4)
    x = rng.normal(0.0, 2.0, 3000)
    design = _design(x)
    y = rng.gamma(shape=2.0, scale=np.exp(design @ [2.0, 0.35]) / 2.0)

    as_gamma = glm_fit(design, y, Family.GAMMA, link=Link.LOG)
    as_exponential = glm_fit(
        design, y, Family.EXPONENTIAL, link=Link.LOG
    )
    assert np.allclose(as_gamma, as_exponential, atol=1e-12)


def test_poisson_weight_differs_from_gamma():
    """The counting families carry ``omega = mu``, not a flat weight."""
    rng = np.random.default_rng(5)
    x = rng.normal(0.0, 1.0, 3000)
    design = _design(x)
    y = rng.poisson(np.exp(design @ [np.log(10.0), 0.35])).astype(float)

    poisson = glm_fit(design, y, Family.POISSON, link=Link.LOG)
    gamma = glm_fit(design, y, Family.GAMMA, link=Link.LOG)
    assert not np.allclose(poisson, gamma, atol=1e-6)
    assert np.allclose(poisson, [np.log(10.0), 0.35], rtol=0.1)


def test_gaussian_identity_is_least_squares():
    """No iteration needed, and none taken."""
    rng = np.random.default_rng(6)
    x = rng.normal(0.0, 2.0, 500)
    design = _design(x)
    y = design @ np.array([1.0, 2.0]) + rng.normal(0.0, 0.5, 500)

    beta = glm_fit(design, y, Family.GAUSSIAN)
    expected, *_ = np.linalg.lstsq(design, y, rcond=None)
    assert np.allclose(beta, expected, atol=1e-14)


def test_step_halving_survives_a_hostile_start():
    """A design that would push ``eta`` negative in one step.

    Without halving the fit walks off: ``mu`` goes negative, ``omega``
    still looks fine because it is squared, and the answer is nonsense.
    """
    rng = np.random.default_rng(7)
    x = rng.normal(0.0, 3.0, 2000)
    design = _design(x)
    truth = np.array([0.125, -0.0125])
    mu = 1.0 / (design @ truth)
    y = rng.gamma(shape=1.0, scale=mu)

    beta = glm_fit(design, y, Family.GAMMA, link=Link.INVERSE)
    assert np.all(design @ beta > 0.0)
    assert np.isfinite(beta).all()


def test_default_links():
    """The link is an argument; these are only the fallbacks."""
    assert default_link(Family.GAUSSIAN) is Link.IDENTITY
    assert default_link(Family.POISSON) is Link.LOG
    assert default_link(Family.GAMMA) is Link.LOG
    assert default_link(Family.EXPONENTIAL) is Link.LOG


def test_predict_rejects_an_unknown_link():
    """A link with no implementation must not silently pick one."""
    design = _design(np.zeros(3))
    with pytest.raises(ValueError, match="unsupported link"):
        predict(design, np.zeros(2), Family.GAMMA, link="cloglog")
