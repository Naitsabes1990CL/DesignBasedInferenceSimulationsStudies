"""AR(1,7) noise: stationary level and autocorrelation (fixed point F7a)."""

import numpy as np
import pytest

from logic.dgp import NoiseSpec
from logic.dgp import noise


@pytest.mark.parametrize("rho", [(0.0, 0.0), (0.5, 0.3), (0.0, 0.6)])
def test_simulated_series_hit_target_sd_and_autocorrelation(rho):
    rng = np.random.default_rng(1)
    series = noise.simulate(rng, 400, 600, rho, sd=2.0, burn_in=200)
    assert series.std() == pytest.approx(2.0, rel=0.03)
    centred = series - series.mean(axis=1, keepdims=True)
    for lag, expected in zip((1, 7), noise.autocorrelation(rho, [1, 7])):
        empirical = (np.mean(centred[:, lag:] * centred[:, :-lag])
                     / np.mean(centred ** 2))
        assert empirical == pytest.approx(expected, abs=0.03)


def test_white_noise_has_unit_stationary_variance():
    assert noise.stationary_variance((0.0, 0.0)) == pytest.approx(1.0)
    assert noise.autocorrelation((0.0, 0.0), [1, 7]) == pytest.approx(0)


def test_weekly_lag_shows_up_at_seven_not_one():
    acf = noise.autocorrelation((0.0, 0.6), [1, 7, 14])
    assert acf[0] == pytest.approx(0.0, abs=1e-12)
    assert acf[1] == pytest.approx(0.6)
    assert acf[2] == pytest.approx(0.36)


@pytest.mark.parametrize("rho", [(0.6, 0.4), (-0.1, 0.0)])
def test_non_stationary_or_negative_rho_rejected(rho):
    with pytest.raises(ValueError):
        NoiseSpec(rho_eps=rho)
