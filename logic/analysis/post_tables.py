"""Tables for the article: designs, parameters, scorecard.

Each function returns a `DataFrame` of display strings, one row per
table row. `logic.viz.table_figures.fig_table` draws them as images,
because Medium has no tables. Every number is read from the specs,
the designs or the study results, never typed in.
"""

from __future__ import annotations

import pandas as pd

from ..designs import ZONED_CODES, make_design
from ..dgp.effects import FALLBACK_DECAY
from ..dgp.network import Network
from ..dgp.specs import EffectSpec, NoiseSpec
from ..dgp.worlds import SIGMA_ETA_H
from ..experiments.grid import AUTOCORRELATION, HORIZONS, PARTITIONS
from ..experiments.runner import RunSettings
from .scorecard import design_scorecard

MAIN: tuple[tuple[str, str], ...] = (
    ("SB-N", "Whole-network switchback (Bojinov et al.)"),
    ("SB-P(g2)", "Pod switchback"), ("SB-R(g2)", "Regional switchback"),
    ("CL(g2)", "Cluster randomization"), ("CR", "Complete randomization"))
"""Design names in the article's order, with their display labels."""

RANDOMIZES: dict[str, str] = {
    "CR": "each flight, once for the whole test",
    "CL": "each cluster of routes, once for the whole test",
    "SB-N": "the whole network, at each switch point",
    "SB-P": "the clusters into two pods once; the pods flip in "
            "opposite phase at each switch point",
    "SB-R": "each cluster on its own coin, at each switch point",
}
"""What one coin flip decides, per design family."""

ASSUMES: dict[str, str] = {
    "CR": "no interference between flights",
    "CL": "no spillover between clusters",
    "SB-N": "carryover lasts at most m days",
    "SB-P": "carryover at most m days; no spillover between clusters",
    "SB-R": "carryover at most m days; no spillover between clusters",
}
"""The identifying assumption, per design family."""


def _family(name: str) -> str:
    return name.split("(")[0]


def _percent(x: float, digits: int = 0) -> str:
    return f"{x:.{digits}%}".replace("-", "−")


def design_table(network: Network, card: pd.DataFrame, m: int = 1,
                 n_periods: int = 56, g: int = 2) -> pd.DataFrame:
    """T1: what each design randomizes, assumes and loses.

    Args:
        network: The geometry.
        card: `design_scorecard` rows for the same ``m`` and horizon.
        m: Carryover order.
        n_periods: Horizon in days.
        g: Cluster size of the clustered designs.

    Returns:
        Display table, one row per main design.
    """
    card = card.set_index("design_name")
    rows = []
    for name, label in MAIN:
        code = _family(name)
        design = make_design(code, network, m, n_periods,
                             g if code in ZONED_CODES else 1)
        rows.append({
            "Design": label,
            "One coin decides": RANDOMIZES[code],
            "Coins": str(design.independent_draws),
            "Assumes": ASSUMES[code],
            "Expected bias": _percent(card.loc[name, "rel_bias_closed"],
                                      1 if code != "CR" else 0),
        })
    return pd.DataFrame(rows)


def parameter_table(network: Network) -> pd.DataFrame:
    """T2: the simulation's settings, read from the specs.

    Args:
        network: The geometry.

    Returns:
        Display table with ``Component`` and ``Setting`` columns.
    """
    noise, effects, run = NoiseSpec(), EffectSpec(), RunSettings()
    sizes = network.flights_per_route
    rho = AUTOCORRELATION["both"][0]
    total = 1 + effects.phi_route + effects.phi_nbr
    rows = [
        ("Network", f"1 hub, {network.n_routes} routes, "
         f"{network.n_flights} daily flights ({sizes.min()} to "
         f"{sizes.max()} per route)"),
        ("Spillover", f"same route {effects.phi_route:g}·θ; adjacent "
         f"regions {effects.phi_nbr:g}·θ"),
        ("Global effect", f"τ = {total:g}·θ; reference θ = 0.3, "
         f"τ = {total * 0.3:.3f}"),
        ("World C", "every flight has the same effect θ"),
        ("World H", f"flight effects θ + η_i, η_i ~ N(0, "
         f"{SIGMA_ETA_H:g}²), mean exactly zero"),
        ("Baseline SDs", f"route {noise.sigma_route:g}, flight "
         f"{noise.sigma_flight:g}, daily network shock "
         f"{noise.sigma_period:g}, flight-day noise {noise.sigma_eps:g}"),
        ("Carryover", f"m ∈ {{0, 1, 2}} days, weights ∝ "
         f"{FALLBACK_DECAY:g}^k"),
        ("Autocorrelation", f"AR(1,7), ρ₁ = {rho[0]:g}, ρ₇ = {rho[1]:g} "
         "(robustness runs only)"),
        ("Clusters", "g ∈ {" + ", ".join(map(str, PARTITIONS))
         + "} neighbouring routes"),
        ("Monte Carlo", f"horizons {', '.join(map(str, HORIZONS))} days; "
         f"{run.n_reps:,} runs per cell; {run.n_bank} FRT redraws"),
    ]
    return pd.DataFrame(rows, columns=["Component", "Setting"])


def _days(row: pd.Series) -> str:
    if row["t_censoring"] == ">":
        return "never"
    if row["t_censoring"] == "<=":
        return "≤ 28"
    return f"{row['t_required']:.0f}"


def scorecard_table(summary: pd.DataFrame, m: int = 1,
                    n_periods: int = 56, theta: float = 0.3,
                    test: str = "frt") -> pd.DataFrame:
    """T3: the main designs in worlds C and H, side by side.

    Args:
        summary: Block A summaries.
        m: Carryover order.
        n_periods: Horizon for size and power.
        theta: Reference direct effect.
        test: ``"frt"`` or ``"z"``.

    Returns:
        Display table: bias, false-positive rate, power and days to
        80 % power, each as ``C / H``.
    """
    cards = {w: design_scorecard(summary, w, m, n_periods, theta,
                                 test=test).set_index("design_name")
             for w in ("C", "H")}
    rows = []
    for name, label in MAIN:
        c, h = cards["C"].loc[name], cards["H"].loc[name]
        rows.append({
            "Design": label,
            "Bias": _percent(c["rel_bias_closed"], 1),
            "False positives (C / H)":
                f"{_percent(c['size'], 1)} / {_percent(h['size'], 1)}",
            f"Power at {n_periods} days (C / H)":
                f"{_percent(c['power'])} / {_percent(h['power'])}",
            "Days to 80% (C / H)": f"{_days(c)} / {_days(h)}",
        })
    return pd.DataFrame(rows)


def days_by_carryover(summary: pd.DataFrame, world: str = "C",
                      theta: float = 0.3, test: str = "frt"
                      ) -> pd.DataFrame:
    """Days to 80 % power for each main design and carryover order.

    Args:
        summary: Block A summaries.
        world: World key.
        theta: Reference direct effect.
        test: ``"frt"`` or ``"z"``.

    Returns:
        Long table: ``design_name``, ``m``, ``t_required`` (``inf`` when
        not reached in 224 days) and ``t_censoring``.
    """
    frames = []
    for m in (0, 1, 2):
        card = design_scorecard(summary, world, m, HORIZONS[1], theta,
                                test=test)
        card = card[card["design_name"].isin([n for n, _ in MAIN])]
        frames.append(card[["design_name", "t_required", "t_censoring"]]
                      .assign(m=m))
    out = pd.concat(frames, ignore_index=True)
    out["t_required"] = out["t_required"].astype(float)
    return out
