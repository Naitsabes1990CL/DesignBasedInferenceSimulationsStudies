## Carryover changes the decision

Nobody knows in advance how many days a fare change keeps moving
bookings. So we ask what a longer carryover costs each design, and what
happens when the true carryover outlasts the m we assumed.

### The price of a longer memory

![Days to 80% power against the carryover order m.](../figures/post/14_days_by_carryover.png)

*Days for the randomization test to detect an effect of 0.47 with 80 %
probability.*

The whole-network switchback needs 46 days at m = 0, 92 at m = 1 and 122
at m = 2. The pod switchback needs 28 or fewer, 28 or fewer and 55, and
the regional switchback 28 or fewer, 39 and 55. World H is within 4 days
of these.

A larger m leaves fewer coins (56, 54 and 26 over 56 days) and drops
more days after each switch, which raises the weights of the days that
survive. The second cost explains why the whole-network switchback's
days double from m = 0 to m = 1 while its coins barely change: at m = 0
every day is usable with weight 2, while at m = 1 a day survives only if
it agrees with the day before, and most survivors carry weight 4.
Cluster and complete randomization never switch, so m costs them only
the first m days, and they still never reach 80 % power.

### When the effect outlasts m

In a second set of runs the effect fades but never stops. Each flight's
exposure follows

exposure today = φ · exposure yesterday + (1 − φ) · w today,

with φ = 0.5, and the outcome moves by θ times the exposure. A day of
treatment k days ago still adds θ · (1 − φ) · φ^k today, and with the
rule on forever these terms sum to θ, the long-run effect. A switchback
that assumes m compares windows of m + 1 days, so it sees only the first
m + 1 terms:

θ · (1 − φ) · (1 + φ + … + φ^m) = θ · (1 − φ^(m+1)).

The older terms come from earlier coins and cancel on average, so the
switchback captures 50 % of the long-run effect at m = 0, 75 % at m = 1
and 87.5 % at m = 2.

![Share of a lingering effect captured against the assumed carryover m.](../figures/post/10b_truncation.png)

*Autoregressive carryover with φ = 0.5. The dashed line is 1 −
0.5^(m+1).*

The simulation agrees: the whole-network switchback captures 51 %, 74 %
and 92 %, and the clustered switchbacks 49 %, 74 % and 88 to 89 %.
Cluster randomization captures 96 % to 99.5 % because it sees the effect
fully built up, but it cannot detect it.

### Choosing m

Bojinov et al. show that an m set too long keeps the estimator centred
and costs only precision, while one set too short changes what is
estimated. Moving from m = 1 to m = 2 costs the pod switchback at least
27 days and cuts its truncation bias from 26 % to 12 %; for the
whole-network switchback it costs 30 days and cuts the bias from 26 % to
8 %. If effects last for weeks, no switchback on this network sees them
in full.
