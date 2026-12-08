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
