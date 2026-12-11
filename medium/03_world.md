## The simulated airline

To score a design we need a world where the true effect is known. Ours
is modelled loosely on the Chilean domestic market: one hub and 20
spoke routes from north to south, with 100 daily flights in total. The
unit of observation is a flight on a day.

![The network as a graph: a hub, 20 spokes, routes and neighbour links.](../figures/post/01_network.png)

*Each spoke is joined to the hub by its route and to the next spoke by
a neighbour link. Grey bands group the routes into clusters of two;
dark links cross a cluster border.*

### How the data are generated

![The outcome model and the value of every parameter.](../figures/post/e1_model.png)

*The outcome model of the simulation, with every parameter.*

The outcome of flight i on day t has two parts. The first is a
baseline: a level for its route (standard deviation 1), a level for
the flight itself (0.5), a shock shared by the whole network that day
(0.5) and noise for that flight on that day (1). The route and flight
levels never change during the test. The second part is what treatment
adds. Flight i gains its direct effect θ when it is treated (w = 1),
plus 0.5θ times the share s of the other flights on its route that are
treated, plus 0.05θ times the average treated share c of the adjacent
routes. A switch keeps acting for m more days, so each term is spread
over the last m + 1 days with weights ω proportional to 0.5^k. In
world C every flight has the same effect θ. In world H the direct
effect of flight i is θ + η_i, where the deviations η_i have a standard
deviation of 0.5 and average exactly zero.

Every term is drawn once and then frozen, so the only randomness left
is the assignment w. This is the design-based setup of Bojinov et al.
For each design, world, carryover order m (0, 1 or 2) and length (28,
56, 112 or 224 days) we draw 1,000 assignments.

### The effect the airline wants

The airline compares the rule live everywhere with the rule live
nowhere. Live everywhere, w, s and c equal 1 on every day and the
weights ω sum to 1, so flight i gains (θ + η_i) + 0.5θ + 0.05θ. Live
nowhere, it gains nothing. Since the η_i average zero, the global
effect, the average gain over flights, is

τ = (1 + 0.5 + 0.05) · θ = 1.55 · θ.

Spillover supplies 0.55 / 1.55, or 35 %, of it.

### Why randomizing flights recovers 64 %

Randomize flights, 50 treated and 50 in control, and compare the
averages. A treated flight and a control flight on the same route each
see about half their route-mates treated, so 0.5 · s cancels from
their difference, and so does 0.05 · c. Only θ survives, and θ / 1.55
is 64.5 % of τ. The draw is without replacement, so a treated flight's
route-mates come from 49 treated and 50 control flights; that lowers
the expected estimate to θ − 0.55 · θ / 99, or 64.2 % of τ. The
spillover leaves the comparison entirely, so no number of flights or
days brings it back.

### Clusters

Clustered designs randomize groups of g neighbouring routes, so a
flight's route-mates always share its arm and the route term is
captured in full. What leaks is the neighbour term across cluster
borders. With clusters of two routes, 45 % of the neighbour links
(weighted by flights) cross a border: the dark links in the network
chart. Across a cut link the neighbour's arm is unrelated to the
flight's own, so that slice cancels. The regional switchback loses
0.05 · θ · 0.45, or 1.5 % of τ. Cluster randomization and the pod
switchback treat exactly half of the 10 clusters, which raises the
loss to 1.6 %.

![Table of the simulation settings.](../figures/post/t2_parameters.png)
