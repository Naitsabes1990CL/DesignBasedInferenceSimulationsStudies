"""Regenerate the publication figures from the saved study results.

Usage (from the repo root, after `src.run_study` and its ``--showcase``
run)::

    python -m src.make_figures                 # every figure, both outputs
    python -m src.make_figures --only 03 05    # a subset, by number
    python -m src.make_figures --profile post  # one output only

Writes ``figures/post/*.png`` (Medium, 1,400 px wide),
``figures/paper/*.pdf`` (Computer Modern, vector) and
``figures/captions.md`` (captions and alt text for both).
"""

from __future__ import annotations

import argparse
import logging
from collections.abc import Callable, Iterator

import numpy as np
import pandas as pd

from logic.analysis import (
    binomial_band,
    design_scorecard,
    effect_decomposition,
)
from logic.analysis.showcase import frt_example
from logic.data_io import load
from logic.dgp import build_world, make_partition
from logic.analysis import post_tables as pt
from logic.designs import make_design
from logic.viz import carryover_figures as cf
from logic.viz import equation_figures as ef
from logic.viz import result_figures as rf
from logic.viz import story_figures as sf
from logic.viz import technical_figures as tf
from logic.viz.table_figures import fig_table
from logic.viz.export import FIGURES_DIR, save_figure
from logic.viz.profiles import Profile, use_profile

SCENARIO = {"world": "C", "m": 1, "n_periods": 56, "spillover": "on"}
"""The reference scenario of the article."""

THETA = 0.3
"""Reference direct effect; τ = 1.55 θ ≈ 0.47."""

CAPTIONS: dict[str, tuple[str, str]] = {
    "01_network": (
        "The simulated network as a graph: 20 spoke routes from a single "
        "hub, north to south, with 100 daily flights. Grey bands group "
        "routes into clusters of two; dark arcs are neighbour links that "
        "cross a cluster border.",
        "A hub with 20 spokes on a fan; node sizes show flight counts, "
        "curved links join adjacent spokes, and callouts explain "
        "same-route and neighbour spillover."),
    "02_designs": (
        "One random assignment of each design over 56 days. Rows are "
        "flights; colour is treatment. Triangles mark the days on which a "
        "switchback draws a new coin.",
        "Five heat-map strips: two fixed in time (complete and cluster "
        "randomization) and three that "
        "switch between treatment and control over days."),
    "03_effect_decomposition": (
        "Expected share of the global effect τ = θ(1 + 0.5 + 0.05) each "
        "design recovers, by channel. Hatched segments are lost to "
        "interference. Closed form; carryover m = 1.",
        "Five horizontal bars. Complete randomization loses the whole "
        "same-route segment and recovers 64% of τ; the other designs "
        "recover 98-100%."),
    "04_sampling_distributions": (
        "Estimates from 1,000 simulated 56-day experiments per design. "
        "The dashed line is the true effect. World C, θ = 0.3, m = 1.",
        "Five histograms. Complete randomization is centred a third "
        "below the truth; the clustered switchbacks are centred on it "
        "and narrowest; cluster randomization is widest."),
    "05_tradeoff": (
        "Closed-form bias against the days needed for 80% power with the "
        "randomization test (τ = 0.47, m = 1). Designs at the top never "
        "reach 80% power within 224 days.",
        "Scatter plot. Clustered switchbacks need 28-52 days with under "
        "2% bias (g = 1 is just over 3%); the whole-network switchback "
        "takes about 92 days; complete and cluster randomization never "
        "get there."),
    "06_power_by_horizon": (
        "Power of the randomization test against experiment length for "
        "the five main designs (τ = 0.47, m = 1, world C).",
        "Rising power curves; the clustered switchbacks cross 80% before "
        "day 56, the whole-network switchback near day 90, complete and "
        "cluster randomization stay low."),
    "07_decision_table": (
        "Design recommendations from the simulation.",
        "A table matching situations to designs and expected costs."),
    "08_frt_example": (
        "One pod-switchback experiment. The histogram shows the "
        "estimate under "
        "999 redrawn assignments; its orange tail beyond the observed "
        "estimate gives the randomization p-value. The curve is the "
        "normal reference of the z-test.",
        "A histogram centred at zero with the observed estimate in its "
        "right tail; the z-test's normal curve is wider than the "
        "histogram."),
    "09_type_one_error": (
        "Rejection rate under no effect for both tests. Shading marks "
        "the 99% Monte Carlo band around 5% for 1,000 runs.",
        "Dot plot. Randomization-test rates sit inside the band; z-test "
        "rates are below 5% for switchbacks and about 31% for "
        "CL(g5)."),
    "10a_autocorrelation": (
        "SD of the estimate under AR(1,7) noise relative to no "
        "autocorrelation, holding each series' variance fixed.",
        "Dot plot. A persistent network shock cuts every design's SD, "
        "SB-N's by 17%; persistent flight noise raises it by up to 9%."),
    "10b_truncation": (
        "Share of a never-ending (autoregressive) carryover effect each "
        "design captures, against the carryover order the analyst "
        "assumes. Dashed: 1 − 0.5^(m+1).",
        "Switchback shares rise from about 0.5 to 0.9 with m, along the "
        "theory line; cluster randomization stays near 1."),
    "11_se_check": (
        "Average estimated SE against the true SD of the estimate.",
        "Switchbacks lie above the diagonal, SB-N furthest; CR and the "
        "cluster designs lie on it."),
    "12_coverage": (
        "Coverage of τ by the z and randomization intervals.",
        "Coverage is near 95% except CR (bias) and CL(g5)'s z interval "
        "(4 clusters)."),
    "13_carryover_window": (
        "One whole-network switchback with carryover m = 2 over 28 days. "
        "A day enters the estimate only if its last m + 1 days were all "
        "treated or all control; numbers are the weights 1/π.",
        "Two strips of day cells: the assignment, and below it the days "
        "the estimator uses, with the two days after each switch "
        "hatched as dropped."),
    "14_days_by_carryover": (
        "Days for the randomization test to reach 80% power at τ = 0.47 "
        "against the carryover order m, world C.",
        "The whole-network switchback rises from 46 to 92 to 122 days; "
        "the clustered switchbacks need 28 days or fewer up to m = 1 and "
        "about 55 at m = 2; complete and cluster randomization never "
        "get there."),
    "t1_designs": (
        "The five designs at m = 1, 56 days and clusters of two routes.",
        "A table of what each design randomizes, its independent coins, "
        "its assumption and its expected bias."),
    "e1_model": (
        "The outcome model of the simulation, with the value of every "
        "parameter.",
        "An equation for the outcome of a flight on a day: route, flight, "
        "daily and noise terms plus the treatment, same-route and "
        "neighbour effects spread over m + 1 days, followed by a list of "
        "each symbol's meaning and distribution."),
    "t2_parameters": (
        "Settings of the simulation.",
        "A two-column table of the network, spillover, effect, noise, "
        "carryover and Monte Carlo settings."),
    "t3_scorecard": (
        "Scorecard of the five designs in worlds C and H, randomization "
        "test, m = 1.",
        "A table showing near-identical false-positive rates, power and "
        "days in the two worlds."),
}
"""``stem: (caption, alt text)``."""


def _scenario(frame: pd.DataFrame, theta: float | None = THETA
              ) -> pd.DataFrame:
    """Rows of the reference scenario (all horizons when T is not set)."""
    mask = np.ones(len(frame), dtype=bool)
    for key, value in SCENARIO.items():
        if key in frame and key != "n_periods":
            mask &= frame[key] == value
    if theta is not None:
        mask &= np.isclose(frame["theta"], theta)
    return frame[mask]


def _builders() -> dict[str, Callable[[Profile], object]]:
    """Figure stem -> function drawing it for a profile."""
    a = load("summary_A")
    one_t = lambda f: f[f["n_periods"] == SCENARIO["n_periods"]]  # noqa
    ref, null = one_t(_scenario(a)), one_t(_scenario(a, 0.0))
    card = design_scorecard(a, SCENARIO["world"], SCENARIO["m"],
                            SCENARIO["n_periods"], THETA, test="frt")
    net = build_world("C").network
    main = _scenario(a)[lambda f: f["design_name"].isin(sf.MAIN_DESIGNS)]
    band = binomial_band(0.05, int(ref["n_reps"].iloc[0]))
    return {
        "01_network": lambda p: sf.fig_network(net, make_partition(net, 2),
                                               p),
        "02_designs": lambda p: sf.fig_designs(net, p),
        "03_effect_decomposition": lambda p: sf.fig_effect_decomposition(
            effect_decomposition(ref), p),
        "04_sampling_distributions": lambda p: sf.fig_sampling_distributions(
            load("showcase"), p, THETA),
        "05_tradeoff": lambda p: rf.fig_tradeoff(card, p),
        "06_power_by_horizon": lambda p: rf.fig_power_by_horizon(main, p),
        "07_decision_table": lambda p: rf.fig_decision_table(rf.DECISIONS, p),
        "08_frt_example": lambda p: tf.fig_frt_example(frt_example(), p),
        "09_type_one_error": lambda p: tf.fig_type_one_error(
            null, band, p),
        "10a_autocorrelation": lambda p: tf.fig_autocorrelation(
            load("summary_B"), p),
        "10b_truncation": lambda p: tf.fig_truncation(load("summary_C"), p),
        "11_se_check": lambda p: tf.fig_se_check(ref, p),
        "12_coverage": lambda p: tf.fig_coverage(ref, p),
    }


def _article_builders() -> dict[str, Callable[[Profile], object]]:
    """The article's carryover figures (N1-N2), tables (T1-T3) and
    model equation (E1)."""
    a = load("summary_A")
    net = build_world("C").network
    card = design_scorecard(a, SCENARIO["world"], SCENARIO["m"],
                            SCENARIO["n_periods"], THETA, test="frt")
    window = make_design("SB-N", net, 2, 28)
    path = window.draw(np.random.default_rng(3), 1)[0][0]
    return {
        "13_carryover_window": lambda p: cf.fig_carryover_window(
            window, path, p),
        "14_days_by_carryover": lambda p: cf.fig_days_by_carryover(
            pt.days_by_carryover(a), p),
        "t1_designs": lambda p: fig_table(
            pt.design_table(net, card), p, "Five designs, five bets",
            "What one coin flip decides, how many independent coins a "
            "56-day test gets (m = 1, clusters of 2 routes), and what each "
            "design must assume.",
            "Expected bias: exact closed form, % of the true effect.",
            widths=(0.19, 0.30, 0.09, 0.27, 0.15)),
        "e1_model": lambda p: ef.fig_equations(
            *ef.model_lines(), p, "How the data are generated",
            "Outcome of flight i on route r(i) on day t. Every term is "
            "drawn once and frozen; only the assignment w is random.",
            "Main runs. Robustness runs add AR(1,7) autocorrelation to "
            "the two noise terms."),
        "t2_parameters": lambda p: fig_table(
            pt.parameter_table(net), p, "The simulated airline",
            "Every setting of the simulation.",
            "Specification: references/Study_Spec.md in the repository.",
            widths=(0.24, 0.76)),
        "t3_scorecard": lambda p: fig_table(
            pt.scorecard_table(a), p,
            "Constant or heterogeneous effects: the same verdict",
            r"Randomization test, carryover m = 1, $\tau = 0.47$. Each "
            "cell shows world C / world H.",
            "False positives at no effect, 1,000 runs (an exact 5% test "
            "lands in 3.2-6.8%). Bias is the closed form, equal in both "
            "worlds.",
            widths=(0.21, 0.10, 0.21, 0.22, 0.26)),
    }


POST_ONLY = ("t", "e")
"""Stem prefixes exported for the article only (tables and equations
are LaTeX in the paper)."""


def build_all(profile: Profile, only: list[str] | None = None
              ) -> Iterator[tuple[str, object]]:
    """Yield ``(stem, figure)`` for every (or every selected) figure.

    Args:
        profile: The output profile, already applied.
        only: Stem prefixes to keep, e.g. ``["03", "05"]``.
    """
    builders = {**_builders(), **_article_builders()}
    for stem, build in builders.items():
        if profile.name == "paper" and stem.startswith(POST_ONLY):
            continue
        if not only or any(stem.startswith(o) for o in only):
            yield stem, build(profile)


def write_captions() -> None:
    """Write ``figures/captions.md`` from `CAPTIONS`."""
    lines = ["# Figure captions and alt text", "",
             "Generated by `python -m src.make_figures`; edit `CAPTIONS` "
             "in that script, not this file.", ""]
    for stem, (caption, alt) in CAPTIONS.items():
        lines += [f"## {stem}", "", f"**Caption.** {caption}", "",
                  f"**Alt text.** {alt}", "",
                  f"Files: `post/{stem}.png`, `paper/{stem}.pdf`", ""]
    FIGURES_DIR.mkdir(exist_ok=True)
    (FIGURES_DIR / "captions.md").write_text("\n".join(lines),
                                             encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    """Build and save the requested figures."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only", nargs="*", default=None)
    parser.add_argument("--profile", choices=("post", "paper"),
                        default=None)
    args = parser.parse_args(argv)
    logging.getLogger("fontTools").setLevel(logging.ERROR)
    for name in [args.profile] if args.profile else ["post", "paper"]:
        profile = use_profile(name)
        for stem, fig in build_all(profile, args.only):
            print(save_figure(fig, stem, profile), flush=True)
    write_captions()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
