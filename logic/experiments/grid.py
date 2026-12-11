"""The study grid, as data: cells grouped into three blocks.

Reference: `references/Study_Spec.md` §7.

A *cell* fixes everything except the replication and the effect size:
world, carryover order, horizon, design, zones, spillover,
autocorrelation and carryover regime. Effect sizes are injected inside
a cell (`injection`), so they are not a grid axis.

- **Block A, spillover and zones**: every design and partition x
  spillover off/on, with no autocorrelation.
- **Block B, autocorrelation**: every design at ``g = 2`` x four
  autocorrelation scenarios, spillover on.
- **Block C, robustness**: the AUTOREGRESSIVE carryover regime, every
  design at ``g = 2``, spillover on, no autocorrelation.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass

from ..dgp.specs import CarryoverRegime

WORLD_KEYS: tuple[str, ...] = ("C", "H")
CARRYOVER_ORDERS: tuple[int, ...] = (0, 1, 2)
HORIZONS: tuple[int, ...] = (28, 56, 112, 224)
"""Days: 4, 8, 16 and 32 full weeks; multiples of every ``m``."""

PARTITIONS: tuple[int, ...] = (1, 2, 5)
"""Routes per zone: 1 is spillover-unaware, 2 and 5 are aware."""

DEFAULT_G = 2
"""Zone size used outside Block A."""

SPILLOVER: dict[str, tuple[float, float]] = {
    "off": (0.0, 0.0),
    "on": (0.5, 0.05),
}
"""``(φ_route, φ_nbr)`` scenarios."""

AUTOCORRELATION: dict[str, tuple[tuple[float, float], tuple[float, float]]]
AUTOCORRELATION = {
    "none": ((0.0, 0.0), (0.0, 0.0)),
    "flight": ((0.5, 0.3), (0.0, 0.0)),
    "network": ((0.0, 0.0), (0.5, 0.3)),
    "both": ((0.5, 0.3), (0.5, 0.3)),
}
"""``(ρ_ε, ρ_λ)`` scenarios, each a ``(ρ1, ρ7)`` pair."""


@dataclass(frozen=True)
class Cell:
    """One configuration of the study.

    Attributes:
        block: ``"A"``, ``"B"`` or ``"C"``.
        world: ``"C"`` or ``"H"``.
        m: Carryover order.
        n_periods: Horizon ``T``.
        design: Design code.
        g: Routes per zone (1 for CR and SB-N).
        spillover: Key of `SPILLOVER`.
        autocorrelation: Key of `AUTOCORRELATION`.
        regime: Carryover regime value.
    """

    block: str
    world: str
    m: int
    n_periods: int
    design: str
    g: int = 1
    spillover: str = "on"
    autocorrelation: str = "none"
    regime: str = CarryoverRegime.FINITE.value

    @property
    def assignment_key(self) -> str:
        """Seed key shared by worlds C and H (common assignments)."""
        return (f"{self.block}|{self.m}|{self.n_periods}|{self.design}|"
                f"{self.g}|{self.spillover}|{self.autocorrelation}|"
                f"{self.regime}")

    def as_row(self) -> dict:
        """The cell's fields, for result tables."""
        return asdict(self)


def _design_variants(partitions: tuple[int, ...]) -> list[tuple[str, int]]:
    """``(code, g)`` pairs: CR and SB-N once, zoned designs per ``g``."""
    variants = [("CR", 1), ("SB-N", 1)]
    for code in ("CL", "SB-P", "SB-R"):
        variants += [(code, g) for g in partitions]
    return variants


def _cells(block: str, variants: list[tuple[str, int]], **fixed
           ) -> list[Cell]:
    """Cross worlds, ``m`` and horizons with the given design variants."""
    return [Cell(block, world, m, n_periods, code, g, **fixed)
            for world in WORLD_KEYS for m in CARRYOVER_ORDERS
            for n_periods in HORIZONS for code, g in variants]


def block_a() -> list[Cell]:
    """Spillover and zones: 11 design variants x spillover off/on."""
    variants = _design_variants(PARTITIONS)
    return [cell for spill in SPILLOVER
            for cell in _cells("A", variants, spillover=spill)]


def block_b() -> list[Cell]:
    """Autocorrelation: 5 designs at ``g = 2`` x 4 scenarios."""
    variants = _design_variants((DEFAULT_G,))
    return [cell for scenario in AUTOCORRELATION
            for cell in _cells("B", variants, autocorrelation=scenario)]


def block_c() -> list[Cell]:
    """Robustness: AUTOREGRESSIVE carryover, 5 designs at ``g = 2``."""
    return _cells("C", _design_variants((DEFAULT_G,)),
                  regime=CarryoverRegime.AUTOREGRESSIVE.value)


def showcase_cells(world: str = "C", m: int = 1, n_periods: int = 56
                   ) -> list[Cell]:
    """The five main designs in one block-A scenario, for figures.

    Their replication-level estimates (not just summaries) are kept, so
    figures can show whole sampling distributions.

    Args:
        world: World key.
        m: Carryover order.
        n_periods: Horizon in days.

    Returns:
        One cell per design family, zoned designs at `DEFAULT_G`.
    """
    variants = [("CR", 1), ("CL", DEFAULT_G), ("SB-N", 1),
                ("SB-P", DEFAULT_G), ("SB-R", DEFAULT_G)]
    return [Cell("A", world, m, n_periods, code, g)
            for code, g in variants]


BLOCKS = {"A": block_a, "B": block_b, "C": block_c}
"""Block builders by name."""


def all_cells() -> list[Cell]:
    """Every cell of the study, blocks A, B and C in order."""
    return [cell for build in BLOCKS.values() for cell in build()]
