"""Tests for stage 5b: the copula and the marginals.

Covers T6 and T9 of `references/Implementation_Guide.md` §2.6, plus the
§1.8 reading of the dial: ``S^2_tau`` falls as ``rho_c`` rises, and the
pathwise floor is the honest readout.
"""

import numpy as np
import pytest

from logic.simulation import (
    ActionGroup,
    CouplingSpec,
    Family,
    OutcomeSpec,
    WorldSpec,
    comonotonic_tau_variance,
    draw_latent_pair,
    draw_outcomes,
    inverse_marginal_cdf,
    to_uniform,
)
from logic.simulation.coupling import _U_EPS

N = 20_000

FAMILIES = {
    "gaussian": OutcomeSpec(family=Family.GAUSSIAN,
                            action=ActionGroup.TRANSLATION),
    "poisson": OutcomeSpec(family=Family.POISSON,
                           action=ActionGroup.SCALING),
    "gamma": OutcomeSpec(family=Family.GAMMA,
                         action=ActionGroup.SCALING, dispersion=2.0),
    "exponential": OutcomeSpec(family=Family.EXPONENTIAL,
                               action=ActionGroup.SCALING,
                               dispersion=1.0),
}


def _uniforms(seed=0, n=N):
    """Uniforms from a fresh stream."""
    rng = np.random.default_rng(seed)
    return to_uniform(rng.standard_normal(n))


def test_comonotonic_is_bitwise_exact():
    """T6. rho_c = 1 must give z1 == z0 in floating point.

    The Cholesky form is what makes this exact; `1.0*z0 + 0.0*xi` would
    be off by float noise and the pathwise floor assertion would fail
    by rounding (§1.7).
    """
    z0, z1 = draw_latent_pair(np.random.default_rng(1), 1000, 1.0)
    assert np.array_equal(z0, z1)
    assert z1 is not z0


def test_antithetic_is_exact():
    """rho_c = -1 is the mirror branch, and equally exact."""
    z0, z1 = draw_latent_pair(np.random.default_rng(1), 1000, -1.0)
    assert np.array_equal(z1, -z0)


def test_latent_correlation_tracks_rho_c():
    """The dial is a correlation, and it is the one requested."""
    for rho_c in (0.0, 0.25, 0.5, 0.75):
        z0, z1 = draw_latent_pair(
            np.random.default_rng(2), 200_000, rho_c
        )
        assert np.corrcoef(z0, z1)[0, 1] == pytest.approx(
            rho_c, abs=0.01
        )


def test_exact_branches_skip_the_second_draw():
    """§1.7: at |rho_c| = 1 draw 6 does not happen.

    That makes rho_c part of the population's identity rather than a
    post-hoc knob, so the stream position is asserted, not assumed.
    """
    rng = np.random.default_rng(5)
    draw_latent_pair(rng, 100, 1.0)
    reference = np.random.default_rng(5)
    reference.standard_normal(100)
    assert rng.standard_normal() == reference.standard_normal()

    rng = np.random.default_rng(5)
    draw_latent_pair(rng, 100, 0.5)
    reference = np.random.default_rng(5)
    reference.standard_normal(100)
    reference.standard_normal(100)
    assert rng.standard_normal() == reference.standard_normal()


def test_rho_c_out_of_range_is_rejected():
    """A correlation outside [-1, 1] is a specification error."""
    with pytest.raises(ValueError, match=r"\[-1, 1\]"):
        draw_latent_pair(np.random.default_rng(0), 10, 1.5)


def test_uniforms_are_clipped_off_the_endpoints():
    """_U_EPS keeps ppf away from inf in the unbounded families."""
    u = to_uniform(np.array([-50.0, 0.0, 50.0]))
    assert u.min() >= _U_EPS
    assert u.max() <= 1.0 - _U_EPS
    exponential = FAMILIES["exponential"]
    y = inverse_marginal_cdf(u, np.full(3, 8.0), exponential)
    assert np.isfinite(y).all()


@pytest.mark.parametrize("name", sorted(FAMILIES))
def test_marginals_are_mean_matched(name):
    """T9. Every family is inverted at its own mean, and hits it."""
    outcome = FAMILIES[name]
    mu = np.full(N, 8.0)
    y = inverse_marginal_cdf(_uniforms(), mu, outcome)
    assert y.mean() == pytest.approx(8.0, rel=0.02)


def test_exponential_has_unit_coefficient_of_variation():
    """World Em's defining property: CV = 1 exactly (§1.9)."""
    mu = np.full(N, 8.0)
    y = inverse_marginal_cdf(_uniforms(), mu, FAMILIES["exponential"])
    assert y.std() / y.mean() == pytest.approx(1.0, rel=0.03)


def test_gamma_shape_controls_dispersion():
    """Gamma(k) mean-matched to mu has CV = 1/sqrt(k)."""
    mu = np.full(N, 8.0)
    y = inverse_marginal_cdf(_uniforms(), mu, FAMILIES["gamma"])
    assert y.std() / y.mean() == pytest.approx(1 / np.sqrt(2.0),
                                               rel=0.03)


def test_poisson_is_integer_valued():
    """The discrete family stays discrete after inversion."""
    y = inverse_marginal_cdf(
        _uniforms(), np.full(N, 10.0), FAMILIES["poisson"]
    )
    assert np.all(y == np.floor(y))


def test_gaussian_shortcut_matches_the_round_trip():
    """The z= shortcut is the same law, without round-trip error."""
    z = np.random.default_rng(4).standard_normal(1000)
    mu = np.full(1000, 3.0)
    outcome = FAMILIES["gaussian"]
    direct = inverse_marginal_cdf(to_uniform(z), mu, outcome, z=z)
    round_trip = inverse_marginal_cdf(to_uniform(z), mu, outcome)
    assert np.allclose(direct, round_trip, atol=1e-8)
    assert np.array_equal(direct, mu + outcome.sigma_eps * z)


def test_part_two_families_are_refused():
    """ZIP is Part II; it must fail loudly, not silently."""
    outcome = OutcomeSpec(family=Family.ZIP)
    with pytest.raises(NotImplementedError, match="Part II"):
        inverse_marginal_cdf(_uniforms(10), np.full(10, 1.0), outcome)


def _spec(rho_c, outcome):
    """A world spec carrying just the coupling and the family."""
    return WorldSpec("T", "test", outcome=outcome,
                     coupling=CouplingSpec(rho_c=rho_c))


def _mu_pair(outcome, n=4000, seed=11):
    """A heterogeneous mean surface and its treated counterpart."""
    x = np.random.default_rng(seed).normal(0.0, 1.0, n)
    eta = np.log(8.0) + 0.35 * x
    return np.exp(eta), np.exp(eta + 0.2)


def test_draw_outcomes_freezes_its_arrays():
    """§1.7: a frozen population that can be mutated is not frozen."""
    mu0, mu1 = _mu_pair(FAMILIES["gamma"])
    out = draw_outcomes(
        np.random.default_rng(0), mu0, mu1, _spec(1.0, FAMILIES["gamma"])
    )
    for array in out:
        assert not array.flags.writeable
    with pytest.raises(ValueError):
        out.y0[0] = 0.0


def test_tau_is_derived_not_drawn():
    """At rho_c = 1 both arms are read at the same uniform."""
    mu0, mu1 = _mu_pair(FAMILIES["gamma"])
    out = draw_outcomes(
        np.random.default_rng(0), mu0, mu1, _spec(1.0, FAMILIES["gamma"])
    )
    assert np.array_equal(out.u0, out.u1)


@pytest.mark.parametrize("name", sorted(FAMILIES))
def test_s2_tau_decreases_in_rho_c(name):
    """T7 (per-family form). The dial moves S^2_tau monotonically."""
    outcome = FAMILIES[name]
    mu0, mu1 = _mu_pair(outcome)
    variances = []
    for rho_c in (0.0, 0.25, 0.5, 0.75, 1.0):
        out = draw_outcomes(
            np.random.default_rng(3), mu0, mu1, _spec(rho_c, outcome)
        )
        variances.append(np.var(out.y1 - out.y0, ddof=1))
    assert np.all(np.diff(variances) < 0.0)


@pytest.mark.parametrize("name", sorted(FAMILIES))
def test_pathwise_floor_binds(name):
    """T6/§1.8. S^2_tau >= the pathwise floor, and meets it at 1."""
    outcome = FAMILIES[name]
    mu0, mu1 = _mu_pair(outcome)
    for rho_c in (0.0, 0.5, 1.0):
        out = draw_outcomes(
            np.random.default_rng(3), mu0, mu1, _spec(rho_c, outcome)
        )
        s2_tau = np.var(out.y1 - out.y0, ddof=1)
        floor = comonotonic_tau_variance(mu0, mu1, outcome, u=out.u0)
        assert s2_tau >= floor - 1e-9
        if rho_c == 1.0:
            assert s2_tau == pytest.approx(floor, rel=1e-12)


def test_average_case_floor_is_not_pathwise():
    """§1.8's warning, as a test.

    With ``u=None`` the value integrates over hypothetical redraws. It
    is a different quantity from the pathwise floor and must not be
    asserted against a realized population.
    """
    outcome = FAMILIES["exponential"]
    mu0, mu1 = _mu_pair(outcome)
    out = draw_outcomes(
        np.random.default_rng(3), mu0, mu1, _spec(1.0, outcome)
    )
    pathwise = comonotonic_tau_variance(mu0, mu1, outcome, u=out.u0)
    average = comonotonic_tau_variance(mu0, mu1, outcome)
    assert average == pytest.approx(pathwise, rel=0.15)
    assert average != pathwise


def test_gaussian_floor_is_zero_variance_of_tau():
    """Under TRANSLATION the comonotonic floor is exactly Var(mu1-mu0).

    With a homogeneous effect that is zero: tau_i = theta for every
    unit, which is the §0/D2 anchor for world N.
    """
    outcome = FAMILIES["gaussian"]
    mu0 = np.random.default_rng(6).normal(0.0, 2.0, 5000)
    mu1 = mu0 + 1.0
    floor = comonotonic_tau_variance(
        mu0, mu1, outcome, u=_uniforms(seed=8, n=5000)
    )
    assert floor == pytest.approx(0.0, abs=1e-20)
