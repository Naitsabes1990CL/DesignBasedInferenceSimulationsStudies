"""Specification dataclasses for a world.

Reference: `references/Implementation_Guide.md` §1.2-1.9, §2.2.

The five specs decompose the simulation along its natural seams, so that
geometry can be varied without touching outcome parameters and the
covariate's variance decomposition can be read off without building a
population at all. Every spec is frozen: a world is a value, not an
object with state.

Nothing here validates itself. `WorldBuilder.__init__` calls
`validation._validate`, which fails fast before any RNG is touched
(§2.5).
"""

from __future__ import annotations

from dataclasses import dataclass, fields, replace

import numpy as np

from .enums import ActionGroup, Family


@dataclass(frozen=True)
class Geometry:
    """The nesting (§1.2). Independent of every outcome parameter.

    Market -> route -> flight -> period. A *row* is a flight-period, so
    `n_units` (flights) and `n_obs` (rows) differ by `n_periods`; this
    is what makes clustering at ``unit`` a real coarsening.

    Attributes:
        n_markets: Number of markets.
        routes_per_market: Routes nested in each market.
        flights_per_route: Flights nested in each route.
        n_periods: Periods each flight is observed in.
    """

    n_markets: int = 15
    routes_per_market: int = 4
    flights_per_route: int = 6
    n_periods: int = 4

    @property
    def n_routes(self) -> int:
        """Number of routes; the cluster count ``G``."""
        return self.n_markets * self.routes_per_market

    @property
    def n_units(self) -> int:
        """Number of flights."""
        return self.n_routes * self.flights_per_route

    @property
    def n_obs(self) -> int:
        """Number of rows (flight-periods); the ``N`` of the design."""
        return self.n_units * self.n_periods

    def block_counts(self) -> dict[str, int]:
        """Blocks per level. The §1.2 table, as data.

        Ordered by block size; the levels are a lattice, not a chain
        (see `index.LEVELS`).
        """
        return {
            "row": self.n_obs,
            "unit": self.n_units,
            "route_period": self.n_routes * self.n_periods,
            "route": self.n_routes,
            "market": self.n_markets,
            "period": self.n_periods,
        }

    def block_sizes(self) -> dict[str, int]:
        """Rows per block. The §1.2 table, as data."""
        return {
            "row": 1,
            "unit": self.n_periods,
            "route_period": self.flights_per_route,
            "route": self.flights_per_route * self.n_periods,
            "market": (self.routes_per_market * self.flights_per_route
                       * self.n_periods),
            "period": self.n_units,
        }


@dataclass(frozen=True)
class CovariateSpec:
    """What Lin adjusts on (§1.3).

    ``X_i = mu_x + a_m(i) + b_r(i) + eps_i`` with independent normal
    components, drawn at the flight level and broadcast across periods.

    Positive ICC is a premise of every design-effect prediction in §5:
    it is what makes coarse clustering conservative rather than merely
    noisy. Plot `variance_shares` before using those predictions.

    Attributes:
        mu_x: Grand mean of the covariate.
        sigma_market: SD of the market component ``a_m``.
        sigma_route: SD of the route component ``b_r``.
        sigma_x: SD of the flight-level idiosyncratic component.
    """

    mu_x: float = 0.0
    sigma_market: float = 1.0
    sigma_route: float = 0.7
    sigma_x: float = 1.7

    @property
    def sigma_X(self) -> float:  # noqa: N802 - the guide's name
        """Total SD of ``X``; ``sqrt(1.0^2 + 0.7^2 + 1.7^2) = 2.093``."""
        return float(np.sqrt(self._total_variance))

    @property
    def icc_market(self) -> float:
        """Share of ``Var(X)`` shared within a market (``= 0.228``)."""
        return self.sigma_market ** 2 / self._total_variance

    @property
    def icc_route(self) -> float:
        """Share of ``Var(X)`` shared within a route (``= 0.340``).

        Cumulative: the market component is shared within a route too.
        """
        return ((self.sigma_market ** 2 + self.sigma_route ** 2)
                / self._total_variance)

    def variance_shares(self) -> dict[str, float]:
        """Variance decomposition for the premise plot. Sums to 1."""
        total = self._total_variance
        return {
            "market": self.sigma_market ** 2 / total,
            "route": self.sigma_route ** 2 / total,
            "flight": self.sigma_x ** 2 / total,
        }

    @property
    def _total_variance(self) -> float:
        return float(self.sigma_market ** 2 + self.sigma_route ** 2
                     + self.sigma_x ** 2)


@dataclass(frozen=True)
class OutcomeSpec:
    """The mean surface and the effect (§1.4-1.5, §1.9).

    ``eta = b0 + b2 * X_c + b_quad * (X_c^2 - Var X_c)
    + b_period * (t - t_bar)`` is the base scale in every world (D3),
    and treatment adds ``theta_i`` to it.

    Attributes:
        family: Outcome marginal.
        action: How treatment acts; fixes the mean map.
        b0: Intercept on the base scale. Under RATE_SHIFT this is read
            directly as a rate, not as a log rate (§1.9).
        b2: Linear covariate coefficient on the base scale.
        b_quad: Quadratic coefficient, pre-centred so it cannot move the
            base level. Zero in all five Part I worlds; carried for
            Part II's rung L2.
        b_period: Slope of a deterministic linear trend across periods,
            pre-centred like ``b_quad``. Zero in all five Part I worlds.
            It exists for the switchback designs: a period-level
            assignment is perfectly collinear with calendar time, so
            without a period effect there is nothing for it to confound
            with and the design looks safer than it is. Being
            deterministic, it consumes **no** RNG and cannot disturb the
            draw order.
        theta: Effect on the base scale, in units of
            ``action.theta_scale``.
        sigma_tau_market: SD of market-level effect heterogeneity. Zero
            in all Part I worlds; when zero, no RNG is consumed (§1.5).
        sigma_eps: Residual SD. Gaussian only.
        dispersion: Gamma shape ``k``; ``1.0`` for Exponential.
        zi_prob: Zero-inflation probability. ZIP only, Part II.
    """

    family: Family = Family.GAUSSIAN
    action: ActionGroup = ActionGroup.TRANSLATION
    b0: float = 0.0
    b2: float = 1.0
    b_quad: float = 0.0
    b_period: float = 0.0
    theta: float = 0.20
    sigma_tau_market: float = 0.0
    sigma_eps: float = 1.0137
    dispersion: float = 2.0
    zi_prob: float = 0.30


@dataclass(frozen=True)
class CouplingSpec:
    """The one dial that moves ``S^2_tau`` (§1.7).

    Attributes:
        rho_c: Correlation of the latent normal pair. ``1`` is
            comonotonic and minimises ``S^2_tau``; ``0`` gives
            independent arms and a large one.
    """

    rho_c: float = 1.0


@dataclass(frozen=True)
class WorldSpec:
    """A complete world: the thing `WORLDS` maps keys to.

    Attributes:
        key: Short identifier, e.g. ``"N"``, ``"Ea"``.
        label: Human-readable name for figures.
        geometry: The nesting.
        covariate: What Lin adjusts on.
        outcome: Mean surface and effect.
        coupling: The ``S^2_tau`` dial.
        seed: Default seed for `WorldBuilder.build`.
        note: Why the non-obvious constants are what they are. Carried
            as data so the catalogue explains itself (§2.4).
    """

    key: str
    label: str
    geometry: Geometry = Geometry()
    covariate: CovariateSpec = CovariateSpec()
    outcome: OutcomeSpec = OutcomeSpec()
    coupling: CouplingSpec = CouplingSpec()
    seed: int = 42
    note: str = ""

    def with_(self, **kw: object) -> "WorldSpec":
        """Return a copy with fields overridden.

        Nested fields use a double underscore::

            spec.with_(coupling__rho_c=0.0, geometry__n_markets=5)

        Args:
            **kw: Top-level field names, or ``block__field`` pairs.

        Returns:
            A new `WorldSpec`; the receiver is unchanged.

        Raises:
            ValueError: If ``block`` is not a nested spec of this world.
        """
        blocks = {
            f.name for f in fields(self)
            if hasattr(getattr(self, f.name), "__dataclass_fields__")
        }
        top: dict[str, object] = {}
        nested: dict[str, dict[str, object]] = {}
        for name, value in kw.items():
            block, sep, field_name = name.partition("__")
            if not sep:
                top[name] = value
            elif block in blocks:
                nested.setdefault(block, {})[field_name] = value
            else:
                raise ValueError(
                    f"{name!r}: {block!r} is not a nested spec; "
                    f"expected one of {sorted(blocks)}"
                )
        for block, changes in nested.items():
            top[block] = replace(getattr(self, block), **changes)
        return replace(self, **top)
