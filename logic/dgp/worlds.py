"""The two study worlds, as data.

Reference: `references/Study_Spec.md` §2.

Both worlds share the network, the noise and the seed, so their
untreated outcomes are identical draw for draw. They differ in one
number: ``sigma_eta``. That makes every C-versus-H contrast a statement
about effect heterogeneity and nothing else.
"""

from __future__ import annotations

from .builder import Population, build_population
from .specs import EffectSpec, WorldSpec

SIGMA_ETA_H = 0.5
"""Flight-level effect heterogeneity in world H, in outcome SD units.

Half the flight-noise SD: large enough that the sharp null visibly
fails at ``theta = 0``, small enough that the average effect stays the
headline.
"""

WORLDS: dict[str, WorldSpec] = {
    "C": WorldSpec(
        name="C", label="Constant effect",
        effects=EffectSpec(sigma_eta=0.0),
        note="Every flight has the same effect. At theta = 0 the sharp "
             "null and the weak null are both true, so the FRT and the "
             "z-test must both hold their size.",
    ),
    "H": WorldSpec(
        name="H", label="Heterogeneous effect",
        effects=EffectSpec(sigma_eta=SIGMA_ETA_H),
        note="Flight effects scatter around theta with mean exactly "
             "zero deviation. At theta = 0 the weak null holds but the "
             "sharp null does not, so the FRT's rejection rate is not a "
             "Type I error for the average effect.",
    ),
}

WORLD_KEYS: tuple[str, ...] = ("C", "H")
"""Catalogue order for tables and figures."""


def build_world(key: str, seed: int | None = None, **effects
                ) -> Population:
    """Build a catalogued world, optionally overriding effect fields.

    Args:
        key: ``"C"`` or ``"H"``.
        seed: Overrides the world's seed when given.
        **effects: ``EffectSpec`` fields to override, e.g. ``m=2``.

    Returns:
        The frozen population.

    Raises:
        KeyError: If ``key`` is not in the catalogue.
    """
    if key not in WORLDS:
        raise KeyError(f"{key!r} is not a world; expected one of "
                       f"{list(WORLD_KEYS)}")
    world = WORLDS[key]
    if effects:
        world = world.with_effects(**effects)
    return build_population(world, seed)
