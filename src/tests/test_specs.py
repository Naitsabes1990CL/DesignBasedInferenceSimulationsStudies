"""Tests for the world specs and the action-group algebra.

Covers T12 of `references/Implementation_Guide.md` §2.6, plus the parts
of T8 that live on `ActionGroup` rather than on `mean_surfaces`.
"""

from dataclasses import FrozenInstanceError, fields

import numpy as np
import pytest

from logic.simulation import (
    ActionGroup,
    CouplingSpec,
    CovariateSpec,
    Geometry,
    Link,
    OutcomeSpec,
    WorldSpec,
)


def test_geometry_sizes():
    """The §1.2 size table, as the defaults produce it."""
    geo = Geometry()
    assert (geo.n_routes, geo.n_units, geo.n_obs) == (60, 360, 1440)
    assert geo.block_counts() == {
        "row": 1440, "unit": 360, "route_period": 240,
        "route": 60, "market": 15, "period": 4,
    }
    assert geo.block_sizes() == {
        "row": 1, "unit": 4, "route_period": 6,
        "route": 24, "market": 96, "period": 360,
    }


def test_block_counts_times_sizes_is_n_obs():
    """Every level partitions the same 1440 rows."""
    geo = Geometry()
    counts, sizes = geo.block_counts(), geo.block_sizes()
    for level in counts:
        assert counts[level] * sizes[level] == geo.n_obs


def test_covariate_variance_shares_sum_to_one():
    """T12. Shares are a decomposition, not three loose numbers."""
    cov = CovariateSpec()
    shares = cov.variance_shares()
    assert sum(shares.values()) == pytest.approx(1.0)
    assert set(shares) == {"market", "route", "flight"}


def test_covariate_iccs_match_the_guide():
    """T12. §1.3: sigma_X = 2.093, ICCs 0.228 and 0.340."""
    cov = CovariateSpec()
    assert cov.sigma_X == pytest.approx(np.sqrt(4.38))
    assert cov.sigma_X == pytest.approx(2.093, abs=5e-4)
    assert cov.icc_market == pytest.approx(0.228, abs=5e-4)
    assert cov.icc_route == pytest.approx(0.340, abs=5e-4)


def test_icc_route_contains_icc_market():
    """The route share is cumulative: market variance is route-shared."""
    cov = CovariateSpec()
    assert cov.icc_route > cov.icc_market


def test_action_group_link_map_is_one_to_one():
    """§1.6, post-D3: the map is total and injective."""
    links = {a: a.link for a in ActionGroup}
    assert links == {
        ActionGroup.TRANSLATION: Link.IDENTITY,
        ActionGroup.SCALING: Link.LOG,
        ActionGroup.RATE_SHIFT: Link.INVERSE,
    }
    assert len(set(links.values())) == len(ActionGroup)


def test_theta_scale_labels_are_distinct():
    """§1.9: theta = 0.03 in Ea must never share an axis with 0.20."""
    scales = {a.theta_scale for a in ActionGroup}
    assert scales == {"mean", "log", "rate"}
    for action in ActionGroup:
        assert action.theta_scale == action.stable_contrast


def test_action_algebra_translation():
    """T8. TRANSLATION: the mean difference is theta, exactly."""
    eta = np.array([-1.0, 0.0, 2.5])
    theta = 0.7
    action = ActionGroup.TRANSLATION
    mu0 = action.to_mean(eta)
    mu1 = action.to_mean(action.act(eta, theta))
    assert np.allclose(mu1 - mu0, theta, atol=0.0, rtol=1e-15)


def test_action_algebra_scaling():
    """T8. SCALING: the log contrast is theta, exactly."""
    eta = np.array([-1.0, 0.0, 2.5])
    theta = 0.2
    action = ActionGroup.SCALING
    mu0 = action.to_mean(eta)
    mu1 = action.to_mean(action.act(eta, theta))
    assert np.allclose(np.log(mu1) - np.log(mu0), theta, rtol=1e-12)


def test_action_algebra_rate_shift():
    """T8. RATE_SHIFT: the rate difference is Delta, exactly."""
    gamma = np.array([0.05, 0.125, 0.4])
    delta = 0.03
    action = ActionGroup.RATE_SHIFT
    mu0 = action.to_mean(gamma)
    mu1 = action.to_mean(action.act(gamma, delta))
    assert np.allclose(1.0 / mu1 - 1.0 / mu0, delta, rtol=1e-12)


def test_rate_shift_rejects_non_positive_rate():
    """D3 positivity (§3.6.4) is checked, not assumed."""
    with pytest.raises(ValueError, match="strictly positive rate"):
        ActionGroup.RATE_SHIFT.to_mean(np.array([0.1, 0.0, 0.2]))


def test_with_overrides_nested_fields():
    """`with_` reaches into nested specs and copies, never mutates."""
    spec = WorldSpec("N", "Gaussian-identity")
    other = spec.with_(coupling__rho_c=0.0, geometry__n_markets=5,
                       seed=7)
    assert other.coupling.rho_c == 0.0
    assert other.geometry.n_markets == 5
    assert other.seed == 7
    assert spec.coupling.rho_c == 1.0
    assert spec.geometry.n_markets == 15
    assert spec.seed == 42


def test_with_rejects_unknown_block():
    """A typo in the block name is an error, not a silent no-op."""
    spec = WorldSpec("N", "Gaussian-identity")
    with pytest.raises(ValueError, match="not a nested spec"):
        spec.with_(couplings__rho_c=0.0)


def test_specs_are_frozen():
    """A world is a value. Every spec rejects assignment."""
    for spec in (Geometry(), CovariateSpec(), OutcomeSpec(),
                 CouplingSpec(), WorldSpec("N", "x")):
        first = fields(spec)[0].name
        with pytest.raises(FrozenInstanceError):
            setattr(spec, first, 0)


def test_public_api_is_importable():
    """Everything in __all__ actually exists on the package."""
    import logic.simulation as sim

    assert [n for n in sim.__all__ if not hasattr(sim, n)] == []
    assert sim.__all__ == sorted(sim.__all__)
