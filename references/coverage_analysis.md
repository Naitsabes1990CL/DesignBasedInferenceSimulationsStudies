## Coverage: formal definition, computation, and nuances

Coverage is the bottom-line diagnostic of the study: a standard error is only "honest"
if the interval it builds contains the truth as often as it advertises. This note gives
the formal definition, states exactly how we compute it here, and flags the nuances that
matter when reading the numbers.

### Formal definition (design-based)

A confidence-interval procedure produces a random interval
$\big[L(W),\,U(W)\big]$ for the estimand. Its **coverage** at nominal level
$1-\alpha$ is the probability that the interval traps the target,

$$
\text{Coverage} \;=\; \Pr\Big(L(W) \le \theta \le U(W)\Big),
$$

and the procedure is *valid* when this equals $1-\alpha$ (here $0.95$).

Two choices make this a **design-based** statement:

- **The randomness is the assignment $W$**, not sampling. The population of potential
  outcomes $\{(Y_i(0), Y_i(1))\}_{i=1}^N$ is fixed; the probability above is taken over
  re-randomizations of the assignment mechanism. The interval $[L(W), U(W)]$ inherits its
  randomness entirely from $W$.
- **The target is the finite-population ATE**, not a super-population parameter,

$$
\theta \;=\; \tau_{\text{fs}} \;=\; \frac{1}{N}\sum_{i=1}^{N}\big(Y_i(1)-Y_i(0)\big).
$$

`covered` in `estimators.py` is graded against exactly this `tau_fs`.

### How we estimate it (Monte Carlo over assignments)

We cannot evaluate the probability in closed form, so we approximate it by re-randomizing
the fixed population $M$ times (`N_ITERS = 5000`). For draw $m$ we build the interval and
record a 0/1 hit against $\tau_{\text{fs}}$; coverage is the mean of those hits:

$$
\widehat{\text{Coverage}} \;=\; \frac{1}{M}\sum_{m=1}^{M}
\mathbf{1}\big\{\,L_m \le \tau_{\text{fs}} \le U_m\,\big\}.
$$

In code (`Result.covered`, aggregated in `study.summarize`):

```python
def covered(self, target):                      # per assignment draw
    if not np.isfinite(self.se):
        return float("nan")                     # undefined cells drop out
    return float(self.ci_low <= target <= self.ci_high)

coverage = ("covered", "mean")                  # averaged over the M draws
```

**How each interval $[L_m, U_m]$ is built** depends on the estimator:

| Spec / method | Engine | Interval | Critical value |
|---|---|---|---|
| `none` (HC2/HC1), `cluster_correct`/`cluster_wrong` (CRV1) | `PyfixestOLS.confint()` | $\hat\tau \pm t_{\nu,\,1-\alpha/2}\,\widehat{\text{se}}$ | **$t$** with $\nu$ dof |
| `design_based`: Neyman, CCV, TSCB | numpy/scipy | $\hat\tau \pm z_{1-\alpha/2}\,\widehat{\text{se}}$ | **$z$** = $\Phi^{-1}(1-\alpha/2)=1.96$ |

### Computation nuances

1. **Normal vs. $t$ critical values are mixed.** The design-based estimators (Neyman, CCV,
   TSCB) use the normal $z=1.96$; the regression specs use pyfixest's $t$ interval. For
   cluster-robust fits the dof is $G-1$ (number of clusters $-1$), which is *small* at
   coarse levels — e.g. `cluster_wrong` at market level has only $15$ markets, so
   $\nu=14$, $t_{14,.975}\approx 2.14$. Part of the wide intervals / over-coverage there is
   the fat-tailed $t$, not just an inflated point SE.

2. **The target is finite-population, so "correct" $\ne$ exactly $0.95$.** Neyman's variance
   is a conservative *upper bound*: it over-states the true design variance by a term
   driven by the dispersion of unit-level effects $S_\tau^2$ (here $S_\tau\approx4.6$ under
   the heterogeneous model, $0$ under constant). So a correctly specified design-based
   interval is expected to **over-cover slightly under heterogeneity** and hit $0.95$ almost
   exactly under constant effects — coverage $\gtrsim 0.95$ for `design_based`/`simple` is a
   feature of the estimand, not a defect.

3. **Undefined cells become `NaN` and are excluded, not counted as misses.** When the SE is
   not finite (e.g. OLS+FE under full clustering — the FE absorbs treatment; see the
   companion note), `covered` returns `NaN` and `mean` skips it. Coverage is therefore an
   average over the *defined* draws; a whole-cell `NaN` means "not estimable," which is a
   different statement from "covers poorly." Watch for cells with few defined draws.

4. **Monte-Carlo error is real and bounds resolution.** $\widehat{\text{Coverage}}$ is a
   binomial proportion over $M$ draws, so

   $$
   \text{se}\big(\widehat{\text{Coverage}}\big) \approx \sqrt{\frac{p(1-p)}{M}}
   \;\approx\; \sqrt{\frac{0.95\cdot 0.05}{5000}} \approx 0.0031 \;(\approx 0.3\text{ pp}).
   $$

   A $\pm 2\sigma$ band is about $\pm0.6$ pp, so differences smaller than that are noise.
   Any coverage plot should show this band (or per-point error bars) so readers don't
   over-interpret a $0.949$ vs $0.951$ gap.

5. **Coverage is already aggregated in `summ`.** `study.summarize` collapses to one row per
   `(model, mechanism, estimand, se_spec, method)`; `coverage` there *is* the mean over
   draws. Re-aggregating with `.mean()` in the figure is a no-op selection (one row per
   key), but it silently hides the per-draw count — pull `n_iter` from `summ` to recover
   $M$ for the error band rather than re-deriving it.

6. **Fix the estimand before comparing.** Coverage is only comparable across mechanisms at a
   *fixed* estimand. We report the OLS world ($Y\sim W$); OLS+FE changes the estimand to a
   variance-weighted average under heterogeneity, so its coverage answers a different
   question and should not share an axis with the OLS numbers.

### Reading it

- **Below $0.95$ → anti-conservative** (over-confident): intervals too narrow, the
  dangerous failure. This is where ignoring clustered assignment (`none` under
  `cluster_full`/`switchback`) collapses.
- **Above $0.95$ → conservative**: intervals wider than necessary; valid but wasteful of
  power (`cluster_wrong`, and mildly the design-based specs under heterogeneity).
- Coverage is the *outcome*; the SE **ratio** (mean se / oracle sd) is the *mechanism*
  behind it. Read them together: a ratio $<1$ predicts under-coverage, $>1$ over-coverage.

> **Axis caveat for the deviation plot.** Coverage is capped at $1.0$, so *over*-coverage
> is at most $+0.05$ regardless of how conservative the SE is. In the deviation view a
> badly conservative spec (e.g. `cluster_wrong`, intervals $2\!-\!3\times$ too wide) shows
> only a tiny positive nudge — its true magnitude lives in the SE **ratio** (Fig 4).

### Reference implementation (Fig 3 — coverage deviation)

```python
from matplotlib.lines import Line2D

def _ckey(d):
    # design_based → CCV / TSCB; every other spec keeps its se_spec name.
    # For `simple`, design_based is Neyman == cluster_correct, so it maps to NaN
    # and is dropped — no info lost, cluster_correct already shows that value.
    return np.where(d.se_spec == "design_based",
                    d.method.str.extract(r"(CCV|TSCB)")[0], d.se_spec)


def fig_coverage_deviation(summ, model="heterogeneous", estimand="ols",
                           nominal=0.95, xlim=(-0.47, 0.10)):
    """Fig 3 — CI coverage as deviation from nominal 0.95 (diverging lollipops).

    Left of zero = under-coverage (over-confident, the dangerous failure);
    right = over-coverage (conservative). Per-point Monte-Carlo error bars and a
    shaded ±2σ band show which deviations are real. Estimand fixed to OLS.
    Returns the Figure, or None if the (model, estimand) slice is empty.
    """
    d = summ[(summ.model == model) & (summ.estimand == estimand)].copy()
    if d.empty:
        return None
    d["ckey"] = _ckey(d)

    mechs = ["simple", "cluster_full", "cluster_partial", "switchback"]
    keys  = ["none", "cluster_correct", "cluster_wrong", "CCV", "TSCB"]
    klabel = {"none": "none (HC)", "cluster_correct": "cluster ✓",
              "cluster_wrong": "cluster ✗", "CCV": "CCV", "TSCB": "TSCB"}

    # Lay rows out top→bottom, grouped by mechanism, specs in fixed order.
    rows, yticks, yticklab, groups = [], [], [], []
    y = 0.0
    for mech in mechs:
        y0, present = y, False
        for k in keys:
            sub = d[(d.mechanism == mech) & (d.ckey == k)]
            if sub.empty:
                continue
            cov = float(sub["coverage"].iloc[0]); n = int(sub["n_iter"].iloc[0])
            if np.isfinite(cov):
                err = 1.96 * np.sqrt(cov * (1 - cov) / n) if n > 0 else 0.0
                rows.append((y, k, cov, cov - nominal, err, True))
            else:
                rows.append((y, k, np.nan, np.nan, np.nan, False))
            yticks.append(y); yticklab.append(klabel[k]); y += 1.0; present = True
        if present:
            groups.append((mech, (y0 + y - 1) / 2)); y += 0.8  # gap between groups

    fig, ax = plt.subplots(figsize=(9, 0.4 * len(rows) + 1.8))

    ax.axvspan(xlim[0], 0, color="#e8756f", alpha=0.05, zorder=0)       # danger wash
    n0 = int(d["n_iter"].max())
    band = 2 * np.sqrt(nominal * (1 - nominal) / n0)                    # MC ±2σ band
    ax.axvspan(-band, band, color=GRID, alpha=0.8, zorder=0)
    ax.axvline(0, color=ORACLE_C, linewidth=1.4, zorder=1)

    for (yy, k, cov, dev, err, ok) in rows:
        if not ok:                                                     # undefined cell
            ax.plot(0, yy, "o", mfc="none", mec=INK2, ms=7, zorder=3)
            ax.annotate("n/a", (0, yy), xytext=(10, 0), textcoords="offset points",
                        va="center", fontsize=8, color=INK2)
            continue
        c = COLOR[k]
        ax.plot([0, dev], [yy, yy], color=c, lw=2, zorder=2)           # stem
        ax.errorbar(dev, yy, xerr=err, fmt="o", color=c, ms=7,
                    elinewidth=1.2, capsize=2.5, zorder=3)
        side = -1 if dev < 0 else 1
        ax.annotate(f"{cov:.2f}", (dev, yy), xytext=(side * 9, 0),
                    textcoords="offset points", ha="right" if side < 0 else "left",
                    va="center", fontsize=8, color=INK2)

    for mech, ymid in groups:                                          # group labels
        ax.text(-0.30, ymid, mech, transform=ax.get_yaxis_transform(),
                ha="right", va="center", fontweight="bold", fontsize=10, color=INK)

    ax.set_yticks(yticks); ax.set_yticklabels(yticklab, fontsize=9); ax.invert_yaxis()
    ax.set_xlim(*xlim)
    ax.set_xlabel("Δ coverage from nominal 0.95      "
                  "← under-covers (over-confident)      over-covers (conservative) →",
                  fontsize=9)
    ax.set_title(f"Fig 3 · Coverage deviation from nominal · OLS ({model})")
    ax.grid(axis="x", color=GRID, linewidth=0.8); ax.grid(axis="y", visible=False)

    handles = [Line2D([0], [0], marker="o", color=COLOR[k], lw=2, label=klabel[k])
               for k in keys]
    ax.legend(handles=handles, frameon=False, ncol=5, fontsize=8,
              loc="lower center", bbox_to_anchor=(0.5, 1.02))
    fig.subplots_adjust(left=0.26, right=0.97, top=0.88, bottom=0.14)
    return fig


for model in ("constant", "heterogeneous"):
    fig = fig_coverage_deviation(summ, model=model, estimand="ols")
    if fig is None:
        continue
    fig.savefig(FIGDIR / f"fig3_coverage_dev_{model}.png", dpi=200)
    fig.savefig(FIGDIR / f"fig3_coverage_dev_{model}.pdf")
    plt.show()
```
