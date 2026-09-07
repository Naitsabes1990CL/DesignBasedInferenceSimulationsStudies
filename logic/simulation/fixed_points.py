"""The four identities that must hold before any result is read.

Reference: `references/Implementation_Guide.md` §3.10.

These are algebra. A deviation is a bug and nothing else, which is why
they run before any simulation -- a broken implementation must not be
able to masquerade as a finding.

============  =========================================  =============
identity      claim                                      holds in
============  =========================================  =============
F1            ``gob(L3).tau_hat == dim().tau_hat``       all worlds
F2            ``gob(L3).psi_tau == dim().psi_tau``       all worlds
F3            ``gob(L0).tau_hat == lin().tau_hat``       Gaussian only
F4            ``HC2 == sqrt(s1^2/n1 + s0^2/n0)``         all, always
============  =========================================  =============

**F2 is the one that protects the study.** F1 says two point estimates
agree; F2 says their *influence functions* agree, which implies every
psi-based standard error agrees too. Part I grades standard errors
rather than points, so F2 is the load-bearing identity -- and it is the
one an earlier implementation computed but never asserted.

**F4 is not gated on the mechanism, and gating it would be a mistake.**
The identity is pure algebra about the design matrix: in ``Y ~ 1 + W``
the leverage is ``1 / n_{W_i}`` whatever the vector ``W`` happens to
be, so the collapse holds for any assignment from any mechanism. What
*is* mechanism-dependent is the interpretation -- that this quantity is
the right variance, which is true under row-level randomization and
false otherwise. An algebraic identity and a validity claim can share a
formula and must never share a test.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from .enums import Family
from .estimators import dim, lin
from .gob import gob
from .rungs import Rung, is_admissible
from .variance import sandwich_se

TOL_IDENTITY = 1e-8
TOL_SANDWICH = 1e-10


def check_fixed_points(
    frame: pd.DataFrame, world_family: Family
) -> dict[str, float | bool | None]:
    """Evaluate F1-F4 on one trial.

    Args:
        frame: A trial frame.
        world_family: The family that generated the data.

    Returns:
        A flat dict of gaps and their ``_ok`` flags. F3's entries are
        ``None`` outside the Gaussian world, where the identity is not
        claimed.
    """
    difference = dim(frame)
    intercept_only = gob(frame, Rung.L3, world_family)

    out: dict[str, float | bool | None] = {}
    _record(out, "F1_L3_vs_dim_tau",
            abs(intercept_only.tau_hat - difference.tau_hat),
            TOL_IDENTITY)
    _record(out, "F2_L3_vs_dim_psi",
            float(np.max(np.abs(
                intercept_only.psi_tau - difference.psi_tau))),
            TOL_IDENTITY)
    _record(out, "F3_L0_vs_lin_tau",
            _f3_gap(frame, world_family), TOL_IDENTITY)
    _record(out, "F4_hc2_vs_neyman",
            _f4_gap(frame), TOL_SANDWICH)
    return out


def neyman_se(frame: pd.DataFrame) -> float:
    """``sqrt(s1^2/n1 + s0^2/n0)``, the feasible Neyman standard error.

    Args:
        frame: A trial frame.

    Returns:
        The standard error.
    """
    y = frame["Y_obs"].to_numpy(dtype=float)
    w = frame["W"].to_numpy(dtype=float)
    treated = w == 1
    variance = (y[treated].var(ddof=1) / treated.sum()
                + y[~treated].var(ddof=1) / (~treated).sum())
    return float(np.sqrt(variance))


def all_ok(results: dict[str, float | bool | None]) -> bool:
    """Whether every claimed identity held.

    Args:
        results: The output of `check_fixed_points`.

    Returns:
        ``True`` if no ``_ok`` flag is ``False``. Flags that are
        ``None`` are identities this world does not claim.
    """
    return all(value is not False for key, value in results.items()
               if key.endswith("_ok"))


def _f3_gap(
    frame: pd.DataFrame, world_family: Family
) -> float | None:
    """F3 holds only where arm-wise OLS is the working model."""
    if world_family is not Family.GAUSSIAN:
        return None
    if not is_admissible(Rung.L0, world_family):
        return None
    return abs(gob(frame, Rung.L0, world_family).tau_hat
               - lin(frame).tau_hat)


def _f4_gap(frame: pd.DataFrame) -> float:
    """F4: the sandwich collapse, for any assignment."""
    hc2 = sandwich_se(dim(frame), "HC2").se
    return abs(hc2 - neyman_se(frame))


def _record(
    out: dict[str, float | bool | None],
    name: str,
    gap: float | None,
    tol: float,
) -> None:
    """Store a gap and its verdict, or ``None`` if not claimed."""
    out[name] = gap
    out[f"{name}_ok"] = None if gap is None else bool(gap < tol)
