"""Per-cell summaries: bias, precision, honesty of the SE, coverage.

Reference: `references/Study_Spec.md` §7.

`summarize` reduces the runner's long table (one row per replication
and effect size) to one row per cell and effect size. Because the world
is frozen and only the assignment is redrawn, the spread of the
estimates across replications *is* the true design SD -- the oracle the
conservative standard errors are graded against.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

ALPHA = 0.05
"""Nominal test level."""

CELL_KEYS: tuple[str, ...] = (
    "block", "world", "m", "n_periods", "design", "g", "design_name",
    "spillover", "autocorrelation", "regime", "phi_route", "phi_nbr",
    "n_flights", "n_blocks", "n_rows", "independent_draws",
    "crossing_share",
)
"""Columns constant within a cell; together with ``theta`` the key."""

SCENARIO_KEYS: tuple[str, ...] = (
    "block", "world", "m", "n_periods", "design_name", "spillover",
    "autocorrelation", "regime",
)
"""The minimal subset of `CELL_KEYS` that identifies a cell."""


def _cell_statistics(group: pd.DataFrame) -> pd.Series:
    """Every summary statistic of one ``(cell, theta)`` group."""
    tau = group["tau"].iloc[0]
    estimate = group["estimate"].to_numpy()
    se = np.sqrt(group["variance"].to_numpy())
    sd = estimate.std(ddof=1)
    covered_z = (group["ci_z_lo"] <= tau) & (tau <= group["ci_z_hi"])
    has_ci = group["ci_frt_lo"].notna()
    covered_frt = ((group["ci_frt_lo"] <= tau) & (tau <= group["ci_frt_hi"])
                   )[has_ci]
    return pd.Series({
        "n_reps": len(group),
        "tau": tau,
        "tau_visible": group["tau_visible"].iloc[0],
        "predicted_bias": group["predicted_bias"].iloc[0],
        "mean_estimate": estimate.mean(),
        "bias": estimate.mean() - tau,
        "bias_mc_se": sd / np.sqrt(len(estimate)),
        "rmse": np.sqrt(np.mean((estimate - tau) ** 2)),
        "design_sd": sd,
        "mean_se": se.mean(),
        "se_ratio": se.mean() / sd if sd > 0 else np.nan,
        "reject_z": np.mean(group["p_z"] <= ALPHA),
        "reject_frt": np.mean(group["p_frt"] <= ALPHA),
        "cover_z": covered_z.mean(),
        "cover_frt": covered_frt.mean() if has_ci.any() else np.nan,
        "width_z": (group["ci_z_hi"] - group["ci_z_lo"]).mean(),
        "width_frt": (group["ci_frt_hi"] - group["ci_frt_lo"]).mean(),
    })


def summarize(frame: pd.DataFrame) -> pd.DataFrame:
    """One row per cell and effect size.

    Args:
        frame: The runner's long table (`run_cell` / `run_grid`).

    Returns:
        The summary, keyed by `CELL_KEYS` plus ``theta``.
    """
    keys = [key for key in CELL_KEYS if key in frame.columns] + ["theta"]
    rows = [
        {**dict(zip(keys, values)), **_cell_statistics(group).to_dict()}
        for values, group in frame.groupby(keys, sort=False)
    ]
    return pd.DataFrame(rows)


def relative_bias(summary: pd.DataFrame) -> pd.Series:
    """Bias as a share of ``τ``; NaN where ``τ = 0``."""
    return summary["bias"] / summary["tau"].where(summary["tau"] != 0)


def binomial_band(rate: float, n: int, z: float = 2.576
                  ) -> tuple[float, float]:
    """Monte Carlo band around a nominal rejection rate.

    Args:
        rate: Nominal rate, e.g. 0.05.
        n: Replications.
        z: Normal quantile; the default is a 99 % band.

    Returns:
        ``(lower, upper)``.
    """
    half = z * np.sqrt(rate * (1 - rate) / n)
    return rate - half, rate + half
