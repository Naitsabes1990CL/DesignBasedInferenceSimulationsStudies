## The SE ratio to truth: mean reported SE ÷ oracle design SD

The ratio is the study's **mechanism** diagnostic. Coverage (Fig 3) tells you *whether*
inference is honest; the ratio tells you *why* — is the reported standard error, on
average, the right size, too small, or too big, and by how much.

### Definition

Two ingredients, both computable only because we own the data-generating process.

**Denominator — the oracle design SD (the truth).** Re-randomize the fixed population
$B = n_{\text{oracle}}$ times, recompute the point estimate $\hat\tau_b$ each time, and take
the empirical standard deviation. This *is* the true standard deviation of the estimator
under the assignment mechanism:

$$
\mathrm{SD}_{\text{oracle}} \;=\; \sqrt{\frac{1}{B-1}\sum_{b=1}^{B}\big(\hat\tau_b-\bar{\hat\tau}\big)^2}.
$$

**Numerator — the mean reported SE (the guess).** In the real study each of $M$ assignment
draws yields one *reported* standard error $\widehat{\mathrm{se}}_m$ from the chosen spec.
Average them:

$$
\overline{\widehat{\mathrm{se}}} \;=\; \frac{1}{M}\sum_{m=1}^{M}\widehat{\mathrm{se}}_m.
$$

**The ratio** (as computed in `study.summarize`, `ratio = mean_se / oracle_sd`):

$$
R \;=\; \frac{\overline{\widehat{\mathrm{se}}}}{\mathrm{SD}_{\text{oracle}}}.
$$

### Reading it

| $R$ | Meaning | Consequence |
|---|---|---|
| $R = 1$ | SE formula is right on average | honest intervals, coverage $\approx 0.95$ |
| $R < 1$ | **anti-conservative** — SE too small | intervals too narrow → **under-coverage**, over-confident |
| $R > 1$ | **conservative** — SE too big | intervals too wide → over-coverage, wasted power |

$R$ lives on a **multiplicative** scale: $R=2$ means "twice too wide," $R=0.5$ means "half
as wide as it should be." A log axis centered at $R=1$ would make $0.5\times$ and
$2\times$ perfectly symmetric; Fig 4 uses a **linear axis centered at $R=1$** for direct
readability of the multiples, keeping in mind that it visually compresses the
anti-conservative side ($R<1$ is bounded below by $0$, while conservatism is unbounded
above).

### Intuition

The oracle SD is the standard deviation of $\hat\tau$ you *would* see if you could rerun
the experiment forever. A standard-error formula is an attempt to recover that one number
from a **single** realized dataset. $R$ asks the only question that matters of such a
formula: *on average, does it land on the truth, and if not, which way does it lean?*

This is why $R$ is the mechanism behind coverage. A confidence interval is
$\hat\tau \pm z_{0.975}\,\widehat{\mathrm{se}}$; if $\widehat{\mathrm{se}}$ is on average
$R$ times the true SD, the interval is on average $R$ times as wide as the calibrated one.
Assuming $\hat\tau$ is approximately normal and centered, the nominal-95% interval then
covers about

$$
\text{Coverage}(R) \;\approx\; 2\,\Phi\!\big(1.96\,R\big) - 1,
$$

so $R=1\Rightarrow 0.95$, $R=0.8\Rightarrow 0.88$, $R=1.3\Rightarrow 0.99$. Two things fall
out of this map:

- **$R$ exposes what coverage hides.** Coverage saturates at $1$ as $R$ grows, so a wildly
  conservative spec ($R=2.7$, e.g. wrong-level clustering) looks like a trivial $+0.04$ in
  coverage but is unmistakable on the ratio. The ratio is unbounded above; coverage is
  capped — which is exactly why Fig 4 is the place to read the *magnitude* of conservatism.
- **Direction is the whole point.** $R<1$ is the dangerous side (over-confidence); $R>1$ is
  merely wasteful. A good design-based SE sits at $R\approx1$ from *above* under
  heterogeneity, never below.

### Nuances

1. **Neyman/design SEs sit slightly above 1 by construction.** Under heterogeneous effects
   the finite-population Neyman variance is a conservative *upper bound* (the unidentified
   $S_\tau^2/N$ term), so $R\gtrsim1$ for `simple`/`design_based` is expected, not a defect
   — the same reason those specs mildly over-cover (see `coverage_analysis.md`, nuance #2).
2. **It is a ratio of a mean to a fixed constant.** The denominator is one oracle number per
   cell; the numerator averages a possibly right-skewed SE distribution, so $R$ uses the
   *mean* SE. A few large $\widehat{\mathrm{se}}_m$ (e.g. bootstrap draws) pull it up.
3. **Both pieces are Monte-Carlo estimates.** The numerator averages over $M$ draws, the
   denominator over $n_{\text{oracle}}$; treating the oracle as fixed, the ratio's MC error
   is $\approx \mathrm{sd}(\widehat{\mathrm{se}})/(\sqrt{M}\,\mathrm{SD}_{\text{oracle}})$ —
   small at $M=5000$ but worth a band/error bar so tiny gaps aren't over-read.
4. **The oracle is per-estimand.** OLS and OLS+FE have different true SDs (different
   estimators), so $R$ must use the matching oracle. We fix the estimand to OLS.
5. **Undefined cells give `NaN`.** Where the SE is not identified (OLS+FE under full
   clustering — the FE absorbs treatment), `mean_se` and hence $R$ are `NaN`; fixing the
   estimand to OLS avoids these.

### Reference implementation (Fig 4 — SE ratio to truth)

Twin of Fig 3: same diverging-lollipop grammar, but the x-axis is the ratio $R$ on a
linear scale centered at $1$, with Monte-Carlo error bars derived from the tidy `results`
frame. Assumes the palette constants (`COLOR`, `GRID`, `ORACLE_C`, `INK`, `INK2`),
`FIGDIR`, and `_ckey` are already defined (see the Fig 3 cell).

```python
from matplotlib.lines import Line2D

def fig_ratio_deviation(summ, results, model="heterogeneous", estimand="ols"):
    """Fig 4 — SE ratio to truth (mean reported SE / oracle design SD), diverging
    lollipops on a linear axis centered at R = 1.

    Left of 1 = anti-conservative (SE too small → under-coverage, dangerous);
    right of 1 = conservative (SE too wide → wasted power). Per-point Monte-Carlo
    error bars come from `results`. Estimand fixed to OLS. Returns the Figure, or
    None if the (model, estimand) slice is empty.
    """
    d = summ[(summ.model == model) & (summ.estimand == estimand)].copy()
    if d.empty:
        return None
    d["ckey"] = _ckey(d)

    # sd(se) and defined-draw counts per cell, for the MC error bars
    r = results[(results.model == model) & (results.estimand == estimand)].copy()
    r["ckey"] = _ckey(r)
    sd_map = r.groupby(["mechanism", "ckey"])["se"].std(ddof=1)
    n_map  = r.groupby(["mechanism", "ckey"])["se"].count()

    mechs = ["simple", "cluster_full", "cluster_partial", "switchback"]
    keys  = ["none", "cluster_correct", "cluster_wrong", "CCV", "TSCB"]
    klabel = {"none": "none (HC)", "cluster_correct": "cluster ✓",
              "cluster_wrong": "cluster ✗", "CCV": "CCV", "TSCB": "TSCB"}

    # pass 1: lay out rows, collect ratios for axis limits
    rows, yticks, yticklab, groups, ratios, errs = [], [], [], [], [], []
    y = 0.0
    for mech in mechs:
        y0, present = y, False
        for k in keys:
            sub = d[(d.mechanism == mech) & (d.ckey == k)]
            if sub.empty:
                continue
            R = float(sub["ratio"].iloc[0]); oracle = float(sub["oracle_sd"].iloc[0])
            if np.isfinite(R):
                sd_se = sd_map.get((mech, k), np.nan); n = int(n_map.get((mech, k), 0))
                err = (1.96 * sd_se / np.sqrt(n) / oracle
                       if n > 1 and oracle > 0 and np.isfinite(sd_se) else 0.0)
                rows.append((y, k, R, err, True)); ratios.append(R); errs.append(err)
            else:
                rows.append((y, k, np.nan, np.nan, False))
            yticks.append(y); yticklab.append(klabel[k]); y += 1.0; present = True
        if present:
            groups.append((mech, (y0 + y - 1) / 2)); y += 0.8

    lo = max(0.2, min(ratios) - 0.20); hi = max(ratios) + 0.28    # asymmetric limits

    fig, ax = plt.subplots(figsize=(9, 0.4 * len(rows) + 1.8))
    ax.axvspan(lo, 1.0, color="#e8756f", alpha=0.05, zorder=0)              # danger (R<1)
    med_err = float(np.median([e for e in errs if e > 0]) or 0.0)
    if med_err > 0:
        ax.axvspan(1 - med_err, 1 + med_err, color=GRID, alpha=0.8, zorder=0)  # MC band
    ax.axvline(1.0, color=ORACLE_C, linewidth=1.4, zorder=1)

    for (yy, k, R, err, ok) in rows:
        if not ok:
            ax.plot(1.0, yy, "o", mfc="none", mec=INK2, ms=7, zorder=3)
            ax.annotate("n/a", (1.0, yy), xytext=(10, 0), textcoords="offset points",
                        va="center", fontsize=8, color=INK2)
            continue
        c = COLOR[k]
        ax.plot([1.0, R], [yy, yy], color=c, lw=2, zorder=2)               # stem from 1
        ax.errorbar(R, yy, xerr=err, fmt="o", color=c, ms=7,
                    elinewidth=1.2, capsize=2.5, zorder=3)
        side = -1 if R < 1 else 1
        ax.annotate(f"{R:.2f}", (R, yy), xytext=(side * 9, 0),
                    textcoords="offset points", ha="right" if side < 0 else "left",
                    va="center", fontsize=8, color=INK2)

    for mech, ymid in groups:
        ax.text(-0.30, ymid, mech, transform=ax.get_yaxis_transform(),
                ha="right", va="center", fontweight="bold", fontsize=10, color=INK)

    ax.set_yticks(yticks); ax.set_yticklabels(yticklab, fontsize=9); ax.invert_yaxis()
    ax.set_xlim(lo, hi)
    ax.set_xlabel("mean reported SE / oracle design SD  (R)      "
                  "← anti-conservative (too small)      conservative (too wide) →",
                  fontsize=9)
    ax.set_title(f"Fig 4 · SE ratio to truth · OLS ({model}) — 1.0 is exact")
    ax.grid(axis="x", color=GRID, linewidth=0.8); ax.grid(axis="y", visible=False)

    handles = [Line2D([0], [0], marker="o", color=COLOR[k], lw=2, label=klabel[k])
               for k in keys]
    ax.legend(handles=handles, frameon=False, ncol=5, fontsize=8,
              loc="lower center", bbox_to_anchor=(0.5, 1.02))
    fig.subplots_adjust(left=0.26, right=0.97, top=0.88, bottom=0.14)
    return fig


for model in ("constant", "heterogeneous"):
    fig = fig_ratio_deviation(summ, results, model=model, estimand="ols")
    if fig is None:
        continue
    fig.savefig(FIGDIR / f"fig4_ratio_{model}.png", dpi=200)
    fig.savefig(FIGDIR / f"fig4_ratio_{model}.pdf")
    plt.show()
```
