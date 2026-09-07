"""The five Part I worlds, as data.

Reference: `references/Implementation_Guide.md` §1.9, §2.4.

Every non-obvious sign carries its reason in ``note``. That is the point
of the catalogue existing as data rather than as five module-level
constants: a coauthor can read why ``b2`` is negative in Ea without
opening the derivation.

``b_quad = 0`` and ``sigma_tau_market = 0`` in all five.
"""

from __future__ import annotations

import numpy as np

from .enums import ActionGroup, Family
from .population import Population
from .specs import OutcomeSpec, WorldSpec
from .validation import validate_spec
from .world_builder import WorldBuilder

WORLDS: dict[str, WorldSpec] = {
    "N": WorldSpec(
        "N", "Gaussian-identity",
        outcome=OutcomeSpec(
            family=Family.GAUSSIAN, action=ActionGroup.TRANSLATION,
            b0=0.0, b2=1.0, theta=1.0, sigma_eps=1.0137,
        ),
        note="Everything exact; the fixed points live here. tau_i = "
             "theta for every unit, so tau_fp coincides with the "
             "structural parameter and there is no composition "
             "dependence at all. sigma_eps = 1.0137 is calibrated, not "
             "arbitrary: it sets R2_link = 0.81, i.e. corr(eta, Y) = "
             "0.9.",
    ),
    "P": WorldSpec(
        "P", "Poisson-log (lambda_bar = 10)",
        outcome=OutcomeSpec(
            family=Family.POISSON, action=ActionGroup.SCALING,
            b0=float(np.log(10.0)), b2=0.35, theta=0.20,
        ),
        note="Canonical link => GOB is prediction-unbiased for free. "
             "The discrete marginal is why u0 has to be stored on the "
             "population: the Poisson CDF is not invertible, so the "
             "uniforms cannot be recovered from y0 (§1.8).",
    ),
    "G": WorldSpec(
        "G", "Gamma-log (k = 2)",
        outcome=OutcomeSpec(
            family=Family.GAMMA, action=ActionGroup.SCALING,
            b0=float(np.log(8.0)), b2=0.35, theta=0.20,
            dispersion=2.0,
        ),
        note="Non-canonical => rung L4 loses prediction unbiasedness "
             "even though the mean model is correctly specified. The "
             "contrast with P is the point of having both.",
    ),
    "Em": WorldSpec(
        "Em", "Exponential, rate x theta",
        outcome=OutcomeSpec(
            family=Family.EXPONENTIAL, action=ActionGroup.SCALING,
            b0=float(np.log(8.0)), b2=0.35, theta=0.20,
            dispersion=1.0,
        ),
        note="CV = 1 exactly; the heavy-tail stress. Same mean surface "
             "as G, so the two differ only in dispersion -- which is "
             "what makes them comparable.",
    ),
    "Ea": WorldSpec(
        "Ea", "Exponential, rate + Delta",
        outcome=OutcomeSpec(
            family=Family.EXPONENTIAL, action=ActionGroup.RATE_SHIFT,
            b0=0.125, b2=-0.0125, theta=0.03, dispersion=1.0,
        ),
        note="Battey & Edgar §4.3 ex. 4: neither tau_fp nor the log "
             "contrast is stable here, only Delta on the rate scale. "
             "The rate is AFFINE (D3, §3.6.3) -- the only form under "
             "which arm-wise GLMs are correct in both arms, since "
             "RATE_SHIFT adds a constant to gamma and the "
             "exponentials are not closed under that. b0 = 0.125 => "
             "mu_bar = 8, matching G and Em. b2 is NEGATIVE so X stays "
             "positively associated with the MEAN (mu = 1/gamma); its "
             "magnitude is bounded by positivity, |b2| < b0 / (kappa * "
             "sigma_X). The shipped value realizes kappa = 4.78, so "
             "RATE_POSITIVITY_KAPPA is 4.5 rather than the 5 quoted in "
             "§2.5 -- see validation.py. theta = 0.03 is a shift on "
             "the RATE scale and must never share an axis with the "
             "0.20 of P, G and Em unrescaled.",
    ),
}

PART1_KEYS: tuple[str, ...] = ("N", "P", "G", "Em", "Ea")
"""Catalogue order for figures and tables: Gaussian first, Ea last."""

# Reason: a contradictory catalogue should fail at import, not at the
# first build. Validation touches no RNG, so this is free.
for _spec in WORLDS.values():
    validate_spec(_spec)


def build_world(key: str, seed: int | None = None) -> Population:
    """Build one catalogued world.

    Args:
        key: One of `PART1_KEYS`.
        seed: Overrides the world's own seed when given.

    Returns:
        The built population.

    Raises:
        KeyError: If ``key`` is not in the catalogue.
    """
    if key not in WORLDS:
        raise KeyError(
            f"{key!r} is not a Part I world; expected one of "
            f"{list(PART1_KEYS)}"
        )
    return WorldBuilder(WORLDS[key]).build(seed)
