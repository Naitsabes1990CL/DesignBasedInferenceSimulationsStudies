## The simulated airline

To score a design we need a world where the true effect is known. Ours
is modelled loosely on the Chilean domestic market: one hub and 20
spoke routes from north to south, with 100 daily flights in total. The
unit of observation is a flight on a day.

![The hub-and-spoke network with its two spillover channels.](../figures/post/01_network.png)

### The effect the airline wants

Let θ be a flight's direct effect, the change in its outcome when only
that flight is treated. On a given day, let w be 1 if the flight is
treated, s the share of the other flights on its route that are
treated, and c the share of treated flights on the adjacent spokes,
weighted by distance. Treatment moves the flight's outcome by

θ · (w + 0.5 · s + 0.05 · c).

Treating all of a flight's route-mates is worth half its direct
effect, and treating all of its neighbours a twentieth. The airline
compares the rule live everywhere (w, s and c all 1) with the rule
live nowhere (all 0), so every flight gains θ · (1 + 0.5 + 0.05) and
the global effect is

τ = 1.55 · θ.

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

### Zones

Zoned designs randomize groups of g neighbouring routes, so a flight's
route-mates always share its arm and the route term is captured in
full. What leaks is the neighbour term across zone borders. With zones
of two routes, 45 % of the neighbour links (weighted by flights) cross
a border, and across a cut link the neighbour's arm is unrelated to
the flight's own, so that slice cancels. The regional switchback loses
0.05 · θ · 0.45, or 1.5 % of τ. The cluster design and the pod
switchback treat exactly half of the 10 zones, which raises the loss
to 1.6 %.

### Noise, worlds and carryover

Without treatment, a flight's outcome is the sum of a route level
(standard deviation 1), a flight level (0.5), a daily shock shared by
the whole network (0.5) and flight-day noise (1). The two levels never
change. In world C every flight has the effect θ; in world H flight
effects scatter around θ with a standard deviation of 0.5. A switch
keeps acting for m more days, with weights proportional to 0.5^k for
k = 0, …, m, and we run m = 0, 1 and 2. As in Bojinov et al., the
analysis is design-based: the outcomes are fixed and only the
assignment is random. For each design, world, m and length (28, 56,
112 or 224 days) we draw 1,000 assignments.

![Table of the simulation settings.](../figures/post/t2_parameters.png)
