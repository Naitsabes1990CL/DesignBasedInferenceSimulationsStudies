"""Inference: normal-approximation tests and randomization tests.

Reference: `references/Study_Spec.md` §6; Bojinov et al. §4.

Two routes to a p-value and an interval:

- **z-test**: ``τ̂`` over the conservative standard error of
  `variance.variance_bound`. Valid asymptotically for the weak null
  (average effect zero).
- **FRT** (Fisher randomization test, Bojinov Algorithm 1): redraw the
  assignment from the design, keep the observed outcomes, recompute
  ``τ̂``. Exact for the sharp null (no flight is ever affected). The
  interval inverts sharp nulls ``Y(w) = Y(0) + τ₀ · E(w)``, where
  ``E`` is the flight's own carryover-weighted exposure; it ignores
  spillover by construction, and that is reported, not hidden.

The FRT is linear in everything: for a bank of ``I`` redraws with
weights ``ω_i`` (`ht.ht_weights`), the redrawn estimate under
hypothesis ``τ₀`` is ``A_i + τ₀ (c_i - d_i)``. One matrix product per
batch of observations therefore serves every ``τ₀`` on the grid.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy.stats import norm

from ..designs.base import Design
from ..dgp.effects import carryover_weights
from .ht import ht_weights

Z_95 = float(norm.ppf(0.975))
"""Two-sided 95 % normal quantile."""


def z_test(estimate: np.ndarray, variance: np.ndarray, level: float = 0.95
           ) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Two-sided test of ``τ = 0`` and the matching interval.

    Args:
        estimate: ``τ̂``.
        variance: Its (conservative) variance estimate.
        level: Confidence level of the interval.

    Returns:
        ``(p_value, lower, upper)``, each shaped like ``estimate``.
    """
    se = np.sqrt(np.maximum(variance, 0.0))
    z = np.divide(np.abs(estimate), se, out=np.full_like(se, np.inf),
                  where=se > 0)
    quantile = norm.ppf(0.5 + level / 2)
    return 2.0 * norm.sf(z), estimate - quantile * se, estimate + quantile * se


def own_exposure_sums(design: Design, paths: np.ndarray, decay: float
                      ) -> np.ndarray:
    """Block sums of ``E_it(w) = Σ_k ω_k w_{t-k}`` (spillover ignored).

    Args:
        design: Supplies ``m`` and the block sizes.
        paths: ``(..., n_blocks, T)`` block paths.
        decay: Carryover decay used for the weights ``ω_k``.

    Returns:
        ``(..., n_blocks, T)`` block sums of the exposure.
    """
    weights = carryover_weights(design.m, decay)
    exposure = weights[0] * paths.astype(float)
    for k in range(1, len(weights)):
        exposure[..., k:] += weights[k] * paths[..., :-k]
    return exposure * design.flights_per_block[:, None]


@dataclass(frozen=True, eq=False)
class RandomizationBank:
    """``I`` redraws of a design, prepared for many FRTs.

    For time-invariant designs (CR, CL) the HT weight of a block is the
    same on every day ``t >= m``, so the bank stores one weight per block
    and works on block *totals*. That cuts CR's bank from
    ``I × N·T`` to ``I × N`` numbers.

    Attributes:
        design: The design redrawn.
        weights: ``(I, n_blocks · T)`` HT weights of each redraw, or
            ``(I, n_blocks)`` when ``collapsed``.
        self_exposure: ``(I,)`` ``c_i``: HT of each redraw's own exposure
            under that redraw.
        decay: Carryover decay of the hypothesis model.
        collapsed: Whether weights act on block totals over ``t >= m``.
    """

    design: Design
    weights: np.ndarray
    self_exposure: np.ndarray
    decay: float
    collapsed: bool = False

    @classmethod
    def draw(cls, design: Design, rng: np.random.Generator,
             n_draws: int, decay: float) -> RandomizationBank:
        """Redraw the design ``n_draws`` times.

        Args:
            design: The design to redraw.
            rng: Source of randomness, independent of the observed draw.
            n_draws: ``I``.
            decay: Carryover decay for the interval's hypothesis model.

        Returns:
            The bank.
        """
        paths = design.draw_blocks(rng, n_draws)
        weights = ht_weights(design, paths)
        exposure = own_exposure_sums(design, paths, decay)
        self_exposure = np.sum(weights * exposure, axis=(-2, -1))
        if design.time_invariant:
            return cls(design, weights[..., design.m], self_exposure,
                       decay, collapsed=True)
        return cls(design, weights.reshape(n_draws, -1), self_exposure,
                   decay)

    @property
    def n_draws(self) -> int:
        """``I``."""
        return self.weights.shape[0]

    def redrawn_estimates(self, sums: np.ndarray) -> np.ndarray:
        """``HT(observed outcome; redraw i)`` for every observation.

        Args:
            sums: ``(R, n_blocks, T)`` observed block sums.

        Returns:
            ``(R, I)`` redrawn estimates.
        """
        if self.collapsed:
            flat = sums[..., self.design.m:].sum(axis=-1)
        else:
            flat = sums.reshape(sums.shape[0], -1)
        return flat @ self.weights.T


def frt_pvalue(observed: np.ndarray, redrawn: np.ndarray) -> np.ndarray:
    """Randomization p-value of the sharp null of no effect.

    Uses ``(1 + #{|τ̂_i| >= |τ̂|}) / (1 + I)``, which is valid for any
    ``I``.

    Args:
        observed: ``(R,)`` observed estimates.
        redrawn: ``(R, I)`` estimates under the redraws.

    Returns:
        ``(R,)`` p-values.
    """
    exceed = np.abs(redrawn) >= np.abs(observed)[:, None] - 1e-12
    return (1.0 + exceed.sum(axis=1)) / (1.0 + redrawn.shape[1])


def frt_interval(observed: np.ndarray, redrawn: np.ndarray,
                 exposure_shift: np.ndarray, grid: np.ndarray,
                 alpha: float = 0.05) -> tuple[np.ndarray, np.ndarray]:
    """Invert sharp-null tests over a grid of constant effects ``τ₀``.

    Under ``H(τ₀)`` the redrawn estimate is ``A_i + τ₀ · shift_i``; the
    hypothesis is kept when its p-value exceeds ``alpha``.

    Args:
        observed: ``(R,)`` observed estimates.
        redrawn: ``(R, I)`` ``A_i``: redraws applied to the observed
            outcome.
        exposure_shift: ``(R, I)`` ``c_i - d_i``.
        grid: ``(R, K)`` candidate ``τ₀`` per observation, sorted.
        alpha: Test level.

    Returns:
        ``(lower, upper)``, each ``(R,)``; NaN where no ``τ₀`` on the
        grid is kept.
    """
    lower = np.full(observed.shape, np.nan)
    upper = np.full(observed.shape, np.nan)
    for r in range(observed.shape[0]):
        tau0 = grid[r][:, None]
        null = redrawn[r][None, :] + tau0 * exposure_shift[r][None, :]
        stat = np.abs(observed[r] - grid[r])[:, None]
        exceed = np.abs(null - tau0) >= stat - 1e-12
        p_value = (1.0 + exceed.sum(axis=1)) / (1.0 + null.shape[1])
        kept = grid[r][p_value > alpha]
        if kept.size:
            lower[r], upper[r] = kept.min(), kept.max()
    return lower, upper
