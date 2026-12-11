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

from logic.analysis import design_scorecard, effect_decomposition
from logic.analysis.showcase import frt_example
from logic.data_io import load
from logic.dgp import build_world, make_partition
from logic.viz import result_figures as rf
from logic.viz import story_figures as sf
from logic.viz import technical_figures as tf
from logic.viz.export import FIGURES_DIR, save_figure
from logic.viz.profiles import Profile, use_profile

SCENARIO = {"world": "C", "m": 1, "n_periods": 56, "spillover": "on"}
"""The reference scenario of the article."""

THETA = 0.3
"""Reference direct effect; τ = 1.55 θ ≈ 0.47."""

DECISIONS: list[tuple[str, str, str]] = [
    ("Treatment spills over within routes and you can switch prices "
     "daily", "SB-P(g2)", "bias under 2% of the effect; about 4 weeks to "
     "detect it"),
    ("Same, but zones cannot be run in opposite phase", "SB-R(g2)",
     "bias under 2%; about 6 weeks"),
    ("The whole network must be on or off together", "SB-N",
     "no spillover bias; about 13 weeks, and less precise"),
    ("Prices must stay fixed for the whole test", "CL(g2) + FRT",
     "under 2% bias, but no reliable detection within 32 weeks"),
    ("You plan to randomize individual flights", "avoid (CR)",
     "a third of the effect is lost to same-route spillover"),
    ("Effects may outlast the carryover you assume", "a larger m",
     "a slowly fading effect is seen about 75% at m = 1, 88% at m = 2"),
]
"""Rows of figure 7; numbers come from the FRT scorecard at m = 1."""

CAPTIONS: dict[str, tuple[str, str]] = {
    "01_network": (
        "The simulated network: 20 routes from a single hub, ordered north "
        "to south, with 100 daily flights. Shading groups routes into "
        "zones of two.",
        "A hub with 20 spoke routes whose line widths show flight counts; "
        "callouts explain same-route and neighbour spillover."),
    "02_designs": (
        "One random assignment of each design over 56 days. Rows are "
        "flights; colour is treatment. Triangles mark the days on which a "
        "switchback draws a new coin.",
        "Five heat-map strips: two fixed in time (CR, CL) and three that "
        "switch between treatment and control over days."),
    "03_effect_decomposition": (
        "Expected share of the global effect τ = θ(1 + 0.5 + 0.05) each "
        "design recovers, by channel. Hatched segments are lost to "
        "interference. Closed form; carryover m = 1.",
        "Five horizontal bars. Randomizing flights (CR) loses the whole "
        "same-route segment and recovers 64% of τ; the other designs "
        "recover 98-100%."),
    "04_sampling_distributions": (
        "Estimates from 1,000 simulated 56-day experiments per design. "
        "The dashed line is the true effect. World C, θ = 0.3, m = 1.",
        "Five histograms. CR is centred a third below the truth; the "
        "zoned switchbacks are centred on it and narrowest; CL(g2) is "
        "widest."),
    "05_tradeoff": (
        "Closed-form bias against the days needed for 80% power with the "
        "randomization test (τ = 0.47, m = 1). Designs at the top never "
        "reach 80% power within 224 days.",
        "Scatter plot. Zoned switchbacks need 28-52 days with under 2% "
        "bias (g = 1 is just over 3%); SB-N takes about 92 days; CR and "
        "the fixed cluster designs never get there."),
    "06_power_by_horizon": (
        "Power of the randomization test against experiment length for "
        "the five main designs (τ = 0.47, m = 1, world C).",
        "Rising power curves; the zoned switchbacks cross 80% before day "
        "56, SB-N near day 90, CR and CL stay low."),
    "07_decision_table": (
        "Design recommendations from the simulation.",
        "A table matching situations to designs and expected costs."),
    "08_frt_example": (
        "One SB-P(g2) experiment. The histogram shows the estimate under "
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
        "theory line; CL(g2) stays near 1."),
    "11_se_check": (
        "Average estimated SE against the true SD of the estimate.",
        "Switchbacks lie above the diagonal, SB-N furthest; CR and the "
        "cluster designs lie on it."),
    "12_coverage": (
        "Coverage of τ by the z and randomization intervals.",
        "Coverage is near 95% except CR (bias) and CL(g5)'s z interval "
        "(4 zones)."),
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
    reps = int(ref["n_reps"].iloc[0])
    half = 2.576 * np.sqrt(0.05 * 0.95 / reps)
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
        "07_decision_table": lambda p: rf.fig_decision_table(DECISIONS, p),
        "08_frt_example": lambda p: tf.fig_frt_example(frt_example(), p),
        "09_type_one_error": lambda p: tf.fig_type_one_error(
            null, (0.05 - half, 0.05 + half), p),
        "10a_autocorrelation": lambda p: tf.fig_autocorrelation(
            load("summary_B"), p),
        "10b_truncation": lambda p: tf.fig_truncation(load("summary_C"), p),
        "11_se_check": lambda p: tf.fig_se_check(ref, p),
        "12_coverage": lambda p: tf.fig_coverage(ref, p),
    }


def build_all(profile: Profile, only: list[str] | None = None
              ) -> Iterator[tuple[str, object]]:
    """Yield ``(stem, figure)`` for every (or every selected) figure.

    Args:
        profile: The output profile, already applied.
        only: Stem prefixes to keep, e.g. ``["03", "05"]``.
    """
    for stem, build in _builders().items():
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
