## How Bojinov et al. estimate and test

The paper supplies a schedule of switch points, an estimator and two
tests. We apply all three to every design; the two designs that never
switch draw once at the start.

### When to flip the coin

If a switch keeps acting for m days, a day's outcome depends on its last
m + 1 assignments, and we learn from days whose whole window was treated
or whole window was control. Daily coins make such windows rare; rare
coins leave few to learn from. Bojinov et al. minimize the estimator's
worst-case error and find the balance: flip a coin every m days, with
the first and last blocks 2m days long. Over 56 days that gives 56 coins
at m = 0, 54 at m = 1 and 26 at m = 2.

### Which days count

![One switchback over 28 days, showing which days the estimator uses.](../figures/post/13_carryover_window.png)

*Carryover m = 2. A day enters the estimate only if its last three days
were all treated or all control; the number on it is its weight.*

A day counts as treated if its whole window was treated, as control if
all of it was control, and is dropped otherwise. Let π be the
probability that a window comes out all treated (by symmetry, also all
control). A window governed by k fair coins is all treated with
probability (1/2)^k, so π = 1/2 under one coin (weight 2) and 1/4 across
a switch point (weight 4).

### The estimator

With N flights over T days, let A¹ be 1 when a flight's window ending on
a given day was all treated, and A⁰ when it was all control. The
Horvitz-Thompson estimator is

τ̂ = 1 / (N · (T − m)) · Σ Y · (A¹ / π¹ − A⁰ / π⁰),

summing over flights and days after the first m, with Y the flight's
outcome that day. Only A¹ and A⁰ are random, and A¹ is 1 with
probability π¹, so Y · A¹ / π¹ averages to the outcome after m + 1
treated days; the control term works the same way. The estimator is
therefore unbiased without any model of the outcomes. The weights 1/π
are its price: a day with weight 4 adds four times its own noise. In a
clustered design "all treated" refers to the cluster, so the neighbour
leak of section 3 enters the result.

### Two tests

The z-test needs the variance of τ̂, which involves a day's treated and
control outcomes, never observed together. Bojinov et al. bound it from
above, and the bound is conservative: at 56 days with m = 1, the
whole-network switchback's estimated standard error averages 0.30
against a true 0.21. With no effect, the z-test rejects only 0.2 % to
1.9 % of the time for the three switchbacks, and the whole-network
switchback needs 162 days to detect a real one.

The Fisher randomization test (FRT) takes as its null that the rule
changes nothing for any flight on any day. The outcomes would then be
the same under any assignment, so we redraw the assignment 999 times,
recompute τ̂ each time and set p = (1 + number of redraws at least as
extreme) / 1,000. The test is exact, with no variance bound.

![Randomization distribution of one experiment with the observed estimate.](../figures/post/08_frt_example.png)

*One pod-switchback experiment in world H: the estimate is 0.34 against
a true effect of 0.47.*

On that experiment the FRT gives p = 0.010 and the z-test p = 0.058.
Across all runs the FRT's false-positive rate stayed between 3.4 % and
6.2 % for every design that can reject, and it needed fewer days: 92 for
the whole-network switchback instead of 162, 28 or fewer for the pod
switchback instead of 44, and 39 for the regional switchback instead of
45. Every result from here on uses the FRT.
