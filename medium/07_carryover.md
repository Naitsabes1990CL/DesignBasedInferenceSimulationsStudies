## Carryover changes the decision

So far m was a number we chose. In practice nobody knows how many days
a fare change keeps moving bookings. That raises two questions: what
does a longer carryover cost each design, and what happens when the
true carryover outlasts the m we assumed?

### The price of a longer memory

![Days to 80% power against the carryover order m.](../figures/post/14_days_by_carryover.png)

*Days for the randomization test to detect an effect of 0.47 with 80 %
probability.*

Every switchback slows down as m grows. The whole-network switchback
needs 46 days at m = 0, 92 at m = 1 and 122 at m = 2. The pod
switchback needs 28 days or fewer up to m = 1 and 55 at m = 2; the
regional switchback needs 28 or fewer, 39 and 55. World H is within 4
days of these numbers.

A larger m costs a switchback in two ways. It leaves fewer coins (56,
54 and 26 over 56 days), and it drops more days after each switch,
which pushes the weights of the surviving days up. The second cost
explains the jump from m = 0 to m = 1, where the coin count barely
moves yet SB-N's days double. With m = 0 every day is usable with
weight 2. With m = 1 a day survives only if it agrees with the day
before, which happens half the time, and most survivors carry weight
4. From m = 1 to m = 2 the coins halve, and the days rise again.

The zoned switchbacks pay the same costs from a better starting point.
The regional switchback has ten coins for every one of SB-N's, one per
zone. The pod switchback compares two halves of the network on the
same day, so a shock that hits the whole network cancels. Cluster and
complete randomization never switch, so m only removes their first m
days. They still never reach 80 % power within 224 days.

### When the effect outlasts m

Now suppose the effect never stops but fades. In a second set of runs
each flight's exposure to the rule builds up and decays day by day:

exposure today = φ · exposure yesterday + (1 − φ) · w today,

where w is 1 on treated days and 0 otherwise, and φ = 0.5. The outcome
moves by θ times the exposure, plus the same noise as before. A day of
treatment k days ago therefore still adds θ · (1 − φ) · φ^k today.
Keep the rule on forever and these contributions sum to
θ · (1 − φ) · (1 + φ + φ² + …), which is θ, because the geometric
series sums to 1 / (1 − φ). That long-run effect is what the airline
cares about.

A switchback that assumes carryover m compares windows of m + 1 days,
so it sees only the first m + 1 terms of that sum:

θ · (1 − φ) · (1 + φ + … + φ^m) = θ · (1 − φ^(m+1)).

The older terms come from earlier coins. On average they leave
treated and control windows with similar histories, so they cancel
from the comparison. The switchback therefore captures a share
1 − 0.5^(m+1) of the long-run effect: 50 % at m = 0, 75 % at m = 1 and
87.5 % at m = 2.

![Share of a lingering effect captured against the assumed carryover m.](../figures/post/10b_truncation.png)

*Autoregressive carryover with φ = 0.5. The dashed line is
1 − 0.5^(m+1).*

The simulation follows the formula. SB-N captures 51 %, 74 % and 92 %,
and the zoned switchbacks 49 %, 74 % and 88 to 89 %. The fixed design
CL(g2) captures between 96 % and 99.5 %, because it observes the
effect after it has fully built up, but it lacks the power to detect
it. With m set too short, a switchback estimates a shorter-run effect,
biased toward zero, and its test is valid for that smaller number.

### Choosing m

Bojinov et al. show that when m is set too long, the estimator still
centres on the effect and only precision suffers, while a value set
too short changes what is estimated. Our numbers put a price on each
side. Moving from m = 1 to m = 2 costs the pod switchback at least 27
more days (from 28 or fewer to 55) and cuts its truncation bias from
26 % to 12 %. For SB-N it costs 30 days (92 to 122) and cuts the bias
from 26 % to 8 %. If effects may last for weeks, no switchback on this
network sees them in full. Measuring the long-run effect would then
take a design fixed in time with many clusters, and this network does
not have enough of them to reach 80 % power.
