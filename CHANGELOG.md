# Changelog

One section per feature branch. Each branch is cut from the previous one,
so the sections read in build order. The study is specified in
[`references/Study_Spec.md`](references/Study_Spec.md).

## feature/simulation_engine — DGP and geometry

**Objective.** Replace the Part I simulation (five GLM worlds, the SE
menu, GOB) with the data-generating process of the new study: a
hub-and-spoke domestic network, modelled loosely on the Chilean market,
with carryover, spillover and autocorrelated noise.

**Changes.**
- Removed `logic/simulation/`, its test suite and the three Part I
  workshop notebooks. They remain in git history.
- Added `logic/dgp/`:
  - `specs.py`: `NetworkSpec`, `NoiseSpec`, `EffectSpec`, `WorldSpec`
    and `CarryoverRegime`, each validating itself on construction.
  - `network.py`: a hub plus 20 spokes ordered north to south, with
    unequal flights per route (100 in total) and row-normalized
    neighbour weights.
  - `partitions.py`: contiguous zones `P_g` (spillover-aware), the
    scrambled control, and the crossing share `x(P_g)`.
  - `noise.py`: stationary AR(1,7) noise, scaled so `ρ` changes only
    the persistence and never the noise level.
  - `effects.py`: carryover weights `ω_k ∝ φ^k` and centred
    heterogeneity `η_i`.
  - `builder.py`: the frozen `Population`. Components use separate
    child seeds, carry a fingerprint, and shorter horizons are prefixes.
  - `outcomes.py`: within-route and neighbour spillover shares,
    carryover under both regimes, and outcomes linear in `θ`
    (`Y = baseline + H + θ·U`); the estimand `τ` and its visible part.
  - `worlds.py`: world C (constant effect) and world H (heterogeneous
    effect). Both share their untreated outcomes.
- Added the Bojinov et al. switchback paper as markdown, its study
  guide, and the study spec to `references/`.
- Tests: `src/tests/test_dgp_*.py` (geometry, noise, outcomes).

## feature/designs — assignment mechanisms

**Objective.** Implement the five designs of the study, each exposing the
closed-form Horvitz–Thompson window probabilities and the number of
independent random draws it makes.

**Changes.**
- Added `logic/designs/`:
  - `base.py`: the `Design` interface. Designs randomize *blocks*
    (flight, zone or network) whose flights share one path, and expose
    `draw_blocks`, `draw`, `window_probabilities` and
    `independent_draws`. Also a vectorized complete-randomization helper.
  - `cross_sectional.py`: **CR** (half the flights, fixed over time)
    and **CL(g)** (half the zones of `P_g`). CL rejects an odd number
    of zones, so it cannot coarsen to the whole network.
  - `switchback.py`: Bojinov's optimal randomization points `T*`
    (Thm 3), exact window probabilities, **SB-R(g)** (independent
    switchback per zone) and **SB-N** (network-wide).
  - `pods.py`: **SB-P(g)** (zones split into two opposite-phase pods)
    and `pod_membership`.
  - `make_design(code, network, m, T, g)` builds any design by code.
- Added `src/smoke.py`, an end-to-end smoke test that each branch
  extends.
- Tests: `src/tests/test_designs.py`. These check Bojinov's Example 9
  (fixed point F1), analytic against empirical window probabilities for
  every design and `m`, balance, opposite pods, SB-R with one zone being
  identical to SB-N, and the independent-draw counts.

## feature/estimators — HT, variance bounds, inference

**Objective.** Estimate the global effect with a single Horvitz–Thompson
estimator under every design, attach a conservative design-based
variance to each design, and provide both of Bojinov's inference routes.

**Changes.**
- Added `logic/estimators/`:
  - `ht.py`: block sums, window indicators, HT weights and
    `ht_estimate`, all batched over assignments.
  - `variance.py`: the Neyman bound on block totals (CR, CL); Bojinov's
    `σ̂²_U2` per block (SB-N, SB-R), with the `m = 0` analogue; and a
    new **SB-P bound**. Conditional on the pod split, SB-P is one
    switchback on the contrast series `Z_t`, so `σ̂²_U2(Z)` applies.
    This closes open item 1 of the spec.
  - `inference.py`: `z_test`, the `RandomizationBank` of redraws, the
    FRT p-value, and the CI by test inversion. The FRT is linear in
    every quantity, so one matrix product per batch serves every `τ₀`
    on the grid.
- Smoke test extended to run HT, the variance bound, the z-test and the
  FRT for every design.
- Tests: `src/tests/test_estimators.py`:
  - F2: HT is exactly unbiased over all 16 SB-N paths.
  - F3: `E[σ̂²_U2] ≥ Var`, exactly.
  - Unbiasedness and conservative bounds for all five designs without
    spillover.
  - FRT size under the sharp null.
  - The inverted CI's coverage and width.

## feature/experiments — Monte Carlo engine

**Objective.** Turn the DGP, designs and estimators into a Monte Carlo
study: inject effect sizes into frozen worlds, know the truth and the
expected bias of every design, lay out the grid, and run cells in
parallel.

**Changes.**
- Added `logic/experiments/`:
  - `injection.py`: outcomes are linear in `θ`, so each assignment is
    pushed through the outcome model once (`base_sums`, `unit_sums`).
    Every effect size then reuses it, which gives common random numbers
    along each power curve.
  - `oracle.py`: the estimand and its visible part, plus a closed-form
    expected bias for every design under the finite regime:
    - CR: `−(γ̄+κ̄)·N/(N−1)`
    - CL and SB-P: `−κ̄·x·G/(G−1)`
    - SB-R: `−κ̄·x`
    - SB-N: `0`
  - `grid.py`: `Cell` and the three blocks. Block A has 528 cells
    (spillover × zones), block B has 480 (autocorrelation scenarios)
    and block C has 120 (autoregressive carryover), 1,128 in total.
  - `runner.py`: `run_cell`, which runs every replication × effect size
    through HT, the variance bound, the z-test, the FRT p-value and the
    inverted FRT CI; and `run_grid`, which runs cells in parallel with
    joblib and applies an optional per-cell reduction. Seeds are keyed
    so that worlds C and H see identical assignments.
- Performance:
  - `RandomizationBank` collapses CR and CL onto block totals.
  - `group_sums` (in `dgp/network.py`) replaces the dense block-sum
    products with segmented sums.
- Smoke test runs one small cell per design through the runner.
- Tests: `src/tests/test_experiments.py`:
  - F4–F6: Monte Carlo bias matches the closed form for 10 design
    variants, with spillover on and off.
  - Only SB-N is unbiased.
  - Grid sizes, runner output, and common assignments across worlds.

## feature/analysis — Type I error, power, sample size

**Objective.** Turn replications into the study's answers: bias, the
honesty of each standard error, Type I error, power, the horizon needed
for 80 % power, and the minimum detectable effect. Also add the entry
point that runs the grid.

**Changes.**
- Added `logic/analysis/`:
  - `metrics.py`: `summarize` gives one row per cell and effect size,
    with bias (and its Monte Carlo SE), RMSE, the oracle design SD,
    mean SE and SE ratio, rejection rates for both tests, coverage and
    width of both intervals. Also `binomial_band` and `relative_bias`.
  - `power.py`: `type_one_error` (labels which null each rate is a size
    for: in world H the FRT's sharp null is false), `power_curves`, and
    `size_adjusted` (flags tests that over-reject).
  - `sample_size.py`: `required_horizon` (T₈₀, interpolated on `log T`)
    and `minimum_detectable_effect` (interpolated in `θ`). Both have
    censoring flags.
- `logic/data_io.py`: CSV `save` and `load` under `data/results`
  (there is no parquet engine in the environment).
- `src/run_study.py`: CLI that runs blocks A–C in parallel, reduces each
  cell in its worker, and writes `summary_<block>.csv`. `--pilot` runs a
  quick R = 50 pass.
- Effect grid widened to `θ ≤ 1.25` after the pilot. Switchbacks reach
  high power by `θ ≈ 0.3`, but the cluster designs need about `θ ≈ 1`.
- `.gitignore`: everything under `data/` except `.gitkeep`, per
  CLAUDE.md.
- Smoke test now summarizes the runner output and reads sizes,
  horizons and MDEs from it.
- Tests: `src/tests/test_analysis.py` covers summaries, the conservative
  SE ratio and coverage, monotone power, null labels, T₈₀ and MDE
  interpolation and censoring, and the CSV round trip.

## feature/viz — Charts for the walkthroughs

**Objective.** Give the notebooks one set of charts that look the same
everywhere. Every chart reads numbers from `logic.dgp`, `logic.designs`
and `logic.analysis` and computes nothing itself.

**Changes.**
- `logic/viz/style.py`:
  - Palette set to the data-viz reference instance (light column):
    categorical slots 1–5, the blue sequential ramp, surface, text inks
    and the neutral midpoint gray.
  - Each design family has a fixed hue (`DESIGN_SLOTS`,
    `design_color`), so color follows the design, never its rank.
  - Zone sizes are told apart by line style (`ZONE_STYLES`): g1 dotted
    (unaware), g2 solid, g5 dashed.
- `logic/viz/dgp_plots.py`: hub-and-spoke map with zones shaded,
  flights per route, theoretical AR(1,7) ACF, untreated series with the
  network shock, carryover weights.
- `logic/viz/design_plots.py`: flight × day assignment grids (treated
  in blue, control in neutral gray; zone boundaries and randomization
  points marked), window probability per day.
- `logic/viz/benchmark_plots.py`: power curves, relative bias against
  the crossing share (hollow markers show the closed form), Type I error
  dot plot with its Monte Carlo band, days to 80 % power (censored bars
  faded and labelled `> T`), MDE against the horizon. Lines have both a
  legend and direct end labels, spread apart with leader lines when
  they converge.
- Every chart was rendered on the pilot results and checked by eye for
  label collisions and overflow.
- `logic/viz/__init__.py` docstring now describes the new packages.
- Smoke test draws every chart off-screen. Tests: `src/tests/test_viz.py`.

## feature/benchmarks — Walkthrough notebooks and the benchmark

**Objective.** Walk through the study step by step and answer its
question: compare the designs within each world on bias, test honesty,
power, MDE and days to 80 % power, check the answer against
autocorrelation and unmodelled carryover, and give recommendations.

**Changes.**
- `notebooks/` (executed on the full study, 1,000 reps per cell):
  1. `01_dgp_and_geometry` — network, spillover channels and τ = 1.55 θ,
     zones and crossing shares, AR(1,7) noise, world H heterogeneity,
     carryover weights.
  2. `02_assignment_mechanisms` — the five designs drawn side by side,
     Bojinov's randomization points, window probabilities, flight-days
     vs independent draws.
  3. `03_design_and_identifying_assumptions` — each design's assumption,
     closed-form vs Monte Carlo bias against the crossing share
     (spillover on/off), bias across horizons.
  4. `04_estimators_and_standard_errors` — one experiment end to end,
     SE ratios, Type I error in both worlds, coverage.
  5. `05_benchmark_and_takeaways` — per-world scorecards (z and FRT),
     power curves by world and m, T₈₀, MDE, autocorrelation and
     autoregressive-carryover robustness, takeaways and
     recommendations.
- `logic/analysis/scorecard.py`: `design_scorecard` (every criterion
  per design for one scenario) and `recommend`. `recommend` ranks
  admissible designs by T₈₀; admissible means not oversized, a finite
  MDE, and closed-form bias within 2 % of τ.
- `logic/viz/benchmark_plots.py`: the bias chart shows ±2 Monte Carlo SE.
- README rewritten (study, quick start, notebooks); CLAUDE.md overview
  and module map updated.
- Tests: scorecard ranking and admissibility.

**Headline results.**
- Only SB-N is unbiased. CR misses about 36 % of τ.
- Spillover-aware zoned switchbacks reach 80 % power in about 45 days at
  m = 1, versus 162 days for SB-N with the z-test (92 with the FRT).
- The FRT is exact everywhere.
- Persistent network shocks help switchbacks.
- Carryover longer than m biases every switchback toward zero.

**Revision (prose).** Rewrote the markdown in all five notebooks.
Derivations now come with words between the steps: τ = 1.55 θ, the
window probabilities, HT unbiasedness, the closed-form bias of every
design, the U2 and Neyman bounds, the FRT and its inversion, the
truncation share 1 − φ^(m+1), and why the CR and CL MDE is flat in T.
Removed stock phrasing, decorative bold and dashes. Rechecked every
quoted number against the outputs, and corrected CL(g5)'s smallest
FRT p-value to 1/3.

## feature/figures — publication figures

**Objective.** Replace the notebook charts with a figure set that can
go into a Medium article now and a paper later: one message per image,
takeaway titles, direct labels, and one drawing function per figure
for both outputs.

**Changes.**
- `logic/viz/profiles.py`: two output profiles. `post` uses sans-serif
  type sized for a phone and puts the takeaway title, a subtitle and a
  source line inside the image, wrapped to its width. `paper` uses
  Computer Modern (`cmr10`, mathtext `cm`) at 9 pt with no title.
- `logic/viz/export.py`: `save_figure` writes `figures/post/<name>.png`
  (1,400 px) or `figures/paper/<name>.pdf`. Run-dependent metadata is
  stripped, so unchanged figures regenerate byte for byte.
- `logic/viz/story_figures.py`, `result_figures.py`,
  `technical_figures.py`: 13 figures.
  - Network with spillover callouts.
  - The five designs on one time axis.
  - Where the effect goes: captured and lost parts of τ.
  - Sampling distributions against τ.
  - Bias against days to 80 % power, with a broken x-axis and a 2 %
    tolerance line.
  - Power against horizon.
  - A decision table.
  - One randomization test drawn out.
  - Type I error, autocorrelation, carryover truncation, SE check and
    coverage.
- `logic/analysis/decomposition.py`: `effect_decomposition` splits each
  design's closed-form bias by channel (route, neighbour).
- `logic/analysis/showcase.py`: `frt_example` runs one experiment and
  keeps every redrawn estimate.
- `logic/experiments/grid.py`: `showcase_cells`, the five main designs
  in the reference scenario. `src/run_study.py --showcase` saves their
  replication-level estimates to `data/results/showcase.csv`.
- `logic/analysis/scorecard.py`: keeps the `t_censoring` flag, so
  figures can mark "28 days or fewer".
- `src/make_figures.py`: regenerates every figure and
  `figures/captions.md`, which holds the captions and alt text.
- `figures/` is versioned (1.6 MB).
- Tests: decomposition against the closed form, both profiles, export,
  decision table.

**Choices.**
- Headline numbers use the Fisher randomization test.
- Paper figures use a serif face to match LaTeX.
- Every title and caption was checked against the plotted numbers.
  Draft titles for the autocorrelation, truncation, SE and coverage
  figures overstated their results and were rewritten.

## feature/notebook-figures — notebooks use the publication figures

**Objective.** Show the same figures in the walkthrough notebooks as in
the article and the paper.

**Changes.**
- Every notebook applies the `post` profile in its setup cell and draws
  with the functions in `logic/viz/story_figures.py`,
  `result_figures.py` and `technical_figures.py`.
  - 01: the network figure replaces the network and flights-per-route
    panels.
  - 02: the five-design figure replaces the assignment grids.
  - 03: adds where the effect goes and the sampling distributions
    (which need `python -m src.run_study --showcase`), each with a
    short paragraph.
  - 04: draws the §4.1 experiment's randomization test and adds the SE
    check and the coverage figure. The Type I error figure replaces the
    two-world dot plot; the table below it still covers both worlds.
  - 05: adds the trade-off chart after the FRT scorecard, the
    autocorrelation and truncation figures, and the decision table.
    Power against horizon replaces the days-to-80 % bars, and the §5.3
    text now describes it.
- Kept the charts with no publication counterpart: bias against
  crossing share, power curves by world and m, MDE by horizon, the
  series and ACF, carryover weights and window probabilities.
- The decision-table rows moved from `src/make_figures.py` to
  `logic/viz/result_figures.DECISIONS`, so notebooks import them from
  `logic/`. `make_figures` now takes the size band from
  `binomial_band`.

## feature/medium — the Medium article

**Objective.** Draft a Medium post that replicates Bojinov et al.'s
switchback and benchmarks it against CR, CL, SB-P and SB-R, for worlds
C and H, with guidance for practitioners.

**Changes.**
- `medium/README.md`: outline of ten sections with word budgets and
  the figures and tables each one uses.
- `medium/01_hook.md`, `02_designs.md`, `03_world.md`: first drafts.
  Section 3 derives τ = 1.55 θ, CR's 64.2 % share and the zoned
  designs' neighbour-spillover loss in words between the steps.
- `logic/viz/carryover_figures.py`: N1 (`13_carryover_window`), one
  switchback with the days the estimator keeps and their weights 1/π;
  N2 (`14_days_by_carryover`), days to 80 % power against m.
- `logic/viz/table_figures.py`: `fig_table` draws a table as an image
  (Medium has no tables). The decision table (figure 7) now uses it.
- `logic/analysis/post_tables.py`: T1 designs, T2 parameters (read from
  the specs) and T3 scorecard (worlds C and H), plus
  `days_by_carryover`. Tables are exported for the post only.
- Decision table: SB-P(g2) now reads "4 weeks or less", matching its
  "28 days or fewer".

**Numbers (randomization test, τ = 0.47, world C).** Days to 80 % power
for m = 0 / 1 / 2: SB-N 46 / 92 / 122; SB-P(g2) ≤ 28 / ≤ 28 / 55;
SB-R(g2) ≤ 28 / 39 / 55. CR and CL never reach 80 % in 224 days.
World H is within 4 days.

**Revision (publishing).** Added `src/build_medium.py`. It joins the
sections, unwraps the 72-character lines that Medium turned into
breaks, turns each image and its italic caption into a figure, and
writes `medium/post.html` (images from GitHub) and
`medium/post_local.html` (local images) for copy-paste into Medium.

## feature/readme-setup — reproducible setup

**Objective.** Let anyone clone the repository and reproduce the study
without pointers to the original workspace.

**Changes.**
- README: setup moved to clone, virtual environment (Windows and
  macOS/Linux), Jupyter kernel and an optional Claude Code section that
  links to its setup guide. The quick start notes that `data/` must be
  regenerated after cloning. The machine-specific Claude Code path is
  gone.
- `src/build_medium.py`: image URLs now use the GitHub repository of
  the clone's `origin` remote (HTTPS or SSH), or `--repo owner/name`,
  so a fork's post points at the fork's figures.

## feature/medium-sections-4-7 — estimators and carryover

- `medium/04_estimators.md`: Bojinov schedule, window weights, the HT
  estimator and why it is unbiased, the conservative z-test and the FRT
  (figures N1 and 08).
- `medium/07_carryover.md`: days to 80 % power by m, the share
  1 - 0.5^(m+1) of a lingering effect a switchback captures, and how to
  choose m (figures N2 and 10b).

## feature/medium-sections-5-6 — bias and days

- `medium/05_bias.md`: share of the effect each design recovers by
  channel, sampling distributions, root mean squared error, and why
  bias breaks the interval but not the test of no effect (figures 03
  and 04).
- `medium/06_days.md`: power by experiment length, why complete and
  cluster randomization stay flat, why the zoned switchbacks are
  fastest, and the scorecard (figure 06, table T3).

## feature/medium-sections-8-10 — worlds, guidance, limits

- `medium/08_worlds.md`: why worlds C and H give the same verdict, and
  the harder no-effect test in world H.
- `medium/09_guidance.md`: five steps behind the decision table
  (figure 07).
- `medium/10_limits.md`: limits of the study and a link to the code.

**Revision (trim).** Sections 3, 4 and 7 cut to their word budgets
(440, 550 and 370 words of prose); every number later sections cite
is kept.

## feature/medium-clusters — clusters, full names, model, graph

- Section 1 ends after introducing the five designs; the trade-off
  chart and its bullets were removed.
- Figure 1 is redrawn as a `networkx` graph (`logic/viz/
  network_figure.py`): spokes on a north-south fan, routes sized by
  flights, neighbour links that cross a cluster border in dark ink.
  `networkx` added to `requirements.txt`.
- New image E1 (`e1_model.png`, `logic/viz/equation_figures.py`): the
  outcome model with every parameter read from the specs. Section 3
  now explains the model in words and derives τ = 1.55θ from it.
- "Zones" are "clusters" throughout the post and the post figures.
- Design codes are spelled out in the post text and, through
  `Profile.full_names` and `style.design_label`, in every post figure;
  paper figures keep the codes.
- New section 11 acknowledges the use of Claude Code.
- New section 12 lists the sources: Bojinov et al. (2023), Battey and
  Edgar (2026) and Abadie, Athey, Imbens and Wooldridge (2020).
