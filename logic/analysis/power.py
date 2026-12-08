"""Type I error and power, from cell summaries.

Reference: `references/Study_Spec.md` §7.

At ``theta = 0`` the rejection rate is a size; above it, a power. What
"size" means depends on the world:

- **World C**: the sharp null (no flight affected) and the weak null
  (average effect zero) both hold, so both tests should reject at 5 %.
- **World H**: only the weak null holds. The z-test targets it; the
  FRT tests the sharp null, which is false, so its rejection rate at
  ``theta = 0`` is *not* a Type I error for the average effect.
"""

from __future__ import annotations

import pandas as pd

from .metrics import ALPHA, SCENARIO_KEYS, binomial_band

TESTS: dict[str, str] = {"z": "reject_z", "frt": "reject_frt"}
"""Test name to rejection-rate column."""


def type_one_error(summary: pd.DataFrame) -> pd.DataFrame:
    """Rejection rates at ``theta = 0``, with a 99 % Monte Carlo band.

    Args:
        summary: Output of `metrics.summarize`.

    Returns:
        The ``theta = 0`` rows with, per test, the rate, whether it lies
        inside the band around 5 %, and which null it is a size for.
    """
    null = summary[summary["theta"] == 0].copy()
    for test, column in TESTS.items():
        bands = [binomial_band(ALPHA, n) for n in null["n_reps"]]
        null[f"{test}_within_band"] = [
            low <= rate <= high
            for rate, (low, high) in zip(null[column], bands)
        ]
        null[f"{test}_band_upper"] = [high for _, high in bands]
    null["frt_null"] = null["world"].map(
        {"C": "sharp (true)", "H": "sharp (false)"})
    null["z_null"] = "weak (true)"
    return null


def power_curves(summary: pd.DataFrame, test: str = "z") -> pd.DataFrame:
    """Power against ``theta`` (and ``τ``), excluding the null.

    Args:
        summary: Output of `metrics.summarize`.
        test: ``"z"`` or ``"frt"``.

    Returns:
        Rows with ``theta > 0`` and a ``power`` column.
    """
    curves = summary[summary["theta"] > 0].copy()
    curves["power"] = curves[TESTS[test]]
    curves["test"] = test
    return curves


def size_adjusted(summary: pd.DataFrame, test: str = "z") -> pd.DataFrame:
    """Flag cells whose test over-rejects at ``theta = 0``.

    A design whose test is too liberal looks powerful for the wrong
    reason; the benchmark marks its power rather than ranking it.

    Args:
        summary: Output of `metrics.summarize`.
        test: ``"z"`` or ``"frt"``.

    Returns:
        ``summary`` with an ``over_rejects`` column per cell.
    """
    sizes = type_one_error(summary)
    keys = list(SCENARIO_KEYS)
    flag = sizes[keys].copy()
    flag["over_rejects"] = (sizes[TESTS[test]]
                            > sizes[f"{test}_band_upper"])
    return summary.merge(flag, on=keys, how="left")
