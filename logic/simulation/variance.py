"""Standard errors: the two §3 needs, not yet the §4 menu.

Reference: `references/Implementation_Guide.md` §3.8, §3.9.

`sandwich_se` and `psi_se` are here because fixed points F2 and F4
cannot be checked without them. The rest of the menu -- CV3, the wild
cluster bootstrap, CCV, TSCB, Eq2 -- belongs to §4 and is not here yet.

Two facts this module encodes rather than documents:

**The sandwich family needs an OLS representation.** It reads the
design matrix, the residuals and the leverages, and GOB has none of
them. So every sandwich method raises for a GOB fit while `psi_se` does
not -- which is what makes `psi_se` the only method that spans all
three estimators.

**D1 and D2 are one line apart.** Sum the influence contributions
within clusters before squaring, or don't. That single branch is the
whole distinction between under-pricing and correctly pricing a
clustered design.
"""

from __future__ import annotations

from typing import NamedTuple

import numpy as np

from .estimators import EstimatorFit

_HC_KINDS = ("HC0", "HC1", "HC2", "HC3")


class StandardError(NamedTuple):
    """One standard error, with what produced it.

    Attributes:
        se: The standard error.
        method: Label, e.g. ``"HC2"`` or ``"psi[route]"``.
        n_clusters: Blocks summed over, or ``None`` for a
            unit-level (D1) estimate.
    """

    se: float
    method: str
    n_clusters: int | None = None


def sandwich_se(
    fit: EstimatorFit, kind: str = "HC2"
) -> StandardError:
    """Heteroskedasticity-robust standard error, HC0 through HC3.

    For the difference in means this is not merely *a* robust standard
    error. In ``Y ~ 1 + W`` the leverage of row ``i`` is exactly
    ``1 / n_{W_i}``, so the HC2 weight is the Bessel correction and the
    sandwich collapses to ``s1^2/n1 + s0^2/n0`` -- the feasible Neyman
    variance, identically rather than asymptotically (§3.3).

    Args:
        fit: An OLS-representable fit.
        kind: One of ``HC0``, ``HC1``, ``HC2``, ``HC3``.

    Returns:
        The standard error of the effect coefficient.

    Raises:
        ValueError: If the fit has no OLS representation, or ``kind``
            is not one of the four.
    """
    _require_ols(fit)
    if kind not in _HC_KINDS:
        raise ValueError(
            f"unknown sandwich kind {kind!r}; expected one of "
            f"{list(_HC_KINDS)}"
        )
    design, resid = fit.design, fit.resid
    n_obs, n_params = design.shape
    squared = resid ** 2
    if kind == "HC1":
        squared = squared * n_obs / (n_obs - n_params)
    elif kind == "HC2":
        squared = squared / (1.0 - fit.leverage)
    elif kind == "HC3":
        squared = squared / (1.0 - fit.leverage) ** 2

    bread = np.linalg.pinv(design.T @ design)
    meat = design.T @ (design * squared[:, None])
    covariance = bread @ meat @ bread
    return StandardError(
        float(np.sqrt(covariance[fit.coef_index, fit.coef_index])),
        kind,
    )


def psi_se(
    fit: EstimatorFit,
    clusters: np.ndarray | None = None,
    label: str = "",
) -> StandardError:
    """Influence-function standard error, D1 or D2.

    ``V_D1 = sum_i psi_i^2 / n^2`` against
    ``V_D2 = sum_g (sum_{i in g} psi_i)^2 / n^2``. One branch.

    The ``G / (G - 1)`` factor is a small-sample patch, not a design
    argument. It is doing real work by the time ``G`` reaches single
    digits, and it is not enough there -- which is why the few-cluster
    section exists.

    Args:
        fit: Any fit; only the influence function is read.
        clusters: Block labels per row, or ``None`` for D1.
        label: Level name, for the returned method string.

    Returns:
        The standard error.
    """
    psi = fit.psi_tau
    n_obs = len(psi)
    if clusters is None:
        variance = float(np.sum(psi ** 2)) / n_obs ** 2
        return StandardError(float(np.sqrt(variance)), "psi", None)

    # Reason: bincount is one pass; the obvious comprehension over
    # unique labels is O(G*n), which at the row level is 1440 full
    # scans per replication (§3.9, change C5).
    _, inverse = np.unique(np.asarray(clusters), return_inverse=True)
    sums = np.bincount(inverse, weights=psi)
    n_groups = len(sums)
    patch = n_groups / max(n_groups - 1, 1)
    variance = patch * float(np.sum(sums ** 2)) / n_obs ** 2
    name = f"psi[{label}]" if label else "psi[clustered]"
    return StandardError(float(np.sqrt(variance)), name, n_groups)


def _require_ols(fit: EstimatorFit) -> None:
    """Guard the sandwich family's precondition.

    Args:
        fit: The fit to check.

    Raises:
        ValueError: If the fit carries no OLS payload.
    """
    if not fit.is_ols or fit.coef_index is None:
        raise ValueError(
            f"{fit.name} has no OLS representation; use psi_se instead"
        )
