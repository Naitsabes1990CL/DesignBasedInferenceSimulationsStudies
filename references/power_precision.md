## Power and average CI width: the cost side of the ledger

Coverage (Fig 3) and the SE ratio (Fig 4) establish *validity*. Power and CI width are the
**cost** metrics: given that a standard error is honest, how *decisive* and how *precise* is
the inference it buys? Fig 5 puts the two together — the price of getting the SE right.

### Average 95% CI width (precision)

The width of a two-sided interval is

$$
\text{width}_m \;=\; U_m - L_m \;=\; 2\,c_m\,\widehat{\mathrm{se}}_m,
$$

where $c_m$ is the critical value ($z_{0.975}=1.96$ for the design-based estimators, or
$t_{\nu,0.975}$ for the pyfixest specs). We report the Monte-Carlo mean over $M$ draws
(`study.summarize`, `mean_ci_width`):

$$
\overline{\text{width}} \;=\; \frac1M\sum_{m=1}^{M}\text{width}_m \;\approx\; 2\,c\,\overline{\widehat{\mathrm{se}}}.
$$

Narrower is more precise. Width is essentially the reported SE on the absolute outcome
scale, scaled by the critical value — so it inherits both the SE magnitude *and* the
degrees-of-freedom penalty (a coarse `cluster_wrong` at 15 markets uses $t_{14}\approx2.14$,
widening intervals beyond the SE inflation alone).

**The honest width floor.** Because the true design SD is $\mathrm{SD}_{\text{oracle}}$, the
tightest interval that can still be valid has width

$$
\text{width}^{\star} \;=\; 2\,z_{0.975}\,\mathrm{SD}_{\text{oracle}}.
$$

Anything narrower is anti-conservative (it undercovers); anything wider is conservative
(valid but wasteful). This floor is the natural reference on the precision axis.

### Power (decisiveness)

Power is the probability of rejecting $H_0:\tau=0$ — i.e. of the interval excluding zero:

$$
\text{Power} \;=\; \Pr\big(0 \notin [L(W),\,U(W)]\big),
\qquad
\widehat{\text{Power}} \;=\; \frac1M\sum_{m=1}^{M}\mathbf{1}\big\{\,0 \notin [L_m,U_m]\,\big\},
$$

computed from `Result.rejects()` and averaged in `study.summarize` (`power`). Because the
true effect is fixed and large ($\tau_{\text{fs}}\approx5$, several SEs from zero), this is
**power, not size** — it measures decisiveness against a real effect, not the false-positive
rate. Approximating $\hat\tau\sim\mathcal N(\tau_{\text{fs}},\sigma^2)$ with a reported SE of
$R\sigma$ (the ratio $R$ from Fig 4),

$$
\text{Power} \;\approx\; \Phi\!\Big(\tfrac{|\tau_{\text{fs}}|}{R\,\sigma}-z_{0.975}\Big)
              + \Phi\!\Big(\tfrac{-|\tau_{\text{fs}}|}{R\,\sigma}-z_{0.975}\Big).
$$

Power falls as the SE inflates ($R\uparrow$ or $\sigma\uparrow$): the same conservatism that
widens intervals also discards detections. Precision and power are two faces of one number —
the reported SE.

### The crucial caveat: read power only among *valid* specs

Higher power is a virtue **only if the test is honest**. An anti-conservative spec buys
power by cheating: `none` under clustered assignment rejects more often *because* its
intervals are too narrow — the same defect that collapses its coverage (Fig 3). Its "power"
is inflated Type-I error in disguise. So Fig 5 must be read **conditional on validity**:

- Among specs that cover at $\approx0.95$, the one with **narrower width / higher power**
  wins — this is the paper's point that design-based SEs recover the power that
  "cluster-to-be-safe" (`cluster_wrong`) throws away.
- Specs that under-cover should be visually flagged, not credited for their power.

### Nuances

1. **Power can saturate.** With a large true effect, most valid specs sit near power $1$, so
   the *discriminating* axis is usually width (precision). When power is flat, the width gap
   carries the story.
2. **Width folds in the dof penalty**, not just the SE — the $t_\nu$ critical value at coarse
   clustering widens intervals on top of the SE inflation.
3. **Monte-Carlo error.** Power is a proportion → binomial SE $\sqrt{p(1-p)/M}$; width is a
   mean → $\mathrm{sd}(\text{width})/\sqrt{M}$. Show both as error bars so small gaps aren't
   over-read.
4. **Undefined cells** (`NaN` SE) drop out of both averages; fixing the estimand to OLS
   avoids the OLS+FE-under-full-clustering holes.
5. **Compare within a design.** Width and power are only comparable at a fixed mechanism and
   estimand — Fig 5 is drawn per mechanism (the partial-clustering design is the showcase).

### Reference implementation (Fig 5 — stacked confidence intervals)

Precision and power read off one axis by drawing the statistical object itself. Each SE
spec's **average** 95% interval is plotted on the effect (τ) axis, centered at the mean
point estimate: **precision** = the bar's length; **power** = how far the near end clears
the solid `0` (null) line, with the exact value annotated; **validity** = the bar against
the grey **honest interval band** `τ_fs ± z·oracleSD` — bars narrower than the band
under-cover and are flagged. Monte-Carlo error on the endpoints is negligible at
$M=5000$ and omitted so the intervals read cleanly. Assumes the palette constants,
`FIGDIR`, and `_ckey` are already defined.

```python
from matplotlib.lines import Line2D

def fig_precision_power(summ, results, mechanism="cluster_partial",
                        model="heterogeneous", estimand="ols"):
    """Fig 5 — precision & power as stacked average confidence intervals.

    Each spec's mean 95% interval is drawn on the effect (τ) axis, centered at mean τ̂.
    Bar length = precision; distance of the near end from the 0 line = power (value
    annotated); grey band = the honest interval τ_fs ± z·oracle SD. Specs narrower
    than the band under-cover and are flagged red. Returns the Figure or None.
    """
    d = summ[(summ.mechanism == mechanism) & (summ.model == model)
             & (summ.estimand == estimand)].copy()
    if d.empty:
        return None
    d["ckey"] = _ckey(d)
    oracle = float(d["oracle_sd"].dropna().iloc[0])

    r = results[(results.mechanism == mechanism) & (results.model == model)
                & (results.estimand == estimand)]
    tau_fs = float(r["tau_fs"].iloc[0])
    z = 1.96
    band = z * oracle                                          # honest half-width

    order = ["none", "cluster_correct", "cluster_wrong", "CCV", "TSCB"]
    klabel = {"none": "none (HC)", "cluster_correct": "cluster ✓",
              "cluster_wrong": "cluster ✗", "CCV": "CCV", "TSCB": "TSCB"}
    d = d.set_index("ckey").reindex(order)
    rows = [k for k in order if k in d.index and np.isfinite(d.loc[k, "mean_ci_width"])]

    fig, ax = plt.subplots(figsize=(8.6, 0.55 * len(rows) + 2.0))
    ax.axvspan(tau_fs - band, tau_fs + band, color=GRID, alpha=0.6, zorder=0)   # honest band
    ax.axvline(0.0, color=INK, linewidth=1.6, zorder=1)                          # H0: τ=0
    ax.axvline(tau_fs, color=ORACLE_C, linestyle="--", linewidth=1.4, zorder=1)  # true τ_fs

    los, his = [], []
    for y, k in enumerate(rows):
        center = float(d.loc[k, "mean_tau_hat"]); half = float(d.loc[k, "mean_ci_width"]) / 2
        cov = float(d.loc[k, "coverage"]); power = float(d.loc[k, "power"]); n = int(d.loc[k, "n_iter"])
        lo, hi = center - half, center + half; los.append(lo); his.append(hi)
        sig = np.sqrt(0.95 * 0.05 / n) if n > 0 else 0.0
        invalid = cov < 0.95 - 2 * sig                        # under-covers (Fig 3)
        c = COLOR[k]
        ax.plot([lo, hi], [y, y], color=c, lw=2.4, alpha=0.5 if invalid else 1.0, zorder=2)
        ax.plot([lo, hi], [y, y], "|", color=c, ms=11, mew=2, zorder=3)          # end caps
        ax.plot(center, y, "o", mfc="none" if invalid else c,
                mec="#c0392b" if invalid else c, mew=1.8 if invalid else 1.0, ms=8, zorder=4)
        note = f"power={power:.2f}" + ("  ✗ under-covers" if invalid else "")
        ax.annotate(note, (hi, y), xytext=(8, 0), textcoords="offset points",
                    va="center", fontsize=8, color="#c0392b" if invalid else INK2)

    ax.set_yticks(range(len(rows))); ax.set_yticklabels([klabel[k] for k in rows], fontsize=9)
    ax.set_ylim(-0.9, len(rows) - 0.2); ax.invert_yaxis()
    xlo = min(min(los), 0.0) - 0.5
    ax.set_xlim(xlo, max(his) + 0.45 * (max(his) - xlo))       # room for power labels
    ax.set_xlabel("effect τ  (outcome units)")
    ax.set_title(f"Fig 5 · Average 95% intervals — precision & power · {mechanism} · OLS ({model})")
    ax.grid(axis="x", color=GRID, linewidth=0.8); ax.grid(axis="y", visible=False)

    ax.annotate("H₀: τ = 0", (0, -0.7), xytext=(4, 0), textcoords="offset points",
                va="center", fontsize=8, color=INK)
    ax.annotate(f"true τ_fs = {tau_fs:.2f}", (tau_fs, len(rows) - 0.4), xytext=(4, 0),
                textcoords="offset points", va="center", fontsize=8, color=ORACLE_C)

    handles = [Line2D([0], [0], color=INK2, lw=6, alpha=0.6,
                      label="honest interval  τ_fs ± z·oracleSD"),
               Line2D([0], [0], marker="o", color="#c0392b", mfc="none", mew=1.8, lw=0,
                      label="under-covers (too narrow)")]
    ax.legend(handles=handles, frameon=False, fontsize=8, loc="lower right")
    fig.tight_layout()
    return fig


for model in ("constant", "heterogeneous"):
    fig = fig_precision_power(summ, results, mechanism="cluster_partial", model=model)
    if fig is None:
        continue
    fig.savefig(FIGDIR / f"fig5_intervals_cluster_partial_{model}.png", dpi=200)
    fig.savefig(FIGDIR / f"fig5_intervals_cluster_partial_{model}.pdf")
    plt.show()
```
