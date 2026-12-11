## Five ways to flip the coin

Every design in this comparison works with the same data: 100 flights
observed once a day for 56 days. What differs is what a single coin
flip decides.

![Five strips of treatment assignments over 56 days, one per design.](../figures/post/02_designs.png)

*One random assignment per design. Rows are flights from north to
south, columns are days, blue is treated.*

**Complete randomization** assigns each flight once, for the whole
test. It has 100 coins, one per flight, and it assumes that flights do
not affect each other, which on this network is false.

**Cluster randomization** groups neighbouring routes into clusters,
here clusters of two routes (10 clusters), and assigns each cluster
once. All flights on a route share an arm, so same-route spillover
stays inside the comparison. The price is 10 coins, and every cluster
keeps its arm for the whole test.

**The whole-network switchback** is Bojinov et al.'s design. The
network is one unit that moves between treatment and control over
time. A coin is flipped at each *switch point*, and its result holds
until the next one. With a carryover of m days, their minimax schedule
flips a coin every m days, with the first and last blocks twice as
long. Over 56 days with m = 1 that gives 54 coins. No treated flight
ever flies on the same day as a control flight, so no spillover crosses
the comparison.

**The pod switchback** splits the clusters into two pods once, at
random. At every switch point one pod is treated and the other is
control. Every day therefore has a treated half and a control half of
the network, and a shock that hits the whole network on that day
cancels out of their difference.

**The regional switchback** gives each cluster its own coin at every
switch point: 10 clusters times 54 points, or 540 coins.

![Table comparing the five designs.](../figures/post/t1_designs.png)

The coin count drives precision and the assumption decides bias.
Complete randomization has 100 coins but assumes away same-route
spillover, and it loses 36 % of the effect. The whole-network
switchback assumes the least about space but has only 54 coins, each
of which moves all 100 flights at once. The clustered switchbacks sit
in between: each route stays inside one cluster, and they still flip a
coin per pod or per cluster at every switch point. They give up the
neighbour spillover on the links their clusters cut, which here is
worth about 1.5 % of the effect.
