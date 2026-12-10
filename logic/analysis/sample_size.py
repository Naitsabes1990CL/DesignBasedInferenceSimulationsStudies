"""Sample size: the horizon needed for 80 % power, and the MDE.

Reference: `references/Study_Spec.md` §7.

The network is fixed, so "sample size" is the horizon ``T`` in days.
Two readings of the same power surface:

- **Required horizon** ``T₈₀``: for a given effect, the shortest
  horizon with 80 % power, interpolated on ``log T`` between grid
  horizons. Censored below the shortest and above the longest horizon.
- **Minimum detectable effect** (MDE): for a given horizon, the
  smallest injected effect with 80 % power, interpolated linearly in
  ``theta``. Censored above the largest injected effect.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from .metrics import SCENARIO_KEYS
from .power import TESTS

TARGET_POWER = 0.8


def _crossing(x: np.ndarray, power: np.ndarray, target: float
              ) -> tuple[float, str]:
    """First ``x`` where ``power`` reaches ``target``, interpolated.

    Returns:
        ``(value, censoring)``: censoring is ``""``, ``"<="`` (already
        reached at the first ``x``) or ``">"`` (never reached).
    """
    reached = np.flatnonzero(power >= target)
    if reached.size == 0:
        return float("nan"), ">"
    first = reached[0]
    if first == 0:
        return float(x[0]), "<="
    x0, x1, p0, p1 = x[first - 1], x[first], power[first - 1], power[first]
    return float(x0 + (target - p0) * (x1 - x0) / (p1 - p0)), ""


def required_horizon(summary: pd.DataFrame, test: str = "z",
                     target: float = TARGET_POWER) -> pd.DataFrame:
    """``T₈₀`` per scenario and effect size.

    Args:
        summary: Output of `metrics.summarize`.
        test: ``"z"`` or ``"frt"``.
        target: Power to reach.

    Returns:
        One row per scenario (without the horizon) and ``theta > 0``,
        with ``t_required`` in days and its ``censoring`` flag.
    """
    keys = [k for k in SCENARIO_KEYS if k != "n_periods"] + ["theta"]
    rows = []
    for values, group in summary[summary["theta"] > 0].groupby(keys):
        group = group.sort_values("n_periods")
        log_t, censoring = _crossing(np.log(group["n_periods"].to_numpy()),
                                     group[TESTS[test]].to_numpy(), target)
        rows.append({**dict(zip(keys, values)),
                     "tau": group["tau"].iloc[0],
                     "t_required": float(np.exp(log_t)),
                     "censoring": censoring, "test": test})
    return pd.DataFrame(rows)


def minimum_detectable_effect(summary: pd.DataFrame, test: str = "z",
                              target: float = TARGET_POWER
                              ) -> pd.DataFrame:
    """MDE per scenario and horizon.

    Args:
        summary: Output of `metrics.summarize`.
        test: ``"z"`` or ``"frt"``.
        target: Power to reach.

    Returns:
        One row per scenario with ``mde_theta`` (injected direct
        effect), ``mde_tau`` (the global effect it implies) and the
        ``censoring`` flag.
    """
    rows = []
    for values, group in summary.groupby(list(SCENARIO_KEYS)):
        group = group.sort_values("theta")
        theta, censoring = _crossing(group["theta"].to_numpy(),
                                     group[TESTS[test]].to_numpy(), target)
        per_theta = (group["tau"] / group["theta"]).replace(
            [np.inf, -np.inf], np.nan).dropna()
        ratio = per_theta.iloc[0] if len(per_theta) else np.nan
        rows.append({**dict(zip(SCENARIO_KEYS, values)),
                     "mde_theta": theta, "mde_tau": theta * ratio,
                     "censoring": censoring, "test": test})
    return pd.DataFrame(rows)
