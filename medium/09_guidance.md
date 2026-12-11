## Choosing a design

![Which design to use in which situation.](../figures/post/07_decision_table.png)

*Recommendations for a network like this one. Days for an effect of 0.47
at carryover m = 1, randomization test.*

The table condenses sections 5 to 8. Behind it are five steps that carry
over to other networks.

First, map where the treatment leaks. On this network, passengers move
between flights on the same route and, more weakly, to neighbouring
regions. A cluster should contain every channel that is strong. The bias
that remains is the spillover that crosses cluster borders: with
clusters of two routes, 45 % of the neighbour links cross, and the
neighbour channel is 0.05θ, so the loss is about 1.5 % of τ. If you can
estimate the crossing share and the strength of the leaking channel, you
can compute this bias before running anything.

Second, if prices can change every day, switch clusters over time. The
pod switchback with clusters of two routes reached 80 % power in 28 days
or fewer, with a bias of 1.6 %. That bias is small next to the
experiment's own noise: its standard deviation of 0.12 is about a
quarter of the effect. If the clusters cannot be kept in opposite phase,
give each cluster its own coin; the regional switchback needed about 39
days.

Third, switch the whole network only when it has to move as one, and
budget about 13 weeks at m = 1. It is the one design with no spillover
bias, and it pays for that in precision.

Fourth, if prices must stay fixed for the whole test, cluster
randomization with the randomization test gives an honest answer, with
under 2 % bias, but on this network it did not detect the effect within
32 weeks. It needs many more clusters or a much larger effect.
Randomizing individual flights is never the right choice here: it loses
a third of the effect, and its intervals miss the truth too often.

Fifth, set m on the long side and test with the randomization test. An m
that is too short estimates only part of a lingering effect, while one
that is too long costs days but keeps the estimate centred. The
randomization test held its false-positive rate near 5 % for every
design that can reject. With carryover it needed fewer days than the
z-test (92 instead of 162 for the whole-network switchback at m = 1);
with none, the two tied.
