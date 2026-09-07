"""One trial: a treatment vector applied to a frozen population.

Reference: `references/Implementation_Guide.md` §4.1, §5.10.

A trial is the population plus one draw of ``W``. Only one arm is ever
observed per row -- that is the whole problem -- and the estimand
``tau_fp`` is a property of the population, unchanged by which mechanism
drew ``W``. What the mechanism changes is the *variance*, and for the
mechanisms with a random ``n_1``, a small ``O(1/G)`` bias.

`assignment_draws` is the honest oracle for any mechanism: only
row-level complete randomization has a closed-form design variance
(`oracle.design_variance`), so everywhere else the truth has to come
from redrawing ``W`` and looking at the spread.

The difference in means here is deliberately minimal. §3's estimator
layer generalizes it; this is what the assignment layer needs to show
its own work.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any, NamedTuple

import numpy as np
import pandas as pd

from .assignment import AssignmentSpec, assign
from .population import Population, to_frame


class DrawSummary(NamedTuple):
    """Monte Carlo summary of one (population, mechanism) cell.

    Attributes:
        tau_hat: The estimate from every draw.
        n_treated: Treated row count from every draw.
        tau_fp: The estimand, from the population.
        bias: ``mean(tau_hat) - tau_fp``.
        bias_mcse: Monte Carlo standard error of ``bias``.
        sd: ``sd(tau_hat)`` -- the design SD, as truth.
        n_draws: How many assignments were drawn.
        n_degenerate: How many of them left an arm empty and were
            excluded. **Every other field is conditional on a usable
            draw.** With few blocks this is not a rounding detail: a
            period-level design on four periods loses 2 of its 16
            possible assignments, so about one draw in eight.
    """

    tau_hat: np.ndarray
    n_treated: np.ndarray
    tau_fp: float
    bias: float
    bias_mcse: float
    sd: float
    n_draws: int
    n_degenerate: int

    @property
    def bias_ratio(self) -> float:
        """Bias in units of its own Monte Carlo error.

        Above about 3 in absolute value, the bias is real rather than
        noise. A fixed-``n_1`` mechanism should sit near zero.
        """
        return self.bias / self.bias_mcse if self.bias_mcse > 0 else 0.0


def observe(pop: Population, w: np.ndarray) -> np.ndarray:
    """The switching equation: reveal one arm per row.

    Args:
        pop: The frozen population.
        w: Treatment vector at row level.

    Returns:
        ``Y_obs = W * Y(1) + (1 - W) * Y(0)``.

    Raises:
        ValueError: If ``w`` is not row-length or not binary.
    """
    w = np.asarray(w)
    if w.shape != (pop.n_obs,):
        raise ValueError(
            f"w must have shape ({pop.n_obs},); got {w.shape}"
        )
    if not np.isin(w, (0, 1)).all():
        raise ValueError("w must be binary")
    return np.where(w == 1, pop.y1, pop.y0)


def difference_in_means(y_obs: np.ndarray, w: np.ndarray) -> float:
    """The difference in observed arm means.

    Args:
        y_obs: Observed outcomes.
        w: Treatment vector.

    Returns:
        ``mean(y | W=1) - mean(y | W=0)``, or ``nan`` if either arm is
        empty -- which a cluster design with few blocks can produce, and
        which must not be silently dropped.
    """
    treated = w == 1
    if not treated.any() or treated.all():
        return float("nan")
    return float(y_obs[treated].mean() - y_obs[~treated].mean())


def run_trial(
    pop: Population, spec: AssignmentSpec, rng: np.random.Generator
) -> tuple[float, int]:
    """Draw one assignment and estimate from it.

    Args:
        pop: The frozen population.
        spec: The mechanism.
        rng: Generator.

    Returns:
        ``(tau_hat, n_treated)`` for this draw.
    """
    w = assign(rng, spec, pop.index)
    return difference_in_means(observe(pop, w), w), int(w.sum())


def assignment_draws(
    pop: Population,
    spec: AssignmentSpec,
    n_draws: int = 2000,
    seed: int = 0,
) -> DrawSummary:
    """Redraw ``W`` many times and summarise what the design does.

    The population never changes; every draw re-randomizes against the
    same frozen arms. That is the design-based sampling distribution,
    and its spread is the design SD that a standard error is trying to
    estimate.

    Args:
        pop: The frozen population.
        spec: The mechanism to draw from.
        n_draws: Number of assignments.
        seed: Base seed. Two mechanisms given the same seed see
            different streams only because they consume differently --
            do not read cross-mechanism differences as paired.

    Returns:
        A `DrawSummary`.

    Raises:
        ValueError: If every draw was degenerate.
    """
    tau_hat, n_treated = _draw_many(pop, spec, n_draws, seed)
    usable = np.isfinite(tau_hat)
    if not usable.any():
        raise ValueError(
            f"every draw was degenerate for {spec.mechanism.value}; "
            "one arm was always empty"
        )
    kept = tau_hat[usable]
    tau_fp = float(pop.attrs["tau_fp"])
    sd = float(kept.std(ddof=1))
    return DrawSummary(
        tau_hat=tau_hat,
        n_treated=n_treated,
        tau_fp=tau_fp,
        bias=float(kept.mean() - tau_fp),
        bias_mcse=sd / np.sqrt(len(kept)),
        sd=sd,
        n_draws=int(usable.sum()),
        n_degenerate=int((~usable).sum()),
    )


def _draw_many(
    pop: Population, spec: AssignmentSpec, n_draws: int, seed: int
) -> tuple[np.ndarray, np.ndarray]:
    """Run ``n_draws`` trials against one population.

    Args:
        pop: The frozen population.
        spec: The mechanism.
        n_draws: Number of assignments.
        seed: Base seed for the assignment stream.

    Returns:
        ``(tau_hat, n_treated)``, both length ``n_draws``. Degenerate
        draws appear as ``nan`` rather than being skipped, so the caller
        can count them.
    """
    rng = np.random.default_rng(seed)
    tau_hat = np.empty(n_draws)
    n_treated = np.empty(n_draws, dtype=np.int64)
    for draw in range(n_draws):
        tau_hat[draw], n_treated[draw] = run_trial(pop, spec, rng)
    return tau_hat, n_treated


def to_trial_frame(pop: Population, w: np.ndarray) -> pd.DataFrame:
    """Population columns plus one realized assignment.

    This is the frame an analyst sees: the covariate, the treatment
    they were given, and the one outcome that was revealed. It carries
    no potential outcomes -- `population.to_oracle_frame` is the view
    that does, and no estimator may take it.

    Args:
        pop: The frozen population.
        w: Treatment vector at row level.

    Returns:
        `population.to_frame` plus ``W``, ``WX_c`` and ``Y_obs``.
    """
    frame = to_frame(pop)
    frame["W"] = np.asarray(w, dtype=float)
    frame["WX_c"] = frame["W"] * frame["X_c"]
    frame["Y_obs"] = observe(pop, w)
    return frame


def replicate(
    pop: Population,
    spec: AssignmentSpec,
    record: Callable[[pd.DataFrame], dict[str, Any]],
    n_draws: int = 1000,
    seed: int = 0,
    skip_degenerate: bool = True,
) -> pd.DataFrame:
    """Redraw ``W`` and record something from each trial.

    The general form of `assignment_draws`: instead of a fixed summary
    it takes a callable, so an estimator study and a standard-error
    study are the same loop.

    Args:
        pop: The frozen population.
        spec: The mechanism to draw from.
        record: Maps a trial frame to a dict of numbers.
        n_draws: Number of assignments.
        seed: Base seed.
        skip_degenerate: Drop draws leaving an arm empty. With few
            blocks these are common and are not estimable, so the
            default is to skip and let the caller compare row counts.

    Returns:
        One row per usable draw.
    """
    rng = np.random.default_rng(seed)
    rows: list[dict[str, Any]] = []
    for draw in range(n_draws):
        w = assign(rng, spec, pop.index)
        if skip_degenerate and len(np.unique(w)) < 2:
            continue
        entry = record(to_trial_frame(pop, w))
        entry["draw"] = draw
        rows.append(entry)
    return pd.DataFrame(rows)
