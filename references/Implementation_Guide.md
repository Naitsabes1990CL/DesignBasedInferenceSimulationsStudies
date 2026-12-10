# Part I — Implementation Guide

Companion to `Part1_Companion_Guide.md`, which is the *specification*. This document is the
*implementation*: exact signatures, invariants, tests, and migration steps.

Written section by section. Status:

| § | Covers | Status |
|---|---|---|
| **1** | Simulation: geometry, covariates, action groups, copula, worlds | **this document** |
| **2** | `WorldBuilder.py` refactor plan | **this document** |
| **3** | Estimators: DiM, Lin, GOB, the ψ interface | **this document** |
| **4** | Standard errors: the menu, the mechanisms, feasibility | **this document** |
| **5** | Registry, runner, grading | **this document** |
| 6 | Visualization and diagnostics | pending |

---

# §0 — Decisions

Resolutions to `Part1_Companion_Guide.md` §11, taken 2026-08-28. These are settled; the sections
below are written against them.

| # | Decision | Consequence |
|---|---|---|
| **D1** | **FRT stays excluded.** Do not reinstate. | §6 claims "the WCB has no 95 % interval below `G = 6`", not "nothing does". `se_frt`, `frt`, `_frt_resolvable`, `_only_at` stay out of the Part I registry. |
| **D2** | **`ρ_c` sweep covers all five worlds.** | §5.3 grows from N/W1 to N, P, G, Em, Ea. See below. |
| **D3** | **Ea gets a correctly specified GOB.** Implement the inverse-link IRLS branch **and** change Ea's rate to be linear in `X_c`. | §1.9, §2.4, §2.5, §3.5, §3.6, §3.11, §3.12 all move. Derivation in §3.6. |
| **D4** | Lin in the §6 sweep, and blockers B1, B4–B6 | **Deferred to Part II.** §6 stays DiM-only. |

**On D2.** The `ρ_c` sweep is the direct test of the conservatism claim, so it needs every
marginal rather than the one where the algebra is easiest. World **N** is the analytic anchor:
under TRANSLATION, `Y_i(w) = μ_iw + σ_ε z_iw`, so at `ρ_c = 1` the latent draws coincide and
`τ_i = θ` **exactly** ⇒ `S²_τ = 0`; at `ρ_c = 0` the arms are independent ⇒ `S²_τ = 2σ_ε²`. The
closed form

$$\text{ratio}_{\text{HC2}} \;=\; \sqrt{1 + \frac{S^2_\tau/N}{V_{\text{true}}}}$$

can therefore be checked against a known zero at one end of the dial and a known `2σ_ε²` at the
other. The remaining four worlds show the result survives non-Gaussian marginals, where `S²_τ,min`
is strictly positive and the floor itself has to be computed pathwise (§1.8).

Grid: `ρ_c ∈ {0, 0.25, 0.5, 0.75, 1}` × 5 worlds = 25 populations. DiM under W1 is the cell where
the closed form applies; report the other three mechanisms alongside without a closed-form
prediction. Cost is one population build per cell plus `R` assignment redraws — cheap, because the
expensive axis (the 20-cell mismatch matrix) is not crossed with it.

---

# §1 — The simulation, in full

Everything in Part I rests on one frozen population. This section specifies exactly how it is
built, in the order the randomness is consumed.

## 1.1 The five stages

A world is built in five stages. Each is a pure function of `(rng, spec)` and each consumes
randomness in a **fixed, contractual order**:

```
  ┌─────────────────────────────────────────────────────────────────────┐
  │ 1. INDEX      geometry → market/route/unit/period arrays  (no RNG)  │
  │ 2. COVARIATE  X = μ_X + a_m + b_r + ε          (3 RNG draws)        │
  │ 3. PREDICTOR  η = b0 + b2·X_c + b_quad·(X_c² − Var X_c)  (no RNG)   │
  │ 4. EFFECT     θ_i = θ + δ_{m(i)}               (1 RNG draw, often 0)│
  │ 5. OUTCOMES   copula → (u0,u1) → (Y(0), Y(1))  (1–2 RNG draws)      │
  └─────────────────────────────────────────────────────────────────────┘
```

Stage 5 is the **only** place outcome randomness enters the programme. Everything downstream
re-randomizes `W` against these frozen arrays.

> **RNG order is a contract, not an implementation detail.** `cache_key` hashes the *declared
> parameters*, not the realized population. Reorder the draws in a refactor and every cached
> parquet silently becomes a stale hit under an unchanged key. §2.6 makes this a test.

## 1.2 Stage 1 — Index (geometry)

```
Market   m = 1..15                       15 markets
└─ Route r = 1..4     within market      60 routes          (G, the cluster count)
   └─ Flight f = 1..6 within route      360 flights         (units)
      └─ Period t = 1..4                1440 flight-periods (rows)
```

Deterministic. Built by two `np.repeat` calls and one `np.tile`:

```python
market_of_route = np.repeat(np.arange(n_markets), routes_per_market)   # len 60
route_of_unit   = np.repeat(np.arange(n_routes),  flights_per_route)   # len 360

unit   = np.tile(np.arange(n_units), n_periods)        # len 1440, cycles 0..359
period = np.repeat(np.arange(n_periods), n_units)      # len 1440, blocks of 360
route  = route_of_unit[unit]
market = market_of_route[route]
```

**The layout matters.** `unit` cycles fast and `period` cycles slow, so rows `0..359` are
period 0, rows `360..719` are period 1, and so on. Any code that assumes the opposite
(period-major) will silently mis-align `route_period`. Assert it:

```python
assert (unit[:n_units] == np.arange(n_units)).all()
assert (period[:n_units] == 0).all()
```

Sizes, which every later section reads against:

| Level | Blocks | Rows/block |
|---|---:|---:|
| `row` | 1440 | 1 |
| `unit` | 360 | 4 |
| `route_period` | 240 | 6 |
| `route` | 60 | 24 |
| `market` | 15 | 96 |

`route_period = route * 1000 + period` — the `1000` multiplier is safe while `n_periods < 1000`,
which the builder should assert rather than assume.

## 1.3 Stage 2 — The covariate (what Lin adjusts on)

`X` is drawn at the **flight** level and broadcast across periods. It is the *only* covariate
in the study.

$$X_i \;=\; \mu_X \;+\; a_{m(i)} \;+\; b_{r(i)} \;+\; \varepsilon_i,
\qquad a_m \sim N(0,\sigma_m^2),\;\; b_r \sim N(0,\sigma_r^2),\;\; \varepsilon_i \sim N(0,\sigma_x^2)$$

```python
a_m = rng.normal(0.0, sigma_market, n_markets)    # draw 1  — 15 values
b_r = rng.normal(0.0, sigma_route,  n_routes)     # draw 2  — 60 values
e_u = rng.normal(0.0, sigma_x,      n_units)      # draw 3  — 360 values
x_unit = mu_x + a_m[market_of_route][route_of_unit] + b_r[route_of_unit] + e_u
x      = x_unit[unit]                             # broadcast to 1440 rows
```

With `σ_market = 1.0`, `σ_route = 0.7`, `σ_x = 1.7`:

$$\sigma_X = \sqrt{1.0^2 + 0.7^2 + 1.7^2} = \sqrt{4.38} \approx 2.093$$

$$\mathrm{ICC}_{\text{market}} = \frac{1.00}{4.38} \approx 0.228,
\qquad \mathrm{ICC}_{\text{route}} = \frac{1.00 + 0.49}{4.38} \approx 0.340$$

**Four properties that the rest of Part I depends on.**

1. **`X` is pre-treatment.** It is drawn before `W` exists and never touched by it. This is what
   makes Lin design-valid without any distributional assumption — the covariate cannot be a
   collider or a mediator because it is fixed before the mechanism runs.

2. **`X` is constant within a flight, across periods.** So the `unit` level carries a perfectly
   correlated covariate block of size 4. This is *why* clustering at `unit` is a real coarsening
   and not a no-op.

3. **Positive ICC is what makes coarse clustering conservative.** The design-effect prediction
   `ratio ≈ √(1 + (m−1)ρ_ψ)` needs `ρ_ψ > 0`, which comes from the shared `a_m`, `b_r`
   components. Without them, coarse clustering would be noisy rather than conservative and §5.2
   of the spec would have no signed prediction. **Plot the variance decomposition before using
   the prediction.**

4. **Centring is a model input, not a convenience.** `X_c = X − mean(X)`, and Lin's design
   matrix is `[1, W, X_c, W·X_c]`. At `n/N = 1` the trial mean *is* the population mean, so
   Part I can centre naively. Part III cannot, which is why `to_covariate_frame` takes
   `x_center` as a required argument. Keep the centring explicit in the builder so the Part III
   distinction stays visible.

**`b_quad` is zero in all five Part I worlds.** The quadratic term
`b_quad·(X_c² − Var X_c)` is pre-centred so it cannot move the base level; it exists for Part
II's rung L2 and should be carried through the builder but never activated here.

## 1.4 Stage 3 — The linear predictor

$$\eta_i \;=\; b_0 \;+\; b_2 X_{c,i} \;+\; b_{\text{quad}}\big(X_{c,i}^2 - \operatorname{Var} X_c\big)$$

Deterministic given `X`. Note `η` **excludes** the treatment term — the effect enters at stage 5.

Diagnostic worth reporting per world (`Params.link_r2`): the share of `Var(η)` explained by the
linear covariate term,

$$R^2_{\text{link}} \;=\; \frac{b_2^2 \sigma_X^2}{b_2^2 \sigma_X^2 + \sigma_\varepsilon^2}$$

for the Gaussian world; for the non-Gaussian worlds it is a link-scale analogue and should be
labelled as such, not as an outcome-scale `R²`.

## 1.5 Stage 4 — The effect, and its heterogeneity

$$\theta_i \;=\; \theta \;+\; \delta_{m(i)}, \qquad \delta_m \sim N(0, \sigma_{\tau,\text{market}}^2)$$

```python
delta_m = rng.normal(0.0, sigma_tau_market, n_markets) if sigma_tau_market > 0 \
          else np.zeros(n_markets)                     # draw 4
theta_i = theta + delta_m[market]
```

`σ_τ,market = 0` in all five Part I worlds — the effect is homogeneous on the **link scale**.
The knob exists because cluster-level effect heterogeneity is what drives Liang–Zeger-at-the-
wrong-level inflation, and Part I may want it as a stressor.

> **Guard the branch.** When `σ_τ,market = 0` the code must *not* call `rng.normal` at all —
> otherwise turning the knob on and off shifts the RNG stream and changes `Y(0)`, which has
> nothing to do with the effect. The existing `if … else np.zeros(…)` is load-bearing. Keep it,
> and test it (§2.6, test T5).

**Homogeneous on the link scale is not homogeneous on the outcome scale.** Under a log link,
`θ_i = θ` for all `i` still gives `τ_i = μ_{i0}(e^θ − 1)`, which varies with `μ_{i0}`. That is
the whole reason `S²_τ > 0` in worlds P, G, Em, Ea even at `ρ_c = 1`.

## 1.6 Stage 5a — Action groups: how treatment acts

This is the concept the five worlds are organised by, and it is currently hidden inside a link
enum. Naming it is the main conceptual gain of the refactor.

Treatment acts by **addition on a base scale** `β`, and the base scale determines the mean:

$$\beta_{i0} = \beta(\eta_i), \qquad \beta_{i1} = \beta_{i0} + \theta_i, \qquad \mu_{iw} = m(\beta_{iw})$$

Three groups, and only three:

| Action group | `β(η)` | `m(β)` | Action on the mean | Stable contrast | Worlds |
|---|---|---|---|---|---|
| **TRANSLATION** | `η` | `β` | `μ₁ = μ₀ + θ` | `μ₁ − μ₀ = θ` | **N** |
| **SCALING** | `η` | `e^β` | `μ₁ = μ₀·e^θ` | `log μ₁ − log μ₀ = θ` | **P**, **G**, **Em** |
| **RATE_SHIFT** | `η` | `1/β` | `μ₁ = μ₀/(1 + Δμ₀)` | `1/μ₁ − 1/μ₀ = Δ` | **Ea** |

**Why this framing earns its keep.** It says, in one table, which estimand is stable in which
world — the Battey & Edgar §4.3 point:

- **TRANSLATION.** `τ_i = θ` for *every* unit. So `τ_fp = θ` exactly, the model-free estimand
  coincides with the structural parameter, and there is no composition dependence at all.
- **SCALING.** `τ_i = μ_{i0}(e^θ − 1)` depends on the unit's baseline, so
  `τ_fp = (e^θ − 1)·mean(μ_0)` — it **drifts with the composition of the population**, while the
  log contrast `θ` does not.
- **RATE_SHIFT.** `τ_i = 1/γ_{i0} − 1/(γ_{i0} + Δ) = Δ / [γ_{i0}(γ_{i0} + Δ)]`. Now *neither*
  `τ_fp` **nor** the log contrast `log(μ₁/μ₀) = −log(1 + Δ/γ_{i0})` is stable — both depend on
  `i`. Only `Δ` on the rate scale carries a population-free meaning. This is exactly Battey &
  Edgar's example 4, and it is why **Ea** exists.

**The mean action for RATE_SHIFT is Möbius, not linear.** `μ₁ = μ₀/(1 + Δμ₀)` is a fractional
linear map. Calling it "the inverse link" is technically right and pedagogically useless; calling
it "treatment shifts the rate" is what a reader needs.

**Implementation note — and an honest retraction (D3).** In an earlier draft this section argued
that `ActionGroup` is *more* faithful to the code than the `Link` enum it replaces, because the
current code does not compute `μ₁ = g⁻¹(η + θ)` for the inverse case — it computes
`γ₀ = e^η; γ₁ = γ₀ + Δ; μ = 1/γ`, which is genuinely not the same thing.

**Decision D3 dissolves that argument.** Once Ea's rate becomes affine (`γ = η = b0 + b2·X_c`,
§3.6.3–§3.6.4), the base map `β(η)` is the **identity in all three action groups**. Every world
then satisfies the textbook GLM form

```
μ_w = m(η + w·θ)        with m ∈ {identity, exp, reciprocal}
```

and `ActionGroup` becomes isomorphic to `Link` after all. This is the price — and, read the other
way, the reward — of D3: the simulation gets *simpler*, not more general. All five worlds are now
ordinary GLMs, which is precisely why a correctly specified GOB can exist in each of them.

**Keep `ActionGroup` as the primitive anyway**, for two reasons that survive the collapse:

1. **It names the contrast, not the transform.** `SCALING` says "treatment multiplies the mean by
   `e^θ`"; `Link.LOG` says nothing about what treatment does. The stable-contrast column of the
   table above is the modelling content, and it has no home on `Link`.
2. **It carries `theta_scale`.** `θ = 0.03` means a rate shift in Ea and a log-ratio in Em. Without
   that tag, the `WORLDS` catalogue is a set of unlabelled magic numbers.

So: `ActionGroup` remains the field on `OutcomeSpec`; `Link` is now derivable from it by a total
one-to-one map (`TRANSLATION→IDENTITY`, `SCALING→LOG`, `RATE_SHIFT→INVERSE`). Expose that map as
`ActionGroup.link` and use it in `mean_surfaces` — one function, three branches, no special case
for the inverse.

## 1.7 Stage 5b — The copula

`S²_τ = Var(Y_i(1) − Y_i(0))` is **never identified** — no design reveals both arms for the same
unit — yet it appears in the design variance:

$$V \;=\; \frac{S_1^2}{n_1} + \frac{S_0^2}{n_0} \;-\; \frac{S_\tau^2}{N}$$

So the study needs a dial that moves `S²_τ` while holding both marginals fixed. That is a copula.

**Three steps, one per line:**

```python
z0, z1   = draw_latent_pair(rng, n, rho_c)   # 1. correlated latent normals  (draw 5)
u0, u1   = Phi(z0), Phi(z1)                  # 2. push to uniforms
y0       = inverse_marginal_cdf(u0, mu0, params, z=z0)   # 3. invert each arm's marginal
y1       = inverse_marginal_cdf(u1, mu1, params, z=z1)
```

$$(z_{i0}, z_{i1}) \sim N_2(0,0,1,1,\rho_c), \qquad u_{iw} = \Phi(z_{iw}),
\qquad Y_i(w) = F^{-1}_{\mu_{iw}}(u_{iw})$$

**`τ_i = Y_i(1) − Y_i(0)` is derived, never drawn.** Drawing `τ_i` directly would fix `S²_τ` by
fiat and destroy the dial. This is the single discipline the module exists to enforce.

**Four implementation details that are load-bearing:**

1. **Cholesky form, so `ρ_c == 1.0` is exact.**
   ```python
   z0 = rng.standard_normal(n)
   if rho_c ==  1.0: return z0, z0.copy()      # EXACT comonotonicity
   if rho_c == -1.0: return z0, -z0
   xi = rng.standard_normal(n)                  # draw 6, only when |rho_c| < 1
   return z0, rho_c * z0 + np.sqrt(1 - rho_c**2) * xi
   ```
   Computing `1.0*z0 + 0.0*ξ` instead would be off by float noise, and the pathwise assertion
   `S²_τ ≥ S²_τ,min` would fail by rounding. **Note the RNG consequence:** at `|ρ_c| = 1` the
   second draw does not happen, so the stream position differs from `|ρ_c| < 1`. That is correct
   and intended, but it means `ρ_c` is part of the population's identity, not a post-hoc knob.

2. **`_U_EPS = 1e-12` clips uniforms off the closed endpoints,** so `ppf` never returns `inf`.
   Matters most for the Exponential/Gamma worlds where the upper tail is unbounded.

3. **Gaussian takes the analytic shortcut** `μ + σ_ε·z`, skipping the `Φ`/`Φ⁻¹` round-trip. Same
   law, no round-trip error. This is why `inverse_marginal_cdf` accepts an optional `z=`.

4. **Freeze the arrays.** `y0`, `y1`, `u0` get `flags.writeable = False`. A frozen population that
   can be mutated is not frozen.

**Marginals per family** (all mean-matched to `μ`):

| Family | `F⁻¹_μ(u)` | Note |
|---|---|---|
| GAUSSIAN | `μ + σ_ε·z` | analytic shortcut |
| POISSON | `stats.poisson.ppf(u, μ)` | discrete — CDF not invertible, see below |
| GAMMA | `stats.gamma.ppf(u, a=k, scale=μ/k)` | mean `= k·(μ/k) = μ` ✓ |
| EXPONENTIAL | `stats.gamma.ppf(u, a=1.0, scale=μ)` | Gamma(1) ✓ |
| ZIP | mean-matched `λ = μ/(1−π)` | Part II only |

## 1.8 Reading the dial correctly

`ρ_c = 1` is comonotonic and **minimises** `S²_τ`. `ρ_c = 0` gives independent arms and a large
`S²_τ`.

> **`corr(Y0, Y1)` is not a readout of `ρ_c`.** Whenever the covariate carries signal, that
> correlation is dominated by the shared mean surface — `μ_0` and `μ_1` are both functions of the
> same `X` — and it sits near 1 regardless of `ρ_c`. Reporting it as evidence the dial works is a
> mistake the guide should pre-empt.
>
> The honest readout is `S_τ` against `S_τ,min`.

**`S²_τ,min` must be computed pathwise.** `comonotonic_tau_variance(mu0, mu1, params, u=pop.u0)`
— **pass `u`**. With `u=None` the function integrates over a grid of hypothetical redraws and
returns an *average-case* floor, which the realized `S²_τ` can legitimately sit below. The
assertion then fires on a correct population and you chase a bug that is not there.

The reason `u0` is stored on `Population` at all: for a continuous family you could recover it as
`F_{μ_0}(Y_0)`, but for Poisson the CDF is not invertible, so the information is destroyed the
moment it leaves the draw function.

## 1.9 The five worlds, as data

Effect on the base scale; `b_quad = 0` and `σ_τ,market = 0` throughout.

| Key | `Params` | Family | Action group | `b0` | `b2` | `θ` | Disp. | Role |
|---|---|---|---|---|---|---|---|---|
| **N** | `WORLD_GAUSSIAN` | Gaussian | TRANSLATION | `0` | `1.0` | `1.0` | `σ_ε=1.0137` | Everything exact; fixed points live here |
| **P** | `WORLD_POISSON` | Poisson | SCALING | `log 10` | `0.35` | `0.20` | — | Canonical ⇒ GOB prediction-unbiased free |
| **G** | `WORLD_GAMMA` | Gamma | SCALING | `log 8` | `0.35` | `0.20` | `k=2` | Non-canonical ⇒ L4 loses prediction unbiasedness |
| **Em** | `WORLD_EXP_MULT` | Exponential | SCALING | `log 8` | `0.35` | `0.20` | `k=1` | CV = 1 exactly; heavy-tail stress |
| **Ea** | `WORLD_EXP_ADD` | Exponential | **RATE_SHIFT** | `0.125` | `−0.0125` | `0.03` | `k=1` | Battey & Edgar §4.3 ex. 4 |

> **Ea's `b0` and `b2` changed under decision D3 (§0).** They were `−log 8` and `−0.35`, paired
> with an exponential rate `γ = e^η`. The rate is now **affine**, `γ = b0 + b2·X_c`, which is the
> only form under which an arm-wise GLM can be correct in both arms — see §3.6.3. `b0 = 0.125`
> because `μ̄ = 1/γ̄ = 8` matches G and Em; `b2 = −0.0125` is bounded by positivity, derived in
> §3.6.4.

**Three things about Ea that look like typos and are not:**

1. **`b0 = 0.125` is on the *rate* scale, not the log scale.** Under RATE_SHIFT the base scale
   `β` **is** `γ`, so `b0` is read directly as a rate. `γ̄ = 0.125 ⇒ μ̄ = 8`.
2. **`b2 = −0.0125` is negative**, so that `X` stays *positively* associated with the **mean**.
   Since `μ = 1/γ`, a positive `b2` would flip the sign of the covariate relationship and Ea would
   stop being comparable to the other four.
3. **`θ = 0.03` is a shift on the rate scale.** It is not comparable to the `0.20` in P/G/Em and
   must never share an axis with them unrescaled. The builder should expose
   `theta_scale: Literal["mean","log","rate"]` so plotting code cannot make this mistake silently.

**Why the rate is affine, and what that costs.** RATE_SHIFT requires `γ > 0`, and an affine
predictor cannot *promise* it — which is exactly why `coupling.py` originally exponentiated. D3
accepts a positivity **constraint** in exchange for a correctly specifiable canonical model:
`|b2| < b0/(κ σ_X)` with `κ ≈ 5`. The price is that Ea's covariate signal falls to ~21 % CV
against ~73 % in G and Em. Battey & Edgar leave the `γ_i` unspecified; both choices are ours, and
the affine one is the one under which their example admits a correct GLM. State this in the
docstring.

## 1.10 Oracle quantities

Computed once per population, cached in `Population.attrs`. These are the denominators everything
downstream is graded against.

| Quantity | Definition | Used by |
|---|---|---|
| `tau_fp` | `mean(y1 − y0)` | the estimand, §3 |
| `S2_0`, `S2_1` | `var(y0, ddof=1)`, `var(y1, ddof=1)` | Eq2, feasible Neyman |
| `S2_tau`, `S_tau` | `var(y1 − y0, ddof=1)` | the unidentified term |
| `S2_tau_min` | `comonotonic_tau_variance(..., u=u0)` | the pathwise floor |
| `corr_Y0_Y1` | — | **diagnostic only**; see §1.8 warning |
| `icc_x`, `link_r2` | from `Params` | premise plots |
| `arm_r2_true` | realized `R²` of the true mean surface | guard: `0.0` when the surface is flat |

**Assertion the builder must run:** `S2_tau >= S2_tau_min - tol` pathwise, for every world.

---

# §2 — `WorldBuilder.py`: the refactor plan

## 2.1 What problem this solves

Today the simulation logic is spread across three modules with the seams in the wrong places:

| Module | Lines | What is wrong with the seam |
|---|---:|---|
| `params.py` | 382 | Geometry, covariate spec, outcome spec and world constants in one flat 20-field dataclass. No way to vary geometry without touching outcome parameters. |
| `population.py` | 374 | `make_population` interleaves all five stages in one 40-line function; stage boundaries invisible. |
| `coupling.py` | 322 | `draw_potential_outcomes` mixes the action-group algebra with the sampling in one 55-line function. |

The cost is concrete: a coauthor cannot answer "where does the effect enter?" without reading all
three, and the action-group concept — the thing the five worlds are *organised by* — appears
nowhere as a named object.

**Goal:** one module where the five stages of §1.1 are five functions, composed by one builder,
with the action group as a first-class primitive.

**Non-goal:** changing any number. This refactor is behaviour-preserving by construction and
§2.6 makes that testable.

## 2.2 Module layout

```
design_based_whitepaper/logic/simulation/world_builder.py     (~320 lines)
```

Five specs, one builder, eight stage functions. The specs decompose the current flat `Params`
along its natural seams:

```python
# ── specs ────────────────────────────────────────────────────────────────────

@dataclass(frozen=True)
class Geometry:
    """§1.2. The nesting. Independent of every outcome parameter."""
    n_markets: int = 15
    routes_per_market: int = 4
    flights_per_route: int = 6
    n_periods: int = 4

    @property
    def n_routes(self) -> int: ...      # 60
    @property
    def n_units(self) -> int: ...       # 360
    @property
    def n_obs(self) -> int: ...         # 1440
    def block_sizes(self) -> dict[str, int]: ...   # the §1.2 table, as data


@dataclass(frozen=True)
class CovariateSpec:
    """§1.3. What Lin adjusts on."""
    mu_x: float = 0.0
    sigma_market: float = 1.0
    sigma_route: float = 0.7
    sigma_x: float = 1.7

    @property
    def sigma_X(self) -> float: ...     # sqrt(sum of squares)
    @property
    def icc_market(self) -> float: ...
    @property
    def icc_route(self) -> float: ...
    def variance_shares(self) -> dict[str, float]:
        """For the premise plot. Must sum to 1."""


class ActionGroup(Enum):
    """§1.6. How treatment acts. Names the *contrast*; `Link` names the transform.

    Post-D3 the base map is the identity in all three groups, so every world is an
    ordinary GLM  mu_w = m(eta + w*theta).  `base()` is therefore gone — see §1.6.
    """
    TRANSLATION = "translation"    # m = identity,   mu1 = mu0 + theta
    SCALING     = "scaling"        # m = exp,        mu1 = mu0 * exp(theta)
    RATE_SHIFT  = "rate_shift"     # m = reciprocal, 1/mu1 = 1/mu0 + Delta

    @property
    def link(self) -> Link:
        """Total one-to-one map. The collapse D3 forced (§1.6)."""
        return {ActionGroup.TRANSLATION: Link.IDENTITY,
                ActionGroup.SCALING:     Link.LOG,
                ActionGroup.RATE_SHIFT:  Link.INVERSE}[self]

    def to_mean(self, beta: np.ndarray) -> np.ndarray:
        """m(beta). RATE_SHIFT asserts beta > 0 — the D3 positivity constraint."""

    def act(self, beta: np.ndarray, theta: np.ndarray) -> np.ndarray:
        """Always addition, always on eta. Only `to_mean` differs across groups."""
        return beta + theta

    @property
    def stable_contrast(self) -> str:      # "mean" | "log" | "rate"
    @property
    def theta_scale(self) -> str:          # what unit θ is in — gates plotting
    @property
    def link(self) -> Link:                # derived, for backward compatibility


@dataclass(frozen=True)
class OutcomeSpec:
    """§1.4–1.5, 1.9. The mean surface and the effect."""
    family: Family = Family.GAUSSIAN
    action: ActionGroup = ActionGroup.TRANSLATION
    b0: float = 0.0
    b2: float = 1.0
    b_quad: float = 0.0                    # Part II only; 0 in all Part I worlds
    theta: float = 0.20
    sigma_tau_market: float = 0.0          # Part I stressor; 0 by default
    sigma_eps: float = 1.0137              # Gaussian only
    dispersion: float = 2.0                # Gamma k; Exponential k=1
    zi_prob: float = 0.30                  # ZIP only, Part II


@dataclass(frozen=True)
class CouplingSpec:
    """§1.7. The one dial that moves S²_τ."""
    rho_c: float = 1.0


@dataclass(frozen=True)
class WorldSpec:
    """A complete world. The thing `WORLDS` maps keys to."""
    key: str                               # "N" | "P" | "G" | "Em" | "Ea"
    label: str
    geometry: Geometry = Geometry()
    covariate: CovariateSpec = CovariateSpec()
    outcome: OutcomeSpec = OutcomeSpec()
    coupling: CouplingSpec = CouplingSpec()
    seed: int = 42
    note: str = ""

    def with_(self, **kw) -> "WorldSpec":
        """Nested override: with_(geometry__n_markets=5, coupling__rho_c=0.0)."""
```

## 2.3 The builder

```python
class WorldBuilder:
    """Composes the five stages of §1.1. Holds no state between builds."""

    def __init__(self, spec: WorldSpec) -> None:
        self.spec = spec
        _validate(spec)             # fails fast; see §2.5

    def build(self, seed: int | None = None) -> Population:
        """Pure function of (spec, seed). The ONLY entry point."""
        rng = np.random.default_rng(self.spec.seed if seed is None else seed)

        idx   = build_index(self.spec.geometry)                        # stage 1
        x     = draw_covariate(rng, self.spec.geometry, self.spec.covariate, idx)
        eta   = linear_predictor(x, self.spec.outcome)                 # stage 3
        th_i  = draw_effects(rng, self.spec.geometry, self.spec.outcome, idx)
        mu0, mu1 = mean_surfaces(eta, th_i, self.spec.outcome.action)  # stage 5a
        out   = draw_outcomes(rng, mu0, mu1, self.spec)                # stage 5b

        pop = _assemble(self.spec, idx, x, eta, th_i, mu0, mu1, out)
        pop.attrs.update(oracle_stats(pop))
        _check_invariants(pop)      # §2.5
        return pop

    def fingerprint(self, seed: int | None = None) -> str:
        """SHA1 of the realized (y0, y1) arrays. See §2.6 — this is the
        cache-safety mechanism, not a debugging convenience."""
```

**Stage functions — all pure, all independently testable:**

| Function | Signature | RNG draws |
|---|---|---:|
| `build_index` | `(Geometry) -> Index` | 0 |
| `draw_covariate` | `(rng, Geometry, CovariateSpec, Index) -> ndarray` | 3 |
| `linear_predictor` | `(x, OutcomeSpec) -> ndarray` | 0 |
| `draw_effects` | `(rng, Geometry, OutcomeSpec, Index) -> ndarray` | 0 or 1 |
| `mean_surfaces` | `(eta, theta_i, ActionGroup) -> (mu0, mu1)` | 0 |
| `draw_latent_pair` | `(rng, n, rho_c) -> (z0, z1)` | 1 or 2 |
| `realize` | `(u, mu, OutcomeSpec, z=None) -> ndarray` | 0 |
| `oracle_stats` | `(Population) -> dict` | 0 |

`mean_surfaces` is the extraction that pays for the whole refactor:

```python
def mean_surfaces(eta, theta_i, action):
    """§1.6. Two lines, post-D3: treatment always adds on eta."""
    return action.to_mean(eta), action.to_mean(action.act(eta, theta_i))
```

Compare with today: the same logic is an `if/elif/else` on `Link` buried at line 237 of a 55-line
function that also does the sampling.

Pre-D3 this needed a third line, `beta0 = action.base(eta)`, because `RATE_SHIFT` exponentiated
first. D3 removed the special case (§1.6). Note what the two-line version asserts: **`eta` is the
base scale in every world**, so `to_mean` is the *only* place a world differs. If a future world
needs `base()` back, that is the signal it is no longer a GLM — and that its GOB will be
misspecified by construction.

## 2.4 The world catalogue

```python
WORLDS: dict[str, WorldSpec] = {
    "N":  WorldSpec("N", "Gaussian-identity",
                    outcome=OutcomeSpec(Family.GAUSSIAN, ActionGroup.TRANSLATION,
                                        b0=0.0, b2=1.0, theta=1.0, sigma_eps=1.0137),
                    note="everything exact; fixed points live here"),
    "P":  WorldSpec("P", "Poisson-log (λ̄=10)",
                    outcome=OutcomeSpec(Family.POISSON, ActionGroup.SCALING,
                                        b0=np.log(10.0), b2=0.35, theta=0.20),
                    note="canonical ⇒ GOB prediction-unbiased for free"),
    "G":  WorldSpec("G", "Gamma-log (k=2)",
                    outcome=OutcomeSpec(Family.GAMMA, ActionGroup.SCALING,
                                        b0=np.log(8.0), b2=0.35, theta=0.20,
                                        dispersion=2.0),
                    note="non-canonical ⇒ L4 loses prediction unbiasedness"),
    "Em": WorldSpec("Em", "Exponential, rate ×θ",
                    outcome=OutcomeSpec(Family.EXPONENTIAL, ActionGroup.SCALING,
                                        b0=np.log(8.0), b2=0.35, theta=0.20,
                                        dispersion=1.0),
                    note="CV = 1 exactly; heavy-tail stress"),
    "Ea": WorldSpec("Ea", "Exponential, rate +Δ",
                    outcome=OutcomeSpec(Family.EXPONENTIAL, ActionGroup.RATE_SHIFT,
                                        b0=0.125, b2=-0.0125, theta=0.03,
                                        dispersion=1.0),
                    note="Battey & Edgar §4.3 ex. 4. Rate is AFFINE (D3, §3.6.3): the only form "
                         "under which arm-wise GLMs are correct in both arms, since RATE_SHIFT "
                         "adds a constant to gamma. b0=0.125 ⇒ mu_bar=8, matching G and Em. "
                         "b2 negative so X stays positively associated with the MEAN; its "
                         "magnitude is bounded by positivity, |b2| < b0/(5*sigma_X) — see §3.6.4."),
}
```

Every non-obvious sign carries its reason in `note`. That is the point of the catalogue existing
as data rather than as five module-level constants.

## 2.5 Validation and invariants

**`_validate(spec)` — fail fast, before any RNG is touched:**

| Check | Why |
|---|---|
| `n_markets ≥ 2` and `routes_per_market ≥ 2` | else `market` and `route` collapse to the same partition and the mismatch contrast compares a thing with itself |
| `n_periods < 1000` | `route_period = route*1000 + period` would collide |
| `−1 ≤ rho_c ≤ 1` | — |
| `dispersion > 0`; `= 1.0` when `family is EXPONENTIAL` | Exponential *is* Gamma(1); a different `k` is a silent contradiction |
| `action is TRANSLATION` ⟹ `family is GAUSSIAN` | a positive-support family under an additive-mean action can produce `μ < 0` |
| `action is RATE_SHIFT` ⟹ `family in {EXPONENTIAL, GAMMA}` | the rate parameterisation is only meaningful there |
| `action is RATE_SHIFT` ⟹ `b0 > 0` and `abs(b2) < b0 / (5 * cov.sigma_X)` | **D3.** The affine rate must stay positive across the whole covariate range; `κ = 5` gives ≈ 4·10⁻⁴ expected violations in 1440 rows (§3.6.4) |
| `sigma_eps > 0` when `family is GAUSSIAN` | — |

**`_check_invariants(pop)` — after the build:**

| Invariant | Tolerance |
|---|---|
| `S2_tau >= S2_tau_min − 1e-9` | pathwise, using `u=pop.u0` |
| `mu0 > 0` and `mu1 > 0` for all non-Gaussian families | strict |
| **RATE_SHIFT only:** `gamma0.min() > 0.2 * b0` | **margin**, not just positivity — catches a near-miss before a seed change makes it a hard failure (§3.6.4) |
| `y0.flags.writeable is False` (same for `y1`, `u0`) | strict |
| `len(y0) == geometry.n_obs` | strict |
| `np.isfinite(y0).all()` | strict |

## 2.6 Tests — including the one that protects the cache

`tests/test_world_builder.py`.

| # | Test | Asserts |
|---|---|---|
| **T1** | **Golden fingerprint** | `WorldBuilder(WORLDS[k]).fingerprint()` matches a committed SHA1, for all five `k`. **This is the refactor's safety net** — see the box below. |
| **T2** | Parity with `make_population` | For all five worlds, old and new `y0`, `y1`, `mu0`, `mu1`, `x`, `eta` are bit-identical. Delete this test only after `make_population` is gone. |
| T3 | Determinism | `build(seed=7)` twice ⇒ identical arrays. |
| T4 | Seed sensitivity | `build(seed=7)` vs `build(seed=8)` ⇒ different `y0`, identical `market`/`route`/`unit`/`period`. |
| **T5** | **Zero-knob RNG neutrality** | `sigma_tau_market=0.0` consumes **no** RNG: `y0` identical to a spec built with the branch removed. Guards §1.5. |
| T6 | Comonotonic exactness | `rho_c=1.0` ⇒ `z1 is` bitwise equal to `z0`, and `S2_tau ≈ S2_tau_min`. |
| T7 | `S²_τ` monotone in `ρ_c` | `S2_tau` decreasing over `ρ_c ∈ {0, 0.25, 0.5, 0.75, 1}`, all five worlds. |
| T8 | Action-group algebra | TRANSLATION ⇒ `τ_i` constant; SCALING ⇒ `log(μ1/μ0) == θ` exactly; RATE_SHIFT ⇒ `1/μ1 − 1/μ0 == Δ` exactly. |
| T9 | Mean-matching | `mean(gamma.ppf(u, a=k, scale=μ/k))` ≈ `μ`; same for Exponential and Poisson. |
| T10 | Index layout | The period-major assertion of §1.2. |
| T11 | Geometry validation | `n_markets=1` and `routes_per_market=1` both raise. |
| T12 | Variance shares | `CovariateSpec.variance_shares()` sums to 1; `icc_market ≈ 0.228`. |

> **T1 is not a formality.** `cache_key` hashes declared parameters, not the realized population.
> If a refactor reorders RNG draws — say, moving the `ε_u` draw before `b_r` — the key is
> **unchanged** while `Y(0)` changes. Every cached parquet becomes a stale hit with no warning and
> no error, and the notebook renders numbers from a population that no longer exists.
>
> Two mitigations, both required:
> 1. **T1** commits the fingerprint so the change fails in CI rather than in a figure.
> 2. **`cache_key` must take the fingerprint as an input**, so a genuine population change
>    produces a new key instead of a silent collision. One line at the call site; do it in the
>    same commit as the builder.

## 2.7 Migration — five steps, each independently revertible

1. **Add `world_builder.py`.** New file, nothing imports it yet. Land T1/T3–T12 green.
2. **Add T2 (parity).** Both paths run; assert bit-identical. This is the commit where a mistake
   surfaces, so keep it small and do not bundle it with anything else.
3. **Reduce `make_population` to a shim** delegating to `WorldBuilder`. Parts II and III keep
   working through it unchanged.
   ```python
   def make_population(params: Params, seed: int | None = None) -> Population:
       """Deprecated. Delegates to WorldBuilder; kept for Parts II/III."""
       return WorldBuilder(_params_to_spec(params)).build(seed)
   ```
4. **Wire the fingerprint into `cache_key`** (§2.6). Invalidate the cache once, deliberately,
   with a note in the commit message.
5. **Point Part I at `WORLDS`.** Part I imports `world_builder` only. `params.py` keeps `Params`
   and the `WORLD_*` constants for Parts II/III; do not delete them.

**Do not** delete `coupling.py`. `inverse_marginal_cdf`, `draw_latent_pair` and
`comonotonic_tau_variance` are good pure functions — the builder imports them. What moves is the
*orchestration* (`draw_potential_outcomes`), not the mathematics.

## 2.8 What §1 gives the premise figure

`plot_worlds(pops)` from the spec's §7.6 reads exactly four things off the builder, and all four
now have a named home:

| Panel | Source |
|---|---|
| Marginal densities of `Y(0)` | `pop.y0`, grouped by `spec.key` |
| Coupling scatter at `ρ_c ∈ {0, 0.5, 1}` | `WorldSpec.with_(coupling__rho_c=…)` — three builds |
| `S_τ` vs `S_τ,min` | `pop.attrs["S_tau"]`, `pop.attrs["S2_tau_min"]` |
| Covariate variance decomposition | `CovariateSpec.variance_shares()` — no build needed |

The fourth needs no population at all, which is the tell that `CovariateSpec` was the right seam.

---

# §3 — Estimators and the ψ interface

Part I reports **one estimand**, `τ_fp`, with **three estimators**. This section fixes what each
one computes, what it emits, and — the part that drives §4 — what standard errors each one makes
*available*.

## 3.1 One representation: everything is GOB

All three estimators are the same object with a different `μ̂_w`:

$$\hat\tau \;=\; \frac1n \sum_{i=1}^{n}\left[\hat\mu_1(X_i) - \hat\mu_0(X_i)\right]$$

| Estimator | `μ̂_w(x)` | Fitted by |
|---|---|---|
| **DiM** | `ȳ_w` — a constant | OLS on `[1, W]` |
| **Lin** | `β̂_{0w} + β̂_{1w}·x_c` — arm-wise line | OLS on `[1, W, X_c, W·X_c]` |
| **GOB** | arm-wise GLM (or forest, Part II) | IRLS per arm, then impute |

This is not a presentational trick. It is why one `EstimatorFit` type serves all three, why one ψ
definition linearizes all three, and why the two collapses below are *algebraic identities* rather
than approximations.

**Imputation is over all `i`, not over the arm.** `mu0_hat` and `mu1_hat` are length-`n` arrays
holding `μ̂_0(X_i)` and `μ̂_1(X_i)` for **every** unit, including units in the other arm. A
common implementation error is to fill only the observed arm and average over `n_w`; that gives a
different estimator with a different (worse) variance.

## 3.2 The `EstimatorFit` contract

```python
@dataclass
class EstimatorFit:
    name: str
    tau_hat: float
    theta_hat: float
    mu0_hat: np.ndarray          # μ̂_0(X_i) for ALL i
    mu1_hat: np.ndarray
    psi0: np.ndarray             # influence contribution to m̄_0
    psi1: np.ndarray             # influence contribution to m̄_1
    w: np.ndarray
    y: np.ndarray
    # analytic-sandwich payload — present ONLY for OLS-representable estimators
    X: np.ndarray | None = None
    resid: np.ndarray | None = None
    leverage: np.ndarray | None = None
    coef_index: int | None = None
    meta: dict[str, Any] = field(default_factory=dict)
```

**The four optional fields are the whole of §3.8.** They are populated by `dim` and `lin` and are
`None` for `gob`. Every sandwich-family SE reads them; every one of those SEs is therefore
undefined for GOB. This is a substantive fact about the estimator, encoded in the type.

> **`theta_hat` is not a Part I output.** It is `log(m̄_1 / m̄_0)`, which presumes a positive mean
> and a meaningful log contrast. In world **N** the intercept is `b0 = 0`, so `m̄_0 ≈ 0` and
> `theta_hat` is NaN or numerically explosive; in world **Ea** the log contrast is
> `−log(1 + Δ/γ_{i0})`, which §1.6 established has no population-free meaning. Part I's registry
> must pass `target="tau_fp"` and nothing else. Enforce it with an assertion in the runner rather
> than a convention in the notebook.

## 3.3 DiM — and why HC2 is not just "a better HC0"

```python
def dim(df) -> EstimatorFit:
    X, beta, resid, lev = _ols_fit(df, ("W",), "dim", 1)
    mu0 = np.full(len(df), beta[0])
    mu1 = np.full(len(df), beta[0] + beta[1])
    return _finish("dim", y, w, mu0, mu1, X=X, resid=resid, leverage=lev, coef_index=1, ...)
```

For the regression `Y ~ 1 + W`, the leverage of unit `i` is exactly `h_i = 1/n_{W_i}`. So the HC2
weight is

$$\frac{1}{1-h_i} \;=\; \frac{1}{1 - 1/n_w} \;=\; \frac{n_w}{n_w-1}$$

— precisely the Bessel correction. Substituting into the sandwich gives

$$\widehat{V}^{\text{HC2}} \;=\; \frac{s_1^2}{n_1} + \frac{s_0^2}{n_0} \;=\; \widehat{V}^{\text{Neyman}}$$

**identically**, not asymptotically. This is Result 1: the workhorse robust SE of applied
economics *is* the design-based estimator — when the design is unit-level. Part I's entire
mismatch story is the observation that the identity dies the moment the mechanism stops being
unit-level, and §5 measures how it dies.

Because this identity is a certification benchmark, `dim` is fitted in closed form and never
through a library. Keep it that way.

## 3.4 Lin — the interaction is the point

```python
X, beta, resid, lev = _ols_fit(df, ("W", "X_c", "WX_c"), "lin", 1)
mu0 = beta[0] + beta[2] * xc
mu1 = beta[0] + beta[1] + (beta[2] + beta[3]) * xc
```

Freedman's (2008) critique targets the *un*-interacted regression `Y ~ 1 + W + X`, which can be
*worse* than DiM. The fully interacted version is asymptotically no worse than DiM, which is
Lin's (2013) result. **Do not drop `WX_c` to simplify the notebook** — it is the difference
between the estimator Part I claims to study and the one Freedman warned about.

**Centring is load-bearing twice.** Because `X_c` is centred over the pooled sample, the
coefficient on `W` equals `n⁻¹ Σ_i [μ̂_1(X_i) − μ̂_0(X_i)]` *exactly* — so Lin **is** GOB with
arm-wise OLS, which is fixed point F3. Centre on anything else and the identity breaks silently:
`beta[1]` stops being the imputation average and starts being the contrast at whatever point you
centred on. §1.3 already flagged that Part III cannot centre naively; this is why it matters.

## 3.5 GOB — which rung, in which world

`gob(df, rung, world_family, *, group_col="route", n_splits=5, seed=0)`.

A rung is a *choice of `μ̂`*, nothing more. Part I uses the **GLM rungs only** — the random-forest
rungs L5/L5C are Part II.

> **Part I must NOT drive through `rungs_by_world()`.** That function resolves `RUNG_WORLD`, which
> is Part II's pre-registration: it maps each rung to the world whose failure mode that rung
> exists to exhibit (`L4 → WORLD_GAMMA`, `L1 → WORLD_POISSON_ZIP`, …). Part I asks the opposite
> question — *given this world, what would a competent analyst fit?* — and therefore needs its own
> map. Crossing the two silently reruns Part II's ladder inside Part I.

```python
#: Part I: the working model a correctly-motivated analyst brings to each world.
PART1_RUNG: dict[str, tuple[Rung, ...]] = {
    "N":  (Rung.L0,),                        # ≡ Lin exactly (F3) — GOB adds nothing, by design
    "P":  (Rung.L0,),                        # canonical log-link Poisson ⇒ PU for free
    "G":  (Rung.L4, Rung.L4C),               # non-canonical ⇒ PU fails; the PAIR is the finding
    "Em": (Rung.L4, Rung.L4C),               # Gamma(k=1) working family; same story as G
    "Ea": (Rung.L4I, Rung.L4, Rung.L4C),     # canonical+correct vs wrong vs repaired — see §3.6
}
```

**Why `G` and `Em` carry two rungs and the others one.** L4 alone is not a result; L4-versus-L4C
is. The claim is that one line of calibration separates "variance-reduction device" from "bias",
and a single point cannot show a separation.

**Why `Ea` carries three.** Decision **D3** (§0) gives Ea a canonical, correctly specified working
model — `L4I`, the inverse-link Gamma. Ea then holds the only three-way contrast in Part I:
correct-and-canonical (`L4I`), wrong-and-uncorrected (`L4`), wrong-but-calibrated (`L4C`). The
`L4I`-vs-`L4C` gap is the measurable price of not knowing the truth. Full derivation in §3.6.6.

**Why `N` carries L0 even though it is redundant.** It is redundant *on purpose*: `L0 ≡ Lin` to
machine precision is the harness self-test. A world where the answer is known is the only place a
plumbing failure can be distinguished from a finding.

**`group_col` is a trap.** In `gob()` it selects the `GroupKFold` folds for the **forest** rungs
only. It has nothing whatsoever to do with the `clusters=` argument of `psi_se`. At the GLM rungs
Part I uses, `group_col` is entirely inert. Two different concepts, similar names, adjacent call
sites — rename the parameter to `crossfit_group_col` in the same commit that touches this file.

## 3.6 The Exponential blockers, and the inverse link (decision D3)

As shipped, GOB **cannot run in Em or Ea**. Three walls, and the third is not the one the spec
recorded.

### 3.6.1 Wall 1 — `glm_fit` rejects `EXPONENTIAL`

`glm_fit` raises `ValueError(f"glm_fit does not support family {family}")`.
`Part1_Companion_Guide.md` records this as blocker **B2** with a 3-line patch to `glm_fit`.
**Reading the IRLS code, there is a strictly better fix that touches `glm_fit` not at all.**

The Gamma-log IRLS weight is `ω = (dμ/dη)²/V(μ)`. With `V(μ) = μ²/k` this is `μ²/(μ²/k) = k` — a
**constant**. Constant weights cancel out of weighted least squares, so the fitted `β` is
identical for every `k`, and the code's `omega = np.ones(n)` is already correct for *any* Gamma,
including `k = 1`. An Exponential is Gamma(1). Therefore:

```python
def working_family(world: Family, rung: Rung) -> Family:
    spec = RUNG_SPEC[rung]
    if spec.force_family is not None:
        return spec.force_family
    if world is Family.ZIP:
        return Family.POISSON          # no ZIP working model in the ladder
    if world is Family.EXPONENTIAL:
        return Family.GAMMA            # Exponential IS Gamma(k=1); IRLS weight is flat either way
    return world
```

**One line, in the one function whose job is exactly this translation.** `working_family` already
exists to say "the family the *analyst* fits need not be the family that generated the data."
Patching `glm_fit` instead would put a distributional fact in a numerical routine and leave
`_predict`, `RUNG_ADMISSIBLE` and `validate_glm_against_statsmodels` each needing their own
Exponential branch. Note `glm_fit` never reads `dispersion` at all, which is the tell that this
was always the right seam.

### 3.6.2 Wall 2 — `RUNG_ADMISSIBLE` excludes `EXPONENTIAL`

`is_admissible` is `False` for every rung, so `check_fixed_points` silently skips Em and Ea. Add:

```python
Rung.L3:  frozenset({..., Family.EXPONENTIAL}),
Rung.L4:  frozenset({Family.GAMMA, Family.EXPONENTIAL}),
Rung.L4C: frozenset({Family.GAMMA, Family.EXPONENTIAL}),
Rung.L4I: frozenset({Family.GAMMA, Family.EXPONENTIAL}),   # new, see below
```

### 3.6.3 Wall 3 — the one the spec got wrong

**Decision D3 is that a correctly specified GOB must exist in all five worlds. The inverse-link
branch is necessary but *not sufficient*, and shipping it alone would not deliver the goal.**

Work out what each link is actually fitting in Ea. The DGP is `coupling.py` line 247:

```python
gamma0 = np.exp(eta)          # γ₀ = exp(b0 + b2·X_c)
gamma1 = gamma0 + theta_i     # γ₁ = γ₀ + Δ
mu0, mu1 = 1.0 / gamma0, 1.0 / gamma1
```

So the truth is `γ_0 = (1/8)·e^{−0.35 X_c}` and `γ_1 = γ_0 + Δ`. Now check both links, arm by arm:

| Working model | Arm 0 truth | Correct? | Arm 1 truth | Correct? |
|---|---|:--:|---|:--:|
| **log** (`log μ = β₀ + β₁x`) | `log μ_0 = log 8 + 0.35x` — linear | **✓ exact** | `log μ_1 = −log(γ_0 + Δ)` | ✗ |
| **inverse** (`1/μ = β₀ + β₁x`) | `γ_0 = (1/8)e^{−0.35x}` — exponential | ✗ | `γ_1 = γ_0 + Δ` — exponential + const | ✗ |

**Neither link is correct in both arms**, and the inverse link is correct in *neither*. Adding the
inverse-link IRLS branch to the current DGP would buy canonicity — and therefore prediction
unbiasedness for free — but not correct specification.

The obstruction is structural, not a bad parameter choice. RATE_SHIFT is **additive on `γ`**, so
arm 1's rate is arm 0's rate plus a constant. For two arm-wise single-index GLMs to be
simultaneously correct, the family of curves must be **closed under adding a constant** — and the
exponentials are not. Only an *affine* rate is:

$$\gamma_0 = b_0 + b_2 X_c \quad\Longrightarrow\quad \gamma_1 = (b_0 + \Delta) + b_2 X_c$$

Both arms linear on the canonical scale, differing only in intercept. **This is the unique fix**,
and it is a change to the world, not to the estimator.

### 3.6.4 What D3 costs: Ea's covariate signal

The reason `coupling.py` exponentiates is stated in its own docstring — "the inverse link requires
`γ > 0` and a linear predictor cannot promise it." An affine rate makes positivity a *constraint*
rather than a guarantee, and that constraint bounds `b2`.

With `σ_X = 2.093` and `b0 = 0.125` (chosen so `μ̄ = 8`, matching G and Em):

$$|b_2| \;<\; \frac{b_0}{\kappa\,\sigma_X} \;=\; \frac{0.125}{\kappa \times 2.093}$$

| Guard `κ` | max \|b2\| | `P(γ ≤ 0)` per row | Expected violations in 1440 rows |
|---:|---:|---:|---:|
| 4σ | 0.0149 | `3.2e-5` | 0.046 |
| **5σ** | **0.0119** | **2.9e-7** | **0.0004** |
| 6σ | 0.0100 | `9.9e-10` | `1.4e-6` |

**Take `b2 = −0.0125`** (κ ≈ 4.8, expected violations ≈ 0.003). Negative, so that `X` stays
*positively* associated with the **mean** — the same reasoning as the old `b2 = −0.35` (§1.9).

The cost, stated plainly:

| | G / Em (log) | Ea (affine rate) |
|---|---:|---:|
| Covariate CV on the link scale | `0.35 × 2.093` = **73 %** | `0.0125 × 2.093 / 0.125` = **21 %** |

**Ea's covariate signal is roughly a third of the other worlds'.** Consequences, and why they are
acceptable:

- Lin and GOB will beat DiM by much less in Ea than elsewhere. That is a *precision* difference,
  not a validity one, and Part I grades validity and honesty before precision (the lexicographic
  scorecard). Ea's job is the estimand-instability point of Battey & Edgar §4.3, not an estimator
  bake-off.
- The `ψ` cluster correlation `ρ_ψ` that drives §5's design-effect predictions comes from `X`'s
  **ICC**, which is a property of the covariate's variance decomposition (§1.3) and is unchanged.
  So §5's predictions keep their signed direction in Ea.
- **Positivity must be a build-time assertion, not an assumption.** `_check_invariants` already
  requires `mu0 > 0, mu1 > 0` (§2.5); add a *margin* check so a near-miss is caught before a seed
  change turns it into a hard failure:
  ```python
  if spec.outcome.action is ActionGroup.RATE_SHIFT:
      assert gamma0.min() > 0.2 * spec.outcome.b0, "Ea rate margin too thin — lower |b2|"
  ```

> **Fallback, one line.** If the weak covariate signal proves unacceptable in §5, reinstate
> `ActionGroup.base()` with `β = e^η` for `RATE_SHIFT` (and the third line of `mean_surfaces`,
> §2.3) and drop `L4I` from `PART1_RUNG["Ea"]`. Every
> other piece of D3 (the inverse-link branch, the `Link` plumbing, `L4I` itself) survives, and Ea
> falls back to "canonical but mean-misspecified" — still a stronger position than the spec's
> original B3.

### 3.6.5 The inverse-link IRLS branch

The inverse link is the **canonical** link for the Gamma family, which is the whole point. Score
equations for a canonical-link GLM with an intercept read `Σ(y_i − μ_i) = 0` — so prediction
unbiasedness holds *identically*, with no calibration. Deriving it through the IRLS quantities:

| link | `μ(η)` | `dμ/dη` | `V(μ)` | `ω = (dμ/dη)²/V` | `z = η + (y−μ)/(dμ/dη)` |
|---|---|---|---|---|---|
| identity | `η` | `1` | `1` | `1` | `y` |
| log (Poisson) | `e^η` | `μ` | `μ` | `μ` | `η + (y−μ)/μ` |
| log (Gamma) | `e^η` | `μ` | `μ²` | `1` | `η + (y−μ)/μ` |
| **inverse (Gamma)** | **`1/η`** | **`−μ²`** | **`μ²`** | **`μ²`** | **`η − (y−μ)/μ²`** |

Check the score: `Σ ω_i(z_i − η_i)x_i = Σ μ_i²·(−(y_i−μ_i)/μ_i²)x_i = −Σ(y_i−μ_i)x_i`. With an
intercept column of ones, the first equation is `Σ(y_i − μ_i) = 0`. **Prediction unbiasedness,
confirmed analytically.** Contrast the Gamma-*log* row, whose flat `ω = 1` yields `Σ(y−μ)/μ = 0`
instead — the §3.1 hinge, now visible as a one-row difference in the same table.

`glm_fit` needs a `link` argument; it currently infers the link from the family, which was fine
while every family had exactly one link and is not fine now.

```python
_ETA_MIN      = 1e-8
_MAX_HALVINGS = 30
_DEFAULT_LINK = {Family.GAUSSIAN: Link.IDENTITY, Family.POISSON: Link.LOG,
                 Family.ZIP: Link.LOG, Family.GAMMA: Link.LOG,
                 Family.EXPONENTIAL: Link.LOG}


def glm_fit(X, y, family, link=None, max_iter=60, tol=1e-11):
    link = link or _DEFAULT_LINK[family]
    n, p = X.shape
    if family is Family.GAUSSIAN and link is Link.IDENTITY:
        beta, *_ = np.linalg.lstsq(X, y, rcond=None)
        return beta

    ybar = max(float(np.mean(y)), _EPS)
    beta = np.zeros(p)
    beta[0] = 1.0 / ybar if link is Link.INVERSE else np.log(ybar)

    for _ in range(max_iter):
        if link is Link.INVERSE:
            eta   = np.maximum(X @ beta, _ETA_MIN)
            mu    = 1.0 / eta
            omega = mu ** 2                       # (dμ/dη)²/V = μ⁴/μ² — NOT flat
            z     = eta - (y - mu) / mu ** 2      # note the SIGN: dμ/dη = −μ²
        else:                                     # log link
            eta   = np.clip(X @ beta, -30.0, 30.0)
            mu    = np.maximum(np.exp(eta), _EPS)
            omega = mu if family in (Family.POISSON, Family.ZIP) else np.ones(n)
            z     = eta + (y - mu) / mu

        sw = np.sqrt(omega)
        beta_new, *_ = np.linalg.lstsq(X * sw[:, None], z * sw, rcond=None)

        # Step-halving: the inverse link has a bounded parameter space (η > 0) and
        # an unconstrained IRLS step can leave it.  Halve toward the last feasible
        # beta until it does not.  This is what R's glm() does, and without it the
        # fit diverges on perhaps 1 replication in 10³ — often enough to poison a
        # Monte-Carlo mean, rarely enough to survive a smoke test.
        if link is Link.INVERSE:
            for _ in range(_MAX_HALVINGS):
                if np.all(X @ beta_new > _ETA_MIN):
                    break
                beta_new = 0.5 * (beta_new + beta)
            else:
                raise RuntimeError("inverse-link IRLS could not keep eta > 0")

        if np.max(np.abs(beta_new - beta)) < tol:
            return beta_new
        beta = beta_new
    return beta


def _predict(X, beta, family, link=None):
    link = link or _DEFAULT_LINK[family]
    eta = X @ beta
    if link is Link.IDENTITY: return eta
    if link is Link.LOG:      return np.exp(np.clip(eta, -30.0, 30.0))
    if link is Link.INVERSE:  return 1.0 / np.maximum(eta, _ETA_MIN)
    raise ValueError(link)
```

**Two things that are easy to get wrong and expensive to debug:**

1. **The sign in `z`.** `dμ/dη = −μ²`, so the working response *subtracts*. Writing
   `z = η + (y−μ)/μ²` gives an algorithm that converges smoothly to the wrong answer — it will
   pass a smoke test and fail T3.13.
2. **Step-halving is not optional.** `η > 0` is a real constraint, unlike the log link's
   unbounded `η`. Without halving, a single bad step yields `μ < 0`, then `ω = μ²` still looks
   fine, and the fit walks off into nonsense. The `for…else` raises rather than returning a
   silently bad `β`.

### 3.6.6 The new rung, and what Ea now shows

Add one entry to `Rung` and one to `RUNG_SPEC`. `WorkingModel` gains a `force_link` field
(defaulting to `None` ⇒ the family's default link), which is the only structural change.

```python
class Rung(str, Enum):
    ...
    L4I = "L4i"    # canonical Gamma (INVERSE link) — correctly specified in Ea, PU for free

RUNG_SPEC[Rung.L4I] = WorkingModel(
    "glm", ("X_c",), calibrate=False,
    force_family=Family.GAMMA, force_link=Link.INVERSE,
    note="canonical link for Gamma ⇒ Σ(y−μ)=0 identically; correct in Ea's affine-rate DGP")
```

`PART1_RUNG["Ea"]` becomes a three-point comparison, and it is the richest cell in Part I:

| Rung | Link | Mean model | Canonical? | PU? | Design-consistent? |
|---|---|---|:--:|:--:|:--:|
| **L4I** | inverse | **correct** | **yes** | **free** | yes |
| L4 | log | wrong | no | **fails** | no |
| L4C | log | wrong | no | restored by calibration | **yes** |

Read across: **L4I vs L4C is the point of Part I's estimator section.** Both are
design-consistent, one because the model is right and one because the model was *made* prediction-
unbiased despite being wrong. The gap between their SEs is the price of not knowing the truth, and
it is now measurable rather than asserted. L4 in the middle shows what happens when you do
neither.

This also puts **Em and Ea** in a clean opposition: same family, same dispersion `k = 1`, same
geometry — differing only in link, and therefore in canonicity. Canonicity, not family, is the
axis Part I is actually varying.

## 3.7 The ψ interface

For `w ∈ {0,1}`, with `m̄_w = n⁻¹ Σ_i μ̂_w(X_i)`:

$$\psi^{(1)}_i = \frac{W_i}{\hat p}\left[Y_i - \hat\mu_1(X_i)\right] + \hat\mu_1(X_i) - \bar m_1,
\qquad
\psi^{(0)}_i = \frac{1-W_i}{1-\hat p}\left[Y_i - \hat\mu_0(X_i)\right] + \hat\mu_0(X_i) - \bar m_0$$

$$\psi^{\tau}_i = \psi^{(1)}_i - \psi^{(0)}_i$$

```python
def _influence(y, w, mu0, mu1):
    p  = np.clip(np.mean(w), _EPS, 1.0 - _EPS)
    m1, m0 = np.mean(mu1), np.mean(mu0)
    psi1 = (w / p)             * (y - mu1) + mu1 - m1
    psi0 = ((1.0 - w) / (1-p)) * (y - mu0) + mu0 - m0
    return psi0, psi1
```

**Two structural properties, both worth asserting:**

- `Σ_i ψ^τ_i` is **not** zero in general, and must not be. `Σ(μ̂_1 − m̄_1) = 0` by construction, so
  the whole of `Σψ^τ` is the residual term — which is exactly the randomness the SE is meant to
  price.
- ψ is a *linearization*, so `n⁻¹Σψ^τ_i ≠ τ̂ − τ_fp` exactly. It is first-order equivalent. Any
  test comparing them must use a tolerance scaled to the second-order term, not `1e-8`.

> **`p̂` is a scalar, and under W3 the true propensity is not.** `_influence` uses the *realized*
> pooled proportion `mean(w)`. Under **W1/W2/W4** the design propensity is constant across units
> and this is the standard (variance-reducing) estimated-propensity substitution. Under **W3
> CLUSTER_PARTIAL** the true propensity is route-specific, `p_r ~ Unif(p ± 0.25)`, so a single
> pooled `p̂` is not the design's propensity for any unit.
>
> Whether this biases the ψ-based SE is **an open question I cannot settle by reading the code**,
> and it matters more than it looks: W3 is the centrepiece mechanism, and a defect here would
> contaminate the *matched* cell of the §5 matrix — the cell the certification claim rests on. It
> must be settled empirically before §5 is run. See test T3.6.
>
> The candidate fix, if the test fails, is a route-level `p̂_r` in place of the scalar. That is a
> two-line change but it alters every ψ-based number in the study, so do not make it speculatively.

## 3.8 What GOB costs: the SE availability matrix

`gob()` returns `X=None, resid=None, leverage=None, coef_index=None`. Every sandwich-family
estimator opens with

```python
if fit.X is None or fit.resid is None or fit.coef_index is None:
    raise ValueError(f"{fit.name} has no OLS representation; use psi_se instead")
```

This table is **computability only** — does the call return instead of raising. Validity is a
different question, answered per mechanism in §4.6, and the two must not be read off one grid.

| SE method | Reads | DiM | Lin | GOB | Class |
|---|---|:--:|:--:|:--:|:--:|
| `sandwich_se` HC0–HC3 | `X, resid, leverage` | ✓ | ✓ | ✗ | D1 |
| `cluster_lz_se` | `X, resid` | ✓ | ✓ | ✗ | D2 |
| `cv3_se` | `X, resid` (refits) | ✓ | ✓ | ✗ | D2 |
| `wild_cluster_bootstrap` | `X` (refits) | ✓ | ✓ | ✗ | D2 |
| **`psi_se`** | **`psi0, psi1` only** | **✓** | **✓** | **✓** | **D1 / D2** |
| `ccv_se` | a *frame* | ✓ | ✗ | ✗ | **D3** |
| `tscb_se` | a *frame* **or `stat_fn`** | ✓ | **⚠️** | **⚠️** | **D3** |
| `eq2_se` | oracle `S²` + a scalar point | ✓ | ⚠️ | ⚠️ | T |

Four readings, all of which §4 needs:

1. **The moment you leave OLS, the entire sandwich menu evaporates.** GOB has exactly one analytic
   SE. This is not a gap in the implementation — there is no hat matrix for a GLM imputation.
2. **`psi_se` is the only method that spans all three estimators**, so it is the only column of §5
   in which the estimator axis and the level axis are fully crossed. Every other method leaves
   holes in the 20-cell matrix, and holes must be rendered as "undefined", never as blank.
3. **CCV takes a `DataFrame`, not a fit**, and recomputes a difference in means internally
   (`_dim(mask)`). It is structurally DiM-only. Registering it against Lin would silently report a
   DiM number under a Lin label.
4. **`eq2_se` is computable for anything and valid for one thing.** It takes a scalar point plus
   oracle `S²`, so nothing stops you passing a Lin or GOB estimate — but the variance formula is
   Neyman's for the difference in means. The ⚠️ is the gap between "runs" and "means something".

> **This table is canonical.** It is the only SE × estimator grid in the document. §4.5 explains
> the two cells that carry ⚠️ and the bug behind them; §4.6 gives the orthogonal SE × mechanism
> grid. If you are about to add a third table of this shape, edit this one instead — it has already
> been wrong twice (TSCB's ✗, and CCV/TSCB mislabelled class D2), and both errors survived because
> the facts lived in two places.

## 3.9 `psi_se`: D1 and D2 are one line apart

```python
if clusters is None:
    v = np.sum(psi ** 2) / n**2                                    # D1
else:
    sums = np.array([psi[c == g].sum() for g in uniq])
    v = np.sum(sums ** 2) / n**2                                   # D2
    corr = G / max(G - 1, 1)                                       # small-G patch
```

$$\widehat V^{D1} = \frac{1}{n^2}\sum_i \psi_i^2, \qquad
  \widehat V^{D2} = \frac{1}{n^2}\sum_g \Big(\sum_{i\in g}\psi_i\Big)^2$$

Sum within clusters before squaring, or don't. That is the entire distinction between
under-pricing and correctly pricing a clustered design, and writing it as one branch is what makes
§5's twenty cells a single loop over `clusters=`.

Two cautions:

- **The `G/(G−1)` factor is a small-sample patch, not a design argument.** It is why §6 exists: it
  is doing real work at `G = 6` and it is not enough.
- **The list comprehension `[psi[c == g].sum() for g in uniq]` is O(G·n).** At `G = 1440` (the
  `row` level) that is 1440 full-array scans per replication. Replace with
  `np.bincount(inverse, weights=psi)` — same numbers, one pass. §5 runs this 20 × 5 × R times; it
  is the hot loop of Part I.

## 3.10 Fixed points

Four identities. They are algebra, so any deviation is a bug and nothing else. **Run them before
any simulation**, so a broken implementation cannot masquerade as a finding.

| # | Identity | Holds in | Tol | Status |
|---|---|---|---|---|
| **F1** | `gob(L3).tau_hat == dim().tau_hat` | all worlds | `1e-8` | in `check_fixed_points` |
| **F2** | `gob(L3).psi_tau == dim().psi_tau` | all worlds | `1e-8` | reported, **not asserted** |
| **F3** | `gob(L0).tau_hat == lin().tau_hat` | Gaussian only | `1e-8` | in `check_fixed_points` |
| **F4** | `sandwich_se(dim,"HC2").se == √(s₁²/n₁ + s₀²/n₀)` | all worlds, **all mechanisms** | `1e-10` | **missing — add** |

§4.8 adds six more (**R1–R6**), all of the same kind and all free to run. F4 **is** R1; R2–R6 cover
`psi_se` vs HC2, `LZ[row] ≡ HC1`, `CCV ≡ LZ` under W2, and the Eq2/oracle benchmark. Assert them in
the same function (change **C13**).

**F2 is stronger than F1 and is currently computed but never checked.** `check_fixed_points`
stores `L3_psi_vs_DiM_psi` and no `_ok` flag beside it. F1 says the two point estimates agree; F2
says the two *influence functions* agree, which implies every ψ-based SE agrees too. Since Part I
grades SEs and not points, F2 is the identity that actually protects the study. Promote it to an
assertion.

**F4 is the certification benchmark of §3.3 and is not tested anywhere.** Add it; it is four
lines.

```python
def check_fixed_points_part1(df, world_family, tol=1e-8) -> dict:
    out = check_fixed_points(df, world_family, tol)
    out["L3_psi_vs_DiM_psi_ok"] = bool(out["L3_psi_vs_DiM_psi"] < tol)          # F2
    d = dim(df)
    y, w = d.y, d.w
    neyman = y[w == 1].var(ddof=1) / (w == 1).sum() + y[w == 0].var(ddof=1) / (w == 0).sum()
    hc2 = sandwich_se(d, "HC2").se
    out["HC2_vs_Neyman"] = abs(hc2 - np.sqrt(neyman))                            # F4
    out["HC2_vs_Neyman_ok"] = bool(out["HC2_vs_Neyman"] < 1e-10)
    return out
```

> **Correction to an earlier draft: do NOT gate F4 on the mechanism.** A previous version of this
> box said "F4 holds under W1 only" and told you to gate the assertion on `Mechanism.SIMPLE`. That
> is wrong, and gating it would have silently disabled the check in three of the four mechanisms.
>
> F4 is **pure algebra about the design matrix**. In `Y ~ 1 + W` the leverage of row `i` is
> `h_i = 1/n_{W_i}` whatever the vector `W` happens to be, so `1/(1−h_i) = n_w/(n_w−1)` and the
> sandwich collapses to `s₁²/n₁ + s₀²/n₀` for **any** assignment, from any mechanism. It is R1 in
> §4.8 and it is listed there as holding "always" for exactly this reason.
>
> What *is* mechanism-dependent is the **interpretation**: that this quantity is the right variance.
> Under W1 it is the feasible Neyman variance (conservative by `S²_τ/N`); under W2/W3/W4 it
> under-prices. That is §5's finding, and it is a statement about validity, not about the identity.
>
> The identity that genuinely needs the W1 gate is **R6** — `eq2_se(oracle)` equals the Monte-Carlo
> oracle SD only under complete randomization at `n/N = 1`. Gate that one; leave F4 ungated.
>
> The general lesson, worth one line in the notebook: **an algebraic identity and a validity claim
> can share a formula and must never share a test.** Conflating them either weakens the algebra
> check or turns an expected mispricing into a spurious failure.

## 3.11 Refactor: what to change, and what to leave alone

**Recommendation: do not fork `estimators.py`.** It is already factored the way §3.1 describes —
one representation, one fit type, rungs as data. Unlike `population.py`, its seams are in the
right places. A Part I-specific rewrite would duplicate 800 lines to change five.

Nine surgical changes, in dependency order. C7–C9 are decision **D3** (§0). §4.11 adds **C10–C14**
(the TSCB centring bug, the availability predicates, `rho_psi`, the R2–R5 assertions, and the B6
comment); they are independent of C1–C9 and can land in either order, with one exception: **C13
extends the function C4 creates**, so C4 lands first.

| # | Change | File | Lines | Unblocks |
|---|---|---|---:|---|
| **C1** | `working_family`: `EXPONENTIAL → GAMMA` | `estimators.py` | 2 | GOB in Em, Ea |
| **C2** | `RUNG_ADMISSIBLE`: add `EXPONENTIAL` to L3/L4/L4C/L4I | `estimators.py` | 4 | `check_fixed_points` stops skipping Em/Ea |
| **C3** | Add `PART1_RUNG` (§3.5) | new `part1.py` | 8 | world → rung, decoupled from `RUNG_WORLD` |
| **C4** | `check_fixed_points_part1` — assert F2, add F4 (**ungated**, see §3.10) | `estimators.py` | 10 | the harness self-test |
| **C5** | `psi_se`: `bincount` instead of the O(G·n) comprehension | `variance.py` | 4 | §5's hot loop |
| **C6** | Rename `gob(group_col=)` → `crossfit_group_col=` | `estimators.py` | 3 | the §3.5 trap |
| **C7** | `glm_fit(link=)` + inverse-link IRLS + step-halving; `_predict(link=)` | `estimators.py` | ~30 | canonical Gamma fit |
| **C8** | `Rung.L4I`; `WorkingModel.force_link`; `RUNG_SPEC[L4I]` | `params.py`, `estimators.py` | 6 | the L4I working model |
| **C9** | **Ea's rate → affine**; new `b0`/`b2`; positivity validator; drop `ActionGroup.base()` (§1.6) | `coupling.py`, `params.py` | ~10 | a *correct* GOB in Ea |

**Three different risk profiles here — do not batch them.**

- **C5 is a pure refactor.** Assert bit-identical output on a fixture before and after.
- **C1, C2, C7, C8 are additive.** They make previously-raising calls return values. Nothing
  regresses, but they *add* rows to every Em/Ea sweep. Land before any cached Part I result exists.
- **C9 changes the population.** Ea's `y0`, `y1`, `mu0`, `mu1` all move. This is the one change in
  the whole plan that invalidates a golden fingerprint on purpose: **T1 will fail for Ea and that
  failure is correct.** Re-commit Ea's fingerprint in the same commit, with the reason in the
  message, and do not touch the other four worlds' fingerprints — if they move, something else
  broke.

**C9 depends on C7 and C8**; landing it first leaves Ea with an affine rate and no model that can
fit it, which is worse than either endpoint. Order matters.

**Leave alone:** `gob_transport` (Part III), `RUNG_WORLD` / `rungs_by_world` (Part II),
`_fit_rf_crossfit` (Part II), `validate_glm_against_statsmodels` (run once, out of the hot loop).
Part I imports none of them.

## 3.12 Tests

`tests/test_estimators_part1.py`.

| # | Test | Asserts |
|---|---|---|
| T3.1 | F1 — `L3 ≡ DiM` in `τ̂` | all five worlds, `< 1e-8` |
| **T3.2** | **F2 — `L3 ≡ DiM` in `ψ_τ`** | all five worlds, `< 1e-8`. Currently unasserted. |
| T3.3 | F3 — `L0 ≡ Lin` | world N, `< 1e-8` |
| **T3.4** | **F4 — HC2 ≡ feasible Neyman** | world N under **W1 only**, `< 1e-10` |
| T3.5 | Imputation is full-length | `len(mu0_hat) == len(mu1_hat) == n`, no NaN, in all worlds |
| **T3.6** | **ψ under W3** | `psi_se(dim, clusters=route)` calibration ratio ∈ [0.9, 1.1] vs oracle SD over ≥2000 reps. **Settles §3.7.** Failure ⇒ route-level `p̂_r`. |
| T3.7 | Prediction unbiasedness, measured | `prediction_bias_gap ≈ 0` at L0 in P (canonical); **≠ 0** at L4 in G; `≈ 0` at L4C in G. The middle row is the finding — assert the *inequality*. |
| T3.8 | GOB SE availability | `sandwich_se`/`cluster_lz_se`/`cv3_se` each raise `ValueError` on a `gob` fit; `psi_se` does not. |
| T3.9 | C1 regression | `gob(df, L4, Family.EXPONENTIAL)` returns a finite `τ̂` in Em and Ea. |
| T3.10 | Ea design-consistency of L4C | over ≥2000 reps in Ea, `mean(τ̂_{L4C}) − τ_fp` within `0.10 × oracle_SD` despite the wrong link. |
| T3.11 | C5 refactor parity | `bincount` and comprehension paths bit-identical on a fixture. |
| T3.12 | `theta_hat` is not consumed | grep-style guard: no Part I registry spec has `target != "tau_fp"`. |

**D3 adds five more (§3.6). These are the ones that catch the sign error and the divergence.**

| # | Test | Asserts |
|---|---|---|
| **T3.13** | **Inverse-link IRLS is correct** | On synthetic data generated from `1/μ = β₀ + β₁x`, `glm_fit(..., link=INVERSE)` recovers `(β₀, β₁)` to `< 1e-6`. **This is the test that catches the `z` sign error** — the wrong sign converges smoothly to a wrong answer and passes everything else. |
| **T3.14** | **Canonicity ⇒ prediction unbiasedness** | `gob(df, L4I, …).prediction_bias == (0, 0)` to `< 1e-9` in Ea, **uncalibrated**. The analytic claim of §3.6.5, measured. Contrast `L4` in the same world, which must be non-zero. |
| **T3.15** | Step-halving never yields `η ≤ 0` | Over ≥1000 Ea replications, no `RuntimeError` and `min(X @ beta) > 0` in every fit. Without halving this fails at roughly 1-in-10³ — run enough reps to see it. |
| **T3.16** | Ea's affine rate stays positive with margin | `gamma0.min() > 0.2 · b0` over 200 seeds. Guards the §3.6.4 constraint against a seed change. |
| **T3.17** | L4I beats L4C on precision, ties on validity | In Ea over ≥2000 reps: both `\|bias\|/oracle_SD < 0.10` (validity, tied) **and** `SD(τ̂_{L4I}) ≤ SD(τ̂_{L4C})` (precision, L4I wins). **This is the §3.6.6 claim** — knowing the truth buys precision, not validity. |

**T3.6, T3.10, T3.15 and T3.17 are Monte-Carlo tests, not unit tests.** They need thousands of
replications and belong in a slow suite the notebook runs once, not in CI. Mark them
`@pytest.mark.slow` with a fixed seed, or they will flake and be disabled. §4.12 adds **T4.1–T4.10**
on the same split: T4.8 joins the slow suite, the other nine are algebra on a single fixture and
belong in CI.

**T3.17 could legitimately fail**, and that would be a finding rather than a bug. Ea's covariate
signal is weak by construction (§3.6.4), so `L4I`'s precision edge over `L4C` may be inside
Monte-Carlo noise. If it is, report the confidence interval on the SD ratio rather than a pass/fail
— "no detectable difference at 21 % covariate CV" is an honest and interesting result. Do not tune
`b2` upward to manufacture a win; positivity binds it.

---

# §4 — Standard errors: the menu, the mechanisms, and what is actually computable

§3 established that every estimator is a `τ̂` plus a `ψ`. §4 establishes what you are allowed to
do with them. It consumes `psi_se` and the availability matrix of §3.8, and it produces the
feasibility predicates that §5 turns into a 20-cell matrix without branching.

## 4.0 Three predicates, kept apart

Most confusion about clustered standard errors comes from collapsing three different questions
into one word, "can". Part I keeps them separate, and the registry carries all three:

| Predicate | Question | Depends on | Failure looks like |
|---|---|---|---|
| **computable** | Does the call return instead of raising? | the **estimator** — what structure it exposes | `ValueError: gob has no OLS representation` |
| **defined** | Does it return a finite number instead of `nan`? | the **data pattern** — within-cluster variation, `G` | `nan`, or an interval covering the whole support |
| **valid** | Does it price the randomness the mechanism contains? | the **mechanism × level** pair | a number that looks fine and is wrong |

The three are independent. A method can be computable, defined, and invalid — that is the entire
subject of §5, and it is the only one of the three that a reader can't detect by looking at the
output. Render `computable=False` and `defined=False` cells as **"undefined"**, never as blank and
never as a number.

```python
class Availability(str, Enum):
    OK          = "ok"            # computable, defined, valid at this (mech, level)
    MISPRICED   = "mispriced"     # computable and defined, wrong class — §5's subject
    UNDEFINED   = "undefined"     # returns nan, or resolution floor not met
    UNAVAILABLE = "unavailable"   # raises — the estimator lacks the structure
```

## 4.1 The four mechanisms, exactly as coded

Assignment is the **only** source of randomness once the population is frozen: `W` is redrawn
against fixed `Y(0), Y(1)`. Read this table against `assignment.py::assign` — every column is a
literal property of that function, not a summary of intent.

| | Mechanism | Randomization primitive | Independent blocks | Block size | `n₁` |
|---|---|---|---:|---:|---|
| **W1** | `SIMPLE` | one complete randomization over 1440 rows | 1440 rows (see caveat) | 1 | **fixed** 720 |
| **W2** | `CLUSTER_FULL` | one complete randomization over 60 routes | 60 routes | 24 | **fixed** 720 |
| **W3** | `CLUSTER_PARTIAL` | per route: a split indicator, a propensity `p_r`, then either a within-route complete randomization or one coin | 60 routes | 24 | **random**, sd ≈ 66 |
| **W4** | `SWITCHBACK` | one independent Bernoulli(½) coin per `(route, period)` | 240 route-periods | 6 | **random**, sd ≈ 46 |

Five properties that the code has and the prose usually doesn't:

**(a) W1's rows are exchangeable, not independent.** `_complete` fixes `Σ W = 720`, which induces
`cov(W_i, W_j) = −p(1−p)/(n−1)` for `i ≠ j`. "Independent block = row" in the table means *the
assignment flips at row level*, not *the rows are independent*. The negative dependence is exactly
what the `−S²_τ/N` term of the Neyman variance accounts for, which is why HC2 — which ignores it —
is conservative rather than wrong (§3.3, and the closed form in the companion §5.3).

**(b) W2 and W4 are the same degeneracy at different levels.** Both assign whole blocks. `route`
under W2 and `route_period` under W4 have **no within-block treatment variation**, which is what
makes TSCB undefined there (§4.4.9). W4 is the one that gets missed, because a switchback *looks*
finer-grained than a cluster design while being structurally identical to one.

**(c) W4 is Bernoulli; W1 and W2 are complete.** `int(rng.random() < spec.p_treat)` per block, so
the number of treated blocks is `Binomial(240, ½)`, not exactly 120. W3's wholesale routes are
Bernoulli too. This is the source of (d).

**(d) `n₁` is fixed under W1/W2 and random under W3/W4, and that decides whether the DiM is
exactly unbiased.** Under W1 and W2 every row has `P(W_i = 1) = ½` and `n₁` is a constant, so
`E[ȳ₁] = N⁻¹ΣY_i(1)` **exactly** — the DiM is unbiased, full stop. Under W3 and W4, `n₁` is random
and `τ̂` becomes a Hájek ratio, which carries the ordinary `O(1/G)` ratio bias: `G = 60` under W3,
`G = 240` under W4. So the harness should see measurable `bias_std` under W3, roughly a quarter of
it under W4, and **exactly zero** under W1 and W2 up to Monte-Carlo error. That is a sharper
pre-registration than "the bias is small", and it is a free correctness check on the harness: a
non-zero `bias_std` under W1 or W2 is a bug, not a finding.

**(e) W3's clip is inert at the defaults.** `p_r ~ Unif(0.25, 0.75)` clipped to `[0.05, 0.95]`
never binds. Do not remove the clip — it binds the moment someone sets `prob_spread > 0.45` — but
do not describe it as part of the design either. It is a guard, and the notebook should say so or
a reader will hunt for its effect.

> **W3 is the centrepiece because the conventional defaults fail in both directions at once.**
> HC2 under-prices the cluster component that the wholesale routes create; Liang–Zeger at `market`
> over-prices it. There is no default that is right, which is why the section exists.

## 4.2 The taxonomy: classify by the randomness priced

Not by software, not by name. Colour in every figure encodes this and nothing else.

| Class | Prices | Needs to know | Methods in Part I |
|---|---|---|---|
| **S** | superpopulation draw of the units | that units are iid | *(reference only — see below)* |
| **D1** | unit-level assignment flips | nothing beyond the fit | `sandwich_se` HC0–HC3, `psi_se(clusters=None)` |
| **D2** | cluster-level assignment flips | a **level** | `cluster_lz_se`, `cv3_se`, `wild_cluster_bootstrap`, `psi_se(clusters=…)` |
| **D3** | the mechanism itself, by simulating it | the **mechanism** | `ccv_se`, `tscb_se` |
| **T** | assignment **and** selection | `N`, the population selected from | `eq2_se` |

**Why S is reference-only, and it is not the reason you'd guess.** S is excluded not because it is
unavailable but because at `n/N = 1` it is **numerically identical to D1** for the DiM: the iid
variance estimate `s²₁/n₁ + s²₀/n₀` is the same arithmetic as HC2 (§4.8, R1). The two differ only
in what they claim — S claims a superpopulation the units were drawn from, D1 claims the assignment
was flipped. Part I has no superpopulation, so the S reading is unwarranted while the D1 reading is
exact. **Reporting the same number under the S label would be a warrant error that no diagnostic
could catch**, which is precisely the kind of error this taxonomy exists to make visible. Show it
once, in §4, as an identity; never register it as a row.

**FRT stays excluded (decision D1, §0).** It prices the mechanism by re-running it and inverting a
test, so it returns a p-value and an interval — never a standard error, so no `E[SÊ]/SD` ratio and
no cell in the calibration column that is the point of §5. `frt` remains in `variance.py`; it is
simply not registered. Do not delete it.

## 4.3 ψ: the common currency, and the one place it is approximate

Everything in D1 and D2 reduces to `ψ`. From `estimators.py::_influence`:

$$\psi^1_i = \frac{W_i}{\hat p}\big(y_i - \hat\mu_{1i}\big) + \hat\mu_{1i} - \bar m_1,
\qquad
\psi^0_i = \frac{1-W_i}{1-\hat p}\big(y_i - \hat\mu_{0i}\big) + \hat\mu_{0i} - \bar m_0,
\qquad \psi^\tau = \psi^1 - \psi^0$$

with `m̄_w = n⁻¹Σ μ̂_{wi}` and — the detail that matters —

```python
p = float(np.mean(w))          # a SCALAR, pooled over the whole sample
```

**`p̂` is pooled, and under W3 the true propensity is route-specific.** `p_r` varies by design, so
the augmented-IPW linearization is using the wrong weight for every route. Two things are true at
once and both need saying:

- The **point estimate is unaffected** — `ψ` is a variance object; `τ̂` never reads `p̂`.
- The **variance may be**, because the `W_i/p̂` term is misweighted route by route. Whether it
  matters is an empirical question with a clean answer: `psi_se[route]` under W3 should still be
  calibrated if the effect is second-order, and visibly off if it isn't.

That is test **T3.6**, already registered. The named fix — a route-level `p̂_r` — is written down
in §3.7 and **must not be applied speculatively**. If the pooled version is calibrated, the fix
adds an untested code path to solve a problem that does not exist; if it isn't, T3.6 says so and
the fix ships with evidence.

## 4.4 The menu, one formula at a time

Nine methods. For each: the class, the estimator, what it reads, when it is defined, and what it
is valid for. Read alongside `variance.py` — the formulas below are transcriptions, not
paraphrases.

### 4.4.1 `sandwich_se` — HC0, HC1, HC2, HC3 · class D1

$$\widehat V \;=\; (X'X)^{-1}\Big(\sum_i \omega_i\, e_i^2\, x_i x_i'\Big)(X'X)^{-1},
\qquad \widehat{\mathrm{SE}} = \sqrt{\widehat V_{jj}}$$

| kind | `ω_i` |
|---|---|
| HC0 | `1` |
| HC1 | `n/(n−k)` |
| HC2 | `1/(1−h_i)` |
| HC3 | `1/(1−h_i)²` |

**Reads** `X`, `resid`, `leverage`, `coef_index`. **Raises** without them ⇒ DiM and Lin only.
**Defined** whenever `X` has full rank. **Valid** under W1 only.

The identity that makes HC2 more than a better HC0: in `Y ~ 1 + W` the leverage of row `i` is
`h_i = 1/n_{W_i}`, so `1/(1−h_i) = n_w/(n_w−1)` is exactly Bessel's correction and

$$\widehat V^{\text{HC2}}_{\text{DiM}} \;=\; \frac{s_1^2}{n_1} + \frac{s_0^2}{n_0}$$

**identically** — the feasible Neyman variance. This is Result 1, it holds as algebra for any data,
and it is why F4 asserts it to `1e-10` rather than testing it statistically. It stops holding the
moment the mechanism stops being unit-level, and *that* is the paper's point.

### 4.4.2 `psi_se(clusters=None)` — class D1

$$\widehat V^{D1} = \frac{1}{n^2}\sum_i \big(\psi^\tau_i\big)^2$$

**Reads** `ψ` only ⇒ **all three estimators**. **Always defined.** **Valid** under W1 only.
No small-sample correction is applied in this branch (`corr = 1.0` unconditionally) — an asymmetry
with the D2 branch that is deliberate and load-bearing for R3 in §4.8.

### 4.4.3 `cluster_lz_se` — Liang–Zeger · class D2

$$\widehat V \;=\; c\,(X'X)^{-1}\Big(\sum_g X_g' e_g e_g' X_g\Big)(X'X)^{-1},
\qquad c \;=\; \frac{G}{G-1}\cdot\frac{n-1}{n-k}$$

**Reads** `X`, `resid`, `coef_index` ⇒ DiM and Lin. **Defined** for `G ≥ 2`. **Valid** at the
matched level under W2 and W4; **conservative** under W3 by exactly the `Σ_g E[C_g]²` term that
CCV subtracts (§4.4.7); **over-prices** at any coarser level.

### 4.4.4 `psi_se(clusters=L)` — class D2

$$\widehat V^{D2} \;=\; \frac{G}{G-1}\cdot\frac{1}{n^2}\sum_g\Big(\sum_{i\in g}\psi^\tau_i\Big)^2$$

**Reads** `ψ` and a level ⇒ **all three estimators**. **Always defined.** This is the **spine of
Part I**: the only cell of the menu that is filled for every (estimator, mechanism, level) triple,
and therefore the only one in which the three estimators can be compared on equal terms. Every
other method leaves holes in the 20-cell matrix.

### 4.4.5 `cv3_se` — cluster jackknife · class D2

$$\hat\beta_{(g)} = \big(X'X - X_g'X_g\big)^{-1}\big(X'y - X_g'y_g\big),
\qquad
\widehat V = \frac{G-1}{G}\sum_g \big(\hat\beta_{(g)} - \bar\beta\big)\big(\hat\beta_{(g)} - \bar\beta\big)'$$

**Reads** `X`, `y`, `coef_index` ⇒ DiM and Lin. **Defined** for `G ≥ 2`; falls back to `pinv` when
deleting a cluster loses rank. Uses a **`t_{G−1}` critical value**, not `1.96` — that is the whole
point of the method at small `G`, and any comparison that silently swaps in `z` has destroyed the
thing being measured. **Valid** wherever LZ is, with better small-`G` coverage.

### 4.4.6 `wild_cluster_bootstrap` — WCR, Rademacher · class D2

One weight per cluster, `v_g ∈ {−1, +1}`, applied to every residual in that cluster:

$$y^*_i = x_i'\tilde\beta + v_{g(i)}\,\tilde e_i$$

with `restricted=True` imposing `H₀` before taking residuals (the WCR variant, better behaved at
small `G`). The interval inverts the bootstrap distribution of the studentized statistic,

$$\mathrm{CI} = \big[\hat\beta_j - q^*_{1-\alpha/2}\,\widehat{\mathrm{SE}}_u,\;\;
                     \hat\beta_j - q^*_{\alpha/2}\,\widehat{\mathrm{SE}}_u\big],$$

and the reported `se` is the implied `width/(2z)` so the row is commensurable with the rest of the
scorecard. **Reads** `X`, `y` ⇒ DiM and Lin.

**Defined only for `G ≥ 6`.** Rademacher weights give `2^G` distinct draws, and a two-sided 95 %
interval needs `n_distinct ≥ 2/α = 40`. At `G = 5`, `2⁵ = 32 < 40` and the interval is the whole
support — which prints as coverage 1.00 and *means* "no resolution". Raising `n_boot` cannot buy
past it. This is a `defined_for` predicate, not a footnote, and it is the left edge of §6's figure.

### 4.4.7 `ccv_se` — Causal Cluster Variance, cross-fitted · class D3

The LZ numerator over-states the truth because the within-cluster score sums have non-zero mean
under cluster-level effect heterogeneity:

$$C_g = \sum_{i\in g} U_i (W_i - \bar W), \qquad \mathbb E[C_g] = n_g \bar W(1-\bar W)(\tau_g - \tau)$$

CCV subtracts an estimate of `Σ_g E[C_g]²`. A naive plug-in `(τ̂_g − τ̂)²` is biased **upward** by
the sampling variance of the within-cluster effect, over-subtracts, and yields SEs that are too
small — a fix worse than the problem. So the square is **cross-fitted**: split within each cluster
into halves A and B and estimate it as a product of independent halves,

$$\widehat V = \frac{1}{n^2\bar W^2(1-\bar W)^2}
\left[\sum_g C_g^2 \;-\; \frac{1}{S}\sum_{s=1}^{S}\sum_g \big(n_g \bar W(1-\bar W)\big)^2
\big(\hat\tau^A_{g} - \hat\tau^A\big)\big(\hat\tau^B_{g} - \hat\tau^B\big)\right]_+$$

with `U_i = y_i − ȳ₀ − τ̂ W_i` and `S = n_splits = 5`. Truncated at zero, and `extra["truncated"]`
records when that bit. **Takes a frame, recomputes a DiM internally ⇒ DiM only.**

**Under W2, CCV degenerates to LZ exactly.** Every cluster is wholesale, so `_dim(cm & A)` returns
`None` for every cluster, every one is skipped, `bias_num = 0.0`, and what remains is the LZ
numerator. This is not a failure — it is the correct answer (there is no within-cluster
heterogeneity to correct for) and it is a **free exact self-test**: R4 in §4.8.

### 4.4.8 `tscb_se` — two-stage cluster bootstrap · class D3

*Stage 1* redraws each cluster's treated fraction from the **empirical distribution of cluster
treated fractions** — this is what makes it price the actual mechanism rather than an assumed one.
*Stage 2* resamples treated and control units within the cluster to the drawn count. `SE` is the
SD of the statistic across draws.

**Undefined when no cluster has within-cluster treatment variation** — returns `nan` with
`undefined_reason`. That is W2 at `route`, and W4 at `route_period`.

> **Partial clustering degrades it gracefully but really.** Under W3 about half the routes are
> wholesale; for those, one arm's pool is empty, stage 2 forces `n_t ∈ {0, n_g}`, and the cluster
> **can never flip** across draws. The bootstrap therefore omits exactly the cluster-level
> randomness it exists to price, and the SE comes out too small. `extra["frac_degenerate_clusters"]`
> reports the share — **predicted ≈ 0.5 under W3 at `within_fraction = 0.5`**, and ≈ 0.125 under W4
> at `route` (a route's four block-coins agree with probability `2·2⁻⁴`). Pre-register both; they
> let the notebook attribute the shortfall instead of reading it as a general failure of TSCB.

### 4.4.9 `eq2_se` — AAIW Proposition 1 · class T

$$V \;=\; \underbrace{\frac{S^2_1}{n_1} + \frac{S^2_0}{n_0}}_{\text{feasible Neyman}}
\;-\; \underbrace{\frac{n}{N}\cdot\frac{S^2_\tau}{n}}_{\text{unidentified}},
\qquad \frac{n}{N}\cdot\frac{S^2_\tau}{n} \equiv \frac{S^2_\tau}{N}$$

**Takes scalars, not a fit** — a point estimate plus oracle `S²` quantities and `N`. It is the only
method here that needs to be told what the units were selected *from*, and that extra argument
**is** the class change: a method cannot price selection without knowing the population.

`S²_τ` is unidentified at every `n/N`, so the function refuses to choose and takes it as an
argument. Two legitimate values, and they are different kinds of object:

- `s_tau_sq="oracle"` — read off the frozen population. A **benchmark**. This is F4's reference.
- `s_tau_sq=s_tau_sq_sharp_bound(s1_sq, s0_sq)` = `(S₁ − S₀)²` — the smallest value the *identified*
  marginals permit. A **procedure**, i.e. something a practitioner could actually run. Because the
  term is subtracted, plugging in the **lower** bound keeps the result an upper bound on the truth.

**Computable for any estimator** (it only needs a scalar point), but the variance formula is the
DiM's, so it is **valid for DiM only**. §3.8 marks it ✓✓✓ on the computability axis; §4.5 corrects
that to validity. **Valid under W1 only** — Neyman's variance is a complete-randomization object,
and under W2/W3/W4 it is not the truth. At `n/N = 1` under W1 it *is* the truth exactly, which is
what makes F4 the strongest check in the study.

## 4.5 Map A — SE × estimator: the two cells that carry ⚠️

**The SE × estimator grid lives in §3.8 and only there.** This section does not repeat it; it
explains the two ⚠️ cells, which are the two places where "the call returns" and "the number means
something" come apart. Both were originally recorded as ✗, and both were wrong in the same
direction — the table had read TSCB's fast path and not its general one.

**Correction 1 — TSCB is not DiM-only.** `tscb_se` has a generic branch
(`stat_fn is not None`) that rebuilds a full bootstrap frame, maintains `WX_c`, and calls an
arbitrary statistic. Its own docstring says "so an arbitrary estimator (Lin, GOB at any rung) can
be recomputed on it." An earlier ✗ for Lin and GOB was wrong on the computability axis.

While correcting that, a second error surfaced in the same two rows: `ccv_se` and `tscb_se` were
labelled class **D2**, but both return `SEClass.D3`. They price the *mechanism*, which is the whole
reason D3 exists — and since colour in every figure encodes class and nothing else (§4.2), the
mislabel would have mis-coloured the paper figure while every number in it stayed correct. §3.8 now
carries the right class.

**Correction 2 — but the generic branch centres the interval on the wrong point.** This is a real
bug, and it is why the cells above are ⚠️ rather than ✅:

```python
tau_hat = float(y[W == 1].mean() - y[W == 0].mean())   # unconditional — always the DiM
...
se = float(np.nanstd(boot, ddof=1))                    # correct for the passed stat_fn
lo, hi = normal_ci(tau_hat, se, alpha)                 # centred on the DiM regardless
```

With `stat_fn` supplied, `se` is right and `lo, hi` are centred on a DiM. For Lin the two points
are close and the bug is nearly invisible; for GOB in **Em** or **Ea** they are not, and the
interval silently moves. **Do not register TSCB for Lin or GOB until this is fixed** (C10 below);
registering it first would produce a coverage number that is wrong in a way no diagnostic in the
harness would flag.

> **§5.3.4 narrows this further, on cost rather than correctness.** The generic branch refits the
> estimator `n_boot` times, which is ~10 ms per call for Lin and ~0.4 s for a GOB IRLS — 17 minutes
> versus 11 hours across the world grid. So Part I runs TSCB for DiM at all five levels, for Lin at
> the matched level only, and **not at all for the GOB**. C10 stays a real bug and still must be
> fixed; "computable after C10" and "run in Part I" are different claims, and only the first is
> about `stat_fn`.

## 4.6 Map B — SE × mechanism: what is valid, at the matched level

`✅` valid · `⚠️` computable and defined but mispriced in a **known direction** · `∅` undefined ·
`✗` not affordable. Level held at the mechanism's matched block throughout (`row`, `route`,
`route`, `route_period`).

| SE method | Class | **W1** `SIMPLE` | **W2** `CLUSTER_FULL` | **W3** `CLUSTER_PARTIAL` | **W4** `SWITCHBACK` |
|---|---|---|---|---|---|
| HC0–HC3 | D1 | ✅ (HC2 exact) | ⚠️ under | ⚠️ under | ⚠️ under |
| `psi_se` D1 | D1 | ✅ (R2) | ⚠️ under | ⚠️ under | ⚠️ under |
| `cluster_lz_se` | D2 | ✅ (≡ HC1, **R5**) | ✅ | ⚠️ **over**, by `Σ E[C_g]²` | ✅ |
| `psi_se[matched]` | D2 | ✅ (R3) | ✅ | ✅ | ✅ |
| `cv3_se` | D2 | ✅ (≈ HC3, **R7**) | ✅ | ⚠️ over | ✅ |
| `wild_cluster_bootstrap` | D2 | ✗ cost | ✅ | ⚠️ over | ✅ |
| `ccv_se[route]` | D3 | ✅ | **≡ LZ** (R4) | ✅ **the point of D3** | ⚠️ crossed |
| `tscb_se[route]` | D3 | ≈ ✅ | **∅** | ⚠️ **under** (½ degenerate) | ⚠️ crossed |
| `eq2_se` | T | ✅ **exact** (F4) | ⚠️ | ⚠️ | ⚠️ |

Four readings worth stating in the notebook rather than leaving to the figure:

1. **The D1 row is the paper's opening move.** HC2 is exactly right under W1 and wrong under
   everything else — same code, same output format, no warning. There is no software signal
   distinguishing the ✅ from the three ⚠️.
2. **W3 is the only column where a D2 method is mispriced at its own matched level.** LZ at `route`
   is conservative under W3, and the over-payment has a name and a formula. CCV subtracting it is
   the reason class D3 exists in the taxonomy at all.
3. **TSCB and CCV disagree about W2 in opposite ways** — CCV silently becomes LZ, TSCB honestly
   returns `nan`. Both are correct behaviours; only one is legible. Report `undefined_reason`.
4. **`✗ cost` is not `∅`.** WCB at `row` (`G = 1440`) is defined and would be valid; it is omitted
   because it costs `n_boot × G` outer products per replication (§4.10). Say "not run", with the
   reason — a blank cell reads as "doesn't work". CV3 at `row` is a different case and an earlier
   version of this table got it wrong: it is `G` solves of a `k×k`, which §4.10 itself calls "fine",
   and §5.11's **R7** shows it is an exactly known function of HC3. It runs.

## 4.7 The predicates, as code

§5 must not branch. It iterates the cross product and asks these three functions.

```python
OLS_MENU   = {"HC0", "HC1", "HC2", "HC3", "LZ", "CV3", "WCB"}
FRAME_MENU = {"CCV"}                      # takes a frame, hardcodes the DiM
SCALAR_MENU = {"Eq2"}                     # takes scalars

def computable(method: str, est: Estimator) -> bool:
    if method in OLS_MENU:                return est.has_leverage
    if method in FRAME_MENU:              return est.key == "dim"
    if method == "TSCB":                  return est.key == "dim" or TSCB_STAT_FN_FIXED
    return True                           # psi_*, Eq2

def defined(method: str, level: str | None, df, spec) -> bool:
    if method == "TSCB":  return has_within_cluster_variation(df, level)
    if method == "WCB":   return n_clusters(df, level) >= 6        # 2^G >= 2/alpha
    if method in ("LZ", "CV3"):  return n_clusters(df, level) >= 2
    if method == "CCV":   return df["W"].nunique() == 2
    return True

def affordable(method: str, level: str) -> bool:
    return not (method == "WCB" and BLOCK_SIZE[level] == 1)        # G = 1440
```

`TSCB_STAT_FN_FIXED` is a module-level flag, `False` until C10 lands. Gate on a named constant
rather than commenting the row out — the reason for the gap stays in the code, and flipping one
boolean turns the rows on once the fix is tested.

**On B6.** `_has_within_cluster_variation` currently excludes `CLUSTER_FULL` and `SWITCHBACK`
outright. That is right at the *matched* level and wrong at coarser ones — a market does contain
both treated and control routes under W2. The static predicate stays for the matched level; the
runtime path already handles the rest, because `tscb_se` returns `nan` with an `undefined_reason`
and the runner records `defined=False`. **No new machinery — add a comment saying so.**

## 4.8 Six exact relations

Algebra, not statistics. Every one holds for any data, so a deviation is a bug. These extend §3.10's
F1–F4 and cost nothing to run. **§5.11 adds two more** — R7 (`CV3[row]` as a known function of HC3)
and R8 (the oracle row's ratio) — so the full list is R1–R8 and the W1 column of §5's mismatch matrix
is analytically anchored for all three of HC2, LZ and CV3.

| # | Relation | Holds | Why it earns its place |
|---|---|---|---|
| **R1** | `HC2(dim) == √(s₁²/n₁ + s₀²/n₀)` | always | = F4. Result 1. |
| **R2** | `V^{ψ,D1}(dim) == (1−1/n₁)s₁²/n₁ + (1−1/n₀)s₀²/n₀` | always | see below |
| **R3** | `psi_se(clusters=row) == psi_se(None) · √(n/(n−1))` | always | the D2 branch's only extra factor at `G = n` |
| **R4** | `ccv_se == cluster_lz_se` under **W2** | W2, same level | the bias term vanishes identically (§4.4.7) |
| **R5** | `cluster_lz_se(level=row) == sandwich_se("HC1")` | always | see below |
| **R6** | `eq2_se(oracle) == oracle MC SD` under **W1**, `n/N = 1` | W1 | = F4's companion; validates harness, oracle and Eq2 at once |

**R2, derived.** For the DiM, `μ̂_w` is the constant `ȳ_w`, so `m̄_w = ȳ_w` and the last two terms of
`ψ^w` cancel. With `p̂ = n₁/n`,

$$\widehat V^{D1} = \frac{1}{n^2}\left[\frac{1}{\hat p^2}\sum_{W=1}(y-\bar y_1)^2
+ \frac{1}{(1-\hat p)^2}\sum_{W=0}(y-\bar y_0)^2\right]
= \frac{\mathrm{SSR}_1}{n_1^2} + \frac{\mathrm{SSR}_0}{n_0^2}
= \sum_w \Big(1 - \tfrac{1}{n_w}\Big)\frac{s_w^2}{n_w}$$

So `psi_se` D1 and HC2 differ by an **exactly known** factor — at `n₁ = n₀ = 720`, a variance ratio
of `1 − 1/720` and an SE ratio of `0.99931`. This upgrades "psi ≈ HC2" from a plausibility check to
an identity, and it is the cleanest possible demonstration that `ψ` is not an approximation to the
sandwich but a reparameterization of it.

**R5, derived.** At the `row` level every cluster is a singleton, so the LZ meat
`Σ_g X_g'e_g e_g'X_g` collapses to `Σ_i e_i² x_i x_i'` — the HC0 meat — and the LZ correction
becomes `c = (n/(n−1))·((n−1)/(n−k)) = n/(n−k)`, which is exactly HC1's `ω`. **`LZ[row] ≡ HC1`.**
That anchors the leftmost column of §5's matrix analytically for LZ, just as R1 anchors it for HC2:
the "finer than the block" cells are not merely predicted to under-price, they are a known
sandwich in disguise.

## 4.9 The design-effect prediction, as machinery

§5 predicts each mispriced cell before running it. The prediction needs one number per
(world, mechanism): `ρ_ψ`, the intra-block correlation of `ψ` **at the matched level**.

$$\frac{V^{D2}(m)}{V^{\text{matched}}} \;\approx\; 1 + (m-1)\rho_\psi
\qquad\Longrightarrow\qquad
\text{ratio} \approx \sqrt{1 + (m-1)\rho_\psi}$$

with `m = BLOCK_SIZE[level] / BLOCK_SIZE[matched]` the **relative** block size — not the absolute
one. Getting that ratio wrong is the easy error: at `market` under W2 the inflation factor is
`96/24 = 4`, not `96`.

```python
def rho_psi(psi: np.ndarray, blocks: np.ndarray) -> float:
    """One-way ANOVA ICC of psi at the matched level. Estimated ONCE per
    (world, mechanism) from a pilot run, then held fixed for every prediction."""
```

Two disciplines that keep this a prediction rather than a fit:

- **Estimate `ρ_ψ` at the matched level only, from the pilot at `R = 50`**, and freeze it before the
  `R = 1000` run. Re-estimating per cell turns a falsifiable prediction into a curve fit.
- **The formula assumes positive `ρ_ψ`**, which §1.3's ICC makes true here and which is *not*
  guaranteed in general. Under W4 at `unit` — the **crossed** cell — the sign is not determined a
  priori. §5's pre-registered prediction is under-pricing, and it is genuinely falsifiable.

Plot predicted against realised. A diagonal is the strongest available evidence that the taxonomy
is the right organising principle; any off-diagonal cell is a finding rather than a bug.

## 4.10 Cost, and the one method that can't run everywhere

Per-replication cost at the `row` level, `G = 1440`:

| Method | Work | Verdict |
|---|---|---|
| `psi_se` | `G` array scans (O(G·n) as written) | **fix with `bincount`** — C5, already registered |
| `cluster_lz_se` | `G` outer products of `k×k` | fine, ~ms |
| `cv3_se` | `G` solves of `k×k` | fine |
| `wild_cluster_bootstrap` | `n_boot × G` outer products ≈ 1.4 M | **not affordable** |

So WCB is restricted to `route_period` and coarser (`G ≤ 240`). That is a budget decision, and it
must appear in the output as `"not run (cost)"` rather than as an empty cell. **No silent caps** —
a blank reads as "doesn't work", and the whole point of §5 is that the difference between "wrong"
and "unavailable" is the thing under study.

C5 is worth restating here because §4 is where it bites: `psi_se` is called for 3 estimators × 5
levels × 4 mechanisms × 5 worlds × R. At `R = 1000` that is 300 000 calls, and the `row` level ones
are each 1440 full-array scans.

## 4.11 Changes

Continues §3.11's numbering. **C10 is a bug fix and gates two table cells.**

| # | Change | File | Lines | Unblocks |
|---|---|---|---:|---|
| **C10** | `tscb_se`: centre the interval on `stat_fn(df)` when supplied, not on the DiM | `variance.py` | 4 | TSCB for Lin and GOB (§4.5) |
| **C11** | `Availability` enum + `computable` / `defined` / `affordable` (§4.7) | new `part1.py` | ~25 | §5 iterates without branching |
| **C12** | `rho_psi` + frozen pilot estimates (§4.9) | new `part1.py` | ~15 | the design-effect prediction |
| **C13** | Assert R2–R5 in `check_fixed_points_part1` (**needs C4**) | `estimators.py` | ~12 | four more exact self-tests |
| **C14** | Comment on `_has_within_cluster_variation` explaining the level-awareness split (B6) | `assignment.py` | 3 | closes B6 without code |

**Ordering.** C10–C14 are independent of C1–C9 with one exception: **C13 extends the function C4
creates**, so C4 must land first. C13 also asserts **R6**, which is the one relation in §4.8 that
*is* mechanism-gated (`Mechanism.SIMPLE` only) — see the correction box in §3.10 for why F4/R1 must
**not** be gated the same way.

**Risk profile.** C11, C12 and C14 are additive or documentation-only. C13 is additive but will
**fail loudly on first run if any of R2–R5 is violated**, which is the point. **C10 is the only one
that changes an existing output** — and only on a code path nothing currently calls, since
`stat_fn` is `None` for every registered row today. No fingerprint moves; no cached result is
invalidated. That is precisely why the bug has survived: it is unreachable from the current
registry and becomes reachable the moment §5 registers TSCB for Lin.

**C10 in full** — the two-line shape of the fix:

```python
if stat_fn is not None:
    centre = float(stat_fn(df))          # the statistic actually being bootstrapped
else:
    centre = float(y[W == 1].mean() - y[W == 0].mean())
...
lo, hi = normal_ci(centre, se, alpha)
```

Land C10 **before** registering any TSCB row for Lin or GOB, and flip `TSCB_STAT_FN_FIXED` in the
same commit. The bug is invisible for DiM (where `stat_fn is None` and the two branches coincide),
so no existing result changes and no fingerprint moves — which is exactly why it would otherwise
survive indefinitely.

## 4.12 Tests

| # | Name | Assertion |
|---|---|---|
| **T4.1** | R2 holds for DiM | `V^{ψ,D1} / V^{HC2} == (1−1/n₁)w₁ + (1−1/n₀)w₀` to `1e-12`, any world, any mechanism. |
| **T4.2** | R5: `LZ[row] ≡ HC1` | Equal to `1e-10` for DiM **and** Lin. Catches a wrong small-sample correction in either method. |
| **T4.3** | R3: row-level D2 vs D1 | Ratio `== √(1440/1439)` to `1e-12`. |
| **T4.4** | R4: CCV ≡ LZ under W2 | Equal to `1e-10`, and `extra["bias_num"] == 0.0` **exactly** — the mechanism of the identity, not just its value. |
| **T4.5** | TSCB undefined where it should be | `nan` + `undefined_reason` under W2 at `route` and W4 at `route_period`; **finite** under W2 at `market`. The third clause is the one that catches an over-eager B6 fix. |
| **T4.6** | WCB resolution floor | `defined(...) == False` for `G < 6`; at `G = 6`, `extra["resolution_floor"] == 2**-6`. |
| **T4.7** | `frac_degenerate_clusters` matches the design | ≈ `1 − within_fraction` under W3 (±0.1 over 200 reps); ≈ 0.125 under W4 at `route`. |
| **T4.8** | DiM unbiasedness split by mechanism | Over ≥2000 reps: `\|bias_std\| < 2·MCSE` under **W1 and W2**; detectably non-zero under **W3**. §4.1(d) as a test. |
| **T4.9** | C10: TSCB centres correctly | With `stat_fn` returning a constant `c`, the returned interval is centred on `c`. Fails before C10, passes after. |
| **T4.10** | Every registered cell has an `Availability` | No cell in the §5 grid is blank; `UNDEFINED` and `UNAVAILABLE` are distinguishable in the output. |

**T4.8 is a Monte-Carlo test** and belongs in the slow suite with T3.6/T3.10/T3.15/T3.17. The rest
are unit tests on a single fixture population and should run in CI in under a second — they are
algebra, and algebra that only gets checked before a paper deadline is algebra that is wrong.

---

# §5 — Registry, runner, and grading

§4 said which standard errors exist and what each one prices. §5 is the machinery that turns that
menu into a table: how a row is declared, how a cell is run, and how a verdict is reached. Three
files — `registry.py` (720 lines), `runner.py` (382), `metrics.py` (257) — plus one new module,
`part1.py`, that holds the Part I grid and nothing else.

The organising rule: **the grid is generated, never typed.** `part1_specs()` in `registry.py` is a
hand-written list of twelve rows. §5 replaces it, for Part I only, with a cross product filtered by
§4.7's three predicates. The reason is not economy — it is that a hand-written list cannot be
checked against the pre-registration, and a cross product can. A reader who wants to know whether
the plan was followed reads the axes, not sixty `Spec(...)` calls.

Five things surfaced while reading the three files against that plan. Four are defects and one is a
new exact relation:

| | Finding | Where |
|---|---|---|
| **1** | `RUNG_ADMISSIBLE[L0]` excludes `EXPONENTIAL`, so the GOB has **no admissible rung in Em or Ea** — D3's registry-side half is unimplemented | §5.3 |
| **2** | `Ctx.levels` carries only `{correct, wrong}`; the five-level cross product cannot be expressed, and there is no `row` column at all | §5.2 |
| **3** | One statically-undefined spec can **null the oracle SD for every other spec in its batch**, turning a whole estimator's rows into `undefined` | §5.5 |
| **4** | Statically-undefined specs are **dropped from the scorecard entirely**, so the table has a hole exactly where §4 promised an explicit marker | §5.4 |
| **5** | **R7**: `cv3_se[row]` is an exactly known function of HC3 — a third analytic anchor for the W1 column | §5.11 |

## 5.1 The `Spec`, and what `batch_key` buys

From `registry.py`, unmodified:

```python
@dataclass(frozen=True)
class Spec:
    name: str
    estimator: str                   # key into estimators.estimate
    se: SEFn                         # (fit, df, ctx) -> SEResult
    se_class: SEClass
    target: Target = Target.TAU_FP
    part: str = "I"
    defined_for: Callable[[Ctx], bool] = lambda ctx: True
    tags: dict[str, Any] = field(default_factory=dict)

    @property
    def batch_key(self) -> str:
        return f"{self.estimator}|{self.target.value}"
```

`estimator` is a **key, not a fit**. The runner keeps a per-replication `fits: dict[str, Any]` and
calls `estimate()` once per distinct key, so the thirty-one DiM rows in a cell all price the *same*
draw of the *same* point estimate. That is not an optimisation. The calibration ratio
`E[SÊ]/SD_oracle` is a statement about its numerator, so every SE being compared has to sit over
one denominator; two SEs divided by two independent Monte-Carlo estimates of the same SD differ by
`√2 ×` the oracle's own MCSE before either method has done anything.

`batch_key` is what makes that denominator explicit. Part I holds `target = TAU_FP` throughout, so
the cell has exactly three batches — `dim|tau_fp`, `lin|tau_fp`, `gob:<rung>|tau_fp` — and three
oracle numbers. Everything in §5.5 is about those three numbers.

**Invariant B1 (batch coherence).** Every spec sharing a `batch_key` must report an identical `est`
in every replication, bit for bit. It is free to test (`T5.6`) and it is the only check that catches
an accidental refit — for example an SE factory that calls `estimate()` internally instead of
reading the fit it was handed. `se_frt` does exactly that, which is one more reason D1 keeps it out.

## 5.2 `Ctx`, and the level problem

`Ctx` is everything a Spec needs that is not the data frame. The relevant part:

```python
def __post_init__(self):
    if not self.levels:
        self.levels = cluster_levels(self.assign_spec.mechanism)

def level(self, which: str) -> str:
    return self.levels[which]
```

and `cluster_levels` returns a **two-key dict**:

```python
SIMPLE          -> {"correct": "unit",         "wrong": "market"}
CLUSTER_FULL    -> {"correct": "route",        "wrong": "market"}
CLUSTER_PARTIAL -> {"correct": "route",        "wrong": "market"}
SWITCHBACK      -> {"correct": "route_period", "wrong": "route"}
```

Three consequences, all of which block §5's grid:

1. **Only two levels are reachable.** `se_lz("route_period")` raises `KeyError`. The 5 × 4 mismatch
   matrix cannot be expressed with the current `Ctx`.
2. **There is no `row` column.** `to_frame` produces `market, route, unit, period, X, X_c, W, WX_c,
   Y_obs`; `add_cluster_columns` adds `route_period`. Nothing produces a singleton-per-row key, so
   `LZ[row]` — which **R5** makes the analytic anchor of the W1 column — is not currently runnable.
3. **`correct` under `SIMPLE` is `unit`, not `row`.** The docstring is candid about why ("no cluster
   structure in the assignment: the matched class is D1"), and for `part1_specs`'s purpose that is a
   defensible stand-in. But it means today's `dim+LZ(correct)` under W1 is `LZ[unit]` — a *coarser*
   level, conservative — while §4.6's W1 column describes `LZ[row] ≡ HC1`. The table and the code
   are describing two different cells.

**C16 fixes all three** by populating `levels` with an identity entry for every physical level
alongside the two aliases, and by materialising `row`:

```python
LEVELS = ("row", "unit", "route_period", "route", "market")     # fine → coarse
BLOCK_SIZE = {"row": 1, "unit": 4, "route_period": 6, "route": 24, "market": 96}

MATCHED = {Mechanism.SIMPLE:          "row",
           Mechanism.CLUSTER_FULL:    "route",
           Mechanism.CLUSTER_PARTIAL: "route",
           Mechanism.SWITCHBACK:      "route_period"}

def part1_levels(mech: Mechanism) -> dict[str, str]:
    return {**{lv: lv for lv in LEVELS},
            "correct": MATCHED[mech],
            "wrong":   cluster_levels(mech)["wrong"]}
```

`Ctx.levels` is already a constructor argument that `__post_init__` only fills *when empty*, so
`part1.py` passes `part1_levels(mech)` and no existing caller changes. `cluster_levels` keeps its
current return for Parts II and III. `add_cluster_columns` gains one line,
`df["row"] = np.arange(len(df))`.

> **Do not "fix" `cluster_levels` to return `row` under `SIMPLE`.** `Ctx.group_col` reads
> `levels["correct"]` to pick the cross-fitting fold column, and maps `unit → route` on the way. A
> `correct = "row"` would fall through that map and hand CCV 1440 singleton folds. The override
> belongs in `part1.py`, where the level axis is the object of study, not in the shared default.

## 5.3 The grid, as a cross product

### 5.3.1 The estimator axis, and the rung that has to be world-dependent

Part I compares three estimators. The third is "a correctly specified GOB", and **which rung that is
depends on the world** — because the axis Part I varies is canonicity, not family:

| World | `Params` | truth link | canonical link | correct rung | canonical? |
|---|---|---|---|---|---|
| **N** | `WORLD_GAUSSIAN` | identity | identity | `L0` | ✅ |
| **P** | `WORLD_POISSON` | log | log | `L0` | ✅ |
| **G** | `WORLD_GAMMA` | log | inverse | `L4` | ❌ |
| **Em** | `WORLD_EXP_MULT` | log | inverse | `L4` | ❌ |
| **Ea** | `WORLD_EXP_ADD` | inverse | inverse | `L0` | ✅ |

Three canonical, two not. That split *is* the finding §3 sets up — prediction unbiasedness comes
free in the first three and has to be bought in the other two — and it is only visible because the
grid names the rung per world instead of hard-coding `L0`.

**Finding 1, and it is a hard blocker.** `estimators.py` currently declares

```python
RUNG_ADMISSIBLE = {
    Rung.L0:  frozenset({Family.GAUSSIAN, Family.POISSON, Family.GAMMA}),
    Rung.L4:  frozenset({Family.GAMMA}),
    ...
}
```

`Family.EXPONENTIAL` appears in neither. So `_rung_ok(L0)` is `False` in **Ea** and `_rung_ok(L4)` is
`False` in **Em**: the GOB has no admissible rung in either exponential world. Combined with §5.4's
`continue`, the consequence is not an error — it is that the GOB rows *silently do not appear* in two
of the five worlds, which is precisely the outcome D3 was taken to prevent. D3 resolved the
statistical obstruction (inverse-link IRLS, plus Ea's rate made linear in `X_c`); this is its
registry-side half and it is still open. **C15**:

```python
Rung.L0:  frozenset({GAUSSIAN, POISSON, GAMMA, EXPONENTIAL}),   # + Ea, canonical inverse
Rung.L4:  frozenset({GAMMA, EXPONENTIAL}),                      # + Em, correct log, non-canonical

CORRECT_RUNG: dict[str, Rung] = {
    "Gaussian-identity": Rung.L0, "Poisson-log (λ̄=10)": Rung.L0,
    "Gamma-log (k=2)":   Rung.L4, "Exponential, rate ×θ": Rung.L4,
    "Exponential, rate +Δ": Rung.L0,
}
```

Key `CORRECT_RUNG` on the world **label**, not on `Family`: Em and Ea are the same family and take
different rungs, so a family-keyed map cannot express the thing being varied. This is also the exact
point at which D3's change to `WORLD_EXP_ADD` (`b0 = 0.125`, `b2 = −0.0125`, rate linear rather than
log-linear) lands — and that change moves Ea's parameters, so **every cached Ea result is
invalidated**. Expected, and §5.10's fingerprint is what makes it happen rather than being hoped for.

### 5.3.2 The axes

```python
ESTIMATORS = ("dim", "lin", "gob")          # "gob" resolves per world via CORRECT_RUNG
LEVELS     = ("row", "unit", "route_period", "route", "market")
MECHANISMS = (SIMPLE, CLUSTER_FULL, CLUSTER_PARTIAL, SWITCHBACK)
WORLDS     = (N, P, G, Em, Ea)

LEVEL_FREE = ("HC1", "HC2", "HC3", "psi")                  # D1 — no level argument
LEVELLED   = ("LZ", "psi_c", "CV3", "WCB", "CCV", "TSCB")  # D2/D3 — one row per level
```

HC0 is omitted, not unavailable: it is one entry away and adds a row that HC1 already covers up to a
known scalar. HC3 is kept because **R7** needs it.

A cell is one `(world, mechanism)` pair — twenty of them — and `run_cell` is called once per cell
with the full level cross product inside it. Two distinct 20-cell objects share that number and must
not be confused:

- the **world grid**, `world × mechanism`, which is what gets run;
- the **mismatch matrix**, `level × mechanism`, which lives *inside* one world's four cells and is
  the thing §6 plots.

### 5.3.3 The generator

```python
def part1_grid(world: Params, mech: Mechanism, *,
               tscb_lin: bool = TSCB_STAT_FN_FIXED) -> list[Spec]:
    out: list[Spec] = []
    for est in ESTIMATORS:
        key = est if est != "gob" else f"gob:{CORRECT_RUNG[world.label].value}"

        # HC2 first, unconditionally — see invariant B2 in §5.5.
        for m in LEVEL_FREE:
            if not computable(m, est):
                continue
            out.append(_spec(est, key, m, level=None, world=world, mech=mech))

        for m in LEVELLED:
            for lv in LEVELS:
                if not (computable(m, est) and affordable(m, lv) and budgeted(m, est, lv, mech)):
                    continue
                out.append(_spec(est, key, m, level=lv, world=world, mech=mech))

        out.append(_oracle_spec(est, key))
    return out
```

`computable` and `affordable` are §4.7's, verbatim. `defined` is *not* called here — it depends on
the realised `df`, so it becomes the Spec's `defined_for` and is evaluated per replication by the
runner. `budgeted` is new and is discussed next.

Names are `f"{est}+{method}"` or `f"{est}+{method}[{level}]"`, which the axes make unique by
construction. Uniqueness is load-bearing: `run_cell` does
`next(s for s in specs if s.name == name)` after a `groupby("spec")`, so a duplicate name silently
grades one spec's replications under another spec's metadata. **T5.2** asserts it.

### 5.3.4 `budgeted` — the two cost caps, stated out loud

Two methods are unaffordable at part of the grid, and the arithmetic decides where:

- **WCB** is `n_boot × G` outer products. Summed over `unit, route_period, route, market`,
  `G = 675`, so `200 × 675 = 135,000` per estimator per replication — and that is before the `row`
  level's 288,000. **WCB runs at the matched level only**, which also retires it entirely under W1
  (matched `= row`, unaffordable). Its real home is §6's few-cluster sweep, where `G ≤ 60`.
- **TSCB's generic branch refits the estimator `n_boot` times.** For Lin that is 200 `lstsq` calls
  on a 1440×3 — roughly 10 ms per call, 50 ms per replication across five levels, ~17 minutes across
  the world grid. Acceptable. For the GOB it is 200 IRLS fits, ~0.4 s per call, ~11 hours across the
  world grid. **Not acceptable.** So: TSCB for DiM at all five levels (fast path, vectorised); for
  Lin at the matched level only; **not at all for the GOB in Part I.**

This revises §4.5's conclusion in one respect and confirms it in another. C10 remains a real bug and
must be fixed — but "TSCB is computable for Lin and GOB" and "TSCB is *run* for Lin and GOB" are
different claims, and only the first is about `stat_fn`. The second is arithmetic.

> **No silent caps.** Every cell dropped by `budgeted` must print as `"not run (cost)"` with the
> reason, never as a blank. §4.6's fourth reading is the rule; `budgeted` is the only place in the
> grid that can violate it, so it is the only place that has to log.

### 5.3.5 Size

Per cell, after `computable`, `affordable` and `budgeted`:

| Estimator | Level-free | LZ | psi_c | CV3 | WCB | CCV | TSCB | oracle | **Total** |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `dim` | 4 | 5 | 5 | 5 | 1 | 5 | 5 | 1 | **31** |
| `lin` | 4 | 5 | 5 | 5 | 1 | — | 1 | 1 | **22** |
| `gob` | 1 | — | 5 | — | — | — | — | 1 | **7** |
| | | | | | | | | | **60** |

Under W1 the WCB rows vanish (matched `= row`), giving 58. Twenty cells ⇒ **≈ 1,196 graded rows**
for the world grid, plus §5.9's `ρ_c` sweep. Before C10, the single Lin TSCB row is gated off: 59.

## 5.4 One replication, and the four ways a cell can be empty

`_one_replication` in `runner.py`, reduced to its Part I path (`selection is None`, so
`trial = fleet`, `mask` all-true, `frac = 1.0`):

```python
rng = np.random.default_rng([ctx_proto.seed, rep])
w   = assign(trial, assign_spec, rng)
df  = add_cluster_columns(to_frame(trial, w), trial)
ctx = dc_replace(ctx_proto, pop=trial, seed=int(ctx_proto.seed + rep))

for spec in specs:
    if not spec.defined_for(ctx):
        rows.append({..., "defined": False, "method": "undefined"});  continue
    try:
        if spec.estimator not in fits:
            fits[spec.estimator] = estimate(spec.estimator, df, ...)
        res   = spec.se(fits[spec.estimator], df, ctx)
        truth = truth_for(spec.target, trial, fleet)
        rows.append({..., "est": fit.point_for(...), "se": res.se, "defined": True})
    except Exception as exc:
        rows.append({..., "defined": True, "method": "error",
                     "error": f"{type(exc).__name__}: {exc}"})
```

Note what does **not** happen: nothing redraws `Y(0)` or `Y(1)`. They are frozen at construction and
`coupling.draw_potential_outcomes` marks them `flags.writeable = False`. The oracle SD is *defined*
as the spread over re-randomizations, so a leak of outcome noise would silently convert it into a
sampling SD and every calibration ratio in the paper would be measured against the wrong
denominator — plausible-looking and wrong. The read-only flag is the enforcement.

A cell can fail to produce a number in four distinct ways, and the current code renders three of
them identically:

| Situation | `defined_for` | row in `raw` | row in scorecard | verdict |
|---|---|---|---|---|
| **static** — TSCB under W2 at `route` | `False` | `defined=False`, `method="undefined"` | **dropped** (`continue`) | — |
| **runtime** — `tscb_se` returns `nan` + `undefined_reason` | `True` | `se=nan`, real `method` | present | `undefined` |
| **error** — the SE raised | `True` | `method="error"`, `error` string | present | `undefined` |
| **budget** — never generated | — | absent | absent | — |

**Finding 4.** The first row is the defect: `run_cell` does

```python
for name, g in raw.groupby("spec", sort=False):
    if not bool(g["defined"].iloc[0]):
        continue
```

so a statically-undefined spec leaves **no trace in the scorecard at all** — the exact blank that
§4.6's fourth reading and **T4.10** forbid. **C18** replaces the `continue` with a placeholder row
carrying `verdict="undefined"`, `availability=UNDEFINED`, and the predicate's own reason string.

**Finding 4b.** Rows two and three are also indistinguishable once graded, because
`summarize_cell` reports `n_failed` but not *why*. A method whose 1,000 replications all raised
`LinAlgError` reads in the table exactly like a method that honestly declined to answer. **C19**
carries `n_error` and the first error message into the scorecard row. Neither is expensive; both are
the difference between a finding and a mystery.

The `budget` row stays absent from `raw` by design — it is a decision, not a result — but it must
appear in the *printed* matrix as `"not run (cost)"`, which is a rendering concern for §6 and a
logging obligation for §5.3.4.

## 5.5 The oracle — and the bug that silently kills a batch

The oracle is the ruler, not a competitor. One number per batch, computed after the loop:

```python
oracles: dict[str, float] = {}
for key, g in raw.groupby("batch_key"):
    one = g.drop_duplicates("rep")
    e = one["est"].to_numpy(float) - one["truth"].to_numpy(float)
    e = e[np.isfinite(e)]
    oracles[key] = float(np.std(e, ddof=1)) if e.size > 1 else np.nan
```

`drop_duplicates("rep")` is correct in intent — every spec in a batch shares one fit, so one row per
replication suffices — and it keeps the **first** row per `rep`, which is the first *spec* in
registry order.

**Finding 3.** If that first spec is statically undefined, its `est` is `nan` for every replication.
`drop_duplicates` keeps the `nan` and discards the finite rows behind it; `e` filters to empty;
`oracles[key]` becomes `nan`. Then in `summarize_cell`,

```python
sd = float(oracle_sd) if oracle_sd is not None else sd
```

— and `nan` is not `None`, so the fallback does not fire. `sd = nan` ⇒ `bias_std = nan` ⇒
`ratio = nan` ⇒ every spec in that batch grades as `undefined`. **One undefined row silently
converts an entire estimator's cell into blanks, with no error and no warning anywhere.**

Is it live today? No — and that is the uncomfortable part. `part1_specs` happens to put
`dim+HC2` first in the DiM batch and `lin+HC2` first in the Lin batch, both unconditionally defined,
so the ordering protects the code by accident. Under the §5.3.3 generator it stays protected, because
`LEVEL_FREE` precedes `LEVELLED` and `HC1` is first. But that is an implicit invariant of a loop
order, and a cross-product refactor is exactly the change that breaks implicit invariants of loop
orders. Concretely: move `LEVELLED` above `LEVEL_FREE` and, under W2, `lin+TSCB[route]` sorts first,
`_has_within_cluster_variation` returns `False`, and every Lin row in all five worlds' W2 cells
reads `undefined`. The table would look like a finding about Lin.

**C17** — the fix is one line, and it is the highest-priority change in §5:

```python
ok  = g["defined"].astype(bool) & np.isfinite(g["est"].to_numpy(float))
one = g[ok].drop_duplicates("rep")
```

Belt and braces, because the fix and the invariant answer different questions:

> **Invariant B2 (batch anchoring).** The first spec generated for each `batch_key` must be
> unconditionally defined. C17 makes violating it harmless; **T5.3** makes violating it visible, by
> asserting `np.isfinite(oracles[k])` for every batch in every cell. Keep both — C17 stops the
> silent failure, T5.3 stops the silent *reliance on C17*.

### 5.5.1 The oracle as a registered row

Part I registers one `se_oracle(Target.TAU_FP)` row per estimator. It is not a method — tag it
`{"feasible": False}` so §6 can never plot it as one — and it does two jobs no feasible row can:

1. **It is a harness self-test.** `se_oracle` returns a `nan` placeholder that `_fill_oracle_ses`
   overwrites from `oracles[batch]`, and `summarize_cell` divides by the *same* dictionary entry. So
   `ratio ≡ 1.0` **exactly**, and any departure means the two reads have drifted apart. Free, and it
   is **R8** in §5.11.
2. **Its coverage is a pure normality test.** The interval is `est ± 1.96 × SD_true`. Bias and
   miscalibration are both removed by construction, so whatever coverage it reports is entirely the
   non-normality of the sampling distribution of `τ̂ − τ`. Every other row's coverage has to be read
   against *this* number, not against 0.95. In the skewed worlds — G, Em, Ea, and P at low `λ` — the
   gap is the difference between "this method is dishonest" and "the normal approximation is".

That second point is worth stating in the notebook before any other coverage number is shown. It is
also what §4.2 gave up when D1 excluded the FRT: an oracle row recovers most of the diagnostic value
of a permutation reference, for one Monte-Carlo SD instead of `n_perm` refits per replication.

## 5.6 Grading — the three tiers as they are actually implemented

`summarize_cell` collapses `R` replications into one row. The fields the verdict reads:

| Field | Definition | Note |
|---|---|---|
| `bias` | `mean(τ̂_r − τ_r)` | over finite rows only |
| `oracle_sd` | `SD(τ̂ − τ)`, **shared per batch** | `nan` if C17 is unfixed |
| `bias_std` | `bias / oracle_sd` | tier 1 |
| `bias_std_mcse` | `1/√R` | exactly; not estimated |
| `mean_se` | `mean(SÊ_r)` over finite | tier 2 numerator |
| `ratio` | `mean_se / oracle_sd` | tier 2 |
| `coverage` | `mean(lo ≤ τ ≤ hi)` | tier 2 |
| `coverage_mcse` | `√(p(1−p)/n_ci)` | ≈ 0.0069 at `R = 1000`, `p = 0.95` |
| `coverage_pred` | `Φ(zr − b) − Φ(−zr − b)` | §5.7 |
| `coverage_gap` | `coverage − coverage_pred` | §5.7 |
| `width` | `mean(hi − lo)` | tier 3 |

and `grade` applies them lexicographically:

```python
noise_floor = th.bias_mcse_mult * row["bias_std_mcse"]           # 2/√R
valid  = np.isfinite(b_abs) and not (b_abs >= th.bias_std and b_abs >= noise_floor)
ratio_ok = th.ratio_lo <= row["ratio"] <= th.ratio_hi            # [0.90, 1.10]
cov_ok   = row["coverage"] >= target_cov - th.coverage_mcse_mult * coverage_mcse
honest   = ratio_ok and cov_ok
```

with verdicts `undefined → invalid → under-priced → over-priced → pass`. Four properties of this
implementation are easy to misread and all four change how the output should be described:

**(a) Tier 1 is double-gated, and `R = 400` is where the gate changes hands.** A method is
disqualified only if `|b| ≥ 0.10` **and** `|b| ≥ 2/√R`. The two coincide at `R = 400`; below it the
noise floor binds and the pre-registered 0.10 is unreachable, above it the threshold binds. So the
`R = 50` pilot (§4.9) **cannot produce a tier-1 verdict at all** — `2/√50 = 0.283` — and must never
be reported as if it could. At `R = 1000` the floor is 0.063 and the threshold governs. State `R` in
every tier-1 claim.

**(b) Tier 2 is two-sided in `ratio` and one-sided in `coverage`.** `cov_ok` tests only
`coverage ≥ 0.95 − 2·MCSE`; over-coverage never fails it. Over-pricing is therefore caught *only*
through `ratio > 1.10`, which is the right design — an over-wide interval is wasteful, not
dishonest — but it means the `over-priced` verdict is entirely a statement about the ratio, and a
method with `ratio = 1.09` and `coverage = 0.97` passes cleanly. Do not describe tier 2 as
"coverage is 95 %"; describe it as "the interval is not too narrow **and** the SE is within 10 % of
the truth".

**(c) `undefined` is tested first and by a different criterion.** A row is `undefined` when *neither*
`ratio` nor `coverage` is finite — not when the SE is `nan`. A method returning `nan` SEs but finite
intervals (there are none today, but `_fill_oracle_ses` writes both) would be graded, not skipped.

**(d) Tier 3 is not a verdict — it is the sort key.** `scorecard` sorts by
`["_rank", "width"]` with `order = {invalid: 0, under-priced: 1, over-priced: 2, pass: 3,
undefined: 4}`. So within `pass`, the narrowest interval comes first, and the "winner" of a cell is
row zero of its `pass` block. There is no `tier3_*` column and there should not be: the tiers are
non-tradeable, and a *column* invites arithmetic across them.

> **`undefined` sorts last, after `pass`.** That is deliberate — the reader's eye should land on
> failures — but it means "the last rows of the table" and "the worst methods" are not the same
> thing. §6 must render `undefined` as a distinct band, not as the tail of a ranking.

## 5.7 Attribution: `coverage_pred` and the gap

For an approximately normal estimator with standardized bias `b` and calibration ratio `r`,

$$\text{coverage} \;\approx\; \Phi(zr - b) - \Phi(-zr - b), \qquad z = z_{1-\alpha/2}$$

`predicted_coverage` evaluates it. This is the cheapest thing in the harness and it does the most
work: comparing it with realised coverage **attributes every coverage failure to bias or to
miscalibration**, with no extra simulation. Three readings:

- `coverage_gap ≈ 0` — the two-parameter normal story is complete. `(b, r)` say everything, and the
  verdict is exactly what the tiers report.
- `coverage_gap < 0` — realised coverage is *worse* than `(b, r)` predict. The sampling distribution
  is skewed or heavy-tailed; the SE is fine and the **normal quantile** is wrong. This is where CV3's
  `t_{G−1}` earns its place, and where an FRT would if D1 had not excluded it.
- `coverage_gap > 0` — realised coverage is better than predicted. Almost always a discreteness
  artefact: the interval is wider than `±z·SÊ` because the method inverted a bootstrap distribution
  (WCB) rather than scaling an SE. Cross-check `extra["resolution_floor"]` before reading anything
  into it.

Anchor all three against §5.5.1's oracle row. If the oracle row itself shows `coverage = 0.93` in
world G, then `0.93` is that world's ceiling for a normal-quantile interval and a method reporting
`0.93` is perfectly calibrated, not two points short.

## 5.8 Tier 3: relative width, and the call the runner does not make

`add_relative_width` normalises `width` against the difference in means **inside each world**:

```python
add_relative_width(card, within=["world", "mechanism"], baseline="dim")
```

Normalising across worlds would measure the outcome scale rather than the method — a Gamma world's
raw widths are not commensurable with a Gaussian world's. `within` must therefore include `world`,
and for Part I it should include `mechanism` as well: the same DiM has a different true dispersion
under W1 and W2, and a ratio pooled across mechanisms silently prices in the design effect.

**`run_cell` never calls it.** The scorecard comes back with `width` and no `rel_width`, so the
notebook must add it after `run_grid` — once, on the stacked frame, never per cell (a per-cell call
with `within=["world","mechanism"]` is a no-op that divides each cell by itself). Wire it into the
Part I driver rather than the plotting code, so that the number a figure shows and the number a table
shows come from one call.

One caveat with teeth: the baseline is `dim`'s **mean width in that cell**, pooled over all of
`dim`'s rows — which includes `dim`'s badly mispriced ones. Pick the baseline row explicitly
(`dim+HC2` under W1, `dim+psi_c[matched]` elsewhere) rather than letting a mean over thirty-one rows
define the unit. `add_relative_width` does not support that today; pass a pre-filtered frame.

## 5.9 The `ρ_c` sweep (decision D2)

The direct test of the conservatism claim: `E[HC2]` over-states the true design variance by exactly
the unidentified `S²_τ/N`, so dialling the copula correlation should trace out a known curve.

**Grid.** `ρ_c ∈ {0, 0.25, 0.5, 0.75, 1}` × 5 worlds = 25 populations, × 4 mechanisms = 100 cells.
The spec list is deliberately thin — `dim+HC2`, `dim+psi_c[matched]`, `dim+oracle` — so a cell is one
`lstsq` and two array scans per replication. Keep `R = 1000`: the quantity under test is a *ratio*,
and its MCSE does not shrink because the cell is cheap. The expensive axis (the level cross product)
is not crossed with `ρ_c`.

**The closed form.** At `n/N = 1` under W1, the true Neyman variance and its feasible estimator are

$$V_{\text{true}} = \frac{S^2_1}{n_1} + \frac{S^2_0}{n_0} - \frac{S^2_\tau}{n},
\qquad
\mathbb E\big[\widehat V^{\text{HC2}}\big] = \frac{S^2_1}{n_1} + \frac{S^2_0}{n_0}
\qquad\Longrightarrow\qquad
\text{ratio}_{\text{HC2}} = \sqrt{1 + \frac{S^2_\tau/N}{V_{\text{true}}}}$$

Two separate checks, and §0 conflated them:

- **Check A — the inference claim, all five worlds under W1.** Compute the right-hand side from the
  frozen population's own `attrs["S2_1"], ["S2_0"], ["S2_tau"]` and compare with the realised
  `ratio`. This needs no analytic `S²_τ` and therefore works everywhere.
- **Check B — the builder, world N only.** Under TRANSLATION `τ_i = θ + σ_ε(z_{i1} − z_{i0})`, so
  `S²_τ = 2σ_ε²(1 − ρ_c)` in closed form: `0` at `ρ_c = 1`, `2σ_ε²` at `ρ_c = 0`. Compare with
  `attrs["S2_tau"]` to `1e-10`. This tests the copula, not the inference.

Tolerance for Check A is `3 × MCSE`, not `1e-10`. `ratio` is `E[SÊ]/SD`, and `E[√V̂] ≤ √E[V̂]` by
Jensen with a gap of order `Var(V̂)/(8V²)` — negligible at `n = 1440` but real, and asserting
machine precision on a Monte-Carlo ratio would fail for the wrong reason.

**The punchline, which is why D2 wanted all five worlds.** `ratio_HC2 ≥ 1` always, with equality iff
`S²_τ = 0`. In world **N** that is reachable: `ρ_c = 1` gives exactly constant effects and HC2
becomes exact. In **P, G, Em, Ea** it is not — the comonotone coupling leaves a strictly positive
pathwise floor `S²_τ,min` (§1.8), because two different marginals cannot have a constant difference.
So:

> **HC2's over-pricing cannot be dialled to zero outside a translation world. The floor is a
> property of the marginals, not of the coupling.** One world lets the conservatism vanish; four do
> not. Reporting only world N — the earlier plan — would have made a general fact look like a
> tunable one.

Plot `ratio_HC2` against `ρ_c`, one line per world, with each world's `√(1 + (S²_τ,min/N)/V_true)`
drawn as a horizontal floor. The N line reaches its floor at 1.0; the other four stop short of it,
and the vertical gap is the whole claim.

Report the other three mechanisms alongside without a closed-form prediction. Under W2/W3/W4 the
Neyman variance is not the truth (§4.4.9), so the curve is descriptive there — say so on the figure
rather than letting a reader infer that the closed form was checked and passed.

## 5.10 Determinism, seeds, and the cache

**Assignment.** `np.random.default_rng([seed, rep])` — a two-element seed sequence, so `[0, 1]` and
`[1, 0]` are distinct streams and cells cannot collide. Every spec in a replication sees the same
`W`, which is required (shared fit) and correct.

**Common random numbers, and what they do to comparisons.** Two cells run with the same `seed` see
the *same sequence of assignments*. That is a feature — cross-cell differences are paired, so the
MCSE of a difference is well below the MCSE of either level — but it has to be said out loud,
because the naive `√(MCSE₁² + MCSE₂²)` for a difference of coverages is then **conservative by an
unknown amount**, and the paired MCSE (the SD of the per-replication difference) is the right one.
Use the paired form whenever two cells share a seed; §6's difference plots must not use the
independent formula.

**Bootstrap seeds, and a small collision.** The SE methods get `ctx.seed = seed + rep`. With
`seed = 0` and `rep ∈ [0, 1000)`, a cell at `seed = 1` shares 999 of its 1,000 bootstrap seeds with
the `seed = 0` cell, offset by one replication. Low severity — WCB, TSCB and CCV all also depend on
the data — but it is free to remove. **C20**: `seed = int(ctx_proto.seed) * 1_000_003 + rep`.

Also note that within one replication, WCB / TSCB / CCV at all five levels share a single seed. That
is harmless (each conditions on a different cluster column) and mildly useful — the level-to-level
comparison is itself CRN-paired.

**The cache, and the hazard §1.1 named.** `cache_key` hashes only what it is handed:

```python
def cache_key(**parts): return sha1(json.dumps(parts, sort_keys=True, default=str)).hexdigest()[:16]
```

so it cannot see a reordered RNG draw, a changed `variance.py`, or D3's new Ea constants. A stale hit
is worse than any recompute, because it is invisible. **C21** adds a code fingerprint:

```python
def code_fingerprint() -> str:
    """AST digest of the simulation modules. Insensitive to comments and
    whitespace; sensitive to every change in behaviour."""
    h = hashlib.sha1()
    for m in sorted(SIM_MODULES, key=lambda m: m.__name__):
        src = Path(m.__file__).read_text()
        h.update(m.__name__.encode())
        h.update(ast.dump(ast.parse(src)).encode())
    return h.hexdigest()[:12]
```

with `SIM_MODULES = [params, population, coupling, assignment, estimators, variance, registry,
metrics, runner, part1]`. The AST form is the right trade: a comment or a reflow does not bust a
14-hour cache, but a reordered draw, a changed constant, or an edited formula does. Docstrings *do*
survive into the AST as string constants, so a docstring edit still invalidates — accept it and note
it, rather than filtering docstrings out and reintroducing the class of change that can hide.

The Part I cell key:

```python
key = cache_key(world=world.label, params=asdict(world), mechanism=mech.value,
                specs=sorted(s.name for s in specs), n_reps=R, alpha=alpha,
                n_boot=n_boot, rf_splits=rf_splits, seed=seed,
                thresholds=asdict(thresholds), code=code_fingerprint())
```

`sorted(spec names)` rather than the list: adding a spec must bust the cache, but re-ordering the
generator must not — and after C17 the order genuinely does not affect any number.

## 5.11 Two more exact relations

Extending §4.8's R1–R6. Both are algebra; a deviation is a bug, not a finding.

| # | Relation | Holds | Cost |
|---|---|---|---|
| **R7** | `cv3_se[row]` is an exactly known function of HC3 — below | always | one extra fit |
| **R8** | the oracle row's `ratio == 1.0` | always | free |

**R7, derived.** At the `row` level every cluster is a singleton, so `G = n` and Sherman–Morrison
gives the deletion in closed form:

$$d_i \;\equiv\; \hat\beta_{(i)} - \hat\beta \;=\; -(X'X)^{-1}\frac{x_i e_i}{1 - h_i},
\qquad
\sum_i d_i d_i' \;=\; (X'X)^{-1}\Big(\sum_i \frac{e_i^2}{(1-h_i)^2} x_i x_i'\Big)(X'X)^{-1}
\;=\; \widehat V^{\text{HC3}}$$

because HC3's weight is exactly `ω_i = 1/(1−h_i)²`. But `cv3_se` centres on `β̄`, not `β̂` —
`dev = B - B.mean(axis=0)` in the source — so with `d̄ = n^{-1}Σ d_i`,

$$\widehat V^{\text{CV3}}[\text{row}] \;=\; \frac{n-1}{n}\Big(\widehat V^{\text{HC3}} - n\,\bar d\,\bar d\,'\Big),
\qquad \bar d = -\frac{1}{n}(X'X)^{-1}\sum_i \frac{x_i e_i}{1-h_i}$$

Note `Σ_i x_i e_i = 0` by the normal equations but `Σ_i x_i e_i/(1−h_i) ≠ 0`, so the rank-one term
does not vanish. Two corollaries: `n d̄ d̄'` is PSD, so **`CV3[row] ≤ √((n−1)/n) · HC3` on the
diagonal** — CV3 at the finest level is slightly *smaller* than HC3, not larger; and `cv3_se` uses
`t_{n−1} = t_{1439} ≈ 1.9614` against `z = 1.9600`, a 0.07 % difference in the interval that is
worth stating so nobody hunts for it.

R7 completes the analytic anchoring of the W1 column. All three D1/D2 workhorses are now known in
closed form at the finest level: `HC2 = ` feasible Neyman (R1), `LZ[row] ≡ HC1` (R5), and
`CV3[row] = ((n−1)/n)(HC3 − n d̄d̄')` (R7). Whatever the mismatch matrix's leftmost column shows, it
is not a surprise — which is what makes the *other* columns evidence.

**R8** is §5.5.1: `ratio ≡ 1.0` for the oracle row, because `_fill_oracle_ses` and `summarize_cell`
read the same `oracles[batch_key]`. It tests the wiring, not the statistics, and it is the only check
that would catch someone "improving" the runner by recomputing the oracle in the summary loop.

## 5.12 Changes

Continues §4.11's numbering. **C17 is a live-fire bug; C15 is a blocker for two of the five worlds.**

| # | Change | File | Lines | Unblocks |
|---|---|---|---:|---|
| **C15** | `RUNG_ADMISSIBLE` gains `EXPONENTIAL` at `L0` and `L4`; add `CORRECT_RUNG` | `estimators.py` | ~8 | the GOB existing at all in **Em** and **Ea** — D3's registry half |
| **C16** | `Ctx.levels` identity map + `part1_levels`; `df["row"]` in `add_cluster_columns` | `assignment.py`, new `part1.py` | ~12 | the 5-level cross product; `LZ[row]` (R5); `CV3[row]` (R7) |
| **C17** | oracle from **defined and finite** rows only | `runner.py` | 2 | stops one undefined spec nulling a whole batch |
| **C18** | placeholder scorecard row instead of `continue` for statically-undefined specs | `runner.py` | ~6 | T4.10 — no blank cells |
| **C19** | carry `n_error` + first error message into the scorecard row | `runner.py` | ~5 | `error` distinguishable from `undefined` |
| **C20** | decorrelate the SE seed stream across cells | `runner.py` | 1 | independent bootstrap noise between cells |
| **C21** | `code_fingerprint()` (AST digest) folded into `cache_key` | `runner.py` | ~10 | stale-cache hazard of §1.1 |
| **C22** | `part1_grid()`, `budgeted()`, the axes, `CORRECT_RUNG` lookup | new `part1.py` | ~70 | §5.3 — the grid as data |

**Ordering.** C16 before C22 (the generator emits levels the `Ctx` must resolve). C15 before any run
that includes Em or Ea. C17 before C18 — C18 *increases* the number of undefined rows reaching the
groupby, so applying it first would widen the window in which C17's bug can fire. C11 (§4.11) gives
C22 its predicates and must land first. C20 and C21 both invalidate the cache: land them together,
before the first long run, not after.

**Risk profile.** C18–C21 are additive. **C16 changes an existing default** — but only by *adding*
keys, so `levels["correct"]` and `levels["wrong"]` resolve exactly as before and Parts II and III are
untouched; the `row` column is new and nothing reads it yet. **C15 changes which rows exist** in Em
and Ea, from none to some; no existing number moves, because the rows it enables were previously
absent rather than wrong. **C17 changes a computed output** wherever B2 is violated — today, nowhere,
which is why the bug is invisible and why T5.3 has to exist independently of the fix.

## 5.13 Tests

| # | Name | Assertion |
|---|---|---|
| **T5.1** | grid completeness | `len(part1_grid(w, m))` matches §5.3.5 for all 20 cells; every spec carries an `Availability`; every `budgeted`-dropped cell logged a reason. |
| **T5.2** | spec names unique | `len({s.name}) == len(specs)` in every cell. Guards the `groupby("spec")` → `next(...)` lookup. |
| **T5.3** | oracle finite per batch | `np.isfinite(oracles[k])` for every `batch_key` in every cell. **Invariant B2.** Fails today if `LEVELLED` is moved above `LEVEL_FREE`; must pass after C17 regardless of order. |
| **T5.4** | R8 — oracle row calibrated by construction | oracle row's `ratio == 1.0` to `1e-12`. |
| **T5.5** | B1 — batch coherence | all specs sharing a `batch_key` report bit-identical `est` in every replication. Catches an accidental refit inside an SE factory. |
| **T5.6** | R7 — `CV3[row]` vs HC3 | `V^{CV3} == ((n−1)/n)(V^{HC3} − n d̄d̄')` to `1e-10`, DiM **and** Lin. Include the rank-one term; without it the check is an inequality and proves nothing. |
| **T5.7** | C15 — a correct rung exists everywhere | `is_admissible(CORRECT_RUNG[w.label], w.family)` for all five worlds. Fails before C15 in Em and Ea. |
| **T5.8** | C18 — undefined rows reach the scorecard | TSCB under W2 at `route` produces a row with `verdict == "undefined"` and a reason string. Fails before C18 (the row is absent). |
| **T5.9** | C19 — errors are distinguishable | inject an SE that raises; assert `n_error == R`, `verdict == "undefined"`, and the message is retained. |
| **T5.10** | tiers are lexicographic | synthetic rows: `bias_std = 0.5, ratio = 1.0, coverage = 0.95` grades `invalid`, not `pass`, whatever tier 3 says. |
| **T5.11** | tier-1 noise floor | `bias_std = 0.15` grades `valid` at `R = 100` (floor 0.20) and `invalid` at `R = 1000` (floor 0.063). The `R = 400` crossover is the assertion. |
| **T5.12** | C20 — seed streams disjoint | two cells at `seed = 0, 1` share no bootstrap seed; assignment streams already differ. |
| **T5.13** | C21 — fingerprint bites | appending a statement to `variance.py` changes `cache_key`; appending a **comment** does not. |
| **T5.14** | ρ_c check A — the closed form | in all five worlds under W1, realised `ratio_HC2` matches `√(1 + (S²_τ/N)/V_true)` from `attrs` within `3 × MCSE`, at all five `ρ_c`. |
| **T5.15** | ρ_c check B — the builder | world N: `attrs["S2_tau"] == 2σ_ε²(1 − ρ_c)` to `1e-10`. Zero at `ρ_c = 1`. |
| **T5.16** | the floor is positive off N | `S²_τ,min > 0` in P, G, Em, Ea at `ρ_c = 1`; `== 0` in N. §5.9's punchline as an assertion. |

T5.14–T5.16 are Monte-Carlo and belong in the slow suite with T3.6 / T3.10 / T3.15 / T3.17 / T4.8.
T5.1–T5.13 run on one fixture population in under a second — they are wiring and algebra, and both
are the kind of thing that is only ever wrong silently.

## 5.14 What Part I costs

Order of magnitude only; the `R = 50` pilot that freezes `ρ_ψ` (§4.9) should also produce the real
numbers, and it is the same run.

| Component | Cells | Specs/cell | Dominant cost | Est. wall-clock |
|---|---:|---:|---|---|
| World grid | 20 | ~60 | TSCB (DiM ×5 levels) + CCV (5 levels × 5 splits) | ~4–6 h |
| `ρ_c` sweep | 100 | 3 | one `lstsq` + two array scans | ~20 min |
| Few-cluster sweep (§6) | — | 4 | WCB at `G ≤ 60` | §6 |
| Pilot (`R = 50`) | 20 | ~60 | as above, `R/20` | ~15 min |

Threads, not processes: `logic` imports eagerly against `cosmos` at ~6 s per interpreter, and
`lstsq` / `cumsum` release the GIL. The `backend="process"` path exists for the FRT sweeps, which D1
has removed from Part I.

Run the pilot first, and run it **for the fingerprint as much as for `ρ_ψ`** — it is the cheapest
way to discover that C15 or C16 is missing before committing six hours to a grid with two silently
empty worlds.

---

## Next section

§6 — visualization and diagnostics. It renders the mismatch matrix (level × mechanism, §5.3.2), the
`ρ_c` curves with their per-world floors (§5.9), and the few-cluster sweep whose left edge is the WCB
resolution floor of §4.4.6. It also has to solve the three rendering obligations §5 hands it:
`undefined` as a distinct band rather than the tail of a ranking (§5.6d), `"not run (cost)"` as
visible text rather than a blank (§5.3.4), and paired MCSEs on every cross-cell difference (§5.10).
