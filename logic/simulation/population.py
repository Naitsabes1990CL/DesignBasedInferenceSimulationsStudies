"""The frozen population, and the frames read off it.

Reference: `references/Implementation_Guide.md` §1.7-1.10, §5.2.

A population is built once and never re-drawn. Everything downstream
re-randomizes ``W`` against these arrays, which is why they are frozen
read-only on construction: a frozen population that can be mutated is
not frozen, whatever the dataclass says.

The frames here carry population columns only. ``W``, ``WX_c`` and
``Y_obs`` belong to the assignment layer, which draws them against a
population it does not own.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from .index import Index
from .specs import WorldSpec

_ARRAY_FIELDS = ("x", "x_c", "eta", "theta_i", "mu0", "mu1", "u0",
                 "y0", "y1")


# Reason: eq=False because a generated __eq__ would compare ndarrays
# elementwise and return an array, which is not a truth value.
@dataclass(frozen=True, eq=False)
class Population:
    """One frozen population: both arms, for every row.

    Attributes:
        spec: The world this was built from.
        index: The row index (§1.2).
        x: Covariate at row level.
        x_c: Centred covariate, as Lin adjusts on it.
        x_center: The centre subtracted; explicit because Part III
            cannot centre naively (§1.3).
        eta: Base-scale predictor, excluding treatment.
        theta_i: Per-unit effect on the base scale.
        mu0: Control-arm mean surface.
        mu1: Treated-arm mean surface.
        u0: Arm-0 uniforms. Kept because the Poisson CDF is not
            invertible, so they cannot be recovered from ``y0`` (§1.8).
        y0: ``Y_i(0)``.
        y1: ``Y_i(1)``.
        attrs: Oracle quantities (§1.10), filled by the builder.
    """

    spec: WorldSpec
    index: Index
    x: np.ndarray
    x_c: np.ndarray
    x_center: float
    eta: np.ndarray
    theta_i: np.ndarray
    mu0: np.ndarray
    mu1: np.ndarray
    u0: np.ndarray
    y0: np.ndarray
    y1: np.ndarray
    attrs: dict[str, float | str] = field(default_factory=dict)

    def __post_init__(self) -> None:
        """Freeze every array the population owns."""
        for name in _ARRAY_FIELDS:
            getattr(self, name).flags.writeable = False

    @property
    def n_obs(self) -> int:
        """Number of rows."""
        return len(self.y0)

    @property
    def tau(self) -> np.ndarray:
        """``tau_i = Y_i(1) - Y_i(0)``: derived, never drawn (§1.7)."""
        return self.y1 - self.y0


def to_covariate_frame(
    pop: Population, x_center: float
) -> pd.DataFrame:
    """Frame of index columns and the covariate, centred explicitly.

    ``x_center`` is required, not defaulted. At ``n/N = 1`` the trial
    mean is the population mean and Part I can pass
    ``pop.x_center``; Part III cannot, and the argument is what keeps
    that distinction visible (§1.3).

    Args:
        pop: The population to read.
        x_center: Centre to subtract from ``X``.

    Returns:
        Columns ``row, market, route, unit, period, route_period, X,
        X_c``, one row per flight-period.
    """
    index = pop.index
    return pd.DataFrame({
        "row": index.row,
        "market": index.market,
        "route": index.route,
        "unit": index.unit,
        "period": index.period,
        "route_period": index.route_period,
        "X": pop.x,
        "X_c": pop.x - x_center,
    })


def to_frame(pop: Population) -> pd.DataFrame:
    """Frame centred at the population's own centre.

    Args:
        pop: The population to read.

    Returns:
        `to_covariate_frame` evaluated at ``pop.x_center``.
    """
    return to_covariate_frame(pop, pop.x_center)


def to_oracle_frame(pop: Population) -> pd.DataFrame:
    """Frame including both arms. Oracle use only.

    No estimator may see this: it holds both potential outcomes for
    every row, which no design reveals.

    Args:
        pop: The population to read.

    Returns:
        `to_frame` plus ``mu0, mu1, Y0, Y1, tau``.
    """
    frame = to_frame(pop)
    frame["mu0"] = pop.mu0
    frame["mu1"] = pop.mu1
    frame["Y0"] = pop.y0
    frame["Y1"] = pop.y1
    frame["tau"] = pop.tau
    return frame
