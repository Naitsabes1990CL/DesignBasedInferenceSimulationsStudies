# Part I Companion — Implementation Guide

**Scope.** Part I asks one question: *when you price the right randomness, does the interval
cover?* Everything here serves that question. Part II (the rung ladder) and Part III
(transport) are out of scope and their code is not imported.

**What this document is.** The mathematical specification and the Python refactor plan.
Notebook cell layout, styling, and execution configuration are deliberately absent.

**What changed from the previous draft.**

| Change | Reason |
|---|---|
| Fisherian Randomization Inference **removed** | It yields a test and an inverted interval, not a standard error. Part I is a statement about standard errors. |
| Guo–Basse GOB **added** as a third estimator | The SE taxonomy is only interesting if it survives leaving OLS. |
| Cluster mismatch made **exhaustive** | Was a `{correct, wrong}` pair; now the full 4 mechanisms × 5 levels matrix. |
| Geometry and copula promoted to their own sections | They were assumed; they are the premises everything else reads against. |
| Per-world estimator admissibility made explicit | Two of the five worlds cannot currently run a GOB at all (§8, blockers B2/B3). |

---

## §0 — Reframed index

Old numbering (from `EmpiricalCompanionPartI.ipynb`) in the right-hand column.

| § | Question it answers | Primary object | Was |
|---|---|---|---|
| **1** | What is a unit, and what levels can you cluster at? | `Params` geometry; the **level lattice** | — (implicit) |
| **2** | How are `Y(0)` and `Y(1)` coupled, and what are the five worlds? | `coupling.py`; `WORLDS` | §1 |
| **3** | What number are we estimating, and with what? | `τ_fp`; DiM / Lin / GOB | — (implicit) |
| **4** | What randomness does each standard error price? | 4 mechanisms × classes S/D1/D2/D3/T | §2 |
| **5** | **The result.** Matched pricing certifies; mismatch fails in a predicted direction. | mechanism × level × estimator matrix | §3 |
| **6** | **The limit.** Below G ≈ 20 even matched pricing under-covers, and the repairs expire first. | G sweep | §4 |

Absorbed rather than deleted:

- Old **§1.5 (AAIW conservatism)** → **§5.3**. It is a closed-form prediction about HC2 under
  W1, not a separate topic.
- Old **§2.5 (analytic fixed points)** → **§3.4**. Self-tests belong beside the estimators
  they test.
- Old **§3.5 (stressor)** → **§5.3**.
- Old **§5–§10** → Parts II and III. Not in this notebook.

---

## §1 — Geometry

### 1.1 The nesting

```
Market   m = 1..15                       15 markets
└─ Route r = 1..4     within market      60 routes          (G, the cluster count)
   └─ Flight f = 1..6 within route      360 flights         (tail numbers)
      └─ Period t = 1..4                1440 flight-periods (N, the row count)
```

```python
N = n_markets * routes_per_market * flights_per_route * n_periods
  = 15 * 4 * 6 * 4
  = 1440
```

A **row** is a *flight-period*. This matters more than it looks: `Params.n_units` is 360
(flights) while `Params.n_obs` is 1440 (rows). The `unit` column in `to_frame` holds the
flight id, so it repeats four times — once per period. `unit` is therefore **not** the row
level, and clustering at `unit` is a real coarsening.

### 1.2 The covariate

`X` is drawn at the **flight** level and held constant across periods
(`x = x_unit[unit]` in `make_population`):

$$X_i \;=\; \mu_X \;+\; a_{m(i)} \;+\; b_{r(i)} \;+\; \varepsilon_i,
\qquad a_m \sim N(0,\sigma_m^2),\; b_r \sim N(0,\sigma_r^2),\; \varepsilon_i \sim N(0,\sigma_x^2)$$

with `σ_market = 1.0`, `σ_route = 0.7`, `σ_x = 1.7`, so

$$\sigma_X = \sqrt{1.0^2 + 0.7^2 + 1.7^2} = \sqrt{4.38} \approx 2.093,
\qquad \mathrm{ICC}_{\text{market}} = \tfrac{1.00}{4.38} \approx 0.228,
\qquad \mathrm{ICC}_{\text{route}} = \tfrac{1.49}{4.38} \approx 0.340.$$

Positive ICC is what makes coarse clustering conservative rather than arbitrary. It is a
premise of every prediction in §5.2, so plot it before you use it.

### 1.3 The level lattice — the part that is easy to get wrong

Five partitions of the 1440 rows are addressable:

| Level | Blocks | Rows/block | Meaning |
|---|---:|---:|---|
| `row` | 1440 | 1 | the flight-period itself |
| `unit` | 360 | 4 | one flight, all periods |
| `route_period` | 240 | 6 | all flights on a route, one period |
| `route` | 60 | 24 | all flights on a route, all periods |
| `market` | 15 | 96 | all routes in a market |

They are **not a chain**:

```
                       row (1440)
                      /          \
           unit (360)              route_period (240)
                      \          /
                        route (60)
                            |
                       market (15)
```

`unit` and `route_period` are **incomparable**. A flight spans all four periods; a
route-period spans all six flights of one period; they intersect in exactly one row. Neither
refines the other.

This gives a **fourth** mismatch mode beyond matched / too-fine / too-coarse: **crossed**.
Under the switchback (§4.1, W4) the matched level is `route_period`, and clustering at `unit`
is crossed — not conservative, not obviously anti-conservative, sign determined by which
ψ-covariances dominate. §5.2 makes a falsifiable prediction about it.

**Implementation.** `add_cluster_columns` currently adds only `route_period`. It must also add
`row = np.arange(len(df))` so all five levels are addressable by name. Row-level D2 and D1
must then agree up to the `G/(G−1)` patch (1440/1439 ≈ 1.0007) — a cheap self-test.

---

## §2 — Worlds: the copula coupling

### 2.1 Why a copula at all

The design-based variance of the difference in means is

$$V \;=\; \frac{S_1^2}{n_1} + \frac{S_0^2}{n_0} \;-\; \frac{S_\tau^2}{N},
\qquad S_\tau^2 = \operatorname{Var}\big(Y_i(1) - Y_i(0)\big).$$

`S²_τ` is **never identified** — no design reveals both arms for the same unit. So the study
needs a dial that moves `S²_τ` while holding both marginals `F_{μ_0}`, `F_{μ_1}` fixed. That is
exactly what a copula is for.

### 2.2 The three steps

```python
# 1. one correlated latent normal pair per ROW, drawn once and frozen
z0, z1 = draw_latent_pair(rng, n=1440, rho_c=params.rho_c)   # corr(z0, z1) = ρ_c

# 2. push to uniforms
u0, u1 = Phi(z0), Phi(z1)

# 3. invert each arm's own marginal at its own mean
y0 = inverse_marginal_cdf(u0, mu0, params)
y1 = inverse_marginal_cdf(u1, mu1, params)
```

$$\big(z_{i0}, z_{i1}\big) \sim N_2(0,0,1,1,\rho_c), \qquad
u_{iw} = \Phi(z_{iw}), \qquad
Y_i(w) = F^{-1}_{\mu_{iw}}(u_{iw})$$

**`τ_i = Y_i(1) − Y_i(0)` is derived, never drawn.** This is the discipline the module exists
to enforce. Drawing `τ_i` directly would silently fix `S²_τ` and destroy the dial.

Two implementation details that are load-bearing, not incidental:

- `draw_latent_pair` uses the Cholesky form so that `ρ_c == 1.0` gives **exactly** `z1 = z0`
  in floating point (`z0.copy()`, not `1.0*z0 + 0.0*ξ`). Comonotonicity has to be exact or the
  `S²_τ ≥ S²_τ,min` check fails by rounding.
- `_U_EPS = 1e-12` clips uniforms off the closed endpoints so `ppf` never returns `inf`.
- The Gaussian branch takes the analytic shortcut `μ + σ_ε·z`, skipping the `Φ`/`Φ⁻¹`
  round-trip. Same law, no round-trip error.

### 2.3 Reading the dial correctly

`ρ_c = 1` is comonotonic and **minimises** `S²_τ`. `ρ_c = 0` gives independent arms and a large
`S²_τ`.

> **Do not read `corr(Y0, Y1)` as a readout of `ρ_c`.** Whenever the covariate carries signal,
> that correlation is dominated by the shared mean surface `μ_0, μ_1`, both functions of the
> same `X`. It stays near 1 regardless of `ρ_c`.
>
> The honest readout is `S_τ` against `S_τ,min`, from
> `comonotonic_tau_variance(mu0, mu1, params, u=pop.u0)`. **Pass `u`.** With `u=None` the
> function integrates over hypothetical redraws and is *not* a pathwise floor — the assertion
> `S²_τ ≥ S²_τ,min` can then fail legitimately and you will chase a bug that is not there.

### 2.4 The five worlds

Effect enters on the **link scale**: `μ_{i0} = g⁻¹(η_i)`, `μ_{i1} = g⁻¹(η_i + θ_i)`, with
`η_i = b0 + b2·X_c + b_quad·(X_c² − Var X_c)`.

| Key | `Params` | Family / link | `b0` | `b2` | `θ` | Disp. | Role in Part I |
|---|---|---|---|---|---|---|---|
| **N** | `WORLD_GAUSSIAN` | Gaussian / identity | `0` | `1.0` | `1.0` | `σ_ε = 1.0137` | The world where everything is exact. Fixed points live here. |
| **P** | `WORLD_POISSON` | Poisson / log | `log 10` | `0.35` | `0.20` | — | Canonical link ⇒ GOB prediction-unbiased for free. |
| **G** | `WORLD_GAMMA` | Gamma / log | `log 8` | `0.35` | `0.20` | `k = 2` | **Non-canonical.** Correctly specified *and still* not prediction-unbiased. |
| **Em** | `WORLD_EXP_MULT` | Exponential / log | `log 8` | `0.35` | `0.20` | `k = 1` | Rates `γ, γθ`. CV = 1 exactly — the heavy-tail stress. |
| **Ea** | `WORLD_EXP_ADD` | Exponential / **inverse** | `−log 8` | `−0.35` | `0.03` | `k = 1` | Rates `γ, γ+Δ`. Battey & Edgar §4.3 ex. 4. |

The inverse link is the one case where `μ_{iw} = g⁻¹(η + θ)` needs care. There the natural
parameter is the rate `γ = 1/μ` and the group action is addition on the rate:

$$\gamma_{i0} = e^{\eta_i}, \qquad \gamma_{i1} = \gamma_{i0} + \Delta, \qquad \mu_{iw} = 1/\gamma_{iw}$$

Two parameterisation choices in **Ea** that will look like typos and are not:

- The rate is `γ_i = exp(η_i)`, log-linear in `X`, because the inverse link needs `γ > 0` and a
  linear predictor cannot promise it. Battey & Edgar leave the `γ_i` unspecified; a simulation
  cannot.
- `b2` is **negative** precisely so `X` stays *positively* associated with the mean, since
  `μ = 1/γ`. The sign flip keeps all five worlds comparable.

`θ = 0.03` in **Ea** is a shift on the *rate* scale, not the log scale. It is not comparable to
the `0.20` in the other worlds and must never share an axis with them unrescaled.

### 2.5 What §2 must show before anything is estimated

Three panels, one figure, no estimators involved:

1. Marginal densities of `Y(0)` per world — establishes scale and tail.
2. The coupling: `Y(1)` vs `Y(0)` scatter at `ρ_c ∈ {0, 0.5, 1}` — shows the dial working.
3. `S_τ` vs `S_τ,min` per world — the honest readout of §2.3.

---

## §3 — Estimand and estimators

### 3.1 The estimand

Part I targets **one** quantity, at `n/N = 1`:

$$\tau_{\text{fp}} \;=\; \frac{1}{N}\sum_{i=1}^{N}\big[Y_i(1) - Y_i(0)\big]$$

`θ_fp`, `θ_plugin`, `θ_structural` exist on `Population` and are **Part III objects**. Do not
put them in a Part I table; they invite the reader to compare an estimator against an estimand
it was never asked about.

### 3.2 The three estimators

All three produce a `τ̂` for the same `τ_fp`. They differ only in how `μ̂_0`, `μ̂_1` are built.

**(a) Difference in means** — `dim(df)`, model `Y ~ 1 + W`.

$$\hat\tau_{\text{DiM}} = \bar Y_1 - \bar Y_0$$

Closed-form OLS. Leverage is supplied, and in this model the leverage of row `i` is
`1/n_{W_i}`, which is why **HC2 ≡ the feasible Neyman variance** exactly under complete
randomization. That identity is load-bearing, not a coincidence.

**(b) Lin-adjusted DiM** — `lin(df)`, model `Y ~ 1 + W + X_c + W·X_c`.

Fully interacted, covariate centred. Design-consistent for `τ_fp` with **no distributional
assumption** — its guarantee is "asymptotically never worse than DiM." It is therefore
computable and meaningful in **all five worlds**, including Ea. Leverage is supplied, so the
whole OLS sandwich menu is available.

**(c) Guo–Basse Generalized Oaxaca–Blinder** — `gob(df, rung, world_family)`.

Fit an arm-wise mean model, then impute both arms for every unit:

$$\hat\tau_{\text{GOB}} \;=\; \frac1n \sum_{i=1}^{n}\Big[\hat\mu_1(X_i) - \hat\mu_0(X_i)\Big]$$

where `μ̂_w` is fitted on arm `w` only. A rung (`RUNG_SPEC`) is *just a choice of `μ̂`*.

The hinge is **prediction unbiasedness**: `Σ_{i:W=w}(y_i − μ̂_w(X_i)) = 0`. A canonical link
with an intercept gives it for free from the score equation. Gamma-log does **not**: its IRLS
weight is flat, `ω = (dμ/dη)²/V(μ) = μ²/μ² = 1`, so the intercept score reads `Σ(y−μ)/μ = 0`,
i.e. `Σ y/μ = n`, and the property is lost. Rung **L4c** applies a one-step additive
calibration `c_w` that restores it. That L4-vs-L4c pair is the whole reason worlds G, Em and Ea
carry two GOB rows while N and P carry one.

The arithmetic is visible right in the weights — `omega = mu if POISSON/ZIP else ones(n)` in
`glm_fit`. Point at that line in the notebook.

### 3.3 Which GOB rung in which world

| World | GOB rungs | Working family fitted | Status of the working model |
|---|---|---|---|
| **N** Gaussian | `L0` | Gaussian identity | Correct. **Numerically identical to Lin** — see §3.4. |
| **P** Poisson | `L0` | Poisson log | Correct **and canonical** ⇒ prediction-unbiased. |
| **G** Gamma | `L4`, `L4c` | Gamma log | Correct but **non-canonical** ⇒ L4 loses prediction unbiasedness; L4c restores it. |
| **Em** Exp ×θ | `L4`, `L4c` | Gamma log (`k = 1`) | Correct mean model, heavy tail. Needs blocker **B2**. |
| **Ea** Exp +Δ | `L4`, `L4c` | Gamma log | **Link-misspecified by design.** Needs **B2**; see **B3**. |

On **Ea**: the truth is `μ = 1/(e^η + ΔW)` and the analyst fits a log link. This is deliberate.
Part I's claim is about *standard errors*, and GOB stays design-consistent for `τ_fp` under a
wrong working model provided prediction unbiasedness holds — which is what L4c buys. So Ea is
the world that asks whether the SE story survives a wrong mean model. Implementing an
inverse-link GLM is an optional extension (B3), not a Part I dependency.

### 3.4 Fixed points — run these before any result

`check_fixed_points` already asserts the first two. Add the third and fourth.

| # | Identity | Why it must hold |
|---|---|---|
| 1 | `gob(L3) == dim` | L3 is intercept-only ⇒ `μ̂_w = ȳ_w`. |
| 2 | `gob(L0) == lin` in world **N** | Arm-wise OLS on `1 + X_c` *is* the fully interacted regression. |
| 3 | `psi_se(clusters=df["row"]) ≈ psi_se(clusters=None)` | D1 and row-level D2 are the same sum; ratio = 1440/1439. |
| 4 | `eq2_se(s_tau="oracle")` == Monte-Carlo oracle SD, under **W1** | At `n/N = 1`, `S²_1/n_1 + S²_0/n_0 − S²_τ/N` *is* the exact Neyman variance under complete randomization. |

Fixed point 4 is the strongest check in the study: it validates the harness, the oracle and the
Eq2 implementation simultaneously. If it fails, nothing downstream is worth reading.

### 3.5 The ψ interface — the reason this composes

Every estimator returns `EstimatorFit` carrying influence contributions:

$$\psi^1_i = \frac{W_i}{p}\big(y_i - \hat\mu_{1i}\big) + \hat\mu_{1i} - \bar m_1,
\qquad
\psi^0_i = \frac{1-W_i}{1-p}\big(y_i - \hat\mu_{0i}\big) + \hat\mu_{0i} - \bar m_0,$$

and `ψ^τ = ψ^1 − ψ^0`. Variance methods consume `ψ` and never look at the estimator. This is
what lets one SE span DiM, Lin and GOB alike — and §4.4 shows it is the *only* one that does.

---

## §4 — Mechanisms and the SE taxonomy

### 4.1 The four assignment mechanisms

Assignment is the **only** source of randomness after the population is frozen. `W` is re-drawn
against fixed `Y(0), Y(1)`.

| | Mechanism | What is randomized | Independent block | Notes |
|---|---|---|---|---|
| **W1** | `SIMPLE` | Complete randomization over all 1440 rows; exactly `n_1 = round(pN)` treated | `row` | *Complete*, not Bernoulli — HC2 ≡ feasible Neyman holds only here. |
| **W2** | `CLUSTER_FULL` | Whole routes treated or control | `route` | **No within-route variation.** TSCB undefined. |
| **W3** | `CLUSTER_PARTIAL` | **The centrepiece.** `within_fraction = 0.5` of routes split internally, the rest wholesale; each route draws `p_r ~ Unif(p ± 0.25)`, clipped to `[0.05, 0.95]` | `route` | Treatment probability itself varies across clusters. |
| **W4** | `SWITCHBACK` | One coin per `(route, period)` block | `route_period` | Blocks assigned wholesale — the same degeneracy as W2, one level down, and easy to miss because the mechanism *looks* finer-grained. |

**W3 and DiM bias — say this out loud in the notebook.** With route-varying `p_r`, an
unweighted difference in means over-represents high-`p_r` routes in the treated mean. This does
*not* bias `τ̂` for `τ_fp`, because `p_r` is drawn independently of the population — the
`rng.uniform` call never sees `b_r`. What remains is the ordinary Hájek ratio bias, `O(1/G)`.
The harness measures it as `bias_std` and tier 1 grades it. A reader who spots `p_r` varying
will otherwise assume the design is broken.

**W3 is also where the conventional defaults fail in both directions at once**: HC2 under-prices
the cluster-level component while Liang–Zeger at `market` over-prices it. That is why it carries
§6.

### 4.2 The taxonomy: classify by *what randomness is priced*

Not by software, not by name. Colour in every figure encodes this and nothing else.

| Class | Prices | Methods in Part I |
|---|---|---|
| **S** | Superpopulation draw of the units | (reference only — Part I is design-based) |
| **D1** | **Unit-level** assignment flips | `sandwich_se` (HC0/1/2/3), `psi_se(clusters=None)` |
| **D2** | **Cluster-level** assignment flips | `cluster_lz_se`, `cv3_se` (+ `t_{G−1}`), `wild_cluster_bootstrap`, `psi_se(clusters=…)` |
| **D3** | **The mechanism itself**, by resampling it | `ccv_se`, `tscb_se` |
| **T** | Assignment **and** selection | `eq2_se` (AAIW Proposition 1) |

**FRT is excluded.** It prices the mechanism by re-running it and inverting a test. What it
returns is a p-value and an interval by inversion — it never forms a standard error, so it has
no `E[SÊ]/SD` ratio and cannot appear in the calibration column that is the entire point of §5.
Removing it also removes `se_frt`, `frt`, `_frt_resolvable` and `_only_at` from the Part I
surface, and drops the `C(G, G_treated)` resolution arithmetic from §6 — which is now told
through the wild bootstrap's `2^G` support alone. See the honest-reporting box in §6.

### 4.3 D1 vs D2 is *one line of code*

$$\widehat V^{D1} = \frac{1}{n^2}\sum_i \psi_i^2,
\qquad
\widehat V^{D2} = \frac{1}{n^2}\sum_{g}\Big(\sum_{i \in g}\psi_i\Big)^{2}$$

The only difference is whether `ψ` are summed within clusters **before** squaring. Over- and
under-pricing are one line apart, which is precisely why the mistake is so easy to make. Put the
two expressions side by side — it is the single most legible thing in Part I.

### 4.4 The SE menu is not the same for all three estimators

A substantive asymmetry, not a gap in the code, and worth stating as a result:

| SE method | Class | DiM | Lin | GOB | Why |
|---|---|:--:|:--:|:--:|---|
| `sandwich_se` HC0–3 | D1 | ✅ | ✅ | ❌ | Needs a hat matrix. `gob()` returns `leverage=None`. |
| `psi_se` (no clusters) | D1 | ✅ | ✅ | ✅ | Needs only `ψ`. |
| `cluster_lz_se` | D2 | ✅ | ✅ | ❌ | Needs `(X'X)⁻¹` and `X_g' e_g`. |
| `psi_se(clusters=L)` | D2 | ✅ | ✅ | ✅ | Needs only `ψ` and a level. |
| `cv3_se` | D2 | ✅ | ✅ | ❌ | Closed-form leave-one-cluster-out refit. |
| `wild_cluster_bootstrap` | D2 | ✅ | ✅ | ❌ | Residual sign-flips against a linear refit. |
| `ccv_se` | D3 | ✅ | ❌ | ❌ | Defined for the difference in means only (AAIW §IV); takes a frame, not a fit. |
| `tscb_se` | D3 | ✅ | ❌ | ❌ | Same — resamples clusters and recomputes a DiM. |
| `eq2_se` | T | ✅ | ❌ | ❌ | Proposition 1 is stated for the DiM. |

**The reading.** The moment you leave OLS, the entire sandwich menu evaporates and `ψ` is the
only analytic option left. That is a fact about the estimator class, not about this codebase.
`psi_se` is therefore the **spine** of Part I: the one method appearing in every row of every
table, and the only one that lets DiM, Lin and GOB be compared on equal terms.

---

## §5 — The result: exhaustive mismatch

### 5.1 The matrix

For each mechanism, classify every level by its relation to the mechanism's independent block:

| | `row` (1440×1) | `unit` (360×4) | `route_period` (240×6) | `route` (60×24) | `market` (15×96) |
|---|---|---|---|---|---|
| **W1** `SIMPLE` | **matched** | coarser | coarser | coarser | coarser |
| **W2** `CLUSTER_FULL` | finer | finer | finer | **matched** | coarser |
| **W3** `CLUSTER_PARTIAL` | finer | finer | finer | **matched** | coarser |
| **W4** `SWITCHBACK` | finer | **crossed** | **matched** | coarser | coarser |

20 cells; 4 matched, 15 mismatched, 1 crossed. Every cell is computable via
`psi_se(clusters=df[level])` for all three estimators, and via `cluster_lz_se` for DiM and Lin.
This is the figure the section exists for.

### 5.2 Pre-registered predictions

**Matched.** Ratio `E[SÊ]/oracle SD ∈ [0.9, 1.1]`, coverage ≈ 0.95. Tiers 1 and 2 pass.

**Finer than the block.** Under-price. The D1 sum drops all cross-terms `Σ_{i≠j∈g} ψ_iψ_j`,
which are positive whenever the block shares a covariate component. Ratio < 1, coverage < 0.95.

**Coarser than the block.** Over-price, *provided* the extra cross-products are positive on
average — which the ICC of §1.2 makes true here but which is **not** guaranteed in general.
Ratio > 1, coverage > 0.95, width inflated. Use the design-effect prediction:

$$\frac{V^{D2}(m)}{V^{\text{matched}}} \;\approx\; 1 + (m-1)\,\rho_\psi
\qquad\Longrightarrow\qquad
\text{ratio} \approx \sqrt{1 + (m-1)\rho_\psi}$$

with `m` the block size from §1.3 and `ρ_ψ` the intra-block correlation of `ψ` estimated at the
matched level. One number per cell, predicted before the run. Plot predicted vs realised — a
diagonal is the strongest available evidence that the taxonomy is the right organising
principle, and any off-diagonal cell is a finding rather than a bug.

**Crossed** (W4 at `unit`). Sign is not determined a priori. **Prediction: under-price.** The
switchback assigns whole `route_period` blocks, so the dominant ψ-covariance is *within*
`route_period`; flight blocks cut across those and capture only the weaker across-period
persistence of a single flight. Ratio < 1. Falsifiable, and worth flagging as such.

### 5.3 The two closed-form conservatism results (old §1.5, folded in)

Under **W1** only, both are exact rather than empirical.

**HC2 is conservative by exactly the unidentified term.** HC2 estimates `S²_1/n_1 + S²_0/n_0`
while the truth is that minus `S²_τ/N`. So

$$\text{ratio}_{\text{HC2}} \;=\; \sqrt{1 + \frac{S^2_\tau/N}{V_{\text{true}}}}$$

**`ρ_c` therefore dials HC2's conservatism directly.** At `ρ_c = 1`, `S²_τ = S²_τ,min` and HC2
is nearly exact; at `ρ_c = 0`, `S²_τ` is large and HC2 is visibly conservative — with a ratio
you can compute *before* running. This is the cleanest demonstration in Part I that the copula
dial does real work, and it costs one extra sweep over `ρ_c ∈ {0, 0.5, 1}` in world **N** with
mechanism **W1** only.

### 5.4 Grading

Three-tier lexicographic, **non-tradeable** — precision never buys back validity:

1. **Validity** — `|bias| / oracle_SD < 0.10`
2. **Honesty** — `ratio ∈ [0.9, 1.1]` **and** coverage within MCSE of 0.95
3. **Precision** — relative width

Verdicts: `undefined | invalid | under-priced | over-priced | pass`.

Monte-Carlo floors at `R = 1000`: MCSE of standardized bias `= 1/√R ≈ 0.032`; coverage MCSE
`≈ 0.7 pp`. Do not report a coverage difference under ~1.4 pp as a finding.

Plot the sanity identity alongside: `coverage ≈ Φ(z·r − b) − Φ(−z·r − b)`, `b` standardized
bias, `r` the ratio. Points off this curve mean a non-normal sampling distribution, which is
itself the finding — expect it in **Em** and **Ea**.

---

## §6 — The limit: few clusters

**The claim.** Matching is *necessary but not sufficient*. Below G ≈ 20 even a correctly matched
SE under-covers, and — the sharper half — **the repairs stop existing before the problem stops.**

**Design.** Shrink the population by construction, not by subsampling, so `G` is exact and the
geometry stays balanced. `G = n_markets × routes_per_market` with both factors ≥ 2, so primes
have no geometry: `1 × g` leaves a single market, and `g × 1` makes route and market the same
partition — which would silently turn the "wrong level" contrast into a comparison of a thing
with itself.

```python
available_cluster_counts(4, 25)
# [4, 6, 8, 9, 10, 12, 14, 15, 16, 18, 20, 21, 22, 24, 25]
# gaps at G = 5, 7, 11, 13, 17, 19, 23 — no valid two-level factorisation
```

`_PREREGISTERED = {6:(3,2), 10:(5,2), 20:(5,4), 30:(10,3), 60:(15,4)}` stays authoritative even
though the rule reproduces it, so a later tweak cannot silently relabel a published point.

**Scope.** Mechanism **W3** only, estimator **DiM** only. The limit claim is about standard
errors at small `G`; DiM is the cleanest carrier and adding worlds or estimators multiplies cost
without sharpening the claim. Four rows: `LZ[route]`, `CV3[route]`, `WCB[route]`, oracle.

**The resolution floor — now told through WCB alone.** A reference distribution with
`n_distinct` equally likely points attains two-sided levels `1 − 2k/n`. An `α/2` tail needs

$$n_{\text{distinct}} \cdot \frac{\alpha}{2} \ge 1
\quad\Longleftrightarrow\quad
n_{\text{distinct}} \ge 2/\alpha = 40 \text{ at } 95\%.$$

The wild cluster bootstrap has support `2^G`, so it needs **G ≥ 6**. Raising `n_boot` cannot buy
past this: drawing 200 times from 16 possibilities still leaves 16 possibilities. Below G = 6 the
"interval" is the entire support — coverage 1.00 by construction — which prints as "valid but
conservative" and *means* "undefined at this resolution." That is why it is a `defined_for`
predicate and not a footnote.

So the figure has a **left edge where the repair line simply stops** while the problem it was
meant to repair keeps getting worse. That is the finding.

> **Honest reporting note — a decision for you.** With FRT excluded, Part I no longer claims
> anything about `C(G, G_treated)`. The "at G = 6 with 3 treated clusters, *nothing* yields a 95 %
> two-sided interval" argument needed the FRT to be universal. Without it the claim narrows to
> "the wild bootstrap has no 95 % interval below G = 6" — true and provable, but weaker. Either
> accept the narrower claim or reinstate the FRT *as a test* in a single footnote cell. This is
> the one place the FRT exclusion costs the argument something.

---

## §7 — Refactor plan

Goal: a coauthor should be able to read one file per concept and know what it does. Current
package is 8,996 lines across 21 modules.

### 7.1 `simulation/worlds.py` — new, ~60 lines

The one object the notebook iterates over. Carries per-world estimator admissibility so §5 needs
no branching.

```python
@dataclass(frozen=True)
class World:
    key: str                        # "N" | "P" | "G" | "Em" | "Ea"
    params: Params
    gob_rungs: tuple[Rung, ...]     # () means "no GOB in this world"
    note: str

WORLDS: dict[str, World] = {
    "N":  World("N",  WORLD_GAUSSIAN, (Rung.L0,),          "exact; fixed points live here"),
    "P":  World("P",  WORLD_POISSON,  (Rung.L0,),          "canonical ⇒ prediction-unbiased"),
    "G":  World("G",  WORLD_GAMMA,    (Rung.L4, Rung.L4C), "non-canonical; L4c repairs"),
    "Em": World("Em", WORLD_EXP_MULT, (Rung.L4, Rung.L4C), "CV = 1; heavy tail"),
    "Ea": World("Ea", WORLD_EXP_ADD,  (Rung.L4, Rung.L4C), "link-misspecified by design"),
}
```

### 7.2 `coupling.py` — do **not** add a class

The functions are pure and testable; wrapping them in a `Coupling` object adds indirection
without meaning. The legibility win is different: make `draw_potential_outcomes` read as the
three steps of §2.2.

```python
def draw_potential_outcomes(rng, eta, theta_i, params):
    z0, z1   = draw_latent_pair(rng, eta.shape[0], params.rho_c)   # step 1
    u0, u1   = _to_uniform(z0), _to_uniform(z1)                    # step 2
    mu0, mu1 = _mean_surfaces(eta, theta_i, params)                # link algebra, isolated
    y0 = inverse_marginal_cdf(u0, mu0, params, z=z0)               # step 3
    y1 = inverse_marginal_cdf(u1, mu1, params, z=z1)
    return _freeze(y0, y1, mu0, mu1, u0)
```

Extracting `_mean_surfaces` is the real gain: it is where the identity/log/inverse branch lives,
and today that branch is buried inside a 55-line function alongside the sampling.

### 7.3 `levels.py` — new, ~80 lines. Replaces `cluster_levels`.

```python
LEVELS     = ("row", "unit", "route_period", "route", "market")
BLOCK_SIZE = {"row": 1, "unit": 4, "route_period": 6, "route": 24, "market": 96}

REFINES = {  # (a, b) means a ⊂ b — a is strictly finer than b
    ("row", "unit"), ("row", "route_period"), ("row", "route"), ("row", "market"),
    ("unit", "route"), ("unit", "market"),
    ("route_period", "route"), ("route_period", "market"),
    ("route", "market"),
}   # note: (unit, route_period) is absent in BOTH directions — they are crossed

BLOCK_OF = {
    Mechanism.SIMPLE:          "row",
    Mechanism.CLUSTER_FULL:    "route",
    Mechanism.CLUSTER_PARTIAL: "route",
    Mechanism.SWITCHBACK:      "route_period",
}

def relation(level: str, mechanism: Mechanism) -> str:
    """'matched' | 'finer' | 'coarser' | 'crossed' — the §5.1 matrix, as code."""
    block = BLOCK_OF[mechanism]
    if level == block:            return "matched"
    if (level, block) in REFINES: return "finer"
    if (block, level) in REFINES: return "coarser"
    return "crossed"

def mismatch_table() -> pd.DataFrame:
    """The §5.1 matrix, rendered. Mechanisms × LEVELS."""
```

Keep `cluster_levels` as a thin shim (`{"correct": BLOCK_OF[m], "wrong": …}`) so Parts II and
III do not break.

`Ctx.level(k)` must fall through to a literal column name when `k` is not a role key, so
`se_psi("market")` works without registering `"market"` as a role.

### 7.4 `estimators.py` — add a declarative `Estimator` record

The functions stay. What is missing is a data description the registry can iterate over instead
of hand-listing Specs.

```python
@dataclass(frozen=True)
class Estimator:
    key: str                                   # "dim" | "lin" | "gob:L4c"
    label: str
    has_leverage: bool                         # gates the entire OLS sandwich menu
    supports: frozenset[str]                   # {"ccv", "tscb", "eq2"} — DiM only
    admissible_in: Callable[[Family], bool]
```

`has_leverage=False` on every GOB row makes §4.4's table *executable* rather than prose.

### 7.5 `registry.py` — make Part I a cross product, not a list

Replace hand-written `part1_specs` with a generator over
`worlds × mechanisms × levels × estimators × se_methods`, filtered by definedness. The current
function builds ~15 Specs by hand; the exhaustive matrix needs ~35–41 per cell and hand-listing
will not survive.

```python
@dataclass(frozen=True)
class SEMethod:
    key: str
    se_class: SEClass
    fn: SEFn
    needs_leverage: bool
    level: str | None                  # literal column, or None for D1
    estimators: frozenset[str] | None  # None = all
    resolvable: Callable[[Ctx], bool] | None

def part1_grid(world: World, mech: Mechanism) -> list[Spec]:
    ...
```

### 7.6 `viz/` — Part I needs **three** figures

Import surface for Part I, and nothing else:

| Function | Shows |
|---|---|
| `plot_worlds(pops)` | §2.5's three panels: marginals, coupling, `S_τ` vs floor |
| `plot_mismatch_matrix(card)` | §5.1 as a ratio heatmap; mechanism × level, faceted by estimator, annotated with `relation()` |
| `plot_few_clusters(card)` | §6, with the WCB line **stopping** at G = 6 |

Plus `plot_verdict_matrix`, reused unchanged. Everything else — `plot_demotion`,
`plot_yield_curve`, the whole of `transport.py` (729 lines) — is Part II/III. **Do not delete
it.** Subtract by not importing: give `viz` a `part1` submodule re-exporting only these four.

`plot_mismatch_matrix` is new and is the paper figure. `plot_calibration_grid` is the closest
ancestor and the right thing to fork.

### 7.7 `viz/style.py` is 885 lines — split it

Not urgent, but the least readable file in the package and the first one a coauthor opens when a
figure looks wrong.

```
style/__init__.py    re-exports everything (nothing downstream changes)
style/palette.py     SE_CLASS_COLOR, WORLD_COLOR, VERDICT_COLOR, LEVEL_STYLE, …
style/rc.py          use_style, paper_mode, render_mode, pt, area, _ensure_upright_font
style/annotate.py    finalize, legend_below, legend_outside, label_points,
                     nominal_line, unity_line, annotate_mcse, line_tag, fmt_pct
```

---

## §8 — Blockers, with fixes

These must be resolved before §5 can run all five worlds.

**B1 — GOB has no OLS SE menu.** `gob()` returns `leverage=None`, so HC0–3, LZ, CV3 and WCB are
all unavailable.
*Fix: none needed.* **Declare it** via `Estimator.has_leverage=False` and let `part1_grid`
filter. Do not fake a hat matrix. Add `psi` D1 and `psi[level]` D2 rows for all three estimators
so one SE spans the whole table.

**B2 — `glm_fit` raises for `Family.EXPONENTIAL`.** Blocks GOB in **Em** and **Ea**.
*Fix, 3 lines.* Exponential is Gamma(`k = 1`); the log-link IRLS weight is already 1 under
`V(μ) = μ²`, and dispersion does not enter the mean-model score:

```python
log_family = family in (Family.POISSON, Family.ZIP, Family.GAMMA, Family.EXPONENTIAL)
...
omega = mu if family in (Family.POISSON, Family.ZIP) else np.ones(n)
```

Then add `Family.EXPONENTIAL` to `RUNG_ADMISSIBLE[L0, L3, L4, L4C]` and map
`EXPONENTIAL → GAMMA` in `working_family`.

**B3 — no INVERSE link in `glm_fit`.** **Ea**'s truth is `μ = 1/(e^η + ΔW)`.
*Decision: do not implement it for Part I.* Fit the log-link Gamma GOB and label Ea
"link-misspecified by design" (§3.3). A ~25-line inverse-link branch is an appendix, not a
dependency.

**B4 — `cluster_levels` returns only `{correct, wrong}`.** Cannot express the 20-cell matrix.
*Fix:* `levels.py` per §7.3, plus `add_cluster_columns` must add `row = np.arange(len(df))`.

**B5 — `ccv_se` / `tscb_se` / `eq2_se` are DiM-only.** They take a frame and compute a difference
in means internally.
*Fix:* declare `estimators=frozenset({"dim"})` on those `SEMethod`s. Do not generalise them —
CCV's derivation (AAIW §IV) is stated for the DiM.

**B6 — `_has_within_cluster_variation` is not level-aware.** It excludes `CLUSTER_FULL` and
`SWITCHBACK` outright, which is right at the *matched* level but wrong at coarser ones — a market
does contain both treated and control routes under W2.
*Fix:* keep the static predicate for the matched level and let the runtime path handle the rest.
`tscb_se` already returns `nan` with an `undefined_reason`, and the runner already records
`defined=False`, so no new machinery is needed — only a comment saying so.

---

## §9 — Compute budget

**These are extrapolations from the previous draft's measurements, adjusted for the FRT removal
and the GOB addition. Re-measure with the PILOT ladder before committing to them.**

| Stage | R | Cells | Estimate |
|---|---:|---:|---:|
| §5 certification | 1000 | 5 worlds × 4 mechanisms = 20 | **≈ 7–9 min** |
| §5.3 `ρ_c` sweep (world N, W1 only) | 1000 | 3 | **≈ 1 min** |
| §6 limit sweep (W3, DiM only) | 1000 | 15 `G` values | **≈ 29 min** |
| **Total** | | | **≈ 37–39 min** |

Spec counts per §5 cell: DiM 16, Lin 13, GOB 6 per rung. Worlds N and P have one GOB rung
(35 specs); G, Em and Ea have two (41). Total ≈ 772 spec-cells.

Cost is dominated by WCB (`n_boot` closed-form refits, cheap), TSCB (`n_boot` bootstrap DiMs) and
CCV (5 splits). GOB adds one IRLS fit per rung per replication — ~60 iterations of a 1440×2
`lstsq`, roughly 0.5 ms — which is why the GOB addition costs far less than the FRT removal
saves.

Use `load_or_run` parquet memoisation throughout (`SIMSTUDY_CACHE` overrides `CACHE_DIR`).
Threads are the right backend: the package import costs ~6 s per interpreter, which dominates any
process-pool gain at these cell sizes.

---

## §10 — Build order

1. **`levels.py`** (B4) + the `row` column + fixed point 3. Nothing else can be written first.
2. **`glm_fit` Exponential** (B2) + `RUNG_ADMISSIBLE` + `working_family`. Verify GOB runs in Em
   and Ea.
3. **`worlds.py`** (§7.1). Verify all five populations build and `S²_τ ≥ S²_τ,min` holds
   pathwise.
4. **Fixed points 1–4** (§3.4). **Stop here if #4 fails.**
5. **`Estimator` / `SEMethod` records + `part1_grid`** (§7.4–7.5). Assert the generated spec
   count matches §9's hand count.
6. **`plot_mismatch_matrix`** (§7.6), forked from `plot_calibration_grid`.
7. **PILOT run** at `R = 50` over all 20 cells. Check verdicts are *plausible*, not correct.
8. **§5 at R = 1000.** Compare realised ratios against the §5.2 design-effect predictions.
9. **§6 sweep.** Confirm WCB disappears at G < 6 and that the runner records it as
   `defined=False`, not as a crash.
10. **`style/` split** (§7.7). Last, because it touches everything and finds nothing.

---

## §11 — Decisions (resolved 2026-08-28)

1. **§6's narrowed claim — RESOLVED: accept the narrowed claim. Do not reinstate the FRT.**
   §6 claims "the WCB has no 95 % interval below G = 6", not "nothing does". `se_frt`, `frt`,
   `_frt_resolvable` and `_only_at` stay out of the Part I registry.
2. **`ρ_c` sweep scope — RESOLVED: all five worlds.** §5.3 extends from N/W1 to N, P, G, Em, Ea.
   The sweep is the direct test of the conservatism claim, and it needs every marginal, not the
   one where the algebra is easiest. World **N** is the analytic anchor: under TRANSLATION with
   `ρ_c = 1` the latent draws coincide, so `τ_i = θ` exactly and `S²_τ = 0` — the closed form
   `ratio_HC2 = √(1 + (S²_τ/N)/V_true)` can be checked against a known zero. The other four show
   the result survives non-Gaussian marginals. See Implementation Guide §0-D2.
3. **Ea's GOB — RESOLVED: implement the inverse link, and change Ea's rate to be linear in `X_c`.**
   A correctly specified GOB must exist in all five worlds. The inverse-link IRLS branch (~27
   lines) is **necessary but not sufficient**: with the current `γ = e^η` rate, *no* single-index
   arm-wise GLM is correct in both arms of Ea, because RATE_SHIFT is additive on `γ` and
   `γ_1 = γ_0 + Δ` leaves the exponential family of curves. The rate must become
   `γ_0 = b0 + b2·X_c` so that both arms are linear on the canonical scale. Cost: Ea's covariate
   signal drops from ~73 % to ~21 % CV, bounded by a positivity constraint. Full derivation,
   numbers and fallback in Implementation Guide §3.6.
4. **Lin in the §6 sweep — DEFERRED to Part II.** Stays DiM-only.

Remaining blockers B1, B4–B6 are likewise deferred to Part II unless §4–§6 surface a dependency.
