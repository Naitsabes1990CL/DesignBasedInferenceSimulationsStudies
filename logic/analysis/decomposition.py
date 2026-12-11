"""Where the effect goes: the parts of τ each design captures or loses.

Reference: `references/Study_Spec.md` §4; `logic/experiments/oracle.py`.

The global effect is ``τ = θ (1 + φ_route + φ_nbr)``: the direct effect
plus within-route and neighbour spillover. Each design's closed-form
bias removes a known amount from the two spillover parts. This module
splits that bias by channel, so a chart can show which part of the
effect a design keeps and which part interference takes away.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

PARTS: tuple[str, ...] = ("direct", "route", "neighbour")
"""The three parts of τ, in the order they add up."""


def _losses(row: pd.Series) -> tuple[float, float]:
    """Lost route and neighbour spillover, per unit of ``θ``.

    Mirrors `logic.experiments.oracle.predicted_bias` channel by channel.
    """
    code, x = row["design"], row["crossing_share"]
    route, nbr = row["phi_route"], row["phi_nbr"]
    if code == "SB-N":
        return 0.0, 0.0
    if code == "CR":
        scale = row["n_flights"] / (row["n_flights"] - 1)
        return route * scale, nbr * scale
    if code in ("CL", "SB-P"):
        zones = row["n_blocks"]
        return 0.0, nbr * x * zones / (zones - 1)
    return 0.0, nbr * x                               # SB-R


def effect_decomposition(summary: pd.DataFrame) -> pd.DataFrame:
    """Captured and lost parts of τ for each design in a summary.

    Args:
        summary: `metrics.summarize` rows for one scenario at one
            ``theta > 0``, one row per design.

    Returns:
        One row per design with, per unit of ``θ``, the size of each
        part (``size_<part>``), the part lost to interference
        (``lost_<part>``, never more than the part itself) and
        ``recovered``, the share of τ the design's estimate centres on.
        Losses use the closed form, so the split is exact.
    """
    rows = []
    for _, row in summary.iterrows():
        lost_route, lost_nbr = _losses(row)
        sizes = (1.0, row["phi_route"], row["phi_nbr"])
        lost = (0.0, lost_route, lost_nbr)
        record = {"design_name": row["design_name"]}
        for part, size, loss in zip(PARTS, sizes, lost):
            record[f"size_{part}"] = size
            record[f"lost_{part}"] = float(np.clip(loss, 0.0, size))
        record["recovered"] = 1.0 - (lost_route + lost_nbr) / sum(sizes)
        rows.append(record)
    return pd.DataFrame(rows)
