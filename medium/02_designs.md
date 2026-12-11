## Five ways to flip the coin

Every design in this comparison works with the same data: 100 flights
observed once a day for 56 days. What differs is what a single coin
flip decides.

![Five strips of treatment assignments over 56 days, one per design.](../figures/post/02_designs.png)

*One random assignment per design. Rows are flights from north to
south, columns are days, blue is treated.*

**Complete randomization (CR)** assigns each flight once, for the whole
test. It has 100 coins, one per flight, and it assumes that flights do
not affect each other, which on this network is false.

**Cluster randomization (CL)** groups neighbouring routes into zones,
here zones of two routes (10 zones), and assigns each zone once. All
flights on a route share an arm, so same-route spillover stays inside
the comparison. The price is 10 coins, and every zone keeps its arm
for the whole test.

**The whole-network switchback (SB-N)** is Bojinov et al.'s design.
The network is one unit that moves between treatment and control over
time. A coin is flipped at each *switch point*, and its result holds
until the next one. With a carryover of m days, their minimax schedule
flips a coin every m days, with the first and last blocks twice as long.
Over 56 days with m = 1 that gives 54 coins. No treated flight ever
flies on the same day as a control flight, so no spillover crosses the
comparison.

**The pod switchback (SB-P)** splits the zones into two pods once, at
random. At every switch point one pod is treated and the other is
control. Every day therefore has a treated half and a control half of
the network, and a shock that hits the whole network on that day
cancels out of their difference.

**The regional switchback (SB-R)** gives each zone its own coin at
every switch point: 10 zones times 54 points, or 540 coins.

![Table comparing the five designs.](../figures/post/t1_designs.png)

The coin count drives precision and the assumption decides bias. CR
has 100 coins but assumes away same-route spillover, and it loses 36 %
of the effect. SB-N assumes the least about space but has only 54
coins, each of which moves all 100 flights at once. The zoned
switchbacks sit in between: each route stays inside one zone, and
they still flip a coin per pod or per zone at every switch point. They
give up neighbour spillover on the links their zones cut, which here
is worth about 1.5 % of the effect.
