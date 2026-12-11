## The simulated airline

To score a design we need a world where the true effect is known. Ours
is modelled loosely on the Chilean domestic market: one hub and 20
spoke routes ordered from north to south, with 2 to 12 daily flights
per route and 100 flights in total. The unit of observation is a flight
on a day.

![The hub-and-spoke network with its two spillover channels.](../figures/post/01_network.png)

### The effect the airline wants

Start with a single flight. Let θ be its direct effect: how much its
outcome moves when that flight is treated and nothing else changes,
measured in the outcome's own units. Two more quantities describe its
surroundings on a given day. The first, s, is the share of the other
flights on its route that are treated, a number between 0 and 1. The
second, c, is the share of treated flights on the adjacent spokes,
weighted by how close they are. With w equal to 1 if the flight itself
is treated and 0 if it is not, the part of its outcome that treatment
moves is

θ · (w + 0.5 · s + 0.05 · c).

The two coefficients are the strengths of the spillovers: treating all
of a flight's route-mates is worth half its direct effect, and treating
all of its neighbours is worth a twentieth.

The airline's question compares two situations: the rule live
everywhere and the rule live nowhere. Everywhere, w, s and c all equal
1, so the expression is θ · (1 + 0.5 + 0.05). Nowhere, all three are 0
and the expression is 0. Every flight therefore gains the same amount,
and the average gain, the global effect, is

τ = 1.55 · θ.

So the answer is half again as large as the direct effect, and
spillover supplies 0.55 / 1.55, or 35 %, of it.

### Why randomizing flights recovers 64 %

Now suppose we randomize flights, 50 treated and 50 in control, and
compare the two averages. Take a treated flight and a control flight
on the same route. Each sees roughly half its route-mates treated, so
the term 0.5 · s is about the same in both and cancels from their
difference, and the same happens to 0.05 · c. What survives is the
direct effect θ, and θ / 1.55 is 64.5 % of τ.

The exact figure is a little lower. The draw is without replacement: a
treated flight's route-mates come from 49 other treated flights and 50
control flights, a control flight's from 50 and 49. Treated flights
therefore see slightly fewer treated neighbours than control flights,
and the expected estimate works out to θ − 0.55 · θ / 99 ≈ 0.994 · θ,
or 64.2 % of τ.

The spillover does not turn into noise that a longer test averages
away. It leaves the comparison entirely, so no number of flights or
days brings it back.

### Zones, and what they still lose

Cluster designs and zoned switchbacks randomize zones of g neighbouring
routes. Every flight on a route shares its zone's arm, so s equals w
and same-route spillover is captured in full. Neighbour spillover is
the remaining leak. Where two adjacent spokes fall into different
zones, the link between them crosses a boundary. The crossing share x
is the flight-weighted share of neighbour links that cross. It is 0
when nothing is cut and 1 when every link is; for zones of two routes,
x = 0.45.

In the regional switchback, each zone has its own coin. Across a cut
link, the neighbour is treated half the time whatever the flight's own
arm, so that slice of the neighbour term cancels, exactly as the route
term did under complete randomization. The design loses
0.05 · θ · x = 0.0225 · θ, which is 1.5 % of τ. The cluster design and
the pod switchback always treat exactly half of the G = 10 zones,
which tilts the draw as before and raises the loss by a factor of
G / (G − 1), to 1.6 %. Only the whole-network switchback cuts no link
and loses nothing.

### Noise, worlds and carryover

Without treatment, a flight's outcome is the sum of a route level
(standard deviation 1), a flight level (0.5), a daily shock shared by
the whole network (0.5) and flight-day noise (1). The route and flight
levels never change. A design that keeps each flight in one arm for
the whole test cannot average them away, which is why complete and
cluster randomization stay below 80 % power even at 224 days.

In world C every flight has the same effect θ. In world H flight
effects scatter around θ with a standard deviation of 0.5. The worlds
share the baseline and, in the simulation, the assignments, so any
difference between their results comes from heterogeneity alone.

A switch keeps acting for m more days, with the effect spread over the
m + 1 days in weights proportional to 0.5^k for k = 0, …, m. We run
m = 0, 1 and 2; section 7 shows how much the choice of m changes the
ranking.

The analysis is design-based, as in Bojinov et al.: the outcomes are
fixed numbers and only the assignment is random. For each design,
world, carryover order and horizon (28, 56, 112 or 224 days) we draw
1,000 assignments and record what the estimator and both tests report.

![Table of the simulation settings.](../figures/post/t2_parameters.png)
