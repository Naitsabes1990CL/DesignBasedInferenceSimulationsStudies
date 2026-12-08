"""One Horvitz-Thompson estimator for every design.

Reference: `references/Study_Spec.md` §5; Bojinov et al. eq. (4).

    τ̂ = 1/(N (T-m)) Σ_i Σ_{t>=m} Y_it [ 1{W_{i,t-m:t} = 1}/π¹_it
                                         - 1{W_{i,t-m:t} = 0}/π⁰_it ]

(days 0-indexed). Every flight in a randomization block shares its
block's path, so the estimator only needs *block sums* of the outcome:
``Σ_{i in b} Y_it``. All functions accept leading batch axes, so one
call evaluates thousands of assignments.
"""

from __future__ import annotations

import numpy as np

from ..designs.base import Design


def block_sums(design: Design, y: np.ndarray) -> np.ndarray:
    """Sum flight outcomes within each randomization block.

    Args:
        design: Supplies the flight-to-block map.
        y: ``(..., n_flights, T)`` outcomes.

    Returns:
        ``(..., n_blocks, T)`` block sums.
    """
    membership = (design.block_of_flight[None, :]
                  == np.arange(design.n_blocks)[:, None]).astype(float)
    return np.einsum("...nt,bn->...bt", y, membership)


def window_indicators(paths: np.ndarray, m: int
                      ) -> tuple[np.ndarray, np.ndarray]:
    """Whether each day closes an all-treated or all-control window.

    Args:
        paths: ``(..., T)`` 0/1 assignment paths.
        m: Carryover order; windows span ``m + 1`` days.

    Returns:
        ``(all_on, all_off)`` booleans shaped like ``paths``; days
        ``t < m`` are always False.
    """
    counts = np.cumsum(paths, axis=-1, dtype=np.int32)
    padded = np.concatenate(
        [np.zeros(paths.shape[:-1] + (1,), dtype=np.int32), counts],
        axis=-1)
    n_periods = paths.shape[-1]
    days = np.arange(m, n_periods)
    in_window = padded[..., days + 1] - padded[..., days - m]
    all_on = np.zeros(paths.shape, dtype=bool)
    all_off = np.zeros(paths.shape, dtype=bool)
    all_on[..., m:] = in_window == m + 1
    all_off[..., m:] = in_window == 0
    return all_on, all_off


def ht_weights(design: Design, paths: np.ndarray) -> np.ndarray:
    """Per block-day weights ``(1{on}/π¹ - 1{off}/π⁰) / (N (T-m))``.

    Args:
        design: Supplies ``m``, ``T`` and the window probabilities.
        paths: ``(..., n_blocks, T)`` block paths.

    Returns:
        Weights shaped like ``paths``; the estimate is
        ``Σ weights · block_sums``.
    """
    pi_on, pi_off = design.window_probabilities()
    all_on, all_off = window_indicators(paths, design.m)
    scale = design.network.n_flights * (design.n_periods - design.m)
    return (all_on / pi_on - all_off / pi_off) / scale


def ht_estimate(design: Design, paths: np.ndarray, sums: np.ndarray
                ) -> np.ndarray:
    """The Horvitz-Thompson estimate for each assignment.

    Args:
        design: The design that drew ``paths``.
        paths: ``(..., n_blocks, T)`` block paths.
        sums: ``(..., n_blocks, T)`` block sums of the outcome under
            those paths.

    Returns:
        ``(...)`` estimates.
    """
    return np.sum(ht_weights(design, paths) * sums, axis=(-2, -1))
