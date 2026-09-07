"""The builder: composes the five stages of §1.1 into a population.

Reference: `references/Implementation_Guide.md` §2.3, §2.6.

**The RNG order is a contract, not an implementation detail.** Draws are
consumed in exactly this order, and nothing may be inserted between
them:

1. ``a_m``   market components of the covariate
2. ``b_r``   route components
3. ``e_u``   flight components
4. ``delta_m``  effect heterogeneity -- **only** when
   ``sigma_tau_market > 0``
5. ``z0``    the latent pair's first arm
6. ``xi``    its second -- **only** when ``abs(rho_c) < 1``

A cache key hashes declared *parameters*, not the realized population.
Reorder these draws and the key is unchanged while ``Y(0)`` changes:
every cached result becomes a stale hit with no warning and no error.
`fingerprint` is the mechanism that turns that silence into a test
failure (§2.6, T1).
"""

from __future__ import annotations

import hashlib

import numpy as np

from .coupling import draw_outcomes
from .index import build_index
from .oracle import oracle_stats
from .population import Population
from .specs import WorldSpec
from .stages import (
    center_covariate,
    draw_covariate,
    draw_effects,
    linear_predictor,
    mean_surfaces,
    period_trend,
)
from .validation import check_invariants, validate_spec


class WorldBuilder:
    """Composes the five stages of §1.1. Holds no state between builds.

    Attributes:
        spec: The world to build. Validated at construction, before any
            RNG is touched.
    """

    def __init__(self, spec: WorldSpec) -> None:
        """Store the spec and check it.

        Args:
            spec: The world to build.

        Raises:
            ValueError: If the spec violates §2.5.
        """
        self.spec = spec
        validate_spec(spec)

    def build(self, seed: int | None = None) -> Population:
        """Build one population. Pure function of ``(spec, seed)``.

        Args:
            seed: Overrides ``spec.seed`` when given.

        Returns:
            A frozen `Population` whose ``attrs`` hold the §1.10 oracle
            quantities.

        Raises:
            AssertionError: If the realized population violates §2.5.
        """
        spec = self.spec
        rng = np.random.default_rng(spec.seed if seed is None else seed)

        index = build_index(spec.geometry)
        x = draw_covariate(rng, spec.geometry, spec.covariate, index)
        x_c, x_center = center_covariate(x)
        eta = linear_predictor(
            x_c, spec.outcome, offset=period_trend(index, spec.outcome)
        )
        theta_i = draw_effects(rng, spec.geometry, spec.outcome, index)
        mu0, mu1 = mean_surfaces(eta, theta_i, spec.outcome.action)
        outcomes = draw_outcomes(rng, mu0, mu1, spec)

        pop = Population(
            spec=spec, index=index, x=x, x_c=x_c, x_center=x_center,
            eta=eta, theta_i=theta_i, mu0=mu0, mu1=mu1,
            u0=outcomes.u0, y0=outcomes.y0, y1=outcomes.y1,
        )
        pop.attrs.update(oracle_stats(pop))
        check_invariants(pop)
        return pop

    def fingerprint(self, seed: int | None = None) -> str:
        """SHA1 of the realized population.

        This is the cache-safety mechanism of §2.6, not a debugging
        convenience: it is the only thing that distinguishes two
        populations built from identical declared parameters by
        different code.

        Args:
            seed: Overrides ``spec.seed`` when given.

        Returns:
            A 40-character hex digest.
        """
        return population_fingerprint(self.build(seed))


def population_fingerprint(pop: Population) -> str:
    """Hash the realized potential outcomes.

    Args:
        pop: The population to fingerprint.

    Returns:
        SHA1 of ``y0`` then ``y1``, each as C-contiguous
        little-endian float64 -- fixed explicitly so the digest does
        not move with platform byte order or integer width.
    """
    digest = hashlib.sha1()
    for array in (pop.y0, pop.y1):
        digest.update(
            np.ascontiguousarray(array, dtype="<f8").tobytes()
        )
    return digest.hexdigest()
