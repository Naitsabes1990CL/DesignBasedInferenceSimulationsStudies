"""The design scorecard: one row per design, every criterion side by side.

Reference: `references/Study_Spec.md` §7.

The benchmark notebook compares designs within a world on four axes:
does the estimate recover the true effect (bias), is the test honest
(size, coverage), is it sensitive (power, MDE), and how long must the
experiment run (``T₈₀``). `design_scorecard` lays those out for one
scenario so the comparison is a single table, not five charts.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from .power import TESTS
from .sample_size import minimum_detectable_effect, required_horizon

SIZE_TOLERANCE = 0.075
"""Rejection rate at the null above which a test is called oversized."""


def _scenario(summary: pd.DataFrame, **fixed) -> pd.DataFrame:
    """Rows matching every ``column=value`` in ``fixed``."""
    mask = np.ones(len(summary), dtype=bool)
    for column, value in fixed.items():
        mask &= summary[column].to_numpy() == value
    return summary[mask]


def design_scorecard(summary: pd.DataFrame, world: str, m: int,
                     n_periods: int, theta: float, test: str = "z",
                     spillover: str = "on") -> pd.DataFrame:
    """Every criterion for every design in one scenario.

    Args:
        summary: Output of `metrics.summarize` covering all horizons.
        world: ``"C"`` or ``"H"``.
        m: Carryover order.
        n_periods: Horizon for bias, size, power and MDE.
        theta: Direct effect for bias, power and ``T₈₀``.
        test: ``"z"`` or ``"frt"`` for size, power, MDE and ``T₈₀``.
        spillover: ``"on"`` or ``"off"``.

    Returns:
        One row per design: ``rel_bias`` (Monte Carlo bias / τ) and its
        ``rel_bias_se``, ``rel_bias_closed`` (closed form), ``size``,
        ``oversized``, ``coverage``, ``power``, ``mde_tau``,
        ``t_required`` (``inf`` when not reached within the grid), its
        ``t_censoring`` flag (``"<="`` when already reached at the
        shortest horizon) and ``independent_draws``.
    """
    scope = _scenario(summary, world=world, m=m, spillover=spillover)
    at_t = _scenario(scope, n_periods=n_periods)
    null = at_t[at_t["theta"] == 0].set_index("design_name")
    hit = at_t[np.isclose(at_t["theta"], theta)].set_index("design_name")
    table = pd.DataFrame({
        "rel_bias": hit["bias"] / hit["tau"],
        "rel_bias_se": hit["bias_mc_se"] / hit["tau"],
        "rel_bias_closed": hit["predicted_bias"] / hit["tau"],
        "size": null[TESTS[test]],
        "coverage": hit[f"cover_{test}"],
        "power": hit[TESTS[test]],
        "independent_draws": hit["independent_draws"],
    })
    table["oversized"] = table["size"] > SIZE_TOLERANCE
    mde = minimum_detectable_effect(at_t, test).set_index("design_name")
    table["mde_tau"] = mde["mde_tau"]
    horizons = required_horizon(scope, test)
    horizons = horizons[np.isclose(horizons["theta"], theta)]
    horizons = horizons.set_index("design_name")
    table["t_required"] = horizons["t_required"].where(
        horizons["censoring"] != ">", np.inf)
    table["t_censoring"] = horizons["censoring"]
    return table.reset_index().sort_values("design_name", kind="stable")


def recommend(card: pd.DataFrame, max_rel_bias: float = 0.02
              ) -> pd.DataFrame:
    """Rank the designs a practitioner could defend, fastest first.

    A design is admissible when its test is not oversized, can detect
    some effect in the grid (a finite MDE: a test that never rejects is
    not a test), and its closed-form bias is within ``max_rel_bias`` of
    the effect; admissible designs are ordered by ``T₈₀``, then MDE.

    Reason: the closed form is exact (and matches the Monte Carlo bias
    within its standard error); the Monte Carlo bias at one horizon is
    too noisy to draw a 2 % line through.

    Args:
        card: Output of `design_scorecard`.
        max_rel_bias: Tolerated ``|bias| / τ``.

    Returns:
        ``card`` with an ``admissible`` flag and a ``rank`` (``NaN``
        for inadmissible designs), sorted by rank.
    """
    card = card.assign(admissible=(~card["oversized"])
                       & card["mde_tau"].notna()
                       & (card["rel_bias_closed"].abs()
                          <= max_rel_bias))
    ranked = card[card["admissible"]].sort_values(["t_required", "mde_tau"])
    card["rank"] = np.nan
    card.loc[ranked.index, "rank"] = np.arange(1, len(ranked) + 1)
    return card.sort_values(["rank", "design_name"], na_position="last")
