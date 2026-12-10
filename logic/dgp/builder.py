"""Build a frozen population: every random draw of a world, made once.

Reference: `references/Study_Spec.md` §2.

After `build_population` the assignment is the only randomness left,
which is the design-based premise. Each component draws from its own
child seed, so changing one component's size (say, the horizon) never
shifts the draws of another; worlds C and H share the same seed and
therefore the same untreated outcomes (common random numbers).
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, replace

import numpy as np

from . import noise
from .effects import draw_heterogeneity, resolve_decay
from .network import Network, build_network
from .specs import WorldSpec

_COMPONENTS = ("route", "flight", "eta", "period", "eps")
"""Child-seed order. Appending is safe; reordering changes every world."""


@dataclass(frozen=True, eq=False)
class Population:
    """The frozen world. Arrays are read-only.

    Attributes:
        world: The spec it was built from.
        network: The built geometry.
        route_level: ``a_r``, ``(n_routes,)``.
        flight_level: ``b_i``, ``(n_flights,)``.
        period_shock: ``λ_t``, ``(n_periods,)``.
        flight_noise: ``ε_it``, ``(n_flights, n_periods)``.
        eta: Effect deviations ``η_i``, ``(n_flights,)``.
        decay: The resolved carryover decay ``φ``.
    """

    world: WorldSpec
    network: Network
    route_level: np.ndarray
    flight_level: np.ndarray
    period_shock: np.ndarray
    flight_noise: np.ndarray
    eta: np.ndarray
    decay: float

    @property
    def n_periods(self) -> int:
        """Horizon in days."""
        return self.period_shock.shape[0]

    @property
    def baseline(self) -> np.ndarray:
        """Untreated outcome ``a_r + b_i + λ_t + ε_it``, ``(N, T)``."""
        level = (self.route_level[self.network.route_of_flight]
                 + self.flight_level)
        return level[:, None] + self.period_shock[None, :] + self.flight_noise

    @property
    def fingerprint(self) -> str:
        """SHA-256 of every draw, to detect silent changes in the DGP."""
        digest = hashlib.sha256()
        for array in (self.route_level, self.flight_level,
                      self.period_shock, self.flight_noise, self.eta):
            digest.update(np.ascontiguousarray(array).tobytes())
        return digest.hexdigest()

    def truncate(self, n_periods: int) -> Population:
        """The same world observed for the first ``n_periods`` days.

        Args:
            n_periods: New horizon; at most the built one.

        Returns:
            A population whose arrays are prefixes of this one's.

        Raises:
            ValueError: If ``n_periods`` exceeds the built horizon.
        """
        if not 1 <= n_periods <= self.n_periods:
            raise ValueError(
                f"n_periods must lie in [1, {self.n_periods}]; got "
                f"{n_periods}"
            )
        world = self.world.with_network(n_periods=n_periods)
        return replace(
            self, world=world, network=build_network(world.network),
            period_shock=self.period_shock[:n_periods],
            flight_noise=self.flight_noise[:, :n_periods],
        )


def build_population(world: WorldSpec, seed: int | None = None
                     ) -> Population:
    """Draw every random component of a world once.

    Args:
        world: The world spec.
        seed: Overrides ``world.seed`` when given.

    Returns:
        The frozen population.
    """
    network = build_network(world.network)
    children = np.random.SeedSequence(
        world.seed if seed is None else seed).spawn(len(_COMPONENTS))
    rngs = dict(zip(_COMPONENTS, map(np.random.default_rng, children)))
    spec = world.noise
    n_periods = world.network.n_periods
    arrays = {
        "route_level": rngs["route"].normal(
            0.0, spec.sigma_route, network.n_routes),
        "flight_level": rngs["flight"].normal(
            0.0, spec.sigma_flight, network.n_flights),
        "eta": draw_heterogeneity(
            rngs["eta"], network.n_flights, world.effects.sigma_eta),
        "period_shock": noise.simulate(
            rngs["period"], 1, n_periods, spec.rho_period,
            spec.sigma_period, spec.burn_in)[0],
        "flight_noise": noise.simulate(
            rngs["eps"], network.n_flights, n_periods, spec.rho_eps,
            spec.sigma_eps, spec.burn_in),
    }
    for array in arrays.values():
        array.setflags(write=False)
    return Population(world=world, network=network,
                      decay=resolve_decay(world.effects, spec), **arrays)
