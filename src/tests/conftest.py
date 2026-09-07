"""Shared fixtures: worlds, and a hand-composed build pipeline.

`make_population` is a deliberately literal transcription of the five
stages of `references/Implementation_Guide.md` §1.1, in the contractual
RNG order. It exists so the stages can be exercised before
`WorldBuilder` lands -- and, once it has, so the builder can be checked
against an independent composition of the same parts.
"""

import numpy as np
import pytest

from logic.simulation import (
    ActionGroup,
    CouplingSpec,
    CovariateSpec,
    Family,
    OutcomeSpec,
    WorldSpec,
    build_index,
    center_covariate,
    draw_covariate,
    draw_effects,
    draw_outcomes,
    linear_predictor,
    mean_surfaces,
    period_trend,
)
from logic.simulation.oracle import oracle_stats
from logic.simulation.population import Population

GAUSSIAN_WORLD = WorldSpec(
    "N", "Gaussian-identity",
    outcome=OutcomeSpec(family=Family.GAUSSIAN,
                        action=ActionGroup.TRANSLATION,
                        b0=0.0, b2=1.0, theta=1.0, sigma_eps=1.0137),
)

POISSON_WORLD = WorldSpec(
    "P", "Poisson-log",
    outcome=OutcomeSpec(family=Family.POISSON,
                        action=ActionGroup.SCALING,
                        b0=float(np.log(10.0)), b2=0.35, theta=0.20),
)

GAMMA_WORLD = WorldSpec(
    "G", "Gamma-log",
    outcome=OutcomeSpec(family=Family.GAMMA, action=ActionGroup.SCALING,
                        b0=float(np.log(8.0)), b2=0.35, theta=0.20,
                        dispersion=2.0),
)

RATE_WORLD = WorldSpec(
    "Ea", "Exponential, rate +Delta",
    outcome=OutcomeSpec(family=Family.EXPONENTIAL,
                        action=ActionGroup.RATE_SHIFT,
                        b0=0.125, b2=-0.0125, theta=0.03,
                        dispersion=1.0),
)

EXP_MULT_WORLD = WorldSpec(
    "Em", "Exponential, rate x theta",
    outcome=OutcomeSpec(family=Family.EXPONENTIAL,
                        action=ActionGroup.SCALING,
                        b0=float(np.log(8.0)), b2=0.35, theta=0.20,
                        dispersion=1.0),
)

TEST_WORLDS = {
    "N": GAUSSIAN_WORLD,
    "P": POISSON_WORLD,
    "G": GAMMA_WORLD,
    "Em": EXP_MULT_WORLD,
    "Ea": RATE_WORLD,
}


def build_by_hand(spec: WorldSpec, seed: int | None = None):
    """Compose the five stages of §1.1 in the contractual order."""
    rng = np.random.default_rng(spec.seed if seed is None else seed)
    index = build_index(spec.geometry)
    x = draw_covariate(rng, spec.geometry, spec.covariate, index)
    x_c, x_center = center_covariate(x)
    eta = linear_predictor(
        x_c, spec.outcome, offset=period_trend(index, spec.outcome)
    )
    theta_i = draw_effects(rng, spec.geometry, spec.outcome, index)
    mu0, mu1 = mean_surfaces(eta, theta_i, spec.outcome.action)
    out = draw_outcomes(rng, mu0, mu1, spec)
    pop = Population(
        spec=spec, index=index, x=x, x_c=x_c, x_center=x_center,
        eta=eta, theta_i=theta_i, mu0=mu0, mu1=mu1,
        u0=out.u0, y0=out.y0, y1=out.y1,
    )
    pop.attrs.update(oracle_stats(pop))
    return pop


@pytest.fixture(name="make_population")
def make_population_fixture():
    """Factory: ``make_population(spec, seed=None) -> Population``."""
    return build_by_hand


@pytest.fixture(name="gaussian_pop")
def gaussian_pop_fixture():
    """World N at its default seed."""
    return build_by_hand(GAUSSIAN_WORLD)


@pytest.fixture(name="rate_pop")
def rate_pop_fixture():
    """World Ea at its default seed."""
    return build_by_hand(RATE_WORLD)


__all__ = [
    "CouplingSpec",
    "CovariateSpec",
    "EXP_MULT_WORLD",
    "GAMMA_WORLD",
    "GAUSSIAN_WORLD",
    "POISSON_WORLD",
    "RATE_WORLD",
    "TEST_WORLDS",
    "build_by_hand",
]


def trial_frame(spec: WorldSpec, mechanism=None, seed: int = 0):
    """A population, one assignment, and the frame an analyst sees."""
    from logic.simulation.assignment import (
        AssignmentSpec,
        Mechanism,
        assign,
    )
    from logic.simulation.trial import to_trial_frame

    pop = build_by_hand(spec)
    assignment = AssignmentSpec(
        mechanism=mechanism or Mechanism.SIMPLE
    )
    w = assign(np.random.default_rng(seed), assignment, pop.index)
    return pop, to_trial_frame(pop, w)


@pytest.fixture(name="make_trial")
def make_trial_fixture():
    """Factory: ``make_trial(spec, mechanism=None, seed=0)``."""
    return trial_frame
