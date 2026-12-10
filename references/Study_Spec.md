# Study Spec — Designs for a Hub-and-Spoke Airline Network

**Status:** draft for review, 2026-12-08. Replaces the Part I scope of
`Implementation_Guide.md` and `Part1_Companion_Guide.md`. Those files stay in
`references/`, but they no longer describe what this repository builds.

**Question.** In a small hub-and-spoke domestic network, with carryover and
spillover, which assignment design gives valid tests (Type I error), the most
power, and the shortest experiment for a given effect?

Primary reference: Bojinov, Simchi-Levi & Zhao, *Design and Analysis of
Switchback Experiments*. See [the study guide](study_guide_Design_and_Analysis_of_Switchback_Experiments.md).

---

## 1. Network (geometry)

The network is modelled loosely on the Chilean domestic market.

- **One hub** (H) and **R = 20 spoke airports**, ordered north → south by
  their position `r = 1..R`. Chile is almost one-dimensional, so a single
  ordering captures "nearby".
- **Route** = the pair hub–spoke `r`, with both directions pooled. This gives
  20 routes, which are also the 20 clusters.
- **Flight** `i` = one scheduled flight on a route, followed over all periods
  (the experimental unit). Each route `r` has `n_r` flights. Sizes are
  **unequal** (a few thick routes, many thin ones). The default is a fixed
  vector with `n_r ∈ [2, 12]`, to be replaced by calibrated frequencies later.
- **Period** `t = 1..T`, for example one day. Carryover is measured in periods.
- **Row** = flight-period `(i, t)`. There are `N = Σ_r n_r` flights and
  `N·T` rows.
- **Neighbour graph.** Spokes `r` and `r'` are neighbours if
  `|r − r'| ≤ k`, with `k = 1` by default. The weights `a_{rr'}` are
  row-normalized so they sum to 1 over the neighbours of `r`.

- **Zones (spillover-aware clustering).** A partition `P_g` of the spokes
  into `G = R/g` **contiguous** blocks of `g` routes. Neighbouring regions
  are the routes that substitute for one another, so grouping them puts most
  neighbour spillover *inside* a block. The partition is a design choice,
  not part of the world:

  | `g` | `G` | Name | Neighbour weight crossing block boundaries |
  |---|---|---|---|
  | 1 | 20 | **unaware** (single routes) | all of it |
  | 2 | 10 | aware, pairs | about half of it |
  | 5 | 4 | aware, zones of 5 | only at the 3 zone boundaries |
  | 20 | 1 | the whole network | none (this is SB-N, see §4) |

  `x(P_g)` is the flight-weighted share of neighbour weight `a_{rr'}` that
  crosses a block boundary. It is computable from the geometry, and it is 0
  only when `G = 1`.

The old market level is dropped. Neighbours and zones take its place.

## 2. Outcome model (Gaussian worlds)

All random terms are drawn **once** and frozen. After that, the assignment
is the only randomness, as in a design-based setup.

```
Y_it(w) = α_i + λ_t + ε_it
        + Σ_{k=0..m} δ_{i,k} · w_{i,t−k}                (direct + carryover)
        + Σ_{k=0..m} γ_k     · s_{i,t−k}(w)             (within-route spillover)
        + Σ_{k=0..m} κ_k     · c_{r(i),t−k}(w)          (neighbour spillover)
```

| Term | Meaning | Default |
|---|---|---|
| `α_i = a_r + b_i` | route and flight levels (between-unit heterogeneity) | `a_r ~ N(0, σ_a²)`, `b_i ~ N(0, σ_b²)` |
| `λ_t` | network-wide daily shock, shared by every flight (demand cycle, holidays) | AR(1,7) with `(ρ_{λ,1}, ρ_{λ,7})`, stationary variance `σ_λ²` |
| `ε_it` | flight-level noise (persistent load factor, crew or aircraft effects) | AR(1,7) per flight with `(ρ_{ε,1}, ρ_{ε,7})`, stationary variance `σ_ε²` |
| `s_{i,t}` | share of the **other** flights on route `r(i)` treated at `t` | — |
| `c_{r,t}` | neighbour-weighted share of flights treated on neighbouring routes | — |
| `m` | carryover order (a parameter) | `m ∈ {0, 1, 2}` |

**Autocorrelation: AR(1,7).** One period is one day. Both noise terms
follow

```
x_t = ρ₁ · x_{t−1} + ρ₇ · x_{t−7} + u_t,      u_t ~ N(0, σ_u²)
```

This gives day-to-day persistence plus a weekly echo. Requiring
`ρ₁, ρ₇ ≥ 0` and `ρ₁ + ρ₇ < 1` keeps the process stationary. The innovation
SD `σ_u` is scaled so that the stationary variance equals the target
`σ_ε²` or `σ_λ²`. Changing `ρ` then moves *only* the persistence, not the
noise level, which keeps scenarios comparable. Each series is drawn with a
burn-in of 10 weeks, which is discarded.

The two placements work against different designs:
- **Flight-level persistence** (`ρ_ε`) makes a flight's time average noisier.
  This hurts the designs that hold assignment fixed over time (CR, CL).
- **Network-wide persistence** (`ρ_λ`) puts the same shock into every flight
  at once. In SB-N those shocks are perfectly confounded with the treatment
  blocks, so it hurts the switchbacks, SB-N most. CR cancels `λ_t`, because
  every period has equally many treated and control flights.

The study varies the two independently (§7).

**Effect profile.** The direct effect spreads over the lags as
`δ_k = θ · ω_k`, with `Σ_k ω_k = 1`. So `θ` is the total direct effect of
sustained treatment. The decay follows the flight-level persistence and stops
at `m`:

```
ω_k ∝ φ^k,  k = 0..m,     φ = ρ_{ε,1}      (φ = 0.5 when ρ_{ε,1} = 0)
```

**Two carryover regimes:**
- **(a) main: finite carryover.** The AR terms live only in the noise, and
  treatment enters through the `m + 1` lags above. Carryover lasts exactly
  `m` periods, so the estimand (§3) and Bojinov's design and bounds stay
  exact.
- **(b) robustness: autoregressive outcome.** Treatment feeds into the outcome
  dynamics,
  `Y_it = φ · Y_{i,t−1} + θ(1−φ) · w_it + (spillover terms) + α_i + λ_t + ε_it`,
  so carryover fades but never ends. With unit gain `θ(1−φ)`, the permanent
  effect is still `θ`. Every design then runs with a truncated `m` and
  carries a small truncation bias. This is Bojinov §5, "misspecified `m`".
  The target is the permanent effect `τ_∞`, and Bojinov's m-misspecified
  estimand (his eq. 13) is reported next to it.

**Spillover as fractions of the direct effect:** `γ_k = φ_route · δ_k` and
`κ_k = φ_nbr · δ_k`. Defaults are `φ_route ∈ {0, 0.5}` and
`φ_nbr ∈ {0, 0.05}`. Neighbour spillover is an order of magnitude smaller than
within-route spillover. Because both are proportional to `θ`, setting
`θ = 0` turns every effect off and gives a clean null.

**The two worlds**

| World | Direct effect | At `θ = 0` |
|---|---|---|
| **C** (constant) | `δ_{i,k} = δ_k` for every flight | sharp null **and** weak null both true |
| **H** (heterogeneous) | `δ_{i,k} = δ_k + η_i ω_k`, with `η_i ~ N(0, σ_η²)` centred so its mean over flights is exactly 0 | weak null true, **sharp null false** |

**Location.** The HT estimator and its variance bounds are not
location-invariant: they scale with `Y²`, not with the variance of `Y`. The
worlds therefore use a zero baseline mean. A sensitivity run with a shifted
mean is listed in §8.

## 3. Estimand

The **global lag-m effect**: everyone permanently treated versus everyone
permanently in control, averaged over flights and over the periods where the
whole window is observable.

```
τ = 1/(N (T−m)) Σ_i Σ_{t>m} [ Y_it(1_{all, m+1}) − Y_it(0_{all, m+1}) ]
  = mean_i Σ_k (δ_{i,k} + γ_k + κ_k)        (shares are 1 vs 0 under the global contrast)
```

In world C this is `θ (1 + φ_route + φ_nbr)`. It is the quantity a manager
needs before rolling a policy out to the whole network.

**Sample size.** Every design uses all flight-periods after the first `m`,
so the reported sample size is `n_rows = N · (T − m)` for every design. Next
to it, each design reports its number of **independent randomization draws**,
which is what limits power:

| Design | Independent draws |
|---|---|
| CR | `N` flights (fixed for the whole horizon) |
| CL(g) | `G` blocks |
| SB-N | `|T*|` coins |
| SB-P(g) | the pod split plus `|T*|` coins |
| SB-R(g) | `G · |T*|` coins |

For CR and CL, a longer `T` averages away within-flight noise but never the
differences *between* flights or blocks. Their power therefore flattens as
`T` grows, and it flattens sooner the larger `ρ_ε` is. Averaging `T`
correlated days is worth fewer than `T` independent ones.

## 4. Designs

All designs use `p = 1/2`.

| Code | Design | What is randomized | Fixed over time? |
|---|---|---|---|
| **CR** | Complete randomization of flights | `N/2` flights treated | yes |
| **CL(g)** | Cluster randomization of blocks of `P_g` | `G/2` blocks treated, with all their flights | yes |
| **SB-N** | Bojinov regular switchback, **network-wide** | one coin per randomization point in `T*`; every flight follows it | no |
| **SB-P(g)** | Two opposite-phase pods | blocks of `P_g` split `G/2`/`G/2` into pods A and B; at each point in `T*`, one coin for A, and B gets the opposite | no |
| **SB-R(g)** | Independent switchback **per block** | each block of `P_g` draws its own coins at the points in `T*` | no |

`g = 1` gives the spillover-**unaware** versions (single routes). `g > 1`
gives the **aware** versions. SB-N is the limit `g = R` of SB-R: one block,
one switchback. CL has no such limit, because with `G = 1` there is no
control arm. That asymmetry is the point of the study: only a switchback can
coarsen all the way to the network.

**Randomization points `T*`** (Bojinov Thm 3):
- for `m = 0`: every period;
- for `m ≥ 1` with `T = n·m`, `n ≥ 4`: `{1, 2m+1, 3m+1, …, (n−2)m+1}`.

The grid only uses `T` that are multiples of every `m` in it, so the
non-integer cases of the paper's eq. 8 never come up.

**What each design can recover under spillover.** The HT estimator (§5)
conditions only on the flight's **own** lag path.

Here `κ̄ = Σ_k κ_k`, and `x = x(P_g)` is the crossing share from §1.

| Design | Within-route spillover `γ` | Neighbour spillover `κ` | Bias, to first order |
|---|---|---|---|
| CR | mostly lost: its route-mates are a random half | lost | ≈ `−(φ_route + φ_nbr)·θ` |
| CL(g) | captured | lost on the crossing share only; block draws are slightly negatively correlated | `−κ̄ · x · G/(G−1)` |
| SB-P(g) | captured | lost, or reversed where a neighbour block is in the opposite pod | depends on pod membership; Monte Carlo |
| SB-R(g) | captured | lost on the crossing share only; blocks are independent | `−κ̄ · x` |
| SB-N | captured | captured | **0: unbiased for τ** |

**What the study is meant to show:**
1. Going from *unaware* (`g = 1`) to *aware* (`g > 1`) removes most of the
   neighbour bias, because `x` falls.
2. On a line of regions no partition with `G ≥ 2` has `x = 0`, so a residual
   bias always remains. It vanishes only at `G = 1`, which only the
   switchback can reach (SB-N).
3. Coarsening costs variance. CL(g) suffers most: at `G = 4` complete
   randomization has only `C(4,2) = 6` assignments, so the smallest two-sided
   FRT p-value is `2/6`, and the FRT can **never** reject at 5 %. The
   switchback designs keep randomizing over time and do not hit that floor.
   SB-N pays instead through the common period shocks `λ_t` and its `|T*|`
   independent coins.

CR is the design that ignores all spillover and sets the reference for the
worst bias.

## 5. Estimator — one Horvitz–Thompson for all designs

```
τ̂ = 1/(N (T−m)) Σ_i Σ_{t>m} Y_it · [ 1{W_{i,t−m:t} = 1} / π¹_it  −  1{W_{i,t−m:t} = 0} / π⁰_it ]
```

Each design supplies `π¹_it = Pr(W_{i,t−m:t} = 1_{m+1})` (and `π⁰_it`)
in closed form:
- **CR / CL:** `π¹ = π⁰ = 1/2`.
- **SB-N / SB-P / SB-R:** `π¹ = π⁰ = 1/2` if no randomization point falls
  inside `(t−m, t]`, and `1/4` if exactly one does. A design that respects
  Bojinov's Lemma 3 never has more than one.

For the switchback designs, this formula equals Bojinov's eq. 4 applied to
the aggregated series (network or route), because every flight on that
series shares the same path.

## 6. Inference

### 6.1 Asymptotic test with a conservative variance

| Design | Variance estimator |
|---|---|
| CR | Neyman bound on flight-level contributions: `(N_g/N)² (s₁²/G₁ + s₀²/G₀)`, where the blocks `g` are flights and `Y_g` is the flight's sum over `t > m` |
| CL(g) | the same formula with blocks = the blocks of `P_g` and `Y_g` = block totals. Block sizes are unequal, so HT on totals is noisy: this is a finding, not a bug. With `G = 4` the normal approximation is not credible; it is reported but flagged |
| SB-N | Bojinov Corollary 1, `σ̂²_U2`, on the network series (`m ≥ 1`). For `m = 0`: `(4/T²) Σ_t Ȳ_t^obs²`, the per-period-coin analogue |
| SB-R(g) | Corollary 1 per block. Blocks are independent, so the variance is `Σ_b (N_b/N)² σ̂²_b` |
| SB-P(g) | **No closed form in the paper.** Derive a conservative bound in the implementation step. Until then, SB-P reports FRT results only |

Test: `z = |τ̂| / σ̂`, with p-value `2 − 2Φ(z)`. The CI is `τ̂ ± 1.96 σ̂`.

**Validity under autocorrelation.** Every bound above is design-based: the
outcomes are fixed, and the only randomness is the assignment. CR and CL
bound the variance on totals per flight or per block, so any correlation
*within* a unit over time is absorbed automatically. Bojinov's bounds assume
nothing about the outcome series. Autocorrelation therefore costs **power**,
not **size**, in regime (a). The FRT is exact at `θ = 0` whatever the `ρ`.
This is the contrast with model-based standard errors that assume
independent rows, which over-reject here. Regime (b) is the exception, and
only through the truncation bias.

### 6.2 Fisher randomization test (Bojinov Algorithm 1)

- Sharp null `H₀: Y_it(w) = Y_it(w')` for every pair of paths.
- Redraw `W` from the **same design** `I` times (default `I = 999`). Keep
  `Y^obs` fixed and recompute `τ̂`. The p-value is the share of draws with
  `|τ̂[i]| ≥ |τ̂|`.
- **CI by test inversion** over a grid of `τ₀`. Each hypothesis is the sharp
  null `Y_it(w) = Y_it(0) + τ₀ · E_it(w)`, where
  `E_it(w) = Σ_k ω_k w_{i,t−k}` is the own-path exposure. This model ignores
  spillover, so under spillover the CI covers its own-exposure version of the
  effect, not `τ`. This is reported, not hidden. Inversion costs grid × `I`,
  so it runs on a subset of replications (§7).

## 7. Grid and metrics

| Axis | Levels |
|---|---|
| World | C, H |
| Carryover `m` | 0, 1, 2 |
| Spillover `(φ_route, φ_nbr)` | (0, 0), (0.5, 0.05) |
| Effect `θ` | 0, plus 3–4 values spanning low to high power (set from a pilot) |
| Horizon `T` (days) | 28, 56, 112, 224, i.e. 4, 8, 16 and 32 full weeks. Multiples of 14, so they divide by every `m` in the grid and never cut a week short |
| Design | CR, CL(g), SB-N, SB-P(g), SB-R(g) |
| Partition `g` (CL, SB-P, SB-R only) | 1 (unaware), 2, 5 (aware) |
| Autocorrelation `(ρ₁, ρ₇)` | **none** (0, 0); **flight** (ε only: 0.5, 0.3); **network** (λ only: 0.5, 0.3); **both** |
| Carryover regime | (a) finite, the main setup; (b) autoregressive outcome, robustness |
| Replications | `R = 1000` for size and power (Monte Carlo SE ≈ 0.7 pp at 5 %); 200 of them also get the inverted CIs |

**The grid runs in blocks, not as one full factorial.** The full cross is
about 10⁴ cells, and the FRT draws make it too slow.
- **Block A, spillover and partitions:** every design and partition ×
  spillover on/off × `m` × `θ` × `T`, with autocorrelation off and regime (a).
- **Block B, autocorrelation:** every design (partition `g = 2`) × the four
  autocorrelation scenarios × `m` × `θ` × `T`, with spillover at its default
  and regime (a).
- **Block C, robustness:** regime (b) for every design at one spillover and
  one autocorrelation setting.

Both worlds, C and H, run in every block. A pilot with `R = 50` sets the
`θ` grid and measures the real cost before the full run.

**Metrics, per cell:**
- bias and RMSE of `τ̂` against `τ`, plotted against the crossing share
  `x(P_g)`, with SB-N at `x = 0`;
- the oracle design SD (Monte Carlo over assignments) against the mean `σ̂`,
  to show how conservative each bound is;
- **Type I error** at `θ = 0` for the z-test and the FRT. In world C this is
  the size for both nulls. In world H it is the size for the weak null, and
  the FRT's rejection rate there is reported separately;
- **power** at `θ > 0`, plotted against `n_rows` and against the number of
  independent draws (§3);
- **required horizon `T₈₀`**: the smallest `T` reaching 80 % power,
  interpolated on log `T`;
- the **MDE** at a fixed `T`;
- coverage of the z-CI and the inverted FRT CI.

## 8. Open items, to settle during implementation

1. **SB-P variance bound**: derive it, or keep SB-P on FRT only.
2. Exact form of the CR/CL Neyman bound for HT with `t > m` trimming,
   checked against the Monte Carlo oracle.
3. The shifted-mean sensitivity run for HT, and whether to show a Hájek
   ratio next to it as a diagnostic (HT stays the estimator).
4. Calibration: `n_r`, `σ_a, σ_b, σ_λ, σ_ε`, `σ_η`, the `ρ` pairs, and
   `φ`. Placeholders
   until there is airline data.
5. Cost of inverting the CIs. Fall back to bisection on `τ₀` if a grid is
   too slow.
6. An optional control: **mis-aware** blocks, i.e. random, non-contiguous
   groups of the same size `g`. These show that it is *aligning* blocks with
   the spillover that helps, not coarsening as such. Off by default.
7. Whether neighbours within distance `k = 2` should also be checked. A
   wider spillover radius raises `x(P_g)` for every partition.

## 9. Code plan (this replaces `logic/simulation/` Part I)

| Module | Status | Responsibility |
|---|---|---|
| `network.py` | new (replaces `index.py`) | spokes, `n_r`, flights, periods, neighbour weights, row index, partitions `P_g`, crossing share `x(P_g)` |
| `specs.py` | trimmed | `NetworkSpec`, `OutcomeSpec`, `WorldSpec` |
| `worlds.py` | rewritten | worlds C and H |
| `world_builder.py`, `population.py` | trimmed | frozen draws (`α, λ, ε, δ_i`) and fingerprint |
| `noise.py` | new | the stationary AR(1,7) generator with burn-in, for `ε_it` and `λ_t` |
| `outcomes.py` | new | exposures (own lags, route share, neighbour share) → `Y^obs(w)` under regime (a) or (b); the true `τ` / `τ_∞` |
| `designs.py` | rewritten (`assignment.py`) | the five designs, `T*`, `π¹/π⁰` |
| `ht.py` | new | the single HT estimator |
| `variance.py` | rewritten | per-design conservative bounds |
| `inference.py` | new | z-test, FRT, inverted CI |
| `oracle.py` | trimmed | true `τ`, Monte Carlo design SD |
| `runner.py`, `metrics.py` | new | grid, replications, size / power / `T₈₀` / MDE |
| `fixed_points.py` | rewritten | checks below |
| `validation.py` | trimmed | spec checks |
| **deleted** | — | `glm.py`, `rungs.py`, `gob.py`, `coupling.py`, `estimators.py`, `stages.py` (folded into the builder), most of `enums.py` |

**Fixed points**, run before any result is read:
- **F1:** Bojinov Example 9: `T = 12`, `m = 2` gives `T* = {1, 5, 7, 9}`.
- **F2:** HT is unbiased for `τ` under SB-N, by exact enumeration on a tiny
  network.
- **F3:** Bojinov Thm 4: the closed-form variance matches the enumerated
  variance.
- **F4:** with no spillover, every design is unbiased.
- **F5:** the CR bias matches `−(φ_route + φ_nbr)·θ` to first order.
- **F6:** the CL(g) and SB-R(g) biases match `−κ̄·x·G/(G−1)` and `−κ̄·x`,
  and SB-R with `g = R` reproduces SB-N exactly.
- **F7:** the AR(1,7) generator hits its target stationary variance and
  autocorrelation at lags 1 and 7, and at `θ = 0` the FRT rejects at its
  nominal rate under every `ρ` scenario.

**Build order** (each step tested before the next):
1. network and worlds;
2. outcomes;
3. designs;
4. HT, variance and inference;
5. runner and metrics, with a pilot run;
6. notebook and figures.
