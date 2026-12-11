## How Bojinov et al. estimate and test

The paper supplies three tools: a schedule of switch points, an
estimator that uses only some of the days, and two tests. We apply the
same three to all five designs. For the two designs that never switch,
the schedule is a single draw at the start.

### When to flip the coin

Suppose a switch keeps acting for m days. A day's outcome then depends
on the last m + 1 assignments. To learn the effect we need days whose
whole window of m + 1 days was treated, and days whose window was all
control. Flip a coin every day and such windows are rare; flip coins
seldom and there are few of them to learn from. Bojinov et al. settle
this trade-off by minimizing the worst-case error of the estimator
below. Their answer is to flip a coin every m days, with the first and
last blocks 2m days long. Over 56 days that schedule gives 56 coins
when m = 0, 54 when m = 1 and 26 when m = 2.

### Which days count

![One switchback over 28 days, showing which days the estimator uses.](../figures/post/13_carryover_window.png)

*Carryover m = 2. A day enters the estimate only if its last three
days were all treated or all control; the number on it is its weight.*

A day counts as treated if all of its last m + 1 days were treated, as
control if all of them were control, and is dropped otherwise. Write π
for the probability, under the design, that a day's window comes out
all treated; by symmetry it is also the probability that it comes out
all control. Each coin is fair and independent of the others, so a
window governed by k coins comes out all treated with probability
(1/2)^k. In the chart, windows under one coin have π = 1/2 and weight
2, and windows that straddle a switch point have π = 1/4 and weight 4.

### The estimator

With N flights observed for T days, let A¹ be 1 when a flight's window
ending on day t was all treated and 0 otherwise, and A⁰ the same for
all control. The Horvitz-Thompson estimator is

τ̂ = 1 / (N · (T − m)) · Σ Y · (A¹ / π¹ − A⁰ / π⁰),

where the sum runs over every flight and every day after the first m,
Y is that flight's outcome on that day, and π¹ and π⁰ are the window
probabilities.

Why does this centre on the effect? The outcomes are fixed numbers;
only A¹ and A⁰ are random. Since A¹ equals 1 with probability π¹, the
expected value of Y · A¹ / π¹ is the outcome the flight would have
after m + 1 treated days, whatever π¹ is. The control term gives the
outcome after m + 1 control days in the same way. Averaging the
difference over flights and days gives the effect, so the estimator is
unbiased without any model of the outcomes. The weights 1/π let the
surviving days stand in for the dropped ones, and they have a price: a
day with weight 4 adds four times its own noise. Section 7 comes back
to this.

What "all treated" means depends on the design. In the whole-network
switchback it means the whole network, so the estimate centres on τ.
In a zoned design it means the zone, and the neighbour leak of section
3 enters the result.

### Two tests

The z-test needs the variance of τ̂. That variance contains products
of a day's treated and control outcomes, which are never observed
together, so it cannot be estimated. Bojinov et al. bound it from
above, replacing the unobservable cross term with the inequality
2ab ≤ a² + b², and estimate the bound. The bound is conservative. At
56 days with m = 1, the average estimated standard error for SB-N is
0.30 against a true standard deviation of 0.21; for the pod and
regional switchbacks it is 1.3 and 1.2 times the truth. With no
effect, the z-test therefore rejects only 0.2 % to 1.9 % of the time
for the three switchbacks, against the nominal 5 %, and it needs more
days to detect a real effect: 162 for SB-N.

The Fisher randomization test (FRT) needs no variance. It starts from
the sharp null hypothesis that the rule changes nothing for any flight
on any day. If that is true, every outcome would have been the same
under any other assignment the design could have drawn. We can then
redraw the assignment 999 times, recompute τ̂ on the same outcomes
each time, and count how often a redraw lands at least as far from
zero as the observed estimate. The p-value is

p = (1 + number of redraws at least as extreme) / (1 + 999).

The test is exact for any number of days, with no normal approximation
and no variance bound.

![Randomization distribution of one experiment with the observed estimate.](../figures/post/08_frt_example.png)

*One pod-switchback experiment in world H: the estimate is 0.34
against a true effect of 0.47.*

On that experiment the FRT gives p = 0.010 and the z-test p = 0.058,
so at the 5 % level the FRT detects the effect and the z-test misses
it. Across all replications, the FRT's false-positive rate stayed
between 3.4 % and 6.2 % for every design that can reject, in both
worlds. It also needs fewer days: 92 for SB-N instead of 162, 28 or
fewer for SB-P(g2) instead of 44, and 39 for SB-R(g2) instead of 45.
Testing each candidate effect and keeping the ones the FRT does not
reject gives a confidence interval as well. Every result from here on
uses the FRT.
