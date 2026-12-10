"""Specifications of a simulated world, as frozen dataclasses.

Reference: `references/Study_Spec.md` §1-2.

A world is four independent pieces: the network (who exists), the noise
(how outcomes wander when nothing is treated), the effects (what
treatment does, including carryover and spillover) and a seed. The
effect *size* ``theta`` is deliberately absent: it is injected later
(`logic.experiments.injection`), so one frozen world serves a whole
power curve with common random numbers.

Every spec validates itself on construction, so a contradictory world
fails where it is written rather than deep inside a Monte Carlo run.
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from enum import Enum

DEFAULT_FLIGHTS_PER_ROUTE: tuple[int, ...] = (
    4, 6, 10, 12, 4, 6, 3, 2, 3, 2,
    8, 4, 6, 3, 2, 10, 4, 3, 2, 6,
)
"""Flights per hub-spoke route, spokes ordered north to south.

A placeholder until calibrated against real frequencies: a few thick
routes (mining north, the southern gateways) and many thin ones. Sums
to 100 flights, an even number, so complete randomization splits
exactly in half.
"""


class CarryoverRegime(Enum):
    """How a treatment's effect propagates through time.

    FINITE is the main setup: the effect lasts exactly ``m`` periods, so
    Bojinov's design and estimand are exact. AUTOREGRESSIVE is the
    robustness check: the effect feeds back into the outcome and fades
    geometrically without ever ending, so every design runs with a
    truncated ``m`` (Bojinov §5, misspecified m).
    """

    FINITE = "finite"
    AUTOREGRESSIVE = "autoregressive"


@dataclass(frozen=True)
class NetworkSpec:
    """A hub with spoke airports ordered north to south.

    Attributes:
        flights_per_route: Flights on each hub-spoke route, in spoke
            order. Every route needs at least two flights, otherwise
            the within-route spillover share is undefined.
        neighbour_radius: Spokes within this many positions of each
            other are neighbours. Zero switches neighbour spillover
            off structurally.
        n_periods: Horizon in days. Worlds are built at the longest
            horizon and truncated, so shorter horizons are prefixes.
    """

    flights_per_route: tuple[int, ...] = DEFAULT_FLIGHTS_PER_ROUTE
    neighbour_radius: int = 1
    n_periods: int = 224

    def __post_init__(self) -> None:
        if len(self.flights_per_route) < 2:
            raise ValueError("the network needs at least two spokes")
        if min(self.flights_per_route) < 2:
            raise ValueError(
                "every route needs >= 2 flights; the within-route "
                "spillover share divides by n_r - 1"
            )
        if self.neighbour_radius < 0:
            raise ValueError("neighbour_radius must be >= 0")
        if self.n_periods < 1:
            raise ValueError("n_periods must be >= 1")

    @property
    def n_routes(self) -> int:
        """Number of spokes, which is also the number of routes."""
        return len(self.flights_per_route)

    @property
    def n_flights(self) -> int:
        """Number of flights, the experimental units."""
        return sum(self.flights_per_route)


def _check_ar(name: str, rho: tuple[float, float]) -> None:
    """Fail unless ``rho`` is a stationary non-negative AR(1,7) pair."""
    rho_1, rho_7 = rho
    if rho_1 < 0 or rho_7 < 0:
        raise ValueError(f"{name} must be non-negative; got {rho}")
    if rho_1 + rho_7 >= 1:
        raise ValueError(
            f"{name} must satisfy rho_1 + rho_7 < 1 for stationarity; "
            f"got {rho}"
        )


@dataclass(frozen=True)
class NoiseSpec:
    """The untreated outcome: levels plus autocorrelated noise.

    Attributes:
        sigma_route: SD of the route level ``a_r``.
        sigma_flight: SD of the flight level ``b_i``.
        sigma_period: Stationary SD of the network-wide shock ``λ_t``.
        sigma_eps: Stationary SD of the flight noise ``ε_it``.
        rho_period: ``(ρ1, ρ7)`` of the network-wide shock.
        rho_eps: ``(ρ1, ρ7)`` of the flight noise.
        burn_in: Days simulated and discarded before day 1.
    """

    sigma_route: float = 1.0
    sigma_flight: float = 0.5
    sigma_period: float = 0.5
    sigma_eps: float = 1.0
    rho_period: tuple[float, float] = (0.0, 0.0)
    rho_eps: tuple[float, float] = (0.0, 0.0)
    burn_in: int = 70

    def __post_init__(self) -> None:
        sigmas = (self.sigma_route, self.sigma_flight,
                  self.sigma_period, self.sigma_eps)
        if min(sigmas) < 0:
            raise ValueError(f"standard deviations must be >= 0: {sigmas}")
        _check_ar("rho_period", self.rho_period)
        _check_ar("rho_eps", self.rho_eps)
        if self.burn_in < 0:
            raise ValueError("burn_in must be >= 0")


@dataclass(frozen=True)
class EffectSpec:
    """What treatment does, per unit of the injected effect ``theta``.

    Attributes:
        m: Carryover order: the effect of a treatment lasts ``m``
            further days (FINITE regime) and every design is built for
            this ``m``.
        decay: Geometric decay ``φ`` of the carryover weights. ``None``
            ties it to the flight-level persistence ``rho_eps[0]``,
            falling back to 0.5 when that is zero.
        phi_route: Within-route spillover as a fraction of the direct
            effect.
        phi_nbr: Neighbour-route spillover as a fraction of the direct
            effect.
        sigma_eta: SD of flight-level effect heterogeneity. Zero gives
            world C; positive gives world H.
        regime: FINITE (main) or AUTOREGRESSIVE (robustness).
    """

    m: int = 1
    decay: float | None = None
    phi_route: float = 0.5
    phi_nbr: float = 0.05
    sigma_eta: float = 0.0
    regime: CarryoverRegime = CarryoverRegime.FINITE

    def __post_init__(self) -> None:
        if self.m < 0:
            raise ValueError("m must be >= 0")
        if self.decay is not None and not 0.0 <= self.decay < 1.0:
            raise ValueError(f"decay must lie in [0, 1); got {self.decay}")
        if self.phi_route < 0 or self.phi_nbr < 0:
            raise ValueError("spillover fractions must be >= 0")
        if self.sigma_eta < 0:
            raise ValueError("sigma_eta must be >= 0")


@dataclass(frozen=True)
class WorldSpec:
    """One simulated world: network, noise, effects and seed.

    Attributes:
        name: Short key, e.g. ``"C"``.
        label: Human-readable name for tables and figures.
        network: The geometry.
        noise: The untreated outcome process.
        effects: The treatment response, per unit of ``theta``.
        seed: Root seed of every random draw in the world.
        note: Why the world exists, for readers of the catalogue.
    """

    name: str
    label: str
    network: NetworkSpec = field(default_factory=NetworkSpec)
    noise: NoiseSpec = field(default_factory=NoiseSpec)
    effects: EffectSpec = field(default_factory=EffectSpec)
    seed: int = 20261208
    note: str = ""

    def with_network(self, **changes) -> WorldSpec:
        """Return a copy with some network fields changed."""
        return replace(self, network=replace(self.network, **changes))

    def with_noise(self, **changes) -> WorldSpec:
        """Return a copy with some noise fields changed."""
        return replace(self, noise=replace(self.noise, **changes))

    def with_effects(self, **changes) -> WorldSpec:
        """Return a copy with some effect fields changed."""
        return replace(self, effects=replace(self.effects, **changes))
