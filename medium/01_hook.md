# Switchbacks on an airline network: replicating Bojinov et al. and testing it against four rival designs

*Five ways to run an experiment when flights interfere with each other,
and how to choose between them.*

An airline wants to know whether a new fare rule raises revenue per
flight. The standard A/B test splits the flights in two: half get the
new rule, half keep the old one, and the difference between the two
averages is the effect. On an airline network that difference is
wrong by a wide margin. In the simulation below it recovers 64 % of
the true effect.

The cause is interference. Passengers move between flights on the same
route, so treating one flight also changes the outcomes of the others
on its route, and to a lesser degree those on routes to neighbouring
regions. In our network these spillovers make up 35 % of the effect of
switching the rule on everywhere. When half the flights on a route are
treated, the spillover lifts the control flights about as much as the
treated ones, and it drops out of their difference. Section 3 works
out why what remains is 64 % of the answer.

Switchback experiments are the usual way around this. Instead of
splitting flights, they move the whole network, or large parts of it,
between treatment and control over time. Bojinov, Simchi-Levi and Zhao
(*Management Science*, 2023) worked out how often such a design should
switch when the effect of a change lingers for a few days, and how to
analyse it without a model of the outcomes. We replicate their design
and test it against four alternatives on a simulated airline network:
complete randomization of flights, randomization of fixed clusters of
routes, a switchback of two pods in opposite phase, and a switchback
in which each cluster flips its own coin.
