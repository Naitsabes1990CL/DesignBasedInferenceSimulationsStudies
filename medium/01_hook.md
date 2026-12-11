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
complete randomization of flights, randomization of fixed zones of
routes, a switchback of two pods in opposite phase, and a switchback
in which each zone flips its own coin.

The chart below scores eleven variants of these five designs on the
two things the airline cares about: whether the estimate centres on
the true effect, and how long the test must run to detect it.

![Scatter plot of bias against days to 80% power for eleven design variants.](../figures/post/05_tradeoff.png)

*Each dot is a design. Across: bias as a share of the true effect.
Up: days until the test detects an effect of 0.47 with 80 %
probability. Lower left is better.*

- The zoned switchbacks sit in the corner. The pod switchback with
  zones of two routes needs 28 days or fewer and the regional
  switchback about 39, both with a bias of about 1.5 %.
- Bojinov et al.'s whole-network switchback is the only unbiased
  design, but it needs about 92 days.
- Randomizing flights loses a third of the effect. Fixing zones for
  the whole test is nearly unbiased but never reaches 80 % power within
  224 days.
- The ranking is the same whether every flight responds alike or the
  effect varies from flight to flight. What can change it is carryover,
  the number of days an effect lingers after a switch.

The rest of the post builds up to that chart: the five designs, the
simulated network, the estimator and the two tests from the paper, the
results, the role of carryover, and a short guide to choosing a design.
