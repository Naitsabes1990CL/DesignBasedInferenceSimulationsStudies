## Why OLS + FE produces `NaN`s: fixed-effect absorption of treatment

The study reports two estimands of the same difference in means:

- **OLS** — the coefficient on $W$ in $Y_i \sim 1 + W_i$, i.e. the raw difference in means
  $\hat\tau_{\text{ols}} = \bar Y_1 - \bar Y_0$;
- **OLS + FE** — the coefficient on $W$ in $Y_i \sim W_i \mid g(i)$, absorbing the level
  $g(\cdot)$ at which treatment was assigned as a fixed effect.

Some `(mechanism, estimand)` cells come back as `NaN`. This is not a bug — it is a
structural consequence of the assignment design interacting with the fixed effect. This
note explains where the `NaN`s come from and why we drop OLS + FE from the headline
figures.

### The within (FWL) form of OLS + FE

By the Frisch–Waugh–Lovell theorem, absorbing a cluster fixed effect is equivalent to
demeaning every variable within its cluster and regressing the residuals. Writing
$\bar W_{g}$ and $\bar Y_{g}$ for cluster-$g$ means,

$$
\tilde W_i = W_i - \bar W_{g(i)}, \qquad \tilde Y_i = Y_i - \bar Y_{g(i)},
\qquad
\hat\tau_{\text{fe}} = \frac{\sum_i \tilde W_i\,\tilde Y_i}{\sum_i \tilde W_i^{2}} .
$$

The estimator — and its standard error, whatever the SE spec — exists **only if the
denominator is nonzero**, i.e. only if treatment still varies *within* clusters after
demeaning. Decompose the total variation in $W$:

$$
\operatorname{Var}(W) \;=\; \underbrace{\operatorname{Var}_{\text{between}}(\bar W_{g})}_{\text{removed by the FE}}
\;+\; \underbrace{\mathbb{E}\big[\operatorname{Var}_{\text{within}}(W)\big]}_{\text{what the FE uses}} .
$$

The fixed effect discards the first term and identifies $\hat\tau_{\text{fe}}$ from the
second. How much of the variance sits in each term is decided by the **assignment
mechanism**.

### Full clustering — the degenerate case (`cluster_full` → `NaN`)

Under full cluster randomization the whole cluster shares one draw,
$W_i = A_{g(i)} \in \{0,1\}$, so treatment is **constant within every cluster**. Then

$$
\bar W_{g} = A_{g} = W_i
\;\;\Longrightarrow\;\;
\tilde W_i = 0 \;\; \forall i
\;\;\Longrightarrow\;\;
\sum_i \tilde W_i^{2} = 0 .
$$

The estimator is $0/0$: the FE has absorbed *all* of the treatment variation, the design
matrix is rank-deficient, and the coefficient is undefined. Every SE spec built on top of
it (`none`/HC, cluster-robust, CCV, TSCB) inherits the `NaN`, because there is no
coefficient — and no residual variance — to report. In the variance decomposition,
$\mathbb{E}[\operatorname{Var}_{\text{within}}(W)] = 0$: nothing is left to use.

### Partial clustering and switchback — the FE absorbs *part* of the variation

These designs keep within-cluster variation, so $\sum_i \tilde W_i^2 > 0$ and the estimate
is defined (no `NaN`):

- **`cluster_partial`** — each cluster draws its own probability and units are
  Bernoulli-assigned, so treatment varies *inside* the cluster.
- **`switchback`** — treatment is randomized on time blocks within each spatial cluster,
  so it varies across periods *inside* the cluster.

But the FE still strips out the between-cluster term $\operatorname{Var}_{\text{between}}(\bar W_g)$,
so $\hat\tau_{\text{fe}}$ is built from within-cluster contrasts only. Two consequences:

1. **It changes the estimand under heterogeneous effects.** The within estimator returns a
   *variance-weighted* average of cluster-level effects — weighting cluster $g$ by its
   within-cluster treated-share variance — not the equal-weighted finite-population ATE
   $\tau_{\text{fs}} = \frac1N\sum_i\big(Y_i(1)-Y_i(0)\big)$ that we grade against. The two
   coincide only when the design is balanced (equal treated shares across clusters), as in
   `cluster_partial` with a constant within-fraction; they diverge exactly where the
   outcome model is heterogeneous.
2. **It discards information**, using only the second variance term, which changes
   efficiency relative to the raw difference in means.

### Simple randomization — OLS + FE $\equiv$ OLS

For `simple` (complete) randomization there is no assignment cluster ($g(\cdot)$ is null),
so there is nothing to absorb: $\tilde W_i = W_i - \bar W$ and OLS + FE reduces to plain
OLS. The cell is defined but redundant — it adds no new "world."

### Summary

| Mechanism | Within-cluster variation in $W$ | OLS + FE status |
|---|---|---|
| `simple` | (no clusters) | Defined; identical to OLS |
| `cluster_full` | none — $W$ constant in cluster | **Undefined → `NaN`** (FE absorbs treatment) |
| `cluster_partial` | yes (Bernoulli within cluster) | Defined; variance-weighted estimand |
| `switchback` | yes (across time blocks) | Defined; variance-weighted estimand |

Because OLS + FE is degenerate under `cluster_full`, redundant under `simple`, and shifts
the estimand under heterogeneity, the headline figures use **OLS only**, keeping the
estimand fixed so the sole moving part is the standard error. OLS + FE is retained as a
scoped comparison for `cluster_partial` and `switchback`, where it is the specification an
applied analyst typically reaches for.
