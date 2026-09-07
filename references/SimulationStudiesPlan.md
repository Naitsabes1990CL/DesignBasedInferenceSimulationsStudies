# Simulation Studies — Step-by-Step Implementation Plan

Companion Monte-Carlo study for the working paper *"From Sampling to Design: Causal
Inference in Airline Operations"* (`Seba_Rai_Draft.md`). This document is a build guide:
follow it top to bottom to produce a **new, from-scratch** Python package (three small
modules), a Monte-Carlo runner, a results notebook, and a short run guide.

> **Greenfield.** Do **not** reuse or import the existing
> `design_based_whitepaper/logic/airline_simulation` package or the
> `notebooks/airline_design_based_simulation.ipynb` notebook. This is an independent
> build.

> **Design principle — keep it flat.** Three functional modules split along the natural
> seams (inputs / analysis / orchestration). Plain functions and dataclasses; **no
> abstract base classes, no registries, no thin one-function files.** The oracle is just
> the runner restricted to point estimates; reporting is a couple of functions; plots
> live in the notebook.

---

## 0. Overview — what we are building and why

The paper's thesis: in airline operations the analyst observes (nearly) the whole fleet
(`n/N ≈ 1`) and **controls the assignment mechanism**, so uncertainty is design-based
(assignment randomness), not sampling-based. The **correct standard error depends on the
design, not on residual correlation**. This study shows that empirically by crossing
assignment mechanisms with outcome models and estimators, then comparing every reported
standard error against the **true** design SD (computable because we own the DGP).

### Deliverable → spec-section map

| Deliverable | Spec section (`SimulationStudiesDetail.md`) | Where in this guide |
|---|---|---|
| `dgp.py` (inputs) | §1 (two interacting modules), §3 (DGP) | Steps 2–3 |
| `estimators.py` (analysis) | §2 (comparisons), §5 (engine ladder) | Step 4 |
| `study.py` (orchestration) | §2, §4 (full stack + summaries) | Step 5 |
| Notebook + visualizations | §4 (distributions & summaries) | Step 6 |
| Run guide + verification | — | Step 7 |

### The three experimental factors

1. **Assignment mechanism** — Simple, Cluster (full & partial), Switchback.
2. **Outcome model** — constant treatment effect vs heterogeneous treatment effect.
3. **Estimator × SE specification** — {OLS, OLS+FE} × {none, cluster-correct,
   cluster-wrong, design-based}.

### Theory anchors (files in this folder)

- `Abadie_2020_Sampling_vs_Design_Uncertainty.md` — EHW is a conservative upper bound on
  the design variance when `n/N → 1`; gap term is `S_τ²/n`.
- `WhenShouldYouClusterStandardErrors.md` — clustering is a design decision; CCV and
  TSCB estimators (their §IV, Algorithm 1) for partial clustering.
- `Wooldridge_Whats_a_Standard_Error.md` — Table 2 three-design pattern we reproduce.
- `Seba_Rai_Draft.md` §3.7 — estimator catalog (Neyman, Lin, cluster-Neyman, CCV/TSCB).

---

## 1. Environment & dependencies

Everything runs under the existing `requirements.txt`; **do not add dependencies**.
Available: `numpy`, `pandas`, `scipy`, `matplotlib`, `pyfixest==0.30.2`,
`statsmodels==0.14.6`, and `atlas-measurement-lib==2.30` (import root `atlas`).

### Regression engine ladder (spec §5 — mandatory order)

1. **`measurement-lib`** — `from atlas.measurement.observational.linear_model import
   PyfixestOLS`. Primary engine for all OLS / OLS+FE fits. It accepts:
   - `vcov="HC1" | "HC2" | "HC3" | "hetero"` for robust SEs,
   - `vcov={"CRV1": col}` or `{"CRV3": col}` for cluster-robust SEs,
   - fixed effects via the pyfixest formula syntax `y ~ x | fe`.
2. **`pyfixest`** (`import pyfixest as pf`; `pf.feols`) — only where `PyfixestOLS` does
   not surface what we need (e.g. `.confint()`, or the exact HC2 SE = Neyman bound in the
   plain DiM regression).
3. **`numpy` / `scipy`** — only for design-only estimators no library provides:
   closed-form Neyman variance, CCV, and the TSCB bootstrap loop.

Put this ladder as a comment banner at the top of `estimators.py`.

---

## 2. Package scaffold

Create the tree below at the repo root. Confirm the package name `simstudies` (rename
consistently if desired).

```
simstudies/
  __init__.py      # re-export the public API (make_population, assign_*, run_study, summarize)
  dgp.py           # INPUTS  — dataclasses + make_population() + assign_* functions
  estimators.py    # ANALYSIS — point/SE estimators + compute_se() dispatch
  study.py         # ORCHESTRATION — run_study(), oracle_sd(), summarize()
notebooks/
  simulation_studies.ipynb   # narrative, tables, 6 plots
tests/
  test_simstudies.py         # unit + theory-sanity checks (one file)
assets/simstudies/           # saved results.parquet + figures
```

Build order: `dgp → estimators → study → notebook`. Each step below has an **acceptance
check** — do not proceed until it passes. (If plot helpers get reused outside the
notebook, factor them into an optional `plots.py`; otherwise keep them in the notebook.)

---

## 3. Steps 2–3 — `dgp.py` (INPUTS: population + assignment)

The "two interacting modules" of spec §1 live here as functions: the **outcome model**
(`make_population`) and the **assignment mechanism** (`assign_*`). Params are dataclasses
at the top of the file.

### 3a. Parameters (dataclasses at top of `dgp.py`)

```python
@dataclass(frozen=True)
class Params:
    # hierarchy: market -> route -> flight, optional periods for switchback
    n_markets: int = 20
    routes_per_market: int = 5
    flights_per_route: int = 10
    n_periods: int = 1
    # outcome model  Y = b0 + b1*D + b2*X + eps
    b0: float = 150.0            # baseline level
    b1: float = 5.0              # average treatment effect (tau_bar)
    b2: float = 0.8             # covariate slope
    sigma_eps: float = 10.0      # idiosyncratic noise SD
    sigma_market: float = 6.0    # market random effect SD (drives ICC)
    sigma_route: float = 3.0     # route random effect SD
    sigma_x: float = 40.0        # covariate SD
    x_corr_y0: float = 0.7       # target corr(X, Y0)
    # heterogeneous-effect knobs (used only when model == "heterogeneous")
    sigma_tau_market: float = 4.0
    sigma_tau_unit: float = 2.0
    seed: int = 42

    @property
    def n_units(self) -> int: ...
```

Keep run-level knobs (`n_iters`, `n_oracle`, `tscb_boot`, `alpha`) as **plain kwargs**
on `run_study()` rather than a second dataclass.

### 3b. `make_population(params, model="constant") -> pd.DataFrame`

Builds a **fixed finite population of potential outcomes** (draw once; thereafter only
assignment varies — the design-based thought experiment). Functional form
`Y = b0 + b1·D + b2·X + ε`.

Steps (single seeded RNG):
1. Hierarchy id columns: `market_id`, `route_id` (unique across markets), `flight_id`,
   `time` (`0..n_periods-1`); one row per unit. Add string copies `market_str`,
   `route_str` for pyfixest clustering.
2. Random effects `alpha_market ~ N(0, σ_market²)`, `alpha_route ~ N(0, σ_route²)`.
3. Covariate `X` with a shared market component so `corr(X, Y0) ≈ x_corr_y0`.
4. `Y0 = b0 + b2·(X − X̄) + alpha_market + alpha_route + eps`, `eps ~ N(0, σ_eps²)`.
5. Treatment effect (the **outcome model** switch):
   - `"constant"`: `tau = b1`.
   - `"heterogeneous"`: `tau = b1 + delta_market + xi`,
     `delta_market ~ N(0, σ_tau_market²)`, `xi ~ N(0, σ_tau_unit²)`.
6. `Y1 = Y0 + tau`; add centred `X_c = X − X̄`.

Return the DataFrame with columns
`unit_id, market_id, route_id, flight_id, time, market_str, route_str, X, X_c, Y0, Y1, tau`.

Attach oracle scalars via `.attrs` (or a small returned dict): `tau_fs = mean(tau)`,
`S0_sq`, `S1_sq`, `S_tau_sq` (ddof=1), `rho = corr(Y0, Y1)`, `icc_y0` (within-market
ANOVA ICC). Provide a tiny `population_summary(pop) -> dict` helper.

### 3c. Assignment functions

Plain functions, signature `assign_*(pop, seed, **kw) -> np.ndarray` (returns `W`), plus
a helper that reports the correct/wrong cluster level for the SE layer.

```python
def assign_simple(pop, seed, p_treat=0.5) -> np.ndarray: ...
    # complete randomization: round(p*n) units treated uniformly

def assign_cluster(pop, seed, level="route_str", p_treat=0.5,
                   within_fraction=1.0) -> np.ndarray: ...
    # assign whole clusters at `level`; within_fraction<1 => PARTIAL clustering (CCV/TSCB regime)

def assign_switchback(pop, seed, block_len=1, level="market_str") -> np.ndarray: ...
    # randomize treatment on time blocks (per spatial cluster); needs n_periods>1

def cluster_levels(mechanism_name, **kw) -> dict:
    # returns {"correct": <level or None>, "wrong": <mismatched level or None>}
    # simple      -> correct=None (=> Neyman), wrong="market_str"
    # cluster     -> correct=level, wrong="market_str" (coarser) or None
    # switchback  -> correct="market_str"/block, wrong=None
```

Represent the mechanism grid in `study.py` as a small list of
`(name, fn, kwargs)` tuples — no class hierarchy needed.

**Acceptance check (`test_simstudies.py`):**
- `make_population(..., "constant")` → `S_tau_sq ≈ 0`, `rho ≈ 1`; `"heterogeneous"` →
  `S_tau_sq > 0`, `0 < rho < 1`; `corr(X, Y0) ≈ x_corr_y0`; `icc_y0 > 0`.
- `assign_simple` treated share ≈ `p_treat`; `assign_cluster(within_fraction=1.0)` gives
  constant `W` within treated clusters and 0 elsewhere; `within_fraction=0.5` ≈ 50%
  treated within treated clusters; `assign_switchback` constant `W` within a block.

---

## 4. Step 4 — `estimators.py` (ANALYSIS: point estimate + SE)

One result container and the estimator functions, following the engine ladder. The SE
taxonomy (spec §2.1) is a single `compute_se` dispatch function — **not** a separate
module.

```python
@dataclass
class Result:
    label: str
    estimate: float          # E[Y(1)] - E[Y(0)]
    se: float
    ci_low: float
    ci_high: float
    p_value: float = np.nan
    def covered(self, target) -> bool: ...   # ci_low <= target <= ci_high
    def rejects(self) -> bool: ...           # 0 not in CI
    def ci_width(self) -> float: ...
```

Estimator functions:

1. **`ols(df, vcov, fe=None)`** — via `PyfixestOLS`. Formula `Y_obs ~ W [+ X_c] [| fe]`.
   `vcov` is `"HC2"` or `{"CRV1": col}`. Backs `none`, `cluster_correct`,
   `cluster_wrong` for both OLS and OLS+FE (pass `fe`). Read estimate/se/ci from the fit;
   if no CI is surfaced, fall back to `pf.feols(...).confint()`.
2. **`neyman(y, W)`** — numpy closed form `sqrt(s1²/n1 + s0²/n0)`; design-based SE for
   **simple** randomization (equals HC2 in the DiM regression — assert in tests).
3. **`lin(df)`** — `PyfixestOLS`, `Y_obs ~ W + X_c + W:X_c`, `vcov="HC2"`; design-safe
   covariate adjustment (Lin 2013), reported as an optional OLS variant.
4. **`ccv(df, cluster_col, alpha)`** — Causal Cluster Variance (AAIW 2023 §IV, eq. 13);
   numpy bias-correction of the LZ variance using within-cluster effect estimates.
5. **`tscb(df, cluster_col, n_boot, alpha, seed)`** — Two-Stage Cluster Bootstrap
   (AAIW 2023 Algorithm 1): resample cluster treated-fractions, then units within
   cluster; SE = SD of τ̂ across draws.
6. *(optional)* **`ri(y, W, n_draws, seed)`** — Fisher sharp-null p-value for skewed
   metrics.

Dispatch:

```python
SE_SPECS = ["none", "cluster_correct", "cluster_wrong", "design_based"]

def compute_se(spec, estimand, df, levels, alpha, tscb_boot, seed) -> Result | list[Result]:
    fe = levels["correct"] if estimand == "ols_fe" else None
    if spec == "none":            return ols(df, "HC2", fe)
    if spec == "cluster_correct": return ols(df, {"CRV1": levels["correct"]}, fe) \
                                         if levels["correct"] else neyman(df.Y_obs, df.W)
    if spec == "cluster_wrong":   return ols(df, {"CRV1": levels["wrong"]}, fe) \
                                         if levels["wrong"] else ols(df, "HC2", fe)
    if spec == "design_based":
        lvl = levels["correct"]
        if lvl is None:           return neyman(df.Y_obs, df.W)     # simple
        return [ccv(df, lvl, alpha), tscb(df, lvl, tscb_boot, alpha, seed)]  # clustered
```

**Acceptance check:** on a fixture `neyman.se ≈ ols("HC2").se` (DiM regression); `ccv`
and `tscb` SEs fall **between** HC-robust and LZ-cluster under partial clustering; all
Results have finite CIs.

---

## 5. Step 5 — `study.py` (ORCHESTRATION: runner + oracle + tables)

Three functions; no classes. The oracle is just the runner restricted to point
estimates, so it shares the assignment loop.

### 5a. `oracle_sd(pop, assign_fn, n_oracle, seed) -> dict`
Re-randomize the fixed population `n_oracle` times, recompute the **point** estimates
(OLS τ̂ and OLS+FE τ̂ — SE specs don't change the estimate), and return the empirical
`std(ddof=1)` per estimand. This is the true design SD — the benchmark for every reported
SE. Cache once per (population, mechanism).

### 5b. `run_study(params, mechanisms, models, n_iters=2000, n_oracle=20000, tscb_boot=200, alpha=0.05, seed=12345) -> pd.DataFrame`
- `mechanisms`: list of `(name, assign_fn, kwargs)`; `models`: `["constant","heterogeneous"]`.
- For each `model`: `pop = make_population(params, model)` (fixed); compute `oracle_sd`
  per mechanism.
- For each `mechanism` × `iter`: draw `W`, build `df = to_frame(pop, W)` (adds `W`,
  `Y_obs`, `X_c`), and for each `estimand ∈ {ols, ols_fe}` × `spec ∈ SE_SPECS` call
  `compute_se`, appending one row per Result.

**Tidy output schema** (spec §4.2 full stack), persisted to
`assets/simstudies/results.parquet`:

| column | meaning |
|---|---|
| `model` | "constant" / "heterogeneous" |
| `mechanism` | mechanism name |
| `estimand` | "ols" / "ols_fe" |
| `se_spec` | one of `SE_SPECS` (design_based split into `ccv`/`tscb`) |
| `iter` | iteration index |
| `tau_hat`, `se`, `ci_low`, `ci_high` | estimator output |
| `covered` | `ci_low ≤ tau_fs ≤ ci_high` |
| `reject` | `0 ∉ CI` (power / size) |
| `ci_width` | `ci_high − ci_low` |
| `tau_fs`, `oracle_sd` | ground-truth columns (constant within a cell) |

### 5c. `summarize(df, by=("mechanism","model")) -> pd.DataFrame`
Group the tidy frame; rows = SE spec, columns grouped by estimand (OLS, OLS+FE), metrics:
`mean_tau_hat`, `mean_se`, `oracle_sd`, **`ratio = mean_se / oracle_sd`**, `coverage`
(target 0.95), `mean_ci_width`, `power`/`size` (mean `reject`). Add a `to_markdown()`
convenience. This is the paper's core artifact (echoes AAIW-2023 Table II and Wooldridge
Table 2 — e.g. "cluster SE 26× too large").

**Acceptance check:** `run_study` completes for all mechanisms × both models; row count ==
`Σ n_iters × 2 estimands × n_specs` (design_based clustered → 2 rows); no NaN SEs.
`summarize` ratios/coverage reproduce theory (Step 7).

---

## 6. Step 6 — notebook + visualizations

**Before writing any plot code, invoke the `dataviz` skill** and adopt its palette / mark
specs so figures read as one system in light and dark. Keep plot helpers in the notebook
(or a small `plots.py` if reused). Six figures from the tidy DataFrame:

1. Sampling distribution of `tau_hat` per estimand, vertical line at `tau_fs`.
2. Reported-`se` distribution per SE spec with an `oracle_sd` reference line
   (conservative vs anti-conservative).
3. Coverage bars per (mechanism × spec × estimand) vs a 0.95 rule line.
4. `mean_se / oracle_sd` ratio bars (the "how many × off" view; echoes AAIW's 26×).
5. CI-width / power across SE specs.
6. Partial-clustering panel: LZ vs CCV vs TSCB coverage as `within_fraction` sweeps
   1.0 → 0.

`notebooks/simulation_studies.ipynb` narrative: setup → population + oracle summary →
per-mechanism runs with summary tables → the six figures → partial-clustering deep-dive →
conclusions mapped back to the paper (§3 interpolation, §3.4 clustering, §4 ops). Pair
with `jupytext` (already a dependency) if a reviewable `.py` is wanted.

**Acceptance check:** notebook runs top-to-bottom on a reduced config
(`n_iters=200, n_oracle=2000`) in a couple of minutes; every figure renders.

---

## 7. Step 7 — run guide & verification

### How to run
```bash
source .venv/bin/activate
python -c "from simstudies.study import run_study, summarize; ..."   # or a small run.py
pytest tests/ -q
jupyter lab notebooks/simulation_studies.ipynb
```
Optionally add a 15-line `run.py` at the repo root that sets `Params`, the mechanism
list, both models, calls `run_study`, writes the parquet, and prints `summarize`.

### Verification checklist
- **Unit tests** (`test_simstudies.py`): population oracle stats (Step 3 check);
  mechanism treated-share / balance (Step 3 check); `neyman.se == ols("HC2").se` in the
  DiM regression; CCV/TSCB between HC-robust and LZ-cluster on a partial-clustering
  fixture.
- **Theory-sanity (the study's whole point)** — reproduce Wooldridge Table 2 / AAIW-2023:
  - Simple + constant → all specs coverage ≈ 0.95, `ratio ≈ 1`.
  - Simple + heterogeneous, `n/N=1` → `none`/Neyman mildly conservative (`ratio ≥ 1`),
    ~0.95 coverage; `cluster_wrong` badly conservative.
  - Cluster (full) + heterogeneous → `none` under-covers; `cluster_correct` valid but
    conservative; `design_based` recovers ≈ 0.95.
  - Cluster (partial) + heterogeneous → `cluster_correct` (LZ) very conservative;
    `design_based` (CCV/TSCB) markedly tighter, coverage ≈ 0.95.
  - Switchback → block-level clustering required; unit-level `none` under-covers.
- **End-to-end:** `run_study(...)` + `summarize(...)` produce the tidy frame and all
  tables with no errors; notebook runs clean.

---

## Appendix — module ↔ spec cross-reference

| Spec (`SimulationStudiesDetail.md`) | Module |
|---|---|
| §1 two interacting modules | `dgp.py` — `make_population` (outcome) + `assign_*` (mechanism) |
| §2 SE specs & OLS/OLS+FE | `estimators.py` — `compute_se` + `ols`/`neyman`/`ccv`/`tscb` |
| §3 DGP `Y=b0+b1D+b2X+ε`, hierarchy, Lin | `dgp.py` (`Params`, `make_population`) + `estimators.lin` |
| §4.1 summary table per mechanism | `study.summarize` |
| §4.2 full stack of results | `study.run_study` tidy DataFrame |
| §5 engine ladder | `estimators.py` (measurement-lib → pyfixest → numpy) |

## Out of scope
Existing `design_based_whitepaper` package and current notebook (untouched); BigQuery /
real-data ingestion; any change to `requirements.txt`.

---

## Implementation notes (built 2026-07-14)

Findings while implementing the package that refine the design above:

- **HC2 with fixed effects is unsupported by pyfixest.** `ols()` auto-downgrades
  HC2→HC1 when a fixed effect is present. The HC2 == Neyman equivalence only concerns
  the plain `Y ~ W` DiM, so nothing of substance is lost.
- **Neyman == HC2 holds to ~0.1%, not exactly**, because pyfixest applies a default
  small-sample correction (`ssc`). The test asserts agreement within 1%.
- **CCV must be cross-fitted.** A naive plug-in `(τ̂_m − τ̂)²` correction over-subtracts
  (SEs too small, ~0.77 coverage). The shipped `ccv()` estimates the squared term as the
  product of two independent sample halves, averaged over `n_splits=5` — recovering
  coverage ≈ 0.92–0.95.
- **Partial clustering needs within-cluster variation in *every* cluster.**
  `assign_cluster(within_fraction<1)` draws a cluster-specific probability
  `A_g ~ Uniform` and Bernoulli-assigns, rather than treating a fraction only inside
  wholesale-selected clusters (which left control clusters pure and broke TSCB).
- **OLS+FE at the assignment level is not identified** under full clustering (treatment
  is constant within the FE group). `ols()` detects zero within-FE treatment variation
  and returns a NaN `Result` (recorded as an undefined cell) instead of crashing.
- **`Result.covered` / `.rejects` return `float` (1.0/0.0/NaN)** so undefined cells drop
  out of coverage/power means cleanly.
- **pytest**: this environment has a plugin conflict (anyio vs the installed `_pytest`).
  Run tests with `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1`. Fast unit tests are unmarked; the
  slower Monte-Carlo theory-sanity test is marked `@pytest.mark.e2e`.

### Delivered artifacts
- Package: `simstudies/{__init__,dgp,estimators,study}.py`
- Tests: `tests/test_simstudies.py` (13 unit + 1 e2e, all passing)
- Notebook: `notebooks/simulation_studies.ipynb` (runs top-to-bottom, 6 figures)
- Results + figures: `assets/simstudies/{results.parquet,summary.csv,fig1..6_*.png}`

### How to run (verified)
```bash
# tests
PYTHONPATH=$PWD PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest tests/test_simstudies.py -m "not e2e" -q
# full study from Python
PYTHONPATH=$PWD .venv/bin/python -c "import simstudies as ss; df=ss.run_study(n_iters=500); ss.summarize(df).to_csv('assets/simstudies/summary.csv', index=False)"
# notebook
PYTHONPATH=$PWD .venv/bin/jupyter nbconvert --to notebook --execute --inplace notebooks/simulation_studies.ipynb
```
