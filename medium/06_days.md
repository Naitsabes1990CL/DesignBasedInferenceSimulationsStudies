## How many days?

![Power against experiment length for the five main designs.](../figures/post/06_power_by_horizon.png)

*Power of the randomization test against experiment length. τ = 0.47, m
= 1, world C.*

Power is the share of experiments in which the test detects the effect
at the 5 % level. We ran every design for 28, 56, 112 and 224 days and
read off the length at which power reaches 80 %, interpolating between
those lengths on a log scale. The pod switchback is already past 80 % at
the shortest length (82 % at 28 days), so we report it as 28 days or
fewer. The regional switchback rises from 66 % at 28 days to 95 % at 56
and crosses 80 % at about 39 days. The whole-network switchback rises
from 58 % at 56 days to 89 % at 112 and crosses at about 92. Complete
randomization stays between 31 % and 37 % at every length, and cluster
randomization between 9 % and 14 %.

The flat lines follow from the noise of section 3. A longer experiment
only averages away noise that changes from day to day. The switchbacks'
standard deviation shrinks roughly with the square root of the length:
from 28 to 224 days, eight times as long, the whole-network switchback's
falls from 0.34 to 0.11 and the pod switchback's from 0.18 to 0.06, both
by about a factor of three (√8 ≈ 2.8). Complete randomization stays at
0.18 and cluster randomization at 0.38 to 0.40. Their treated and
control groups are fixed for the whole test, so the route and flight
levels that separate the groups are the same on every day, and adding
days does not remove them. Complete randomization is also centred on
0.30 rather than 0.47, so it is trying to detect a smaller effect.

Among the switchbacks, speed follows the noise in each comparison. The
whole-network switchback compares days when the whole network was
treated with days when none of it was, so the network-wide daily shock
(standard deviation 0.5) enters every comparison, and it has only 54
coins to average over. The pod switchback compares two halves of the
network on the same day, so that shock cancels. The regional switchback
has 540 coins, one per cluster and block, and on most days about half
the clusters are treated, so the shock largely cancels there too.

![Scorecard of the five designs in worlds C and H.](../figures/post/t3_scorecard.png)

*The five designs in both worlds. Randomization test, m = 1.*

The scorecard collects these results. Every false-positive rate lies
between 3.4 % and 6.2 %, inside the 3.2 % to 6.8 % range that an exact 5
% test produces in 1,000 runs, so no design's test raises false alarms
more often than it should. The designs differ in what they estimate and
in how many days they need to estimate it. Section 8 returns to the
world H column.
