"""Assignment mechanisms: the only randomness left once a world is built.

Reference: `references/Implementation_Guide.md` §4.1; companion §4.1.

The population is frozen. ``W`` is redrawn against fixed ``Y(0), Y(1)``,
and *how* it is drawn is the whole subject: it fixes the design
variance, and it fixes the level at which a clustered standard error is
correctly matched.

**The matched level is set by what is independently randomized, not by
what visibly varies.** A symmetric switchback varies treatment within
every unit, yet the unit is the randomization block -- the alternation
after the first period is deterministic. Clustering at ``route_period``
there would be too fine even though treatment plainly moves within a
route-period. That distinction is what `Mechanism.matched_level`
records.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

import numpy as np

from .index import Index
from .specs import Geometry


class Mechanism(Enum):
    """How the treatment vector is drawn.

    Six designs, four distinct matched levels, and three different
    answers to "is ``n_1`` random?".
    """

    SIMPLE = "simple"
    CLUSTER_FULL = "cluster_full"
    CLUSTER_PARTIAL = "cluster_partial"
    SWITCHBACK = "switchback"
    FULL_SWITCHBACK = "full_switchback"
    SYMMETRIC_SWITCHBACK = "symmetric_switchback"

    @property
    def matched_level(self) -> str:
        """The level whose blocks are independently randomized.

        This is the level a clustered SE must use to be correctly
        matched; anything finer under-prices and anything coarser
        over-prices.
        """
        return MATCHED[self]

    @property
    def has_fixed_n1(self) -> bool:
        """Whether the treated count is constant across draws.

        Fixed ``n_1`` makes the difference in means *exactly* unbiased
        for ``tau_fp``. A random ``n_1`` turns it into a Hajek ratio,
        which carries the ordinary ``O(1/G)`` ratio bias -- so a
        non-zero measured bias under a fixed-``n_1`` mechanism is a bug,
        not a finding (§4.1d).
        """
        return self in _FIXED_N1

    @property
    def primitive(self) -> str:
        """One-line description of what is actually drawn."""
        return _PRIMITIVE[self]


MATCHED: dict[Mechanism, str] = {
    Mechanism.SIMPLE: "row",
    Mechanism.CLUSTER_FULL: "route",
    Mechanism.CLUSTER_PARTIAL: "route",
    Mechanism.SWITCHBACK: "route_period",
    Mechanism.FULL_SWITCHBACK: "period",
    Mechanism.SYMMETRIC_SWITCHBACK: "unit",
}

_FIXED_N1: frozenset[Mechanism] = frozenset({
    Mechanism.SIMPLE,
    Mechanism.CLUSTER_FULL,
    Mechanism.SYMMETRIC_SWITCHBACK,
})

_PRIMITIVE: dict[Mechanism, str] = {
    Mechanism.SIMPLE: "one complete randomization over rows",
    Mechanism.CLUSTER_FULL: "one complete randomization over routes",
    Mechanism.CLUSTER_PARTIAL:
        "per route: split indicator, propensity p_r, then a within-route "
        "complete randomization or a single coin",
    Mechanism.SWITCHBACK: "one Bernoulli coin per (route, period)",
    Mechanism.FULL_SWITCHBACK: "one Bernoulli coin per period",
    Mechanism.SYMMETRIC_SWITCHBACK:
        "a phase per unit, then deterministic alternation",
}


@dataclass(frozen=True)
class AssignmentSpec:
    """Parameters of one mechanism.

    Attributes:
        mechanism: Which design to draw.
        p_treat: Marginal treatment probability. Every mechanism here
            gives ``P(W_i = 1) = p_treat`` for every row, which is what
            makes the difference in means unbiased for ``tau_fp``.
        within_fraction: CLUSTER_PARTIAL only. Share of routes split
            internally rather than assigned wholesale.
        prob_spread: CLUSTER_PARTIAL only. Half-width of the uniform
            the route propensity ``p_r`` is drawn from.
        prob_clip: CLUSTER_PARTIAL only. Bounds on ``p_r``. Inert at
            the defaults -- it binds only once ``prob_spread > 0.45`` --
            so it is a guard, not part of the design.
        phase_share: SYMMETRIC_SWITCHBACK only. Share of units that
            start treated. It moves the per-period balance without
            touching ``n_1``, which stays exactly ``N/2`` for an even
            period count whatever ``phase_share`` is.
    """

    mechanism: Mechanism
    p_treat: float = 0.5
    within_fraction: float = 0.5
    prob_spread: float = 0.25
    prob_clip: tuple[float, float] = (0.05, 0.95)
    phase_share: float = 0.5


def assign(
    rng: np.random.Generator, spec: AssignmentSpec, index: Index
) -> np.ndarray:
    """Draw one treatment vector.

    Args:
        rng: Generator. Each mechanism documents what it consumes.
        spec: The mechanism and its parameters.
        index: The row index of the population being assigned.

    Returns:
        ``W`` at row level, ``int8``, length ``index.geometry.n_obs``.

    Raises:
        ValueError: If the spec is inadmissible for this geometry.
    """
    validate_assignment(spec, index.geometry)
    return _DISPATCH[spec.mechanism](rng, spec, index)


def n_blocks(spec: AssignmentSpec, geometry: Geometry) -> int:
    """Number of independently randomized blocks, ``G``.

    Args:
        spec: The mechanism.
        geometry: The nesting.

    Returns:
        The block count at the mechanism's matched level -- the ``G``
        that every cluster-robust method's resolution floor is measured
        against.
    """
    return geometry.block_counts()[spec.mechanism.matched_level]


def validate_assignment(
    spec: AssignmentSpec, geometry: Geometry
) -> None:
    """Check an assignment spec against the geometry it will run on.

    Args:
        spec: The mechanism and its parameters.
        geometry: The nesting.

    Raises:
        ValueError: On any inadmissible parameter.
    """
    if not 0.0 < spec.p_treat < 1.0:
        raise ValueError(
            f"p_treat must lie in (0, 1); got {spec.p_treat}"
        )
    if not 0.0 <= spec.within_fraction <= 1.0:
        raise ValueError(
            f"within_fraction must lie in [0, 1]; got "
            f"{spec.within_fraction}"
        )
    if spec.prob_spread < 0.0:
        raise ValueError(
            f"prob_spread must be >= 0; got {spec.prob_spread}"
        )
    low, high = spec.prob_clip
    if not 0.0 < low < high < 1.0:
        raise ValueError(
            f"prob_clip must satisfy 0 < low < high < 1; got "
            f"{spec.prob_clip}"
        )
    if not 0.0 <= spec.phase_share <= 1.0:
        raise ValueError(
            f"phase_share must lie in [0, 1]; got {spec.phase_share}"
        )
    if (spec.mechanism is Mechanism.SYMMETRIC_SWITCHBACK
            and geometry.n_periods < 2):
        raise ValueError(
            "SYMMETRIC_SWITCHBACK needs at least 2 periods to alternate"
        )


def _simple(
    rng: np.random.Generator, spec: AssignmentSpec, index: Index
) -> np.ndarray:
    """W1. One complete randomization over all rows.

    Complete, not Bernoulli: ``sum(W)`` is fixed, which induces
    ``cov(W_i, W_j) = -p(1-p)/(n-1)``. That negative dependence is
    exactly what the ``-S2_tau/N`` term of the Neyman variance prices,
    and it is why HC2 is conservative rather than wrong.
    """
    n_obs = index.geometry.n_obs
    return _complete(rng, n_obs, round(n_obs * spec.p_treat))


def _cluster_full(
    rng: np.random.Generator, spec: AssignmentSpec, index: Index
) -> np.ndarray:
    """W2. Complete randomization over routes; whole routes flip.

    No within-route treatment variation, which is what makes some
    methods undefined rather than merely wrong at that level.
    """
    n_routes = index.geometry.n_routes
    treated = _complete(rng, n_routes, round(n_routes * spec.p_treat))
    return treated[index.route]


def _cluster_partial(
    rng: np.random.Generator, spec: AssignmentSpec, index: Index
) -> np.ndarray:
    """W3. Some routes split internally, the rest wholesale.

    Draw order, which is the reproducibility contract: split
    indicators, then propensities, then wholesale coins, then the
    within-route permutations in route order.
    """
    geometry = index.geometry
    n_routes = geometry.n_routes
    is_split = rng.random(n_routes) < spec.within_fraction
    propensity = np.clip(
        rng.uniform(spec.p_treat - spec.prob_spread,
                    spec.p_treat + spec.prob_spread, n_routes),
        *spec.prob_clip,
    )
    wholesale = rng.random(n_routes) < propensity

    w = np.zeros(geometry.n_obs, dtype=np.int8)
    for route in range(n_routes):
        rows = np.flatnonzero(index.route == route)
        if is_split[route]:
            n_treated = round(len(rows) * propensity[route])
            w[rows] = _complete(rng, len(rows), n_treated)
        else:
            w[rows] = np.int8(wholesale[route])
    return w


def _switchback(
    rng: np.random.Generator, spec: AssignmentSpec, index: Index
) -> np.ndarray:
    """W4. One Bernoulli coin per (route, period).

    Structurally a cluster design one level down from W2, and easy to
    miss because it *looks* finer-grained than one.
    """
    geometry = index.geometry
    n_blocks_ = geometry.n_routes * geometry.n_periods
    treated = (rng.random(n_blocks_) < spec.p_treat).astype(np.int8)
    block = index.route * geometry.n_periods + index.period
    return treated[block]


def _full_switchback(
    rng: np.random.Generator, spec: AssignmentSpec, index: Index
) -> np.ndarray:
    """W5. One Bernoulli coin per period; everything flips together.

    The extreme case: ``G`` equals the period count, so every
    cluster-robust method is at or below its resolution floor. Treatment
    is perfectly collinear with calendar time, so any period effect is
    confounded with it -- which is invisible in a world whose predictor
    has no period term (`stages.period_trend`).

    A variant not implemented here draws a single global ABAB/BABA
    phase, giving ``G = 1`` and a randomization distribution with
    support of size two. There is no design-based standard error to
    compute in that case, which is why the Bernoulli-per-period form is
    the one that can appear in a table.
    """
    treated = (rng.random(index.geometry.n_periods)
               < spec.p_treat).astype(np.int8)
    return treated[index.period]


def _symmetric_switchback(
    rng: np.random.Generator, spec: AssignmentSpec, index: Index
) -> np.ndarray:
    """W6. A phase per unit, then deterministic alternation.

    A share ``phase_share`` of units start treated; every unit then
    alternates. Only the phase is random, so the **unit** is the
    independent block even though treatment varies within it.

    With an even period count each unit is treated in exactly half its
    periods, so ``n_1 = N/2`` exactly, for any ``phase_share`` and any
    draw. With an odd count the units that start treated get one extra
    treated period and the balance is only approximate.
    """
    n_units = index.geometry.n_units
    starts_treated = _complete(
        rng, n_units, round(n_units * spec.phase_share)
    )
    phase = 1 - starts_treated          # 0 => treated in period 0
    return ((index.period + phase[index.unit]) % 2 == 0).astype(np.int8)


def _complete(
    rng: np.random.Generator, n: int, n_treated: int
) -> np.ndarray:
    """Complete randomization: exactly ``n_treated`` of ``n`` flip."""
    w = np.zeros(n, dtype=np.int8)
    w[rng.permutation(n)[:n_treated]] = 1
    return w


_DISPATCH = {
    Mechanism.SIMPLE: _simple,
    Mechanism.CLUSTER_FULL: _cluster_full,
    Mechanism.CLUSTER_PARTIAL: _cluster_partial,
    Mechanism.SWITCHBACK: _switchback,
    Mechanism.FULL_SWITCHBACK: _full_switchback,
    Mechanism.SYMMETRIC_SWITCHBACK: _symmetric_switchback,
}
