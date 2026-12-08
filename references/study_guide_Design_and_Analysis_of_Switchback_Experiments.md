# Study Guide: Design and Analysis of Switchback Experiments

**Authors:** Iavor Bojinov, David Simchi-Levi, Jinglong Zhao · **Year:** 2020 · **Venue:** Harvard Business School Working Paper 21-034 (later published in *Management Science*, 2023)
**Source:** [Design_and_Analysis_of_Switchback_Experiments.md](Design_and_Analysis_of_Switchback_Experiments.md)
**Depth:** Summary

## In one paragraph

A switchback experiment takes one aggregated unit, such as a city on a ride-hailing platform or a retailer's whole catalogue. It flips treatment on and off over T periods, and past treatments are allowed to carry over into later outcomes for m periods. The paper picks which periods to randomize at by minimizing the worst-case variance (a minimax problem) of a Horvitz–Thompson estimator of the lag-m effect. The answer is simple: randomize once every m periods, with the first and last blocks twice as long (2m). The paper then gives two kinds of design-based inference under that design: an exact randomization test, and a CLT-based test with a conservative variance estimator. Both stay valid when m is misspecified, and overestimating m costs less than underestimating it.

## The problem

Switchbacks are the standard workaround when units interfere with each other, for example drivers competing in a marketplace or SKUs cannibalizing each other's sales. Two practices make them fragile. Practitioners usually either assume there are **no carryover effects**, or randomize every period (a fair coin each time). With carryover, randomizing too often makes "m+1 consecutive treated (or control) periods" rare, so most periods contribute nothing to the estimate. Randomizing too rarely leaves too few independent coin flips. There was also no theory telling practitioners where the optimum lies. On top of that, most inference used super-population or outcome-model arguments (equilibrium, Markov or interference structure) that do not fit a single unit.

## What they do

- **Fully design-based setup.** Potential outcomes Y_t(w_{1:T}) are fixed and unknown, and the coin flips are the only source of randomness (the authors cite Abadie et al. 2020).
- **Three assumptions:**
  - outcomes are bounded by some B, which need not be known;
  - outcomes do not depend on future treatments (*non-anticipating*);
  - *no m-carryover*: Y_t depends only on w_{t−m:t}.
- **Estimand.** The *average lag-p causal effect* τ_p: the mean over periods of Y_t(1_{p+1}) − Y_t(0_{p+1}). It is the effect of a permanent policy switch.
- **Designs considered.** The family of *regular switchback experiments*: a fair coin is flipped at chosen randomization points t_0 = 1 < t_1 < … < t_K, and its result holds until the next point.
- **Estimator.** A Horvitz–Thompson (HT) estimator weighted by Pr(W_{t−p:t} = 1_{p+1}). It is unbiased (Thm 1).
- **The design problem.** Minimize the maximum risk over all bounded outcome sets. The worst-case outcomes are all +B or all −B (Lemma 1). Optimal designs must be *persistent*: t_1 ≥ m+2, t_K ≤ T−m, and t_{k+1} − t_{k−1} ≥ m (Lemmas 2–3). The risk then has a closed form (Thm 2, eq. 7), and the problem reduces to a convex subset-selection problem (eq. 8).

## Key results

- **Optimal design (Thm 3).**
  - If m = 0, randomize every period.
  - If T = n·m with n ≥ 4, then T\* = {1, 2m+1, 3m+1, …, (n−2)m+1}. Interior blocks have length **m, not m+1**, and the two end blocks have length 2m.
  - Example: T = 12, m = 2 gives {1, 5, 7, 9}.
  - The "intuitive" design with blocks of length m+1 is *not* optimal.
- **Simulations (T = 120, m = 2, 100k draws), compared with per-period coin flips (H1) and length-(m+1) blocks (H2):**
  - worst-case risk: 26.78 (optimal) vs 33.67 (H1) vs 27.85 (H2);
  - under the linear carryover model (eq. 15), H1's risk is **28–32 % higher** than the optimum and H2's is **1–2 % higher**.
- **Inference:**
  - *Exact test* (Algorithm 1): the Fisher sharp null, tested by redrawing assignment paths from the design.
  - *Asymptotic test*: the HT estimator is asymptotically normal as n = T/m → ∞ (Thm 5). This needs Var ≥ Ω(1/n) (Assumption 5).
  - The exact variance (Thm 4) contains cross terms that can never be observed. Corollary 1 gives two upper bounds, Var ≤ Var^{U1} ≤ Var^{U2}, each with an unbiased estimator.
  - In simulation these bounds exceed the true variance by about 4–25 %. For example, the true variance 7.96 is estimated as 8.50 / 8.48, and 20.10 as 24.40 / 24.25.
- **Misspecified m (Section 5):**
  - *Overestimating m* (designing for p > m): the estimand and unbiasedness are unchanged, but variance rises (7.96 → 11.92 in Table 4).
  - *Underestimating m* (p < m): the estimator becomes conditionally unbiased for an "m-misspecified lag-p effect", padded with the observed history (eq. 13).
  - Asymptotic normality holds in both cases (Cor. 2). The authors recommend erring toward a larger m.
- **Identifying m (Section 7.1).** Run two independent switchbacks at p_1 < p_2 and test H_0: m ≤ p_1 with a z-test on τ̂_{p1} − τ̂_{p2}. Separating candidates well needs T/p ≈ 100.

## Assumptions and limits

- **The m-carryover bound is the binding assumption.** Everything (the estimand, the optimal design, the variance formula) is indexed by m. If m is comparable to T, the method is still unbiased but its variance is too large to be useful.
- **A single unit only.** There is no cross-sectional dimension, no clustering and no covariates. Using covariates to reduce variance is left as future work.
- **Minimax is a worst-case criterion.** The design is optimal against outcomes that are all ±B. Under benign outcome models it still won in the simulations, but the paper does not prove that it does in general.
- **The asymptotic CI is conservative by construction** (the variance is bounded above). Exact p-values ran slightly smaller than asymptotic ones in every case in Table 5.
- **Clean optimum only when T is a multiple of m.** Otherwise the optimal points are found by solving the integer program (8); the appendix (EC.4.5.2) shows that block lengths then differ by at most 1.
- **Extraction caveats.** In the converted markdown, the expectations quoted in the text of Section 6.2.2 (−0.0291, 0.0104, −0.0478) disagree with Table 2 (0.0250, 0.0200, 0.0059). The paper's own text also labels the H2 risk as "r(η_TH1)". Check the PDF before quoting those numbers.

## When to reach for this

Reach for this paper whenever treatment varies over time on the same aggregate unit and past treatment can affect current outcomes. In this repo that means the `SWITCHBACK`, `FULL_SWITCHBACK` and `SYMMETRIC_SWITCHBACK` mechanisms in `logic/simulation/assignment.py`. All three use one Bernoulli coin per period (per route-period for `SWITCHBACK`). That matches the paper's per-period benchmark design H1, which is optimal only when m = 0. If the airline DGP ever gains carryover, this paper says how to fix both the block length and the estimand. It also backs the design-based framing of the working paper: the variance is a property of the randomization points, not of the residuals.

## Open threads

- How the result extends to **many units switched in parallel** (route × period panels). Cross-unit interference and clustering are outside this paper. Later work by the same group on panel and switchback designs may cover it, but that has not been checked here.
- The HT estimator ignores covariates. Whether a Lin- or GOB-style adjustment keeps the minimax design optimal is open.
- The carryover identification procedure is expensive (T/p ≈ 100 per comparison). For short airline schedules, domain knowledge about m will probably have to replace it.
