## Who estimates the right thing?

![Share of the true effect each design recovers, by channel.](../figures/post/03_effect_decomposition.png)

*Share of the true effect each design's estimate centres on, split by
channel. Hatched parts are lost to interference. Exact formulas,
carryover m = 1.*

The chart draws the formulas of section 3 for the five main designs.
Each bar splits τ = 1.55θ into the direct effect θ, the same-route
spillover 0.5θ and the neighbour spillover 0.05θ. Every design recovers
the direct effect. Complete randomization loses both spillover channels
and centres on 64 % of τ. The clustered designs switch whole routes
together, so they keep the route channel and lose only part of the
neighbour channel: 1.6 % of τ for the pod switchback and cluster
randomization, 1.5 % for the regional switchback. The whole-network
switchback switches every flight at once and recovers all of it.

![Histograms of 1,000 estimates per design.](../figures/post/04_sampling_distributions.png)

*Estimates from 1,000 simulated 56-day experiments per design. The
dashed line is the true effect, 0.47. World C, θ = 0.3, m = 1.*

A bias moves the whole distribution, and the noise sets its width.
Complete randomization sits a third to the left of the truth. The two
clustered switchbacks are centred close to it and are the narrowest,
with standard deviations of 0.12 and 0.13. The whole-network switchback
is centred on the truth but almost twice as wide, at 0.21, and cluster
randomization is the widest at 0.39. The bias printed on each panel is
an average over 1,000 runs and carries a simulation error of 1 to 3
points, which is why the pod switchback shows −3 % against an exact −1.6
%. The scorecard in section 6 uses the exact values.

An airline runs one experiment, so what matters is how far a single
estimate typically lands from the truth. That distance combines both
parts, as the root mean squared error √(bias² + SD²). For the pod
switchback the bias is −0.0075 and the SD 0.124, which gives 0.12. For
the whole-network switchback, with no bias, it is the SD, 0.21. For
complete randomization a bias of −0.17 and an SD of 0.18 give 0.25. The
pod switchback's small bias therefore costs almost nothing, and its
typical error is about half that of the whole-network switchback.
Counting misses gives the same order: an estimate lands 20 % or more
below the truth in 24 % of pod-switchback experiments, 26 % for the
regional switchback, 35 % for the whole-network switchback, 43 % for
cluster randomization and 65 % for complete randomization.

Bias does not break the test of "no effect". A rule that changes nothing
also spills nothing, so complete randomization's randomization test
still raises a false alarm only 4.0 % of the time. The interval is what
suffers. In 200 runs per experiment length, its 95 % interval contained
the true effect in only 84 % to 88 % of runs, while the switchbacks'
intervals did so in 92.5 % to 97 %, within simulation error of 95 %.
