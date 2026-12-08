"""Conservative design-based variance estimators, one per design.

Reference: `references/Study_Spec.md` §6.1; Bojinov et al. Cor. 1.

Every bound treats outcomes as fixed and the assignment as the only
randomness, so none of them assumes anything about the outcome series:
autocorrelation inflates the variance, but never invalidates the bound.

- **CR, CL(g)**: the Neyman bound on block totals. Both designs fix each
  block's arm for the whole horizon, so any within-block correlation
  over time is absorbed into the block total.
- **SB-N, SB-R(g)**: Bojinov's ``σ̂²_U2`` on each block's mean series;
  blocks are independent, so the variances add with weights
  ``(N_b / N)²``. For ``m = 0`` the per-day-coin analogue
  ``(4 / T²) Σ_t Y_t²`` is used.
- **SB-P(g)**: conditional on the pod split the design is one
  switchback on the contrast series ``Z_t``, so ``σ̂²_U2(Z)`` bounds the
  conditional variance. Without interference the conditional mean does
  not depend on the split, so it bounds the total variance as well.
"""

from __future__ import annotations

import numpy as np

from ..designs.base import Design
from ..designs.cross_sectional import CompleteRandomization
from ..designs.pods import PodSwitchback, pod_membership
from ..designs.switchback import ZoneSwitchback


def bojinov_bound(series: np.ndarray, path: np.ndarray, m: int
                  ) -> np.ndarray:
    """Bojinov's unbiased estimator of the upper bound ``Var^{U2}``.

    Args:
        series: ``(..., T)`` observed outcome of one switchback unit.
        path: ``(..., T)`` its assignment path, drawn from the optimal
            design for ``m`` (so ``T = n·m``, ``n >= 4``, when
            ``m >= 1``).
        m: Carryover order.

    Returns:
        ``(...)`` variance estimates for the HT estimate on ``series``.
    """
    n_periods = series.shape[-1]
    if m == 0:
        return 4.0 * np.sum(series ** 2, axis=-1) / n_periods ** 2
    n_epochs = n_periods // m
    epoch_sums = series[..., m:].reshape(
        series.shape[:-1] + (n_epochs - 1, m)).sum(axis=-1)
    starts = np.arange(1, n_epochs - 2) * m
    same = path[..., starts] == path[..., starts + m]
    middle = 32.0 * np.sum(epoch_sums[..., 1:-1] ** 2 * same, axis=-1)
    ends = 8.0 * (epoch_sums[..., 0] ** 2 + epoch_sums[..., -1] ** 2)
    return (ends + middle) / (n_periods - m) ** 2


def neyman_block_bound(design: Design, paths: np.ndarray,
                       sums: np.ndarray) -> np.ndarray:
    """Neyman bound for designs that fix each block's arm.

    ``τ̂ = G/(N(T-m)) · (mean_treated(Y_b) - mean_control(Y_b))`` on
    block totals ``Y_b``, so ``Var <= (G/(N(T-m)))² (s₁²/G₁ + s₀²/G₀)``.

    Args:
        design: A time-invariant design.
        paths: ``(..., n_blocks, T)`` block paths.
        sums: ``(..., n_blocks, T)`` block sums of the outcome.

    Returns:
        ``(...)`` variance estimates.
    """
    m = design.m
    totals = sums[..., m:].sum(axis=-1)
    treated = paths[..., 0].astype(bool)
    terms = []
    for mask in (treated, ~treated):
        count = mask.sum(axis=-1)
        mean = np.sum(totals * mask, axis=-1) / count
        spread = np.sum(((totals - mean[..., None]) ** 2) * mask, axis=-1)
        terms.append(spread / (count - 1) / count)
    scale = design.n_blocks / (design.network.n_flights
                               * (design.n_periods - m))
    return scale ** 2 * (terms[0] + terms[1])


def _block_means(design: Design, sums: np.ndarray) -> np.ndarray:
    """Per-block mean series ``Σ_{i in b} Y_it / N_b``."""
    return sums / design.flights_per_block[:, None]


def switchback_bound(design: ZoneSwitchback, paths: np.ndarray,
                     sums: np.ndarray) -> np.ndarray:
    """Sum of per-block Bojinov bounds for independent switchbacks."""
    shares = design.flights_per_block / design.network.n_flights
    per_block = bojinov_bound(_block_means(design, sums), paths, design.m)
    return np.sum(shares ** 2 * per_block, axis=-1)


def pod_bound(design: PodSwitchback, paths: np.ndarray,
              sums: np.ndarray) -> np.ndarray:
    """Bojinov bound on the pod contrast series ``Z_t``."""
    shares = design.flights_per_block / design.network.n_flights
    sign = np.where(pod_membership(paths), 1.0, -1.0)
    contrast = np.sum((sign * shares)[..., None]
                      * _block_means(design, sums), axis=-2)
    return bojinov_bound(contrast, paths[..., 0, :], design.m)


def variance_bound(design: Design, paths: np.ndarray, sums: np.ndarray
                   ) -> np.ndarray:
    """The conservative variance estimate for any design of the study.

    Args:
        design: The design that drew ``paths``.
        paths: ``(..., n_blocks, T)`` block paths.
        sums: ``(..., n_blocks, T)`` block sums of the outcome.

    Returns:
        ``(...)`` variance estimates.

    Raises:
        TypeError: For a design this module has no bound for.
    """
    if isinstance(design, CompleteRandomization):
        return neyman_block_bound(design, paths, sums)
    if isinstance(design, PodSwitchback):
        return pod_bound(design, paths, sums)
    if isinstance(design, ZoneSwitchback):
        return switchback_bound(design, paths, sums)
    raise TypeError(f"no variance bound for {type(design).__name__}")
