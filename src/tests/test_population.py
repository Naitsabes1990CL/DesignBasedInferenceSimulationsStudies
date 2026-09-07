"""Tests for the frozen population container and its frames."""

import numpy as np
import pandas as pd
import pytest

from logic.simulation.population import (
    to_covariate_frame,
    to_frame,
    to_oracle_frame,
)

FRAME_COLUMNS = ["row", "market", "route", "unit", "period",
                 "route_period", "X", "X_c"]


def test_population_freezes_every_array(gaussian_pop):
    """§1.7: the population owns its arrays, and they are frozen."""
    for name in ("x", "x_c", "eta", "theta_i", "mu0", "mu1", "u0",
                 "y0", "y1"):
        assert not getattr(gaussian_pop, name).flags.writeable
    with pytest.raises(ValueError):
        gaussian_pop.y1[0] = 0.0


def test_tau_is_derived(gaussian_pop):
    """``tau`` is a view on the two arms, not a stored draw."""
    assert np.array_equal(
        gaussian_pop.tau, gaussian_pop.y1 - gaussian_pop.y0
    )
    assert gaussian_pop.n_obs == gaussian_pop.spec.geometry.n_obs


def test_frame_has_population_columns_only(gaussian_pop):
    """W, WX_c and Y_obs belong to the assignment layer, not here."""
    frame = to_frame(gaussian_pop)
    assert list(frame.columns) == FRAME_COLUMNS
    assert len(frame) == gaussian_pop.n_obs
    assert isinstance(frame, pd.DataFrame)


def test_frame_centres_at_the_population_mean(gaussian_pop):
    """Part I centres naively; the value used is the one recorded."""
    frame = to_frame(gaussian_pop)
    assert frame["X_c"].mean() == pytest.approx(0.0, abs=1e-12)
    assert np.allclose(frame["X"] - gaussian_pop.x_center,
                       frame["X_c"])


def test_covariate_frame_requires_an_explicit_centre(gaussian_pop):
    """§1.3 item 4: Part III cannot centre naively, so it must ask."""
    with pytest.raises(TypeError):
        to_covariate_frame(gaussian_pop)
    shifted = to_covariate_frame(gaussian_pop, x_center=2.0)
    assert np.allclose(shifted["X_c"], gaussian_pop.x - 2.0)
    assert not np.allclose(shifted["X_c"], gaussian_pop.x_c)


def test_frame_levels_match_the_index(gaussian_pop):
    """The frame carries all five addressable levels."""
    frame = to_frame(gaussian_pop)
    index = gaussian_pop.index
    for level in ("row", "unit", "route_period", "route", "market"):
        assert np.array_equal(frame[level].to_numpy(),
                              index.level(level))


def test_oracle_frame_carries_both_arms(gaussian_pop):
    """Oracle use only: no estimator may see this frame."""
    frame = to_oracle_frame(gaussian_pop)
    assert set(FRAME_COLUMNS) < set(frame.columns)
    for extra in ("mu0", "mu1", "Y0", "Y1", "tau"):
        assert extra in frame.columns
    assert np.allclose(frame["tau"], frame["Y1"] - frame["Y0"])


def test_frames_do_not_alias_the_population(gaussian_pop):
    """A frame is a copy; writing to it cannot corrupt the world."""
    frame = to_frame(gaussian_pop)
    frame.loc[0, "X"] = 999.0
    assert gaussian_pop.x[0] != 999.0
