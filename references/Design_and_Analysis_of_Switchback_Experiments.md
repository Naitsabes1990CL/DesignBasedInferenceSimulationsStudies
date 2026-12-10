Design and Analysis of Switchback
Experiments
Iavor Bojinov
David Simchi-Levi
Jinglong Zhao
Working Paper 21-034

Design and Analysis of Switchback
Experiments
Iavor Bojinov
Harvard Business School
David Simchi-Levi
Massachusetts Institute of Technology
Jinglong Zhao
Massachusetts Institute of Technology
Working Paper 21-034
Copyright © 2020 by Iavor Bojinov, David Simchi-Levi, and Jinglong Zhao.
Working papers are in draft form. This working paper is distributed for purposes of comment and discussion only. It may
not be reproduced without permission of the copyright holder. Copies of working papers are available from the author.
Funding for this research was provided in part by Harvard Business School.

Design and Analysis of Switchback Experiments
Iavor Bojinov
TechnologyandOperationsManagementUnit,HarvardBusinessSchool,Boston,MA02163,ibojinov@hbs.edu
David Simchi-Levi
InstituteforData,Systems,andSociety,DepartmentofCivilandEnvironmentalEngineering,andOperationsResearch
Center,MassachusettsInstituteofTechnology,Cambridge,MA02139,dslevi@mit.edu
Jinglong Zhao
InstituteforData,Systems,andSociety,MassachusettsInstituteofTechnology,Cambridge,MA02139,jinglong@mit.edu
In switchback experiments, a firm sequentially exposes an experimental unit to a random treatment, mea-
sures its response, and repeats the procedure for several periods to determine which treatment leads to the
bestoutcome.Althoughpractitionershavewidelyadoptedthisexperimentaldesigntechnique,thedevelop-
ment of its theoretical properties and the derivation of optimal design procedures have been, to the best
of our knowledge, elusive. In this paper, we address these limitations by establishing the necessary results
to ensure that practitioners can apply this powerful class of experiments with minimal assumptions. Our
main result is the derivation of the optimal design of switchback experiments under a range of different
assumptionsontheorderofcarryovereffect—thatis,thelengthoftimeatreatmentpersistsinimpacting
theoutcome.Wecasttheexperimentaldesignproblemasaminimaxdiscreterobustoptimizationproblem,
identify the worst-case adversarial strategy, establish structural results for the optimal design, and finally
solve the problem via a continuous relaxation. For the optimal design, we derive two approaches for per-
forming inference after running the experiment. The first provides exact randomization based p-values and
thesecondusesafinitepopulationcentrallimittheoremtoconductconservativehypothesistestsandbuild
confidence intervals. We further provide theoretical results for our inferential procedures when the order of
the carryover effect is misspecified. For firms that possess the capability to run multiple switchback exper-
iments, we also provide a data-driven strategy to identify the likely order of carryover effect. To study the
empirical properties of our results, we conduct extensive simulations. We conclude the paper by providing
some practical suggestions.
1. Introduction
Academic scholars have appreciated the benefits that experimentation brings to firms for many
decades (March 1991, Sitkin 1992, Sarasvathy 2001, Thomke 2001, Kohavi and Thomke 2017).
However, widespread adoption of the practice has only taken off in the last decade, partly fueled
by the rapid cost reductions achieved by firms in the technology sector (Kohavi et al. 2007, 2009,
Azevedo et al. 2019, Kohavi et al. 2020). Most large firms now possess internal tools for experi-
1

2
mentation, and a growing number of smaller and more conventional companies are purchasing the
capabilities from third-party sellers that offer full-stack integration (Thomke 2020). These tools
typically allow simple “A/B” tests that compare the standard offering “A” to a new or improved
version “B”. The comparisons are made across a range of different business outcomes, and the
tests are usually conducted for at least a week. This simple practice has provided tremendous value
to firms (Koning et al. 2019). Some firms and authors, however, have recognized the limitations
of these simple A/B tests (Bojinov et al. 2020b). Principle amongst these is adequately handling
interference1 (the scenario where the assignment of one subject impacts another) or estimating
heterogeneous (or personalized) effects2.
In this paper, we simultaneously tackle both of these challenges by developing a theoretical
framework for the optimal design and analysis of switchback (or time series) experiments. In
switchbackexperiments,wesequentiallyexposeaunittoarandomtreatment,measureitsresponse,
and repeat the procedure for a fixed period of time (Robins 1986, Bojinov and Shephard 2019). By
administering alternate treatments to the same unit, we can directly estimate an individual level
causal effect and alleviate the challenges posed by interference.
There are two classes of applications where switchback experiments are widely used in practice.
The first arises when units interfere with each other either through a network or some more
complicated unknown structure. For example, consider a ride-hailing platform that wants to test
a new fare pricing algorithm’s effectiveness in a large city (Farronato et al. 2018). Administering
the test version to a subset of drivers can impact their behavior, which, in turn, could change the
behavior of drivers that are receiving the old version. Directly comparing the revenue generated
by the drivers across the two groups will likely provide a biased estimate of what would happen
if everyone were assigned to the new version compared to the old. Instead, practitioners treat the
city as a single aggregated unit and use a switchback experiment to estimate the intervention’s
effectiveness, thereby alleviating the problem caused by interference. A similar issue often arises
in revenue management when, for example, a retailer wants to test the effectiveness of a new
promotion planning algorithm (Ferreira et al. 2016). Administering the new version to a subset
of stock keeping units (SKU’s) cannibalizes the sales from the other SKU’s. Again comparing
the generated revenue across the two groups is unlikely to provide an accurate measure of the
promotion’s effectiveness. Instead, practitioners can treat all the SKU’s as a single aggregated unit
anduseaswitchbackexperimenttoobtainaccurateestimatesofthepromotion’seffectiveness.The
1Many online platforms and retail marketplaces have observed different levels of interference when the assignment
of one subject impacts another. See Kastelman and Ramesh (2018), Farronato et al. (2018), Glynn et al. (2020) for
online platforms (e.g., DoorDash, Lyft, Uber), and Caro and Gallien (2012), Ferreira et al. (2016), Ma et al. (2020)
for retail markets (e.g., AB InBev, Rue la la, Zara).
2See Nie et al. (2018), Deshpande et al. (2018), Hadad et al. (2019) for estimating heterogeneous effects.

3
second application arises when we have a limited number of experimental units, and we believe the
effects are likely to be heterogeneous. For example, Bojinov and Shephard (2019) used switchback
experiments to make causal claims about the relative effectiveness of algorithms compared with
humans at executing large financial trades across a range of financial markets. More generally,
psychologists and biostatisticians regularly use switchback experiments whenever studying the
effectiveness of an intervention on a single unit (e.g., Lillie et al. (2011) and Boruvka et al. (2018)).
There are three significant challenges to using switchback experiments. The first is that causal
estimators from switchback experiments have large variances as the precision is a function of the
total number of assignments. The second is that past interventions are likely to impact future
outcomes; this is often referred to as a carryover effect. Typically, many authors assume that there
are no carryover effects, e.g., Chamberlain (1982), Athey and Imbens (2018), and Imai and Kim
(2019), although some recent work has relaxed this assumption (Sobel 2012, Bojinov et al. 2020a).
The third is that standard super population inference - where people either assume a model for the
outcome3, or that the units are sampled from an infinitely large population - requires unrealistic
assumptions that fail to capture the problem’s personalized nature (Bojinov and Shephard 2019).
This paper’s main contributions are to address these three challenges and present a framework
that allows firms and researchers to run reliable switchback experiments. First, we derive optimal
designs for switchback experiments, ensuring that we can select a design that leads to the lowest
variance among the most popular class assignment mechanisms. Second, we assume the presence
of a carryover effect and show that our estimation and inference are valid both when the order
of carryover effect is correctly specified and misspecified, the later leading to a minor increase
in the variance. For practitioners and managers, we also propose a method to identify the order
of carryover effect by running a series of carefully designed switchback experiments. Finally, we
take a purely design-based perspective on uncertainty; that is, we treat the outcomes as unknown
but fixed (or equivalently, we condition on the set of potential outcomes) and assume that the
assignment mechanism is the only source of randomness (Abadie et al. 2020). The main benefit of
a design-based perspective is that the inference, and in turn the causal conclusions, do not depend
on our ability to correctly specify a model describing the phenomena we are studying, ensuring
that our findings are wholly non-parametric and robust to model misspecification (Imbens and
Rubin 2015, Chapter 5).
Thepaperisstructuredasfollows.InSection2wedefinethenotations,theassumptions,andthe
assignmentmechanismthatwe focus on,whichisreferred toastheregular switchback experiments.
3Forexample,WagerandXu(2019),Joharietal.(2020)assumethatthemarkettheyareexperimentingonisinan
equilibrium state, Glynn et al. (2020) assumes an underlying Markovian model for the outcomes, and Athey et al.
(2018), Eckles et al. (2016), Sussman and Airoldi (2017), Puelz et al. (2019) make assumptions on the structure of
the interference.

4
InSection3,wediscusshowtodesignaneffectiveregularswitchbackexperimentundertheminimax
rule. We cast the design problem as a minimax robust optimization problem. We identify the
worst-case adversarial strategy, establish structural results, and then explicitly find the optimal
design. In Section 4, we discuss how to perform inference and conduct statistical testing based
on the results obtained from an optimally designed switchback experiments. We propose an exact
test for sharp null hypotheses, and an asymptotic test for testing the average treatment effect.
We provide p-values and construct confidence intervals based on such two hypotheses tests. In
Section 5, we discuss cases when carryover effects are misspecified. We show that our estimation
andinferencestillremainvalid,withonlyalittlemorevariance.InSection6,werunsimulationsto
test the correctness and effectiveness of our proposed experiments under various simulation setups.
In Section 7, we discuss how to conduct hypothesis testing to identify the true order of carryover
effects. We give empirical illustrations on how to conduct a switchback experiment in practice. All
the proofs can be found in the Appendix.
2. Notations, Assumptions, and Regular Switchback Experiments
2.1. Assignment Paths and Potential Outcomes
Wefocusourdiscussiononasingleexperimentalunit.Forexample,thisunitcouldbearide-hailing
platform testing the effectiveness of a new fare pricing algorithm in a large city, or a retailer testing
the effectiveness of a new promotion planning algorithm over all its SKU’s. At each time point
t∈[T]={1,2,...,T}, we assign the unit to receive an intervention W ∈{0,1}. For example, one
t
experimental period could be several minutes to one hour for a ride-hailing platform or one to two
days for a retailer; the intervention could be a new pricing or promotion planning algorithm. In
some applications, external factors determine the time horizon, T; however, when T is not fixed,
Section 7.2, provides details for how the manager can determine an appropriate T.
Following convention, we say that the unit is assigned to treatment if W =1 and control when
t
W =0; in A/B testing terminology, “A” is control and “B” is treatment. The assignment path is
t
then the collection of assignments and is denoted using a vector notation whose dimensions are
specified in the subscript, W =(W ,W ,...,W )∈{0,1}T. We adopt the convention that W
1:T 1 2 T 1:t
standsforarandomassignmentpath,whilew standsforonerealizationoftherandomassignment
1:t
path. Though we focus on binary assignments, our results easily extend to more complex settings.
After administering the assigned intervention, we observed a corresponding outcome. For exam-
ple, this could be total traffic or total revenue generated during each experimental period. Let {t:
t(cid:48)}={t,t+1,...,t(cid:48)}.Followingtheextendedpotentialoutcomesframework,attimet∈[T],weposit
thatforeachpossibleassignmentpathw thereexistsacorrespondingpotentialoutcomedenoted
1:T
byY (w ).ThesetofallpotentialoutcomeswillthenbewrittenasY={Y (w )} .
t 1:T i 1:T t∈[T],w1:T∈{0,1}T

5
Figure1 Illustrator of assignment paths and potential outcomes when T =4. The green path stands for one
assignmentpathw =(1,1,0,0).ThetworeddotsstandfortwopotentialoutcomesthatareequalinExample3.
1:4
Example 1. When T =4, there are 16 assignment paths as shown in Figure 1. Associated with
each assignment path w are potential outcomes Y (w ),Y (w ),Y (w ),Y (w ). (cid:3)
1:4 1 1:4 2 1:4 3 1:4 4 1:4
Throughout this paper, we do not directly model the potential outcomes or impose a parametric
relationship with the assignment path; instead, we treat them as unknown but fixed quantities,
or, equivalently, we will implicitly condition on Y (Imbens and Rubin 2015, Chapter 5). The
benefit of this approach is that we can be completely agnostic to the outcome process, allowing
us to make nonparametric causal claims. To make inference possible, we rely on the variation
introducedbytherandomassignmentpath;thisiscommonlyreferredtoasfinite-sampleordesign-
based perspective. Unlike traditional sampling-based inference, our approach does not require a
hypothetical population from which we sampled our experimental units (Abadie et al. 2020).
Sincethepotentialoutcomesarefixedbutunknown,wecanassumethattheirabsolutevaluesare
bounded from above (Robins et al. 1999, Bai 2019, Li et al. 2020). Assumption 1 is almost always
satisfied, since it only assumes that the potential outcomes are bounded by the same constant B,
e.g., the total traffic or revenue generated from each experimental period is some finite amount.
Assumption 1 (Bounded Potential Outcomes). Assume that the potential outcomes are
bounded by some constant, i.e., ∃B>0,s.t.∀t∈[T],∀w∈{0,1}T,
|Y (w)|≤B
t
and denote Y∈[−B,B]T :=Y. In particular, knowledge about the magnitude of B is not required.

6
We further make the following two assumptions that limit the dependence of the potential
| outcomes | on assignment |     | paths. |     |     |     |     |     |     |     |     |     |     |
| -------- | ------------- | --- | ------ | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Assumption 2 (Non-anticipating Potential Outcomes). Assume for any t ∈ [T], w ∈
1:t
| {0,1}T, and | for | any w(cid:48) | ,w(cid:48)(cid:48) |       | ∈{0,1}T−t,    |       |     |                    |     |     |     |     |     |
| ----------- | --- | ------------- | ------------------ | ----- | ------------- | ----- | --- | ------------------ | --- | --- | --- | --- | --- |
|             |     |               | t+1:T              | t+1:T |               |       |     |                    |     |     |     |     |     |
|             |     |               |                    | Y     | (w ,w(cid:48) | )=Y   | (w  | ,w(cid:48)(cid:48) | ).  |     |     |     |     |
|             |     |               |                    | t     | 1:t           | t+1:T | t   | 1:t t+1:T          |     |     |     |     |     |
Assumption 2 states that the potential outcomes at time t do not depend on future treatments
(Bojinov and Shephard 2019, Basse et al. 2019, Rambachan and Shephard 2019). Since we control
the assignment mechanism, the design ensures that this assumption is satisfied.
Example 2 (Example 1 Continued). Under Assumption 2, Y (1,1,1,1) = Y (1,1,1,0). So
|     |     |     |     |     |     |     |     |     |     | 3   |     | 3   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
we use the red dot at Y (1,1,1) to stand for both Y (1,1,1,1) and Y (1,1,1,0). (cid:3)
|     |     |     | 3   |     |     |     | 3   |     |     | 3   |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Assumption 3 (No m-Carryover Effects). Assume there exists a fixed and given m, such
that for any t∈{m+1,m+2,...,T},w ∈{0,1}T−t+m+1, and for any w(cid:48) ,w(cid:48)(cid:48) ∈
|     |     |     |     |     |     | t−m:T |     |     |     |     | 1:t−m−1 | 1:t−m−1 |     |
| --- | --- | --- | --- | --- | --- | ----- | --- | --- | --- | --- | ------- | ------- | --- |
{0,1}t−m−1,
|     |     |     | Y   | (w(cid:48) | ,w  | )=Y   | (w(cid:48)(cid:48) |         | ,w    | ).  |     |     |     |
| --- | --- | --- | --- | ---------- | --- | ----- | ------------------ | ------- | ----- | --- | --- | --- | --- |
|     |     |     |     | t 1:t−m−1  |     | t−m:T | t                  | 1:t−m−1 | t−m:T |     |     |     |     |
Assumption 3 restricts the order of carryover effect (Laird et al. 1992, Senn and Lambrou 1998,
Bojinov and Shephard 2019, Basse et al. 2019). In many applications, Assumption 3 is satisfied;
however, practitioners must rely on their domain knowledge to choose an appropriate m. For
example, surge pricing on a ride-hailing platform is typically known not to carry over for more
than 1∼2 hours, depending on the city size (Garg and Nazerzadeh 2019). Stockpiling of bever-
age drinks induced by a promotion is typically consumed within a few days, due to the “pantry
effect” (Ailawadi and Neslin 1998, Bell et al. 1999). Assuming an incorrect m will not invalidate
the subsequent inference, but will lead to a little increase in variance. See Section 5 and 6.5 for
discussions. Moreover, we can always correctly identify m with a little more experimental budget.
| See Section | 7.1 | for discussions. |     |     |     |     |     |     |     |     |     |     |     |
| ----------- | --- | ---------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Under both Assumptions 2 and 3, we simplify notations as follows. For any t∈{m+1,...,T},
w ∈{0,1}m+1, and for any w(cid:48) ,w(cid:48)(cid:48) ∈{0,1}t−m−1, any w(cid:48) ,w(cid:48)(cid:48) ∈{0,1}T−t,
| t−m:t |     |     |            | 1:t−m−1 |            | 1:t−m−1 |                    |         |       | t+1:T              | t+1:T |     |     |
| ----- | --- | --- | ---------- | ------- | ---------- | ------- | ------------------ | ------- | ----- | ------------------ | ----- | --- | --- |
|       |     | Y   | (w(cid:48) | ,w      | ,w(cid:48) | )=Y     | (w(cid:48)(cid:48) |         | ,w    | ,w(cid:48)(cid:48) | ).    |     |     |
|       |     |     | t          |         | t−m:t      |         | t                  |         | t−m:t |                    |       |     |     |
|       |     |     | 1:t−m−1    |         |            | t+1:T   |                    | 1:t−m−1 |       | t+1:T              |       |     |     |
In the remainder of this paper, we will write Y (w ,w ,w )=Y (w ).
|         |            |     |     |             |     | t       | 1:t−m−1 | t−m:t  |       | t+1:T       | t   | t−m:t |        |
| ------- | ---------- | --- | --- | ----------- | --- | ------- | ------- | ------ | ----- | ----------- | --- | ----- | ------ |
| Example | 3 (Example |     | 2   | Continued). |     |         |         |        |       |             |     |       |        |
|         |            |     |     |             |     | Suppose |         | m = 1. | Under | Assumptions |     | 2 and | 3, the |
potential outcomes at the 2 red dots in Figure 1 are equal, i.e., Y (1,1,1)=Y (0,1,1). (cid:3)
|     |     |     |     |     |     |     |     |     | 3   |     | 3   |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

7
| 2.2. Causal | Effects |     |     |     |     |     |
| ----------- | ------- | --- | --- | --- | --- | --- |
In the potential outcomes approach to causal inference, any comparison of potential outcomes
p∈N,
has a causal interpretation. For any let 1 =(1,1,...,1) be a vector of p+1 ones; let
p+1
0 =(0,0,...,0) be a vector of p+1 zeros. In this paper, we focus on the average lag-p causal
p+1
effect of consecutive treatments on the outcome, defined for any p∈[T −1],
T
1 (cid:88)
(Y)=
|     |     | τ   |      | [Y (1 )−Y | (0 )]. | (1) |
| --- | --- | --- | ---- | --------- | ------ | --- |
|     |     | p   | T −p | t p+1     | t p+1  |     |
t=p+1
This estimand captures the effects of permanently deploying a new policy4, and has been widely
studied in the longitudinal experiments since the early work of Robins (1986).
Although we focus on an average causal effect, all of our results and analysis trivially extend to
(Y).
thetotalcausaleffect,whichdoesnotdividethesumbythenumberofestimands,i.e.,(T−p)τ
p
The optimal design as we will show in Section 3 will not be changed. We mainly focus on the p=m
case in this section. We refer to Section 5 when m is misspecified, and Section 7.1 to identify m.
The challenge of causal inference on switchback experiments is that we only observe one assign-
ment path. So in each period t, we observe at most either Y (1 ) or Y (0 ) (and sometimes
t p+1 t p+1
neither). To link the observed and potential outcomes, we assume there is only one version of
the treatment, and there is no non-compliance. Let wobs be the realized assignment path. Let
1:T
Yobs=Y (wobs) be the observed outcome at time t, under the realized assignment path wobs.
| t t          | 1:T        |             |     |     | 1:T |     |
| ------------ | ---------- | ----------- | --- | --- | --- | --- |
| 2.3. Regular | Switchback | Experiments |     |     |     |     |
It is the manager’s decision to decide the design of switchback experiments. In this paper, we
narrow our scope to the family of regular switchback experiments. This family of experiments are
| parameterized | by  |     |     |     |     |     |
| ------------- | --- | --- | --- | --- | --- | --- |
T={t
|     |     |     | =1<t | <t <...<t | }⊆[T], |     |
| --- | --- | --- | ---- | --------- | ------ | --- |
|     |     |     | 0 1  | 2         | K      |     |
where K ∈N belongs to the set of all positive integers, and T contains a total of K+1 integers.
| For the ease | of notations | also let t | =T +1. |     |     |     |
| ------------ | ------------ | ---------- | ------ | --- | --- | --- |
K+1
Definition 1 (Regular Switchback Experiments). For any K∈N and any T={t =1<
0
t <t <...<t }⊆[T], a regular switchback experiment T administers a probabilistic treatment
| 1 2         | K            |     |              |     |     |     |
| ----------- | ------------ | --- | ------------ | --- | --- | --- |
| at any time | t, given by: |     |              |     |     |     |
|             |              |     | (cid:40)1/2, |     | t∈T |     |
if
|     |     | Pr(W | =1)= |     |     | (2) |
| --- | --- | ---- | ---- | --- | --- | --- |
t
|     |     |     | 1{W | =1}, | if t∈/T |     |
| --- | --- | --- | --- | ---- | ------- | --- |
t−1
4What is typical in companies is that after the switchback experiment is finished, managers decide to permanently
deploy (or not to deploy) a new policy. So the unit is always exposed to treatment (or control) hereon.

8
Figure2 Two designs. The blue lines stand for the possible treatment assignments that a design could
administer. Left: regular switchback experiment (Example 4); Right: irregular switchback experiment (Example 5).
In words, the manager decides on a collection of randomization points, which consists of flipping
a fair coin at each period t∈{t ,...,t }. If the resulting flip at period t is heads, then the manager
|     |     |     | 0   | K   |     |     |     | k   |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
assigns the unit to treatment during periods (t ,t +1,...,t −1); otherwise, if tails, then the
|     |     |     |     |     | k   | k   | k+1 |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
manager assign the unit to control during periods (t ,t +1,...,t −1). The reason behind fair
|     |     |     |     |     |     | k k | k+1 |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
coin flips are the inherent symmetry and ignorance of the manager. When t∈T, the treatment
| probability | that leads | to the | smallest | variance | is  | 1/2. |     |     |     |     |
| ----------- | ---------- | ------ | -------- | -------- | --- | ---- | --- | --- | --- | --- |
| Example     | 4.         |        | T={t     |          |     |      |     |     |     |     |
When T =4, =1,t =3} corresponds to the following design: with proba-
|     |     |     |     | 0   | 1   |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
bility 1/4, W =(1,1,1,1); with probability 1/4, W =(1,1,0,0); with probability 1/4, W =
|     | 1:4 |     |     |     |     | 1:4 |     |     |     | 1:4 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
(0,0,1,1); with probability 1/4, W =(0,0,0,0). See Figure 2 (left figure). (cid:3)
1:4
| Example | 5.  |     |     |     |     |     |     |     |     |     |
| ------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Not all switchback experiments are regular. For example, when T =4: with prob-
ability 1/4, W =(1,1,1,0); with probability 1/4, W =(1,0,0,0); with probability 1/4, W =
|     | 1:4 |     |     |     |     | 1:4 |     |     |     | 1:4 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
(0,1,1,1); with probability 1/4, W =(0,0,0,1). See Figure 2 (right figure). (cid:3)
1:4
Any design of switchback experiment induces a probabilistic distribution over assignment paths
w ∈{0,1}T. Define a design of switchback experiment to be any η:{0,1}N →[0,1] such that
1:T
(cid:88)
∈{0,1}T.
|     |     |     | η(w )=1, |     |     | η(w | )≥0, | ∀w  |     |     |
| --- | --- | --- | -------- | --- | --- | --- | ---- | --- | --- | --- |
|     |     |     | 1:T      |     |     |     | 1:T  | 1:T |     |     |
w1:T∈{0,1}T
Explicitly, η(·) is the underlying discrete distribution of the random assignment path W . For
1:T
any regular switchback experiment T, we refer to the probability distribution using η (·).
T
|     | T,  |     |     | 2K+1 |     |     |     |     |     |     |
| --- | --- | --- | --- | ---- | --- | --- | --- | --- | --- | --- |
For any there are a total of many assignment paths, which are uniquely determined
by the values of W ,W ,...,W . The assignment path is random, and follows the probability
|              |        | t0 t1 | tK  |     |     |     |     |     |     |     |
| ------------ | ------ | ----- | --- | --- | --- | --- | --- | --- | --- | --- |
| distribution | η (·): |       |     |     |     |     |     |     |     |     |
T
(cid:40)
|     |      |     | 1/2K+1, | if  | ∀k∈{0,1,...,K},w |     | =w      | =...=w | ,   |     |
| --- | ---- | --- | ------- | --- | ---------------- | --- | ------- | ------ | --- | --- |
|     |      |     |         |     |                  |     | tk tk+1 | tk+1−1 |     |     |
|     | η (w | )=  |         |     |                  |     |         |        |     | (3) |
T 1:T
|     |     |     | 0,  | otherwise. |     |     |     |     |     |     |
| --- | --- | --- | --- | ---------- | --- | --- | --- | --- | --- | --- |
In the remainder of this paper, unless explicitly noted, all probabilities and expectations are taken
| with respect | to this | probability | distribution |     | η (·). |     |     |     |     |     |
| ------------ | ------- | ----------- | ------------ | --- | ------ | --- | --- | --- | --- | --- |
T

9
2.4. Estimation
Now that η T (·) is determined, following any realization of the assignment path W =w , we
1:T 1:T
| use the | Horvitz-Thompson |       |      | estimator |          | to estimate |      | the lag-p | effect:   |      |           |          |     |
| ------- | ---------------- | ----- | ---- | --------- | -------- | ----------- | ---- | --------- | --------- | ---- | --------- | -------- | --- |
|         |                  |       |      |           | T        | (cid:26)    | 1{w  |           |           | 1{w  |           | (cid:27) |     |
|         |                  |       |      | 1         | (cid:88) |             |      | =1        | }         |      | =0        | }        |     |
|         | τˆ (η            | ,w    | ,Y)= |           |          | Yobs        |      | t−p:t     | p+1 −Yobs |      | t−p:t p+1 |          | (4) |
|         | p                | T 1:T |      |           |          | t           |      |           |           | t    |           |          |     |
|         |                  |       |      | T −p      |          |             | Pr(W | =1        | )         | Pr(W | =0        | )        |     |
|         |                  |       |      |           | t=p+1    |             |      | t−p:t     | p+1       |      | t−p:t p+1 |          |     |
SincetheassignmentpathW israndom,thisHorvitz-Thompsonestimatorisrandom,aswell.We
1:T
emphasizethatestimatordependson(i)theprobabilitydistributionbehindtherandomassignment
path, (ii) the realization of the assignment path, and (iii) the potential outcomes.
| Example |     | 6.  |     |     |     |     |     |     |     |     |     |     |     |
| ------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Suppose T =4,p=m=1. See Figure 1. Suppose the assignments are probabilistic
and Pr(W t =1)=Pr(W t =0)=1/2,∀t∈[4]. With probability 1/16 the green assignment path is
administered, W =(1,1,0,0). The estimator is τˆ = 1{4Y (1,1)+0−4Y (0,0)}. (cid:3)
|     |     | 1:4 |     |     |     |     |     | 1   | 2   |     | 4   |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
3
It is well-known that the Horvitz-Thompson estimator is unbiased under the probabilistic treat-
ment assignment assumption, which is satisfied by regular switchback experiments.
Assumption 4 (Probabilistic Treatment Assignment). Assume for any t ∈ {p + 1 : T},
| both 0<Pr(W |     |       | =1  | ),Pr(W |       | =0  | )<1. |     |     |     |     |     |     |
| ----------- | --- | ----- | --- | ------ | ----- | --- | ---- | --- | --- | --- | --- | --- | --- |
|             |     | t−p:t | p+1 |        | t−p:t | p+1 |      |     |     |     |     |     |     |
It is easy to verify that regular switchback experiments satisfy Assumption 4, since the assign-
| ment | on the | firs period | is  | random, |     | i.e. Pr(W | =1)=1/2. |     |     |     |     |     |     |
| ---- | ------ | ----------- | --- | ------- | --- | --------- | -------- | --- | --- | --- | --- | --- | --- |
1
Theorem 1 (Unbiasedness of the Horvitz-Thompson Estimator). In a regular switch-
back experiment, under Assumptions 2 and 3, the Horvitz-Thompson estimator is unbiased for the
| average | lag-p | causal | effect | of consecutive |         | treatments |       | on outcome, |      | i.e., |     |     |     |
| ------- | ----- | ------ | ------ | -------------- | ------- | ---------- | ----- | ----------- | ---- | ----- | --- | --- | --- |
|         |       |        |        |                | E       | [τˆ        | (η ,W | ,Y)]=τ      | (Y). |       |     |     |     |
|         |       |        |        |                | W1:T∼ηT |            | p T   | 1:T         | p    |       |     |     |     |
The proof to Theorem 1 is standard, by checking the expectations. We defer its proof to Sec-
tion EC.3 in the Appendix. When m is misspecified, the above estimator is still meaningful with
| causal | interpretations. |     | See | Section | 5   | for a | discussion. |     |     |     |     |     |     |
| ------ | ---------------- | --- | --- | ------- | --- | ----- | ----------- | --- | --- | --- | --- | --- | --- |
2.5. Evaluation of Experiments: the Decision-Theoretic Framework
To evaluate the quality of a design of experiment, we adopt the decision-theoretic framework
(Berger 2013, Bickel and Doksum 2015). When the random design is η (·), the assignment path
T
W is random. For any realization of the assignment path w and any set of potential outcomes
| 1:T   |        |          |          |     |     |         |     |          | 1:T   |     |     |     |     |
| ----- | ------ | -------- | -------- | --- | --- | ------- | --- | -------- | ----- | --- | --- | --- | --- |
| Y, we | define | the loss | function |     |     |         |     |          |       |     |     |     |     |
|       |        |          |          | L(η | ,w  | ,Y)=(τˆ | (η  | ,w ,Y)−τ | (Y))2 |     |     |     |     |
|       |        |          |          |     | T   | 1:T     | p   | T 1:T    | p     |     |     |     |     |

10
| and the risk | function |     |       |            |           |      |     |     |     |     |     |     |
| ------------ | -------- | --- | ----- | ---------- | --------- | ---- | --- | --- | --- | --- | --- | --- |
|              |          |     | ,Y)=E |            |           | ,Y)] |     |     |     |     |     |     |
|              |          | r(η | T     |            | [L(η T ,W |      |     |     |     |     |     |     |
|              |          |     |       | W1:T∼ηT(·) |           | 1:T  |     |     |     |     |     |     |
(cid:88)
|     |     |     | =   |     | η (w  | )·(τˆ | (η ,w | ,Y)−τ | (Y))2 |     |     | (5) |
| --- | --- | --- | --- | --- | ----- | ----- | ----- | ----- | ----- | --- | --- | --- |
|     |     |     |     |     | T 1:T | p     | T     | 1:T   | p     |     |     |     |
w1:T∈{0,1}T
Such a risk function quantifies the expected loss incurred by one design of experiment. Since
the estimator is unbiased, the risk function also has a second interpretation: the variance of the
estimator. A design with lower risk is also a design whose estimator has a lower variance.
| Example | 7   | (Examples | 4   | and 6 Revisited). |     |          |     |                          |     |     |     |     |
| ------- | --- | --------- | --- | ----------------- | --- | -------- | --- | ------------------------ | --- | --- | --- | --- |
|         |     |           |     |                   |     | SupposeT |     | =4andp=m=1.AsinExample4, |     |     |     |     |
the experiment is T={1,3}. With probability 1/4, W =(1,1,0,0), and τˆ (T)= 1{2Y (1,1)−
|     |     |     |     |     |     |     | 1:4 |     |     | 1   | 2   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
3
2Y (0,0)}. So L(η ,w ,Y)= 1(Y (1,1)+Y (0,0)−Y (1,1)+Y (0,0)−Y (1,1)−Y (0,0))2. As in
| 4   |     | T˜  | 1:T | 2   | 2   | 3   |     | 3   |     | 4 4 |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
9
|     | T˜  |     |     |     |     |     |     |     |     | (T˜)= |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ----- | --- | --- |
Example 6, ={1,2,3,4}. With probability 1/16, W =(1,1,0,0), and τˆ 1{4Y (1,1)−
|     |     |     |     |      |     |     | 1:4 |     |     | 1 3 | 2        |     |
| --- | --- | --- | --- | ---- | --- | --- | --- | --- | --- | --- | -------- | --- |
|     |     |     | ,Y) | 1(3Y |     |     |     |     |     |     | (0,0))2. |     |
4Y (0,0)}. So L(η T ,w = (1,1)+Y (0,0)−Y (1,1)+Y (0,0)−Y (1,1)−3Y
| 4   |     |     | 1:T | 9   | 2 2 |     | 3   |     | 3   | 4   | 4   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
(cid:3)
Example 7 suggests that, even if the two realizations of the assignment path are the same and
T,T˜
the potential outcomes are the same, since the probability distributions are different, the
corresponding loss functions could be different. This motivates us to find a probability distribution
Y,
with a smaller expected loss against some which we will detail in Section 3.
3. Design of Regular Switchback Experiments under Minimax Rule
The minimax decision rule (Berger 2013, Wu 1981) finds an optimal design of experiment, such
that the worst-case risk against an adversarial selection of potential outcomes is minimized,
|     |        |     |          |           | (cid:88) |     |     |          |       | (Y))2. |     |     |
| --- | ------ | --- | -------- | --------- | -------- | --- | --- | -------- | ----- | ------ | --- | --- |
|     | minmax |     | r(η ,Y)= | minmax    |          | η   | (w  | )·(τˆ (w | ,Y)−τ |        |     | (6) |
|     |        |     | T        |           |          | T   | 1:T | p        | 1:T   | p      |     |     |
|     | T∈[T]  | Y∈Y |          | T∈[T] Y∈Y |          |     |     |          |       |        |     |     |
w1:T∈{0,1}T
The goal of this section is to find the optimal T∗ ⊆[T]. Throughout this section we assume
| perfect knowledge |     | of m | and assume | p=m. |     |     |     |     |     |     |     |     |
| ----------------- | --- | ---- | ---------- | ---- | --- | --- | --- | --- | --- | --- | --- | --- |
In practice, there is a trade-off between having too few randomization points ( corresponding to
small K) and too many (corresponding to large K). Intuitively, too many decreases the probability
ofobservinganassignmentpath1 or0 ,which,inturn,decreasestheamountofusefuldata.
|     |     |     |     | m+1 | m+1 |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
On the other hand, too few decreases the number of independent observations and reduces our
ability to produce reliable results. Both of these scenarios reduce our ability to draw valid causal
claims. To make switchback experiments useful in practice, we need to find the optimal number
of randomization points that allows us to draw valid inference while minimizing the variance. We
formalizethisgoalthroughtheminimaxframework,wherewetrytoderivethebestpossibledesign
| for the worse | possible |     | set of potential |     | outcomes. |     |     |     |     |     |     |     |
| ------------- | -------- | --- | ---------------- | --- | --------- | --- | --- | --- | --- | --- | --- | --- |

11
To solve the minimax problem, we start by focusing on the inner maximization part of (6). We
characterize the worst-case potential outcomes by identifying two dominating strategies for the
adversarial selection of potential outcomes. Denote Y+={Y (1 )=Y (0 )=B} and
|     |     |     |     |     |     |     |     | t m+1 |     | t m+1 |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ----- | --- | ----- | --- |
t∈{m+1:T}
| Y−={Y | (1    | )=Y | (0    | )=−B} |     |     |     |     |     |     |     |
| ----- | ----- | --- | ----- | ----- | --- | --- | --- | --- | --- | --- | --- |
|       | t m+1 |     | t m+1 |       |     |     |     |     |     |     |     |
t∈{m+1:T}
Lemma 1. Under Assumptions 1–3, Y+ and Y− are the only two dominating strategies for the
adversarial selection of potential outcomes. That is, for any T⊆[T] and for any Y∈Y,
|     |     |     | r(η ,Y+)≥r(η |     | ,Y); |     |     | r(η ,Y−)≥r(η |     | ,Y). |     |
| --- | --- | --- | ------------ | --- | ---- | --- | --- | ------------ | --- | ---- | --- |
|     |     |     | T            |     | T    |     |     | T            |     | T    |     |
Moreover, for any Y∈Y such that Y(cid:54)=Y+ or Y−, the above two inequalities are strict.
The proof of Lemma 1 and an implication of Lemma 1 can be found in Sections EC.4.2.2
| and EC.4.2.3, |     | respectively. |     |     |     |     |     |     |     |     |     |
| ------------- | --- | ------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Example 8 (Example 4 Continued). Suppose T =4, p=m=1, and T={1,3}. The risk
|     |     |     |     |     | ,Y) | (cid:80)4 |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --------- | --- | --- | --- | --- | --- |
function can be calculated by r(η = [(Y (1,1)+Y (0,0))2] + 2Y (1,1)2 + 2Y (0,0)2 +
|           |     |     |     |     | T   | t=2 | t   | t   |     | 3   | 3   |
| --------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| (cid:80)3 |     |     |     |     |     |     |     |     |     |     | Y   |
2 [(Y (1,1)+Y (0,0))(Y (1,1)+Y (0,0))]. The risk function is maximized by (only) at
| t=2 | t   |     | t   | t+1 |     | t+1 |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
(cid:3)
| Y t (1,1)=Y | t (0,0)=±B,∀t∈{2:4}. |     |     |     | This | is what | Lemma | 1 says. |     |     |     |
| ----------- | -------------------- | --- | --- | --- | ---- | ------- | ----- | ------- | --- | --- | --- |
Lemma1simplifiestheminimaxproblemin(6).Insteadofdirectlysolvingtheminimaxproblem,
we can now replace Y by either Y+ or Y−, and solve only a minimization problem.
Using Lemma 1, we now establish two structural results that limit the class of optimal designs
of regular switchback experiments. Lemma 2 states the optimal starting and ending structure;
Lemma 3 states the optimal middle-case structure. The proofs to Lemma 2 and Lemma 3 are
| deferred | to Sections |     | EC.4.3.1 | and | EC.4.3.2, | respectively. |     |     |     |     |     |
| -------- | ----------- | --- | -------- | --- | --------- | ------------- | --- | --- | --- | --- | --- |
Lemma 2. When Y=Y+ or Y=Y−, under Assumptions 1–3, any optimal design of experiment
T must satisfy
|     |     | t   | ≥m+2, |     |     | and |     |     | t   | ≤T −m. |     |
| --- | --- | --- | ----- | --- | --- | --- | --- | --- | --- | ------ | --- |
|     |     |     | 1     |     |     |     |     |     | K   |        |     |
Lemma 2 suggests that the first coin flip on period 1 should be followed by at least m periods
that do not flip a coin, and that the last coin flip should be followed by at least m periods that do
not flip a coin. It guarantees that the assignment path during {1:m+1} and during {T −m:T}
| are both | useful, | i.e., | 1   | or 0 | .   |     |     |     |     |     |     |
| -------- | ------- | ----- | --- | ---- | --- | --- | --- | --- | --- | --- | --- |
|          |         |       | m+1 | m+1  |     |     |     |     |     |     |     |
Lemma 3. When Y=Y+ or Y=Y−, under Assumptions 1–3, any optimal design of experiment
T
must satisfy
|     |     |     |     |     | t   | −t ≥m, | ∀k∈[K]. |     |     |     |     |
| --- | --- | --- | --- | --- | --- | ------ | ------- | --- | --- | --- | --- |
|     |     |     |     |     | k+1 | k−1    |         |     |     |     |     |

12
Lemma 3 suggests that in every consecutive m+1 periods, there could be at most 3 random-
ization points. This is because too many randomization points in every consecutive m+1 periods
decreases the chance of observing an useful assignment path of 1 or 0 . Lemma 3 formalizes
|     |     |     |     |     |     |     |     | m+1 |     | m+1 |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
such intuition, and suggests that when m grows large, the optimal design randomizes less often.
Lemmas2and3restrictthespaceofpossibleoptimalregularswitchbackexperimenttoasmaller
| class | of switchback |     | experiments, |     | which | we  | define below. |     |     |     |     |     |     |
| ----- | ------------- | --- | ------------ | --- | ----- | --- | ------------- | --- | --- | --- | --- | --- | --- |
Definition 2 (Persistent Switchback Experiments). Wesayaregularswitchbackexper-
| iment | T is persistent, |         | if  | it satisfies |     | the following | three conditions, |      |     |         |     |     |     |
| ----- | ---------------- | ------- | --- | ------------ | --- | ------------- | ----------------- | ---- | --- | ------- | --- | --- | --- |
|       |                  | t ≥m+2; |     |              |     | t ≤T          | −m;               | t −t | ≥m, | ∀k∈[K]. |     |     |     |
|       |                  | 1       |     |              |     | K             |                   | k+1  | k−1 |         |     |     |     |
,Y).
For persistent switchback experiments, we can explicitly calculate the risk function r(η T
Theorem 2 (Risk Function). When Y = Y+ or Y = Y−, under Assumptions 1–3, the risk
| function | for | any persistent |          | switchback |     | experiment | is given        | by  |     |          |     |      |          |
| -------- | --- | -------------- | -------- | ---------- | --- | ---------- | --------------- | --- | --- | -------- | --- | ---- | -------- |
|          |     |                | (cid:40) |            |     |            |                 |     |     |          |     |      | (cid:41) |
|          |     | 1              |          | K+1        |     |            |                 |     |     | K        |     |      |          |
| ,Y)=     |     |                |          | (cid:88)   |     |            |                 |     |     | (cid:88) |     |      |          |
| r(η      |     |                | 4        | (t         | −t  | )2+8m(t    | −t )+4m2K−4m2+4 |     |     | [(m−t    | +t  | )+]2 | B2       |
| T        | (T  | −m)2           |          | k          | k−1 |            | K 1             |     |     |          | k   | k−1  |          |
|          |     |                |          | k=1        |     |            |                 |     |     | k=2      |     |      |          |
(7)
Theorem 2 explicitly describes the risk function of any optimal design of regular switchback
experiments, which lies in the class of persistent switchback experiments. The proof of Theorem 2
| is deferred | to  | Section | EC.4.4 |     | in the | appendix. |     |     |     |     |     |     |     |
| ----------- | --- | ------- | ------ | --- | ------ | --------- | --- | --- | --- | --- | --- | --- | --- |
(cid:80)K+1(t
To understand the risk function in (7), note that the first summation of the squares −
|     |     |     |     |     |     |     |     |     |     |     |     | k=1 | k   |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
t )2 suggests that the gap between two consecutive randomization points should not be too big;
k−1
|     |     |     |     |     |     | (cid:80)K |     | )+]2 |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --------- | --- | ---- | --- | --- | --- | --- | --- |
while the last summation of the squares [(m−t +t suggests that the gap should not
|     |     |     |     |     |     |     | k=2 k | k−1 |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | ----- | --- | --- | --- | --- | --- | --- |
be too small. Such a contrast formalized the trade-off that we have described earlier in this section.
Based on the risk function in (7), we are able to describe the optimal design, as we state in the
next Theorem.
| Theorem |     | 3   |     | Design). |     |     |     |     |     |     |     |     |     |
| ------- | --- | --- | --- | -------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
(Optimal Under Assumptions 1–3, the optimal solution to the design
of regular switchback experiment as we have introduced in (6) is equivalent to the optimal solution
| to the | following | subset   | selection |     | problem. |     |              |     |          |     |         |          |     |
| ------ | --------- | -------- | --------- | --- | -------- | --- | ------------ | --- | -------- | --- | ------- | -------- | --- |
|        |           | (cid:40) |           |     |          |     |              |     |          |     |         | (cid:41) |     |
|        |           |          | K         |     |          |     |              |     | K−1      |     |         |          |     |
|        |           | (cid:88) |           |     |          |     |              |     | (cid:88) |     |         |          |     |
|        | min       | 4        | (t        | −t  | )2+8m(t  | −t  | )+4m2K−4m2+4 |     | [(m−t    |     | +t )+]2 |          | (8) |
|        |           |          | k+1       | k   |          | K   | 1            |     |          | k+1 | k       |          |     |
T⊂[T]
|     |     | k=0 |     |     |     |     |     |     | k=1 |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
In particular, when m=0 then T∗={1,2,3,...,T}; when m>0, and if there exists n≥4∈N, s.t.
| T =nm, | then | T∗={1,2m+1,3m+1,...,(n−2)m+1}. |     |     |     |     |     |     |     |     |     |     |     |
| ------ | ---- | ------------------------------ | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

13
T∗
The optimal design under two remarkable special cases are, when m=0, ={1,2,3,...,T};
T∗={1,3,4,...,T
and when m=1, −1}. When managers believe there to be very little carryover
effect, the optimal designs are almost the same. Moreover, Theorem 3 presents the optimal design
in a class of perfect cases when the time horizon split into several epochs. In practice, selecting
T is part of the design of the experiment; our recommendation is to pick a T that satisfies the
| conditions | in  | Theorem | 3. See | Section | 7.2. |     |     |     |     |     |     |     |
| ---------- | --- | ------- | ------ | ------- | ---- | --- | --- | --- | --- | --- | --- | --- |
We can also find the optimal design for other imperfect cases by solving (8); however, since
there are integrality issues in the subset selection problem, the discussion of optimal design in such
imperfect cases are rather technical. We defer to Section EC.4.5 in the appendix to discuss such
details. The proof of Theorem 3 is deferred to Section EC.4.5.1 in the appendix.
Example 9 (An Optimal Design). When T =12, p=m=2, the optimal design of regular
| switchback | experiment |     | is T∗={1,5,7,9}. |     |     | See Table | 1.  | (cid:3) |     |     |     |     |
| ---------- | ---------- | --- | ---------------- | --- | --- | --------- | --- | ------- | --- | --- | --- | --- |
Table1 AnexampleoftheoptimaldesignT∗ versusanarbitrarydesignT˜ whenT=12andp=m=2.
|     | 1        | 2   | 3   | 4   | 5        | 6   | 7        | 8   | 9        | 10  | 11  | 12  |
| --- | -------- | --- | --- | --- | -------- | --- | -------- | --- | -------- | --- | --- | --- |
| T∗  | (cid:88) | −   | −   | −   | (cid:88) | −   | (cid:88) | −   | (cid:88) | −   | −   | −   |
T˜
|     | (cid:88) | −   | −   | (cid:88) | −   | −   | (cid:88) | −   | −   | (cid:88) | −   | −   |
| --- | -------- | --- | --- | -------- | --- | --- | -------- | --- | --- | -------- | --- | --- |
Eachcheckmarkbeneathatimeperiodtindicatesthattisarandomizationpoint.
It is worth noting that both the causal estimand and the Horvitz-Thompson estimator involve
consecutive treatments or controls for m+1 periods. By contrast, Theorem 3 suggests that the
optimal design have epochs of equal length m (ignoring the first and last epoch).
At a first sight this is counter-intuitive. Intuitively, each epoch should contain at least m+1
periods so there exist periods that always have consecutive treatments 1 or 0 and always
|     |     |     |     |     |     |     |     |     |     | m+1 | m+1 |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
t˜=4,7,10
generate useful data; e.g., periods in the third row of Table 1. However, even if each
epoch had m+1 periods, there are still many periods that do not always generate useful data (e.g.,
| periods | t˜=5,6,8,9); |     | invalidating | this | intuition. |     |     |     |     |     |     |     |
| ------- | ------------ | --- | ------------ | ---- | ---------- | --- | --- | --- | --- | --- | --- | --- |
To understand the implications of Theorem 3, the correct intuition is the there is a trade-off
between too many and too few randomization points. Due to the inherent underlying discrete
convexity nature behind the minimax problem (6), the optimum balances randomization frequency
| between | the       | two extremes. |             | Theorem | 3, quantifies |     | this balance. |     |     |     |     |     |
| ------- | --------- | ------------- | ----------- | ------- | ------------- | --- | ------------- | --- | --- | --- | --- | --- |
| 4.      | Inference | and           | Statistical |         | Testing       |     |               |     |     |     |     |     |
After designing and running the experiment, we obtain two time series. The first is the observed
assignmentpathwobs,andthesecondisthecorrespondingobservedoutcomesYobs .SeeFigure3.
|     |     | 1:T |     |     |     |     |     |     |     |     | p+1:T |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ----- | --- |
To draw inference from this data we propose two methods, the exact inference and the asymptotic
| inference, | as  | we detail | below. |     |     |     |     |     |     |     |     |     |
| ---------- | --- | --------- | ------ | --- | --- | --- | --- | --- | --- | --- | --- | --- |

14
Figure3 Illustrator of the observed assignment path wobs (blue and red dots) and the observed outcomes
1:T
Yobs (black curve). The dashed lines are the potential outcomes under consecutive treatments / controls.
p+1:T
Throughout this section we assume perfect knowledge of m, i.e., p=m, and we will write τ
m
and τˆ to stand for τ and τˆ , respectively. When m(cid:54)=p, our inference methods are still valid. See
| m   | p   | p   |     |     |     |
| --- | --- | --- | --- | --- | --- |
Section 5 for a discussion, and see Section 6.5 for a numerical example.
| 4.1. Exact | Inference |     |     |     |     |
| ---------- | --------- | --- | --- | --- | --- |
We propose an exact non-parametric test for the sharp null of no causal effect at every time point
|     | H   | :Y (1 )−Y (0 | )=0 | for all t=1,2,...,T. | (9) |
| --- | --- | ------------ | --- | -------------------- | --- |
|     |     | 0 t m+1 t    | m+1 |                      |     |
This will be tested against a portmanteau alternative. The sharp null hypothesis implies that
Y (wobs )=Y (w(cid:48) ) for all w(cid:48) ∈{0,1}t; that is, regardless of the assignment path w(cid:48)
| t t−m:t       | t t−m:t  | t−m:t              |     |     | t−m:t |
| ------------- | -------- | ------------------ | --- | --- | ----- |
| we would have | observed | the same outcomes. |     |     |       |
We can conduct exact tests by using the known assignment mechanism to simulate new assign-
mentpaths.Algorithm1providesthedetailsofhowtoimplementit.Inparticular,underthesharp
nullhypothesisofnotreatmenteffect(9),anyassignmentpathw[i] leadstothesameobservedout-
1:T
comes. So in Step 3, we always plug in the same observed outcomes Yobs . To obtain a confidence
p+1:T
interval, we propose inverting a sequence of exact hypothesis tests to identify the region outside of
which (9) is violated at the prespecified nominal level (Imbens and Rubin 2015, Chapter 5).

15
Algorithm 1 Algorithm for performing a sharp-null hypothesis test
Require: Fix I, total number of samples drawn.
1: for i in 1:I do
2: Sample a new assignment path w[i] according to the assignment mechanism.
1:T
3: Hold Yobs unchanged. Compute τˆ[i] according to (4),
p+1:T
(cid:40) (cid:41)
1 (cid:88) T 1{w[i] =1 } 1{w[i] =0 }
τˆ[i]= Yobs t−m:t m+1 −Yobs t−m:t m+1 .
T −m t Pr(W =1 ) t Pr(W =0 )
t−m:t m+1 t−m:t m+1
t=m+1
4: end for
5: Compute pˆ =I−1
(cid:80)I 1(cid:8)(cid:12)
(cid:12)τˆ[i]
(cid:12)
(cid:12)>|τˆ|
(cid:9)
F i=1
6: return pˆ , the estimated p-value. For large I, this is exact.
F
4.2. Asymptotic Inference
Now we introduce the asymptotic inference method, which tests the following null hypothesis
T
1 (cid:88)
H :τ = [Y (1 )−Y (0 )]=0. (10)
0 m T −m t m+1 t m+1
t=m+1
The testing of such null hypothesis is based on the Horvitz-Thompson estimator in (4) being
asymptotically Gaussian. Below we introduce how to conduct asymptotic inference.
Assume n = T/,≥ 4 is an integer, then under the optimal design as shown in Theorem 3,
the assignment path is determined by the realizations at W ,W ,...,W . To make
1 2m+1 (n−2)m+1
the dependence on randomization clear, denote the following notations. Let N be the set of
0
all non-negative integers. For any k ∈N , let Y¯ (1 )= (cid:80)(k+2)m Y (1 ) and Y¯ (0 )=
0 k m+1 t=(k+1)m+1 t m+1 k m+1
(cid:80)(k+2)m Y (0 ). Moreover, let Y¯obs = (cid:80)(k+2)m Yobs be the summation of observed out-
t=(k+1)m+1 t m+1 k t=(k+1)m+1 t
comes.
Theorem 4 (Variance of the Horvitz-Thompson Estimator). Under Assumptions 1–3,
if n=T/m≥4 is an integer, then under the optimal design as shown in Theorem 3, the variance
of the Horvitz-Thompson estimator, Var(τˆ ), is
m
(cid:40)
1
Var(τˆ )= Y¯ (1 )2+Y¯ (0 )2+2Y¯ (1 )Y¯ (0 )
m (T −m)2 0 m+1 0 m+1 0 m+1 0 m+1
n−3
+ (cid:88)(cid:2) 3Y¯ (1 )2+3Y¯ (0 )2+2Y¯ (1 )Y¯ (0 ) (cid:3)
k m+1 k m+1 k m+1 k m+1
k=1
+Y¯ (1 )2+Y¯ (0 )2+2Y¯ (1 )Y¯ (0 )
n−2 m+1 n−2 m+1 n−2 m+1 n−2 m+1
(cid:41)
n−3
+ (cid:88) 2 (cid:2) Y¯ (1 )+Y¯ (0 ) (cid:3) · (cid:2) Y¯ (1 )+Y¯ (0 ) (cid:3) (11)
k m+1 k m+1 k+1 m+1 k+1 m+1
k=0

16
Theorem 4 provides the variance of the estimator. Since we never observe all the potential
outcomes, many of the cross-product terms from the variance can never be estimated. As an
alternative, we provide the following two upper bounds, and detail two unbiased estimators of such
| two       | upper | bounds, | respectively. |     |     |     |     |     |     |     |     |     |     |
| --------- | ----- | ------- | ------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Corollary |       |         | 1.            |     |     |     |     |     |     |     |     |     |     |
UndertheconditionsinTheorem4,thereexisttwoupperboundsforthevariance
of the Horvitz-Thompson estimator, Var(τˆ ) ≤ VarU1(τˆ ) ≤ VarU2(τˆ ). These two upper bounds
|     |     |     |     |     |     |     | m   | m   |     |     | m   |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
VarU1(τˆ ) and VarU2(τˆ ) can be estimated by σˆ2 and σˆ2 , respectively, where
|     | m   |     |     | m   |     |     | U1  | U2  |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
(cid:40)
|     |       | 1    |            |     | n−3                    |     |      |          |     |           |     |     |     |
| --- | ----- | ---- | ---------- | --- | ---------------------- | --- | ---- | -------- | --- | --------- | --- | --- | --- |
| σˆ2 |       |      | 6(Y¯obs)2+ |     | (cid:88) 24(Y¯obs)21{W |     |      |          |     | }+6(Y¯obs | )2  |     |     |
|     | =     |      |            |     |                        |     |      | =W       |     |           |     |     |     |
|     | U1 (T | −m)2 |            | 0   |                        | k   | km+1 | (k+1)m+1 |     |           | n−2 |     |     |
k=1
(cid:41)
n−3
(cid:88) 16Y¯obsY¯obs1{W
|     |     |     |     |     |     | +   |     |     |      | =W  |          | =W       | } , |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | ---- | --- | -------- | -------- | --- |
|     |     |     |     |     |     |     | k   | k+1 | km+1 |     | (k+1)m+1 | (k+2)m+1 |     |
k=0
and
|     |     |       |         | (cid:40)   |     |                        |     |      |     |          |           | (cid:41) |     |
| --- | --- | ----- | ------- | ---------- | --- | ---------------------- | --- | ---- | --- | -------- | --------- | -------- | --- |
|     |     |       | 1       |            |     | n−3                    |     |      |     |          |           |          |     |
|     |     |       |         | 8(Y¯obs)2+ |     | (cid:88) 32(Y¯obs)21{W |     |      |     |          | }+8(Y¯obs |          |     |
|     |     | σˆ2 = |         |            |     |                        |     |      | =W  |          |           | )2 .     |     |
|     |     | U2    | (T −m)2 |            | 0   |                        | k   | km+1 |     | (k+1)m+1 |           | n−2      |     |
k=1
Moreover, σˆ2 and σˆ2 are unbiased, i.e., E[σˆ2 ]=VarU1(τˆ ), and E[σˆ2 ]=VarU2(τˆ ).
|     |     | U1  | U2  |     |     |     | U1  |     | m   |     | U2  | m   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Corollary 1 provides the foundation to make conservative inference. We make the following
| technical |     | assumption |     | for the asymptotic |     | normal | distribution |     | to  | hold. |     |     |     |
| --------- | --- | ---------- | --- | ------------------ | --- | ------ | ------------ | --- | --- | ----- | --- | --- | --- |
Assumption 5 (Non-negligible Variance). Assume that the randomization distribution has
| a non-negligible |     |     | variance, | i.e., |     |        |          |     |     |     |     |     |      |
| ---------------- | --- | --- | --------- | ----- | --- | ------ | -------- | --- | --- | --- | --- | --- | ---- |
|                  |     |     |           |       |     | Var(τˆ | )≥Ω(n−1) |     |     |     |     |     | (12) |
m
In particular, one sufficient condition for (12) is to assume that all the potential outcomes are
positive, i.e., there exists some constant b>0, such that ∀t∈[T],∀w ∈{0,1}T, Y (w )≥b.
|     |     |     |     |     |     |     |     |     |     | 1:T |     | t 1:T |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ----- | --- |
Intuitively, the key to Central Limit Theorem is that all the variables roughly have the same
order of variance, i.e., there cannot be a small number of variables such that their variances make
the majority of the sum. Assumption 5 suggests that the variance is large enough, such that it
| cannot | come | from | only | a few | of the | time periods. |     |     |     |     |     |     |     |
| ------ | ---- | ---- | ---- | ----- | ------ | ------------- | --- | --- | --- | --- | --- | --- | --- |
Theorem 5 (Asymptotic Normality). Let m be fixed. For any n≥4∈N, define an n-replica
experiment such that there are T =nm time periods. We take the optimal design as in Theorem 3
whose randomization points are at T∗={1,2m+1,3m+1,...,(n−2)m+1}. Under Assumptions 2–
3, and under Assumption 5, the limiting distribution of the Horvitz-Thompson estimator in the

17
n-replica experiment has an asymptotic normal distribution. That is, let Var(τˆ ) be defined in
m
| Theorem | 4. As n→+∞, |     |     |     |     |     |     |     |     |     |
| ------- | ----------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
τˆ −τ
|     |     |     |     | m   | m   | D   |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
−→ N(0,1).
(cid:112)
|     |     |     |     | Var(τˆ |     | )   |     |     |     |     |
| --- | --- | --- | --- | ------ | --- | --- | --- | --- | --- | --- |
m
In particular, Theorem 5 does not require Var(τˆ ) to converge as n→+∞.
m
To conduct inference, we replace Var(τˆ ) by σˆ2, one of the two bounds provided in Corollary 1.
m
√
Define the test statistic to be z =|τˆ |/ σˆ2. When the alternative hypothesis is two-sided, the
m
estimatedp-valueisgivenbypˆ =2−2Φ(z),whereΦistheCDFofastandardnormaldistribution.
N
The proofs of Theorem 4, Corollary 1, and Theorem 5 are deferred to Sections EC.5.2, EC.5.3,
| and EC.5.4 | in the Appendix, |       | respectively. |              |     |     |     |     |     |     |
| ---------- | ---------------- | ----- | ------------- | ------------ | --- | --- | --- | --- | --- | --- |
| 5. A       | Discussion       | about |               | Misspecified |     | m   |     |     |     |     |
So far we have discussed cases when m is correctly specified. When m is misspecified, the esti-
mation and inference are still valid and meaningful. We will detail below cases when m is either
| overestimated | m<p,    | or underestimated |     | m>p. |     |     |     |     |     |     |
| ------------- | ------- | ----------------- | --- | ---- | --- | --- | --- | --- | --- | --- |
| 5.1. Causal   | Effects |                   |     |      |     |     |     |     |     |     |
When m is overestimated, m<p. Due to Assumption 3, Y (1 )=Y (1 ),∀t∈{p+1:T}, so
|           |               |                |     |           |        |         | t p+1 | t m+1 |     |     |
| --------- | ------------- | -------------- | --- | --------- | ------ | ------- | ----- | ----- | --- | --- |
| the lag-p | causal effect | is essentially |     | the lag-m | causal | effect. |       |       |     |     |
When m is underestimated, m>p. The lag-p effect in (1) is not well defined. Instead, we define
the m-misspecified lag-p causal effect that pads the p+1 assignments with the earlier observed
treatments.
(cid:40)
m
|          | 1   | (cid:88) (cid:2) |           |     |     |           | (cid:3) |     |     |     |
| -------- | --- | ---------------- | --------- | --- | --- | --------- | ------- | --- | --- | --- |
| τ(m)(Y)= |     |                  | Y (wobs   | ,1  | )−Y | (wobs     | ,0 ) +  |     |     |     |
| p        |     |                  | t 1:t−p−1 | p+1 |     | t 1:t−p−1 | p+1     |     |     |     |
T −p
t=p+1
(cid:41)
T
|     |     |     |     | (cid:88) | (cid:2) |             |        |             | (cid:3) |        |
| --- | --- | --- | --- | -------- | ------- | ----------- | ------ | ----------- | ------- | ------ |
|     |     |     |     |          | Y       | (wobs       | ,1 )−Y | (wobs       | ,0 )    | . (13) |
|     |     |     |     |          |         | t t−m:t−p−1 | p+1    | t t−m:t−p−1 | p+1     |        |
t=m+1
Thisisaspecialcaseoftheweightedlag-pcausaleffectintroducedinBojinovandShephard(2019).
τ(m)(Y)
Similarly to the average lag-p causal effect, captures how administering p+1 consecutive
p
treatments as opposed to p+1 consecutive controls impact the outcomes at time t, conditional on
the observed assignment path up to time t−p−1. See Section 6.5 for numerical results.
5.2. Estimator
When m is overestimated (m < p) Theorem 1 still holds, i.e., E[τˆ ] = τ (Y) = τ (Y). When m
|     |     |     |     |     |     |     |     | p p | m   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
is underestimated (m > p), sometimes we have to slightly augment the results and study the
| conditional | expectation. |     |     |     |     |     |     |     |     |     |
| ----------- | ------------ | --- | --- | --- | --- | --- | --- | --- | --- | --- |

18
:[T]→T
Define f to be the “determining randomization point of period t,”
T
|     |     |     |     |     |     | f (t)=max{j|j∈T,j≤t} |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | -------------------- | --- | --- | --- | --- | --- |
T
such that, it is the realization at time f T (t) that uniquely determines the assignment at time t,
i.e. W =W ,∀t∈[T]. See Example 10 for an illustration of f (·). When T is clear from the
|     | t   | fT(t) |     |     |     |     |     |     | T   |     |     |
| --- | --- | ----- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
context we drop the subscript and use f(·)=f (·). Depending on if f(t−p)≤t−m, we establish
T
| an analogy |     | of Theorem    |     | 1 for | the m-underestimated |               |     | case.  |                |       |         |
| ---------- | --- | ------------- | --- | ----- | -------------------- | ------------- | --- | ------ | -------------- | ----- | ------- |
| Theorem    |     | 6             |     |       |                      |               |     |        | Misspecified). |       |         |
|            |     | (Unbiasedness |     |       | of                   | the Estimator |     | when m | is             | Under | Assump- |
tions 2 and 3, for m>p, at each time t≥m+1, the Horvitz-Thompson estimator is either unbiased
for the lag-m causal effect when f(t−p)≤t−m, or conditionally unbiased for the m-misspecified
lag-p causal effect when f(t−p)>t−m. When p+1≤t≤m, the Horvitz-Thompson estimator
is either unbiased for the lag-t causal effect when f(t−p)=1, or conditionally unbiased for the
| m-misspecified |     | lag-t | causal | effect | when | f(t−p)>1. |     |     |     |     |     |
| -------------- | --- | ----- | ------ | ------ | ---- | --------- | --- | --- | --- | --- | --- |
To remove the conditional expectation, we can further take an outer loop of expectation averaged
over the past assignment paths. Although this is somewhat different from the average lag-p effect
introducedearlierin(1),itdoescapturetheimpactofasequenceoftreatmentrelativetoasequence
of controls.
All the mathematical expressions of Theorem 6, as well its proof, are all stated in Section EC.6.1
in the Appendix. See Example 10 below for a specific illustration of Theorem 6. For a numerical
illustration of the estimand and estimator in more general setups, see Section 6.5.
Example 10 (Misspecified m). SupposeT =4,m=2,p=1,T={1,3}.Thenthedetermining
| randomization |        | points  | are | f (1)=1,f |      | (2)=1,f | (3)=3,f  | (4)=3,    | and     |     |     |
| ------------- | ------ | ------- | --- | --------- | ---- | ------- | -------- | --------- | ------- | --- | --- |
|               |        |         |     | T         |      | T       | T        | T         |         |     |     |
| (cid:20)      |        |         |     |           |      |         | (cid:21) |           |         |     |     |
|               | 1{W    | =(1,1)} |     |           | 1{W  | =(0,0)} |          |           |         |     |     |
| E Yobs        |        | 1:2     |     | −Yobs     |      | 1:2     |          |           |         |     |     |
|               |        |         |     |           |      |         | =Y       | (1,1)−Y   | (0,0)   |     |     |
|               | 2 Pr(W | =(1,1)) |     | 2         | Pr(W | =(0,0)) |          | 2         | 2       |     |     |
|               |        | 1:2     |     |           |      | 1:2     |          |           |         |     |     |
| (cid:20)      |        |         |     |           |      |         | (cid:21) |           |         |     |     |
|               | 1{W    | =(1,1)} |     |           | 1{W  | =(0,0)} |          |           |         |     |     |
| E Yobs        |        | 2:3     |     | −Yobs     |      | 2:3     |          |           |         |     |     |
|               |        |         |     |           |      |         | =Y       | (1,1,1)−Y | (0,0,0) |     |     |
|               | 3 Pr(W | =(1,1)) |     | 3         | Pr(W | =(0,0)) |          | 3         | 3       |     |     |
|               |        | 2:3     |     |           |      | 2:3     |          |           |         |     |     |
| (cid:20)      |        |         |     |           |      |         | (cid:21) |           |         |     |     |
|               | 1{W    | =(1,1)} |     |           | 1{W  | =(0,0)} |          | 1         |         |     |     |
E Yobs 3:4 −Yobs 3:4 = [Y (1,1,1)+Y (0,1,1)−Y (0,0,0)−Y (1,0,0)]
|     |        |         |     |     |      |         |     | 4   | 4   | 4   | 4   |
| --- | ------ | ------- | --- | --- | ---- | ------- | --- | --- | --- | --- | --- |
|     | 4 Pr(W | =(1,1)) |     | 4   | Pr(W | =(0,0)) |     | 2   |     |     |     |
|     |        | 3:4     |     |     |      | 3:4     |     |     |     |     |     |
(cid:3)
| Note | that | this is | the 2-misspecified |     |     | lag-1 causal | effect. |     |     |     |     |
| ---- | ---- | ------- | ------------------ | --- | --- | ------------ | ------- | --- | --- | --- | --- |
5.3. Inference
The exact inference procedure as in Section 4.1 remains valid when m is misspecified. For the
asymptotic inference procedure as in Section 4.2, Theorem 5 still holds when m is misspecified, as
we state in Corollary 2. The proof is deferred to Section EC.6.2 in the Appendix.

19
| Corollary |     | 2           |     |           |        | Misspecified). |         |       | N,  |
| --------- | --- | ----------- | --- | --------- | ------ | -------------- | ------- | ----- | --- |
|           |     | (Asymptotic |     | Normality | when m | is             | For any | n ≥ 4 | ∈   |
define an n-replica experiment such that there are T =np time periods. Take the optimal design as
in Theorem 3 whose randomization points are at T∗={1,2p+1,3p+1,...,(n−2)p+1}. We have
| the following | two | observations. |     |     |     |     |     |     |     |
| ------------- | --- | ------------- | --- | --- | --- | --- | --- | --- | --- |
i When m < p, under Assumptions 2–3, the variance of the Horvitz-Thompson estimator,
| Var(τˆ | ), is | explicitly | given by | (11). |     |     |     |     |     |
| ------ | ----- | ---------- | -------- | ----- | --- | --- | --- | --- | --- |
p
ii Furthermore, no matter if m<p or m>p, under Assumptions 1–3 and assume Var(τˆ )≥
p
Ω(n−1), the limiting distribution of the Horvitz-Thompson estimator in the n-replica experi-
| ment | has | an asymptotic | normal | distribution. | That     | is, as n→+∞, |     |     |     |
| ---- | --- | ------------- | ------ | ------------- | -------- | ------------ | --- | --- | --- |
|      |     |               |        |               | τˆ −τ    |              |     |     |     |
|      |     |               |        |               | p p −→ D | N(0,1).      |     |     |     |
(cid:112)
|     |     |     |     |     | Var(τˆ ) |     |     |     |     |
| --- | --- | --- | --- | --- | -------- | --- | --- | --- | --- |
p
Corollary 2, together with Theorem 5, is the key to identify m, the order of the carryover effect.
| In Section | 7.1,       | we will provide      | methods | to  | identify m. |     |     |     |     |
| ---------- | ---------- | -------------------- | ------- | --- | ----------- | --- | --- | --- | --- |
| 5.4.       | Robustness | to Misspecifications |         |     |             |     |     |     |     |
So far we have discussed estimation and inference when the order of carryover effects are misspec-
ified. We conclude with a short discussion on the robustness of our method.
First,theoptimaldesignbetweenm=0andm=1arealmostthesame.Thissuggeststhatwhen
there is very little carryover effect, our proposed optimal design is robust. Second, as we will see in
Section 6, when the order of carryover effect is slightly overestimated the variance is only a little
larger. This adds an extra layer of robustness that a slight misspecification is often acceptable.
| 6. Simulation |     | Study | and | Empirical | Illustration |     |     |     |     |
| ------------- | --- | ----- | --- | --------- | ------------ | --- | --- | --- | --- |
There are 5 goals for this simulation study. First, to illustrate how to conduct a switchback exper-
iment for various outcome models. Second, to show that our proposed optimal design has the
smallest risk, compared with two benchmarks. There are two dimensions for our comparison: the
worst-caseriskandtheriskunderaspecificoutcomemodel.Third,toverifytheasymptoticnormal
distribution under a non-asymptotic setup, and to study the quality of the upper bound proposed
in Corollary 1. Fourth, to understand the rejection rate and its dependence on the length of time
horizon. Fifth, under randomly generated cases, to study the performance of the optimal design
under a misspecified m, and to compare the difference of the two inference methods proposed in
Section 4.
| 6.1. | Outcome | Models |     |     |     |     |     |     |     |
| ---- | ------- | ------ | --- | --- | --- | --- | --- | --- | --- |
The potential outcome framework is flexible. As we will see below, it is easy to use the potential
outcome framework to describe many complex relationships between assignments and outcomes.

20
We start with a simple model which originates from Oman and Seiden (1988):
|     |     |     |     | Y (w  | )=µ+α | +δw | +γw | +(cid:15) |     |     | (14) |
| --- | --- | --- | --- | ----- | ----- | --- | --- | --------- | --- | --- | ---- |
|     |     |     |     | t 1:t |       | t   | t   | t−1       | t   |     |      |
where µ is a fixed effect; α is a fixed effect associated to period t; δw is the contemporaneous
|     |     |     | t   |     |     |     |     |     | t   |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
effect, and γw is the carryover effect from period t−1; (cid:15) is the random noise in period t. Such
|     | t−1 |     |     |     |     |     |     | t   |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
a model as well as a few very similar ones are widely used in the literature (Hedayat et al. 1978,
| Jones and | Kenward | 2014). |     |     |     |     |     |     |     |     |     |
| --------- | ------- | ------ | --- | --- | --- | --- | --- | --- | --- | --- | --- |
A more general variant from the above model is to consider carryover effects of any arbitrary
order:
|     |     | Y   | (w )=µ+α |     | +δ(1)w | +δ(2)w | +...+δ(t)w |     | +(cid:15) |     | (15) |
| --- | --- | --- | -------- | --- | ------ | ------ | ---------- | --- | --------- | --- | ---- |
|     |     |     | t 1:t    |     | t      | t      | t−1        |     | 1 t       |     |      |
where δ(1),δ(2),...,δ(t) are non-stochastic coefficients. The dotted terms are carryover effects of
higher orders. And all the other parameters are as defined in (14). We will run simulations based
on this more general model, which enables us to test the performance of our proposed optimal
| design under | a misspecified |     | m.  |     |     |     |     |     |     |     |     |
| ------------ | -------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
The autoregressive model (Arellano 2003) is even more general: Y (w )=δ w +(cid:15) and ∀t>1
|          |       |      |       |       |     |         |     |       | 1 1 1,1   | 1 1         |      |
| -------- | ----- | ---- | ----- | ----- | --- | ------- | --- | ----- | --------- | ----------- | ---- |
| Y (w )=φ |       | Y (w | )+φ   | Y     | (w  | )+...+φ |     | Y (w  | )+        |             |      |
| t 1:t    | t,t−1 | t−1  | 1:t−1 | t,t−2 | t−2 | 1:t−2   | t,1 | 1 1   |           |             |      |
|          |       |      |       |       |     |         | δ   | w +δ  | w +...+δ  | w +(cid:15) | (16) |
|          |       |      |       |       |     |         |     | t,t t | t,t−1 t−1 | t,1 1       | t    |
where φ and δ are non-stochastic coefficients; the dotted terms are carryover effects of higher
| t,t˜ | t,t˜ |     |     |     |     |     |     |     |     |     |     |
| ---- | ---- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
orders; (cid:15) is the random noise in period t. We can iteratively replace Y (w ) using a linear combi-
| t   |     |     |     |     |     |     |     |     | t t |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
nation of w ,w ,...,w . So the autoregressive model in (16) can be written in a similar form of
|     | t t−1 | 1   |     |     |     |     |     |     |     |     |     |
| --- | ----- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
(15). The only difference is that the coefficients are different and dependent on t.
For all these models, we first decide what is the order of carryover effects, namely m. Then we
use Theorem 3 to find the optimal design of experiment. Finally, we use the exact randomization
| test in Section | 4 to | conduct | hypothesis |           | test. |     |     |     |     |     |     |
| --------------- | ---- | ------- | ---------- | --------- | ----- | --- | --- | --- | --- | --- | --- |
| 6.2. Comparison |      | of      | the Risk   | Functions |       |     |     |     |     |     |     |
6.2.1. Simulation setup. We consider two setups. The first setup is for the worst-case risk.
We consider T = 120,p = m = 2 where m is correctly identified, and Y (1 ) = Y (0 ) = 10. We
|     |     |     |     |     |     |     |     |     | t 3 | t 3 |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
compare three different designs of switchback experiments. The first one is our proposed optimal
design as in Theorem 3, such that T∗={1,5,7,...,117}. The second one is the most common and
naive switchback experiment, which independently assign treatment/control in every period with
half-half probability. It is parameterized by TH1={1,2,3,...,120}. The third one is the “intuitive”

21
experiment discussed in Example 9, which divides the time horizon into several epochs each with
TH2={1,4,7,...,118}.
| length | m+1=3. | It  | is parameterized |     | by  |     |     |     |     |
| ------ | ------ | --- | ---------------- | --- | --- | --- | --- | --- | --- |
Second, we run simulations based on the outcome model as in (15). We consider T =120,p=
m=2 where m is correctly identified. For the outcome model, we consider µ=0, α =log(t), and
t
(cid:15) ∼N(0,1) are i.i.d. standard normal distributions. For any t>3, let δ(t) =0. We will vary the
t
|     | δ(1),δ(2),δ(3)∈{1,2} |     |     |     |     |     | 23=8 |     |     |
| --- | -------------------- | --- | --- | --- | --- | --- | ---- | --- | --- |
values of and conduct experiments under different scenarios. Again we
compare the same three different designs of switchback experiments. T∗ ={1,5,7,...,117},TH1 =
{1,2,3,...,120},TH2={1,4,7,...,118}.
We simulate one assignment path at a time, and conduct experiment following this assignment
path. Since the outcome model is prescribed, we can calculate both the causal estimand and and
the observed outcomes (along the simulated assignment path). Then we calculate the Horvitz-
Thompsonestimatorbasedonthesimulatedassignmentpathandthesimulatedobservedoutcomes.
With both the estimand and estimator, we can calculate the loss function. By repeating the above
procedure enough (in this simulation, 100000) times we approximately have the risk function.
6.2.2. Simulation results. We calculate the worst-case risk functions via simulation. Notice
that even though we could calculate the worst-case risk function explicitly via Theorem 2, we still
| run the | simulation | to  | confirm | this result. | See Table | 2 for results. |     |     |     |
| ------- | ---------- | --- | ------- | ------------ | --------- | -------------- | --- | --- | --- |
E[τˆ∗]
The causal effect is τ = 0 because Y (1 ) = Y (0 ) = 10. The simulated estimator is =
|     |     |     | 2   |     | t 3 | t 3 |     |     | 2   |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
−0.0291 for our proposed optimal design, and E[τˆH1]=0.0104 and E[τˆH2]=−0.0478 for the two
|     |     |     |     |     |     | 2   | 2   |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
benchmarks, respectively. It is worth noting that such estimation errors are quite small for all
three designs, because the reported numbers are for total effects, not average effects. If we further
divide them by T −p then the errors are very clode to zero. The risk function is r(η T∗ )=26.78
for our proposed optimal design, and r(η )=33.67 and r(η )=27.85 for the two benchmarks,
|     |     |     |     |     | TH1 | TH1 |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
respectively. Such simulation results suggest that our proposed optimal design have the smallest
| risk, under | the                | worst | case outcome | model.                                         |         |          |           |           |     |
| ----------- | ------------------ | ----- | ------------ | ---------------------------------------------- | ------- | -------- | --------- | --------- | --- |
|             |                    |       | Table2       | Simulationresultsfortheworst-caseriskfunction. |         |          |           |           |     |
|             |                    |       | E[τˆ∗]       | E[τˆH1]                                        | E[τˆH2] |          |           |           |     |
|             | τ 2                |       |              |                                                |         | r(η T∗ ) | r(η TH1 ) | r(η TH2 ) |     |
|             |                    |       | 2            | 2                                              | 2       |          |           |           |     |
|             | 0                  |       | 0.0250       | 0.0200                                         | 0.0059  | 26.78    | 33.67     | 27.85     |     |
|             | TheoptimaldesignT∗ |       |              | assuggestedinTheorem3yieldsthesmallestrisk.    |         |          |           |           |     |
We also calculate the risk functions based on the outcome model in (15). See Table 3. As we vary
the values of δ(1), δ(2) and δ(3), the total lag-2 causal effect is being changed. All three estimators
are able to reflect the change as the estimand changes. The risk function can be simulated and we
see that the risk function associated with the first benchmark TH1 is 28%∼32% larger than the
optimal design; and the second benchmark TH2 is 1%∼2% larger. Such simulation results suggest

22
|      | Table3    | Simulationresultsfortheriskfunctionbasedontheoutcomemodelin(15). |        |         |         |          |           |           |
| ---- | --------- | ---------------------------------------------------------------- | ------ | ------- | ------- | -------- | --------- | --------- |
| δ(1) | δ(2) δ(3) |                                                                  | E[τˆ∗] | E[τˆH1] | E[τˆH2] |          |           |           |
|      |           | τ 2                                                              |        |         |         | r(η T∗ ) | r(η TH1 ) | r(η TH2 ) |
|      |           |                                                                  | 2      | 2       | 2       |          |           |           |
| 1    | 1 1       | 3                                                                | 3.016  | 3.012   | 3.002   | 7.96     | 10.22     | 8.11      |
| 1    | 1 2       | 4                                                                | 4.018  | 4.013   | 4.002   | 9.57     | 12.39     | 9.74      |
| 1    | 2 1       | 4                                                                | 4.018  | 4.013   | 4.002   | 9.57     | 12.39     | 9.74      |
| 2    | 1 1       | 4                                                                | 4.018  | 4.013   | 4.002   | 9.57     | 12.39     | 9.74      |
| 1    | 2 2       | 5                                                                | 5.020  | 5.015   | 5.003   | 11.34    | 14.81     | 11.52     |
| 2    | 1 2       | 5                                                                | 5.020  | 5.015   | 5.003   | 11.34    | 14.81     | 11.52     |
| 2    | 2 1       | 5                                                                | 5.020  | 5.015   | 5.003   | 11.34    | 14.81     | 11.52     |
| 2    | 2 2       | 6                                                                | 6.022  | 6.016   | 6.003   | 13.28    | 17.48     | 13.47     |
Foreachrow,therandomseedthatgeneratesthesimulationsetupisfixed.TheoptimaldesignT∗assuggestedinTheorem3,
thoughsolvedfromaminimaxprogram,stillyieldsthesmallestriskfortheoutcomemodelin(15).
again that our proposed optimal design have the smallest risk. Moreover, based on the fact that
r(η )isratherclosetor(η )andmuchsmallerthanr(η ),wesuggestthataslightoverestimate
| TH2          |           | T∗      |                |     | TH1 |     |     |     |
| ------------ | --------- | ------- | -------------- | --- | --- | --- | --- | --- |
| of m is more | desirable | than an | underestimate. |     |     |     |     |     |
As the magnitude of treatment effects increase, the associated risk functions also increase. The
relativedifferencebetweenriskfunctionsofr(η )andr(η )increases,whiletherelativedifference
|     |     |     |     | TH1 | T∗  |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
between r(η ) and r(η T∗ ) decreases. This coincides with the intuitions discussed in Section 3.
TH1
| 6.3. Asymptotic |     | Normality |     |     |     |     |     |     |
| --------------- | --- | --------- | --- | --- | --- | --- | --- | --- |
6.3.1. Simulation setup. We run simulations based on the outcome model as in (15). We
consider T =120,m=2. We will consider three cases: (i) m is correctly specified so p=2; (ii)
m is overestimated to be 3 so p=3, and we estimate lag-3 causal estimand as in (1); (iii) m is
underestimated to be 1 so p=1, and we pretend as if we estimated the lag-1 causal estimand.
However, the lag-1 causal estimand is not well defined – and we instead estimate the 2-misspecified
| lag-1 causal | estimand | as in (13). |     |     |     |     |     |     |
| ------------ | -------- | ----------- | --- | --- | --- | --- | --- | --- |
Fortheoutcomemodel,weconsiderµ=0,α =log(t),and(cid:15) ∼N(0,1)arei.i.d.standardnormal
|     |     |     |         | t   |                   | t   |     |     |
| --- | --- | --- | ------- | --- | ----------------- | --- | --- | --- |
|     |     |     | δ(t)=0. |     | δ(1)=δ(2)=δ(3)=δ. |     |     |     |
distributions. For any t>3, let For simplicity, let We vary δ∈{1,2,3}
| and conduct | experiments | under | 3 different | scenarios. |     |     |     |     |
| ----------- | ----------- | ----- | ----------- | ---------- | --- | --- | --- | --- |
We simulate one assignment path at a time, and conduct experiment following this assignment
path.Sincetheoutcomemodelisprescribed,wecalculatetheobservedoutcomesbasedonthesim-
ulated assignment path. Then we calculate the Horvitz-Thompson estimator, and two conservative
estimators of the randomization variance (Corollary 1), both based on the simulated assignment
path and the simulated observed outcomes. On the other hand, the lag-p causal estimand is easy
to calculate once the outcome model is prescribed. Yet the m-misspecified lag-p causal estimand
has to be calculated in conjunction with the simulated assignment path. By repeating the above
procedure enough (in this simulation, 100000) times we obtain a distribution of the estimator, and
we calculate the mean value of the estimator (and the m-misspecified lag-p causal estimand).

23
6.3.2. Simulation results. Figure 4 shows approximate normality of the randomization dis-
tribution, under all 9 cases. There are three specifications of m: correctly specified when p=2;
overestimated when p=3; underestimated when p=1. There are three specifications of δ=1,2,3.
In all 9 cases, the distributions are all centered around the red vertical lines, which are the mean
values of the randomization distributions. Specifically, Figures (a) – (c) validates Theorem 5, and
| Figures | (d) – (i) validates | Corollary | 2.  |     |     |     |     |     |
| ------- | ------------------- | --------- | --- | --- | --- | --- | --- | --- |
Foralltheabovecases,seeTable4fortheexpectedvaluesandthevariancesoftherandomization
distributions, as well two conservative estimators of the randomization variances. Note that the
three cases all have the same underlying outcome model. It is the different knowledge of m that
| leads to       | three different | designs. |                                                   |      |       |          |       |       |
| -------------- | --------------- | -------- | ------------------------------------------------- | ---- | ----- | -------- | ----- | ----- |
|                |                 | Table4   | Simulationresultsfortherandomizationdistribution. |      |       |          |       |       |
|                |                 |          |                                                   | τ[m] | E[τˆ  |          | E[σˆ2 | E[σˆ2 |
|                |                 |          | τ                                                 |      | ]     | Var(τˆ ) | ]     | ]     |
|                |                 |          | p                                                 | p    | p     | p        | U1    | U2    |
|                |                 | δ=1      | 3                                                 | −    | 3.016 | 7.96     | 8.50  | 8.48  |
| correct        | m               | δ=2      | 6                                                 | −    | 6.022 | 13.28    | 15.24 | 15.16 |
|                |                 | δ=3      | 9                                                 | −    | 9.028 | 20.10    | 24.40 | 24.25 |
|                |                 | δ=1      | 3                                                 | −    | 3.006 | 11.92    | 12.77 | 12.67 |
| overestimated  | m               | δ=2      | 6                                                 | −    | 6.009 | 19.89    | 22.91 | 22.70 |
|                |                 | δ=3      | 9                                                 | −    | 9.012 | 30.10    | 36.69 | 36.32 |
|                |                 | δ=1      | −                                                 | 2    | 2.016 | 4.00     | 4.13  | 4.13  |
| underestimated | m               | δ=2      | −                                                 | 4    | 4.026 | 6.69     | 7.09  | 7.06  |
|                |                 | δ=3      | −                                                 | 6    | 6.037 | 10.14    | 11.01 | 10.92 |
Therandomizationdistributionsinall9casesareunbiased.Theconservativeestimationofthevarianceupperbounds
fromCorollary1areclosetothetruevariance.
From Table 4, we make the following two observations. (i) Unbiasedness of the Horvitz-
Thompson estimator. When m is correctly specified, R[τˆ ] is very close to τ , verifying the
|     |     |     |     |     |     | p   |     | p   |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
unbiasednessoftheestimator.Whenmisoverestimated,theestimandremainsunchanged,andthe
estimatorremainsunbiased.Butthevarianceoftheestimatorislarger.Whenmisunderestimated,
the estimand is the m-misspecified estimand, and the estimator is unbiased for this m-misspecified
estimand.
(ii) Quality of Corollary 1. As we increase δ, the variance of the randomization distribution
also increases. The two conservative estimators of the randomization variance are very close to
the true variance, which suggests that Corollary 1 approximates the true variance quite well. Even
though the second upper bound VarU2(τˆ ) is larger than the first one VarU1(τˆ ), its estimator σˆ2
|     |     |     | p   |     |     |     | p   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
U2
| turns out | to be smaller | than σˆ2 | in most | cases. |     |     |     |     |
| --------- | ------------- | -------- | ------- | ------ | --- | --- | --- | --- |
U1
| 6.4. Rejection | Rates |     |     |     |     |     |     |     |
| -------------- | ----- | --- | --- | --- | --- | --- | --- | --- |
6.4.1. Simulation setup. We run simulations based on the outcome model as in (15). We
very T ∈{60,120,180,...,600}. We consider p=m=2 where m is correctly specified. Similar to

24
(a) m correctly specified, δ=1. (b) m correctly specified, δ=2. (c) m correctly specified, δ=3.
(d) m overestimated, δ=1. (e) m overestimated, δ=2. (f) m overestimated, δ=3.
(g) m underestimated, δ=1. (h) m underestimated, δ=2. (i) m underestimated, δ=3.
Figure4 Approximate normality of the randomization distributions in all 9 cases. The red vertical lines are the
expected values of the randomization distributions.
Section 6.3, we consider the same parameterization and conduct experiments under 3 different
scenarios δ∈{1,2,3}.
We simulate one assignment path at a time, and conduct experiment following this assignment
path. We first calculate the observed outcomes and the Horvitz-Thompson estimator. Then we
conduct the two inference methods as proposed in Section 4 (for the asymptotic inference method,

25
we plug in the second upper bound σˆ2 ) and obtain two estimated p-values. We reject the corre-
U2
sponding null hypothesis when the p-value is smaller than 0.1. By repeating the above procedure
enough (in this simulation, 1000) times we obtain the frequency of a null hypothesis being rejected,
which we refer to as the rejection rate.
6.4.2. SimulationResults. Wecalculatetherejectionratesviasimulation,andplotFigure5.
In all the simulations, δ(cid:54)=0,τ (cid:54)=0, so ideally we would wish to reject the null hypothesis (whether
p
if it is (9) or (10)).
Figure5 Rejection rates and their dependence on T/m. The blue dots are rejection rates under exact
inference; the red dots are under asymptotic inference. Left: δ=1; Middle: δ=2; Right: δ=3
From Figure 5 we make the following three observations. (i) Dependence on T/m. The rejec-
tion rates increase as the length of the horizon increases – more specifically, as T/m the total
number of epochs increases. In practice, when firms have choose the length of T and decide how
much experimental budgets to allocate, they can refer to Figure 5 to choose T properly. Also see
discussion in Section 7.2.
(ii) Between two inference methods. In all three cases, the rejection rate from testing a
sharp null hypothesis (9) is slightly higher than that from testing the Neyman’s null (10). This
coincides with our intuition that a sharp null is more likely to be rejected. We discuss this in
Section 6.5.2 together with the associated p-values.
(iii) Dependence on the signal-to-noise ratio. The rejection rates all increase as δ increases
from 1 to 3 (while holding the noise from the model fixed). This suggests that when the treatment
effectisrelativelylarger,wedonotrequirealongexperimentalhorizontoachieveadesiredrejection
rate.
6.5. Estimation under a Misspecified m
6.5.1. Simulation setup. We run simulations based on the outcome model as in (15). We
consider T =120,m=2. We consider three cases: (i) m correctly specified p=2; (ii) m is overesti-
mated p=3, and we estimate the lag-3 causal estimand as in (1); (iii) m is underestimated p=1,

26
and we pretend as if we estimated the lag-1 causal estimand. However, the lag-1 causal estimand
is not well defined. Instead, we estimate the 2-misspecified lag-1 causal estimand as in (13).
For the outcome model, we consider the same parameterization as in Section 6.3, and conduct
| experiments | under 3 | different scenarios | δ∈{1,2,3}. |     |     |     |     |     |
| ----------- | ------- | ------------------- | ---------- | --- | --- | --- | --- | --- |
We only simulate one assignment path. Since the outcome model is prescribed, we calculate the
observed outcomes. There is only one time series of such observed outcomes. We calculate the
Horvitz-Thompson estimator based on the simulated assignment path and the simulated observed
outcomes. We calculate the lag-p causal estimand directly, and also the m-misspecified lag-p causal
estimandinconjunctionwiththesimulatedassignmentpath.Finally,weperformthetwoinference
methods from Section 4, and report their associated estimated p-values. The conservative sampling
σˆ2
variance we take is . We choose I =100000 to be the number of samples drawn in the exact
U2
| inference | method as | shown in Algorithm |     | 1.  |     |     |     |     |
| --------- | --------- | ------------------ | --- | --- | --- | --- | --- | --- |
6.5.2. Simulation results. Notice this is only one experiment under one simulated experi-
mentalsetupfromonesimulatedassignmentpath.Sotheestimatorsτˆ wederivearedifferentfrom
p
τ . But they are still roughly following the true causal effects which they estimate. See Table 5.
p
Table5 Simulationresultsforcorrectlyspecifiedm,overestimatedm,andunderestimatedm.
|                |     |     | τ   | τ[m] | τˆ    | σˆ2   | pˆ    | pˆ    |
| -------------- | --- | --- | --- | ---- | ----- | ----- | ----- | ----- |
|                |     |     | p   | p    | p     | U2    | F     | N     |
|                |     | δ=1 | 3   | −    | 1.35  | 8.81  | 0.626 | 0.648 |
| correct        | m   | δ=2 | 6   | −    | 4.30  | 15.16 | 0.231 | 0.269 |
|                |     | δ=3 | 9   | −    | 7.25  | 23.88 | 0.101 | 0.138 |
|                |     | δ=1 | 3   | −    | 1.77  | 14.26 | 0.606 | 0.639 |
| overestimated  | m   | δ=2 | 6   | −    | 5.00  | 24.69 | 0.262 | 0.314 |
|                |     | δ=3 | 9   | −    | 8.23  | 39.00 | 0.136 | 0.188 |
|                |     | δ=1 | −   | 2    | -1.03 | 3.87  | 0.590 | 0.599 |
| underestimated | m   | δ=2 | −   | 4    | 0.41  | 6.28  | 0.866 | 0.870 |
|                |     | δ=3 | −   | 6    | 1.86  | 9.47  | 0.530 | 0.547 |
Thesimulationsetupforthethreeδ=1casesisthesame;soaretheδ=2casesandδ=3cases.Theestimatedp-values
derivedfromtheexactinferenceisslightlysmallerthanthep-valuesderivedfromtheasymptoticinference.
From Table 5 we see that both our estimator and the estimated variance are well defined in all
the cases when m is correctly specified, is overestimated, and is underestimated. In each case, as
delta increases from 1 to 3, the associated p-values exhibit decreasing trends, suggesting a stronger
rejection rate against the null hypothesis. Moreover, the p-values suggested by the exact inference
is always slightly smaller than the p-values suggested by the asymptotic inference. This coincides
with our intuition that: (i) the exact inference method possesses a stronger null hypothesis (9)
which implies the null hypothesis of (10); (ii) in the asymptotic inference we replaced the true
randomization variance by its conservative upper bound, which further leads to a larger p-value.

27
| 7. Practical |     | Implications |     |     |     |     |     |
| ------------ | --- | ------------ | --- | --- | --- | --- | --- |
We recap what would a manager do to practically run a switchback experiment. First, the gran-
ularity and the length of horizon are sometimes given to a manager; when the manager has more
flexibility to choose the granularity and the length of horizon, see discussions in Section 7.2. Sec-
ond, the manager either consults domain knowledge to decide what is the order of carryover effect,
or when such knowledge is not perfect, run a first phase experiment to identify such an order.
See discussions in Section 7.1. Third, the manager decides on a collection of randomization points,
and draws one sample from the randomization distribution to be the assignment path. We recom-
mend the optimal design as we discussed in Section 3. Finally, the manager collects data from the
experiment, and draws causal conclusions using the methods in Section 4.
| 7.1. Identifying |     | the | Order | of  | Carryover |     | Effect |
| ---------------- | --- | --- | ----- | --- | --------- | --- | ------ |
We borrow Theorem 5 and Corollary 2 to define a sub-routine, which, combined with searching
| method, | identifies | the | order | of carryover | effect. |     |     |
| ------- | ---------- | --- | ----- | ------------ | ------- | --- | --- |
Suppose we have access to two i.i.d. experimental units. Such two experimental units could be
two identical units. They can also be two time spans on one single experimental unit, such that
the two spans are well separated and the carryover effect from one does not affect the outcomes of
the other.
On the first experimental unit, we design an optimal experiment under p=p ; while on the
1
second unit, p=p . Without loss of generality let p <p . We observe the outcomes, collect the
|     |     | 2   |     |     |     |     | 1 2 |
| --- | --- | --- | --- | --- | --- | --- | --- |
data, and find the following statistics from the two experiments. In the first one, calculate τˆ , the
p1
sampling average, and σˆ2 , the conservative sampling variance as suggested by Corollary 1. In the
p1
| second one, | calculate     |     | τˆ and | σˆ2 . |               |      |             |
| ----------- | ------------- | --- | ------ | ----- | ------------- | ---- | ----------- |
|             |               |     | p2     | p2    |               |      |             |
| Define      | a sub-routine |     | that   | tests | the following | null | hypothesis: |
|             |               |     |        |       |               | H :  | m≤p (17)    |
|             |               |     |        |       |               | 0    | 1           |
Under the null hypothesis (17), τ = τ . Furthermore, given that the two experimental units
|     |     |     |     |     | p1 p2 |     |     |
| --- | --- | --- | --- | --- | ----- | --- | --- |
are independent, the difference between the two sample means should be a normal distribution
(cid:112)
centered around zero, i.e., (τˆ −τˆ )/ Var(τ )+Var(τ )−→ D N(0,1). To test the null hypothesis
|     |     |     |     | p1  | p2  | p1  | p2  |
| --- | --- | --- | --- | --- | --- | --- | --- |
(cid:112)
(17), define the test statistic to be z=|τˆ −τˆ |/ σˆ2 +σˆ2 . The estimated p-value is given by
|             |     |       |          |     |               | p1 p2 | p1 p2                |
| ----------- | --- | ----- | -------- | --- | ------------- | ----- | -------------------- |
| pˆ=2−2Φ(z), |     | where | Φ is the | CDF | of a standard |       | normal distribution. |
Suchasub-routineenablesustotestthenullhypothesis(17).Wecancombinesuchasub-routine
| with any | searching | method |     | to identify | m.  |     |     |
| -------- | --------- | ------ | --- | ----------- | --- | --- | --- |
To take an example, suppose we are running an experiment whose setup is in Section 6.5, and
that δ=3. Suppose we have narrowed down the range of the order of carryover effect to be m≤3.

28
In the first round, we consult the sub-routine to test a null hypothesis m≤2. Then we would
observe row 3 and 6 from Table 5, with τˆ =7.25,σˆ2=23.88;τˆ =8.23,σˆ2=39.00. So the estimated
|     |     |     | 2   |     | 3   |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- |
|     |     |     |     | 2   |     | 3   |     |
p-value for the null hypothesis m≤2 is estimated to be pˆ=0.902, which is quite big to reject the
null hypothesis. In the second round, we consult the sub-routine to test a null hypothesis m≤1.
Then we would observe row 3 and 9 from Table 5, with τˆ =1.86,σˆ2=9.47;τˆ =7.25,σˆ2=23.88.
|     |     |     |     |     | 1   |     | 2   |
| --- | --- | --- | --- | --- | --- | --- | --- |
3 2
Theestimatedp-valueforthenullhypothesism≤1isestimatedtobepˆ=0.350.Thisisstillrather
big, yet a significant difference from the previous 0.902. In practice, we suggest to increase the
| length of     | the horizon | to a degree | such that | T/p≈100.   |            |     |     |
| ------------- | ----------- | ----------- | --------- | ---------- | ---------- | --- | --- |
| 7.2. Choosing | the         | Granularity | and       | the Length | of Horizon |     |     |
The selection of T depends on the following two components: first, the granularity of one single
time period; and second, the number of total epochs T/p included in the time horizon.
The granularity of each time period refers to how long in the physical world a single time period
corresponds to. As long as each time period is granular enough such that its length is smaller than
the length of the carryover effect, and that the length of the carryover effect is some multiple times
of the length of one time unit, then the selection of granularity makes no difference to the optimal
| design and | analysis | of switchback | experiments. | See | Example 11. |     |     |
| ---------- | -------- | ------------- | ------------ | --- | ----------- | --- | --- |
Example 11 (Two Granularity Levels). In the ride-sharing application, suppose the
firms have two options to either treat one single time period as 15 minutes, or as 30 minutes. See
Figure 6. Each smallest time period stands for 15 minutes, and the carryover effect lasts for 1 hour.
In the time granularity as shown in blue, each time period lasts for 15 minutes, and the carryover
effect lasts for m=4 time periods. In the time granularity as shown in red, each time period lasts
| for 30 minutes, | and | the carryover | effect lasts | for m=2 | time periods. |     |     |
| --------------- | --- | ------------- | ------------ | ------- | ------------- | --- | --- |
Figure6 Illustrator of two granularity levels. Blue: each period is 15 minutes; Red: each period is 30 minutes.
From Theorem 3, the optimal design exhibits an optimal structure that randomizes once every
m time periods (except for the first and last epoch, which lasts for 2m time periods each). In both
cases, the optimal design would randomize once every 1 hour. Furthermore, from Theorem 1 we
knowthatunderbothcasesthemeanvalueoftheHorvitz-Thompsonestimatorremainsunchanged.
|     |     |     |     |     | Y¯  | (cid:80)(k+2)m |     |
| --- | --- | --- | --- | --- | --- | -------------- | --- |
From Theorem 4, the variance consists of terms like (1 )= Y (1 ), which are
|     |     |     |     |     | k m+1 | t=(k+1)m+1 | t m+1 |
| --- | --- | --- | --- | --- | ----- | ---------- | ----- |
the sum across all the outcomes within 1 hour. So under both cases the variance of the estimator
| remains | unchanged. | (cid:3) |     |     |     |     |     |
| ------- | ---------- | ------- | --- | --- | --- | --- | --- |

29
Ontheotherhand,whenthelengthofeachtimeperiodislongerthanthelengthofthecarryover
effect,thiswillcauseunnecessaryoverestimationofthelengthofthecarryovereffect.Inanextreme
case, the length of carryover effect is 1 minute while each period is selected to be 1 hour. Then
the minimum order of carryover effect would be 1, which overestimates the length of the carryover
effect to be 1 hour. So we suggest that the length of each time period should be smaller than the
length of the carryover effect.
Second, after we have decided about the granularity of each time period, we can consult the
procedures from Section 7.1 to identify m. The next to choose is how long the experiment should
last, n=T/m. We choose n by referring to the rejection rate curve as shown in Section 6.4. We
first prescribe which inference method to use (exact inference or asymptotic inference). Then we
borrow our domain knowledge to get a sense of the signal-to-noise ratio. Finally, we choose any
desired rejection rate and find out the length of horizon required.
8. Concluding Remarks, Limitations and Future Work
We studied the design and analysis of switchback experiments. We formulated and solved a min-
imax problem for the design of optimal switchback experiments. We then analyzed our proposed
optimal design and proposed two inferential methods. In particular, we showed asymptotic nor-
mality of the randomization distribution. We discussed cases when the order of carryover effect, m,
is misspecified, and detailed a method to identify the order of carryover effect. We gave empirical
suggestions that a slight overestimate of m is acceptable and better than an underestimate.
We point out two limitations of our paper. First, when m the order of carryover effect is as large
as comparable to T the length of horizon, our method, though still unbiased in theory, incurs a
huge variance that typically prohibits the experimental designer to make any inference. This is due
to the fact that our method is general and requires the minimum amount of modeling assumptions.
When the outcome model has some structures, for example the equilibrium effects as in Wager and
Xu (2019), utilizing such structures will lead to difference designs. Second, our method does not
take advantage of covariate information to further reduce the randomization variance. This could
lead to future work.
Finally, we do encourage empirical researchers who apply our method to use domain knowledge
to narrow down m first, before using the procedure in Section 7.1 to identify m. This is because,
empirically, each sub-routine to identify (17) needs to consume experimental resources at the scale
of T/p≈100 to well distinguish two candidate values, which could be luxurious when the resource
is scarce.

30
References
Abadie A, Athey S, Imbens GW, Wooldridge JM (2020) Sampling-based versus design-based uncertainty in
| regression |     | analysis. | Econometrica |     |     | 88(1):265–296. |     |     |
| ---------- | --- | --------- | ------------ | --- | --- | -------------- | --- | --- |
Ailawadi KL, Neslin SA (1998) The effect of promotion on consumption: Buying more and consuming it
| faster.  | Journal  |       | of Marketing |              | Research | 35(3):390–398.     |     |         |
| -------- | -------- | ----- | ------------ | ------------ | -------- | ------------------ | --- | ------- |
| Arellano | M (2003) | Panel | data         | econometrics |          | (Oxford university |     | press). |
Athey S, Eckles D, Imbens GW (2018) Exact p-values for network interference. Journal of the American
| Statistical |     | Association |     | 113(521):230–240. |     |     |     |     |
| ----------- | --- | ----------- | --- | ----------------- | --- | --- | --- | --- |
Athey S, Imbens GW (2018) Design-based analysis in difference-in-differences settings with staggered adop-
| tion. | Technical |     | report, | National | Bureau | of Economic | Research. |     |
| ----- | --------- | --- | ------- | -------- | ------ | ----------- | --------- | --- |
Azevedo EM, Alex D, Montiel Olea J, Rao JM, Weyl EG (2019) A/b testing with fat tails. Available at
| SSRN | 3171224 |     | .   |     |     |     |     |     |
| ---- | ------- | --- | --- | --- | --- | --- | --- | --- |
Bai Y (2019) Optimality of matched-pair designs in randomized control trials. Available at SSRN 3483834 .
Basse G, Ding Y, Toulis P (2019) Minimax crossover designs. arXiv preprint arXiv:1908.03531 .
Bell DR, Chiang J, Padmanabhan V (1999) The decomposition of promotional response: An empirical
| generalization. |     |     | Marketing | Science |     | 18(4):504–526. |     |     |
| --------------- | --- | --- | --------- | ------- | --- | -------------- | --- | --- |
Berger JO (2013) Statistical decision theory and Bayesian analysis (Springer Science & Business Media).
Bickel PJ, Doksum KA (2015) Mathematical statistics: basic ideas and selected topics, volume I, volume 117
| (CRC | Press). |     |     |     |     |     |     |     |
| ---- | ------- | --- | --- | --- | --- | --- | --- | --- |
Bojinov I, Rambachan A, Shephard N (2020a) Panel experiments and dynamic causal effects: A finite pop-
| ulation | perspective. |     | arXiv | preprint |     | arXiv:2003.09915 | .   |     |
| ------- | ------------ | --- | ----- | -------- | --- | ---------------- | --- | --- |
BojinovI,Saint-JacquesG,Tingley M(2020b)Avoid thepitfallsofa/b testingmake sureyour experiments
| recognize |     | customers’ |     | varying | needs. | Harvard Business | Review | 98(2):48–53. |
| --------- | --- | ---------- | --- | ------- | ------ | ---------------- | ------ | ------------ |
Bojinov I, Shephard N (2019) Time series experiments and causal estimands: exact randomization tests and
| trading. |     | Journal | of the | American |     | Statistical Association |     | 114(528):1665–1682. |
| -------- | --- | ------- | ------ | -------- | --- | ----------------------- | --- | ------------------- |
Boruvka A, Almirall D, Witkiewitz K, Murphy SA (2018) Assessing time-varying causal effect moderation
in mobile health. Journal of the American Statistical Association 113(523):1112–1121.
Caro F, Gallien J (2012) Clearance pricing optimization for a fast-fashion retailer. Operations Research
60(6):1404–1422.
Chamberlain G (1982) Multivariate regression models for panel data. Journal of econometrics 18(1):5–46.
Deshpande Y, Mackey L, Syrgkanis V, Taddy M (2018) Accurate inference for adaptive linear models.
| International |     | Conference |     | on  | Machine | Learning, 1194–1203 |     | (PMLR). |
| ------------- | --- | ---------- | --- | --- | ------- | ------------------- | --- | ------- |
Eckles D, Karrer B, Ugander J (2016) Design and analysis of experiments in networks: Reducing bias from
| interference. |     | Journal |     | of Causal | Inference | 5(1). |     |     |
| ------------- | --- | ------- | --- | --------- | --------- | ----- | --- | --- |
Farronato C, MacCormack A, Mehta S (2018) Innovation at uber: The launch of express pool. Harvard
| Business |     | School | Case | 620(062). |     |     |     |     |
| -------- | --- | ------ | ---- | --------- | --- | --- | --- | --- |

31
Ferreira KJ, Lee BHA, Simchi-Levi D (2016) Analytics for an online retailer: Demand forecasting and price
optimization. Manufacturing & Service Operations Management 18(1):69–88.
Garg N, Nazerzadeh H (2019) Driver surge pricing. arXiv preprint arXiv:1905.07544 .
GlynnP,JohariR,RasouliM(2020)Adaptiveexperimentaldesignwithtemporalinterference:Amaximum
| likelihood | approach. | arXiv preprint | arXiv:2006.05591 |     | .   |
| ---------- | --------- | -------------- | ---------------- | --- | --- |
Hadad V, Hirshberg DA, Zhan R, Wager S, Athey S (2019) Confidence intervals for policy evaluation in
| adaptive | experiments. | arXiv preprint | arXiv:1911.02768 |     | .   |
| -------- | ------------ | -------------- | ---------------- | --- | --- |
HedayatA,AfsarinejadK,etal.(1978)Repeatedmeasurementsdesigns,ii.TheAnnalsofStatistics 6(3):619–
628.
Hoeffding W, Robbins H (1948) The central limit theorem for dependent random variables. Duke Mathe-
| matical Journal |     | 15(3):773–780. |     |     |     |
| --------------- | --- | -------------- | --- | --- | --- |
Imai K, Kim IS (2019) When Should We Use Unit Fixed Effects Regression Models for Causal Inference
with Longitudinal Data? American Journal of Political Science 63(2):467–490, URL http://dx.doi.
org/10.1111/ajps.12417.
Imbens GW, Rubin DB (2015) Causal Inference for Statistics, Social, and Biomedical Sciences: An Intro-
duction (Cambridge University Press), URL http://dx.doi.org/10.1017/CBO9781139025751.
Johari R, Li H, Weintraub G (2020) Experimental design in two-sided platforms: An analysis of bias. arXiv
| preprint arXiv:2002.05670 |     | .   |     |     |     |
| ------------------------- | --- | --- | --- | --- | --- |
Jones B, Kenward MG (2014) Design and analysis of cross-over trials (CRC press).
Kastelman D, Ramesh R (2018) Switchback tests and randomized experimentation under network effects at
doordash. URL: https://medium.com/@DoorDash/switchback-tests-and-randomized-experimentation-
| under-network-effects-at-doordash-f1d938ab7c2a |     |     |     | .   |     |
| ---------------------------------------------- | --- | --- | --- | --- | --- |
KohaviR,CrookT,LongbothamR,FrascaB,HenneR,FerresJL,MelamedT(2009)Onlineexperimentation
| at microsoft. | Data | Mining Case | Studies 11(2009):39. |     |     |
| ------------- | ---- | ----------- | -------------------- | --- | --- |
Kohavi R, Henne RM, Sommerfield D (2007) Practical guide to controlled experiments on the web: listen to
your customers not to the hippo. Proceedings of the 13th ACM SIGKDD international conference on
| Knowledge | discovery | and data | mining, 959–967. |     |     |
| --------- | --------- | -------- | ---------------- | --- | --- |
Kohavi R, Tang D, Xu Y (2020) Trustworthy Online Controlled Experiments: A Practical Guide to A/B
Testing (Cambridge University Press), URL http://dx.doi.org/10.1017/9781108653985.
KohaviR,ThomkeS(2017)Thesurprisingpowerofonlineexperiments.Harvard Business Review 95:74–82.
KoningR,HasanS,ChatterjiA(2019)Experimentationandstartupperformance:Evidencefroma/btesting.
| Technical | report, | National Bureau | of Economic | Research. |     |
| --------- | ------- | --------------- | ----------- | --------- | --- |
LairdNM,SkinnerJ,KenwardM(1992)Ananalysisoftwo-periodcrossoverdesignswithcarry-overeffects.
| Statistics | in Medicine | 11(14-15):1967–1979. |     |     |     |
| ---------- | ----------- | -------------------- | --- | --- | --- |
LiX,DingP,RubinDB,etal.(2020)Rerandomizationin2k factorialexperiments.The Annals of Statistics
48(1):43–63.

32
Lillie EO, Patay B, Diamant J, Issell B, Topol EJ, Schork NJ (2011) The n-of-1 clinical trial: the ultimate
| strategy | for individualizing | medicine? |     | Personalized |     | medicine 8(2):161–173. |     |
| -------- | ------------------- | --------- | --- | ------------ | --- | ---------------------- | --- |
MaW,Simchi-LeviD,ZhaoJ(2020)Dynamicpricingunderastaticcalendar.Forthcoming at Management
| Science | .   |     |     |     |     |     |     |
| ------- | --- | --- | --- | --- | --- | --- | --- |
March JG (1991) Exploration and exploitation in organizational learning. Organization science 2(1):71–87.
Nie X, Tian X, Taylor J, Zou J (2018) Why adaptively collected data have negative bias and how to correct
for it. International Conference on Artificial Intelligence and Statistics, 1261–1269.
| Oman SD, Seiden | E (1988) | Switch-back | designs. | Biometrika |     | 75(1):81–89. |     |
| --------------- | -------- | ----------- | -------- | ---------- | --- | ------------ | --- |
Puelz D, Basse G, Feller A, Toulis P (2019) A graph-theoretic approach to randomization tests of causal
| effects under | general | interference. | arXiv | preprint | arXiv:1910.10862 |     | .   |
| ------------- | ------- | ------------- | ----- | -------- | ---------------- | --- | --- |
Rambachan A, Shephard N (2019) Econometric analysis of potential outcomes time series: instruments,
shocks, linearity and the causal response function. arXiv preprint arXiv:1903.01637 .
RobinsJ(1986)Anewapproachtocausalinferenceinmortalitystudieswithasustainedexposureperiod—
applicationtocontrolofthehealthyworkersurvivoreffect.Mathematical Modelling 7(9-12):1393–1512.
Robins JM, Greenland S, Hu FC (1999) Estimation of the causal effect of a time-varying exposure on
the marginal mean of a repeated binary outcome. Journal of the American Statistical Association
94(447):687–700.
Romano JP, Wolf M (2000) A more general central limit theorem for m-dependent random variables with
| unbounded | m. Statistics | & probability |     | letters | 47(2):115–124. |     |     |
| --------- | ------------- | ------------- | --- | ------- | -------------- | --- | --- |
Sarasvathy SD (2001) Causation and effectuation: Toward a theoretical shift from economic inevitability to
| entrepreneurial | contingency. | Academy |     | of management |     | Review 26(2):243–263. |     |
| --------------- | ------------ | ------- | --- | ------------- | --- | --------------------- | --- |
SennS,LambrouD(1998)Robustandrealisticapproachestocarry-over.StatisticsinMedicine 17(24):2849–
2864.
Sitkin SB (1992) Learning through failure: The strategy of small losses. Research in organizational behavior
14:231–266.
Sobel ME (2012) Does Marriage Boost Men’s Wages?: Identification of Treatment Effects in Fixed Effects
Regression Models for Panel Data. Journal of the American Statistical Association 107(498):521–529,
| URL http://dx.doi.org/10.1080/01621459.2011.646917. |     |     |     |     |     |     |     |
| --------------------------------------------------- | --- | --- | --- | --- | --- | --- | --- |
Sussman DL, Airoldi EM (2017) Elements of estimation theory for causal effects in the presence of network
| interference. | arXiv preprint | arXiv:1702.03578 |     |     | .   |     |     |
| ------------- | -------------- | ---------------- | --- | --- | --- | --- | --- |
ThomkeS(2001)Enlightenedexperimentation.thenewimperativeforinnovation.Harvard Business Review
79(2):66–75.
Thomke SH (2020) Experimentation Works: The Surprising Power of Business Experiments (Harvard Busi-
| ness Press). |     |     |     |     |     |     |     |
| ------------ | --- | --- | --- | --- | --- | --- | --- |
Wager S, Xu K (2019) Experimenting in equilibrium. arXiv preprint arXiv:1903.02124 .
Wu CF (1981) On the robustness and efficiency of some randomized designs. The Annals of Statistics 1168–
1177.

ec1
| e-companionto |          | Bojinov, | Simchi-Levi, | and | Zhao: SwitchbackExperiments |     |     |     |     |     |     |
| ------------- | -------- | -------- | ------------ | --- | --------------------------- | --- | --- | --- | --- | --- | --- |
| Online        | Appendix |          |              |     |                             |     |     |     |     |     |     |
| EC.1.         | Recap    |          | of Notations |     |                             |     |     |     |     |     |     |
N,N
Within this paper, let be the set of positive integers and non-negative integers, respectively.
0
ForanyT ∈N,let[T]={1,...,T}bethesetofpositiveintegersnolargerthanT.Foranyt<t(cid:48)∈N,
let {t:t(cid:48)}={t,t+1,...,t(cid:48)} be the set of integers between (including) t and t(cid:48). For any m∈N,
let 1 =(1,1,...,1) be a vector of m ones; let 0 =(0,0,...,0) be a vector of m zeros. We use
| m   |     |     |     |     |     |     | m   |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
parentheses for probabilities, i.e., Pr(·); brackets for expectations, i.e., E[·]; and curly brackets for
| indicators, | i.e.,    | 1{·}. | For any | a∈R, | let (a)+=max{a,0}. |     |     |     |     |     |     |
| ----------- | -------- | ----- | ------- | ---- | ------------------ | --- | --- | --- | --- | --- | --- |
| EC.2.       | Theorems |       | Used    |      |                    |     |     |     |     |     |     |
We summarize here the preliminaries that we have directly used in our proof.
Definition EC.1 (φ-Dependent Random Variables, Hoeffding and Robbins (1948)).
For any sequence {X ,X ,...}, if there exists φ such that for any s−r>φ, the two sets
|                  |     |      | 1 2 |          |           |       |              |        |     |     |     |
| ---------------- | --- | ---- | --- | -------- | --------- | ----- | ------------ | ------ | --- | --- | --- |
|                  |     |      |     | (X       | ,X ,...,X | ),    | (X ,X        | ,...,X | )   |     |     |
|                  |     |      |     |          | 1 2       | r     | s            | s+1    | n   |     |     |
| are independent, |     | then | the | sequence | is said   | to be | φ-dependent. |        |     |     |     |
Lemma EC.1 (Romano and Wolf (2000), Theorem 2.1). Let {X } be a triangular array
n,i
φ∈N
of zero-mean random variables. Let be a fixed constant. For each n=1,2,..., let d=d , and
n
suppose that X ,X ,...,X is an φ-dependent sequence of random variables. Define
|          |        | n,1   | n,2       | n,d            |                  |     |            |        |       |          |            |
| -------- | ------ | ----- | --------- | -------------- | ---------------- | --- | ---------- | ------ | ----- | -------- | ---------- |
|          |        |       |           | (cid:32)       | (cid:33)         |     |            |        |       | (cid:32) | (cid:33)   |
|          |        |       |           | a+k−1 (cid:88) |                  |     |            |        |       |          | (cid:88) d |
|          |        | B2    |           |                |                  |     |            | B2 =B2 |       |          |            |
|          |        |       | =Var      |                | X ,              |     |            |        | =Var  |          | X          |
|          |        | n,k,a |           |                | n,i              |     |            | n      | n,d,1 |          | n,i        |
|          |        |       |           | i=a            |                  |     |            |        |       |          | i=1        |
| For some | δ>0    | and   | −1≤γ≤1,   |                | if the following |     | conditions | hold:  |       |          |            |
| 1. E|X   | |2+δ≤∆ |       | , for all | i;             |                  |     |            |        |       |          |            |
|          | n,i    |       | n         |                |                  |     |            |        |       |          |            |
| 2. B2    | /k1+γ  | ≤K    | , for     | all a          | and k≥φ;         |     |            |        |       |          |            |
|          | n,k,a  |       | n         |                |                  |     |            |        |       |          |            |
B2/(dφγ)≥L
| 3.   |     |        | ;   |     |     |     |     |     |     |     |     |
| ---- | --- | ------ | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|      | n   | n      |     |     |     |     |     |     |     |     |     |
| 4. K | /L  | =O(1); |     |     |     |     |     |     |     |     |     |
|      | n n |        |     |     |     |     |     |     |     |     |     |
5. ∆/L(2+δ)/2=O(1),
n
then
|     |     |     |     |     | (cid:80)d | X   |     |     |     |     |     |
| --- | --- | --- | --- | --- | --------- | --- | --- | --- | --- | --- | --- |
n,i D
|     |     |     |     |     | i=1 |     | −→ N(0,1). |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | ---------- | --- | --- | --- | --- |
B
n
D
We explain Lemma EC.1. The −→ notation stands for convergence in distribution. The definition
ofasequenceofφ-dependentrandomvariablesisgiveninDefinitionEC.1.Tocheckiftheconditions
in Lemma EC.1 hold, we will first calculate B2 for any k and a, and then construct some proper
n,k,a
| ∆ ,K | , and | L . |     |     |     |     |     |     |     |     |     |
| ---- | ----- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| n n  |       | n   |     |     |     |     |     |     |     |     |     |

ec2
|     |     |     |     |     |     | e-companionto | Bojinov, |     | Simchi-Levi, | and Zhao: SwitchbackExperiments |     |     |
| --- | --- | --- | --- | --- | --- | ------------- | -------- | --- | ------------ | ------------------------------- | --- | --- |
EC.3. Proof of Unbiasedness of the Horvitz-Thompson Estimator
Proof of Theorem 1. First observe that for regular switchback experiments, both 0 <
Pr(W =1 ),Pr(W =0 )<1. So Assumption 4 is naturally satisfied.
| t−p:t |     | p+1 | t−p:t |     | p+1 |     |     |     |     |     |     |     |
| ----- | --- | --- | ----- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
So for any t∈{p+1:T}, with probability Pr(W =1 )(cid:54)=0, 1{W =1 }=1, and
|        |       |       |           |                 |     |           | t−p:t |           | p+1       | t−p:t             | p+1       |       |
| ------ | ----- | ----- | --------- | --------------- | --- | --------- | ----- | --------- | --------- | ----------------- | --------- | ----- |
|        |       |       | (cid:104) |                 |     | (cid:105) |       |           | (cid:104) |                   | (cid:105) |       |
|        |       | E     |           | 1{Wt−p:t=1p+1}  |     |           |       |           | E         | 1{Wt−p:t=0p+1}    |           |       |
| Yobs=Y | (1    | ). So | Yobs      |                 |     | =Y        | (1 ). | Similarly |           | Yobs              | =Y        | (0 ). |
| t      | t p+1 |       | t         | Pr(Wt−p:t=1p+1) |     | t         | m+1   |           |           | t Pr(Wt−p:t=0p+1) |           | t p+1 |
(cid:3)
| Sum them | up     | for any | t∈{p+1:T} |             | we  | finish | the proof. |     |     |     |     |     |
| -------- | ------ | ------- | --------- | ----------- | --- | ------ | ---------- | --- | --- | --- | --- | --- |
| EC.4.    | Proofs |         | and       | Discussions |     | from   | Section    |     | 3   |     |     |     |
In Section 3 we focus on the case when p=m. Throughout this section in the appendix, we use
| only m  | instead    | of p.     |          |      |     |            |      |         |          |     |     |     |
| ------- | ---------- | --------- | -------- | ---- | --- | ---------- | ---- | ------- | -------- | --- | --- | --- |
| EC.4.1. | Extra      | Notations |          | Used | in  | the Proofs | from | Section |          | 3   |     |     |
| For any | t∈{m+1:T}, |           | denote   |      |     |            |      |         |          |     |     |     |
|         |            |           | (cid:34) |      |     |            |      |         | (cid:35) |     |     |     |
m
(cid:89)
| 1 (T,Y)=Y |     | (1    | ) 1{W |       | =(1 | )}·2· | 21{t−l+1∈T}−1 |     |     |     |     |     |
| --------- | --- | ----- | ----- | ----- | --- | ----- | ------------- | --- | --- | --- | --- | --- |
| t         |     | t m+1 |       | t−m:t | m+1 |       |               |     |     |     |     |     |
l=1
|     |     |     |     |     |     | (cid:34) |     |     |     |     |     | (cid:35) |
| --- | --- | --- | --- | --- | --- | -------- | --- | --- | --- | --- | --- | -------- |
m
(cid:89)
|     |     |     |     |     | −Y (0 | )   | 1{W   | =(0 | )}·2· | 21{t−l+1∈T}−1 |     | (EC.1) |
| --- | --- | --- | --- | --- | ----- | --- | ----- | --- | ----- | ------------- | --- | ------ |
|     |     |     |     |     | t     | m+1 | t−m:t |     | m+1   |               |     |        |
l=1
(cid:81)m
where we use 2 21{t−l+1∈T} to calculate the inverse propensity score. When T and Y are clear
l=1
|          |           |           |           |     |       | 1        | 1 (T,Y). |     |     |     |     |     |
| -------- | --------- | --------- | --------- | --- | ----- | -------- | -------- | --- | --- | --- | --- | --- |
| from the | context   | we        | omit them | and | use   | for      |          |     |     |     |     |     |
|          |           |           |           |     |       | t        | t        |     |     |     |     |     |
| Using    | the above | notation, |           | we  | could | re-write |          |     |     |     |     |     |
|          |           |           |           |     |       |          | 1 T      |     |     |     |     |     |
(cid:88)
|     |     |     |     |     | τˆ −τ | =   |     | 1 (T,Y) |     |     |     |     |
| --- | --- | --- | --- | --- | ----- | --- | --- | ------- | --- | --- | --- | --- |
|     |     |     |     |     | m     | m T | −m  | t       |     |     |     |     |
t=m+1
| Note that | ∀t∈{m+1,m+2,...,T}, |     |     |     |     |               |     |     |     |     |     |        |
| --------- | ------------------- | --- | --- | --- | --- | ------------- | --- | --- | --- | --- | --- | ------ |
|           |                     |     |     |     |     | E[1 (T,Y)]=0. |     |     |     |     |     | (EC.2) |
t
Recall that any regular switchback experiment can be represented by T={t ,t ,...,t }⊆[T].
0 1 K
Define f :[T]→T to be the “determining randomization point of period t”, i.e.
T
(t)=max{j|j∈T,j≤t}
f
T
T
such that W uniquely determines the distribution of W , i.e. W =W . When is clear from
|             | fT(t) |      |          |           |     |         |          | t        | t   | fT(t) |     |     |
| ----------- | ----- | ---- | -------- | --------- | --- | ------- | -------- | -------- | --- | ----- | --- | --- |
| the context | we    | also | omit the | subscript |     | and use | f(t) for | f T (t). |     |       |     |     |
Similarly, we define fm(t):[T]→{0,1}T, which maps a time period to a subset of the set T, to
T
be the “determining randomization points of periods {t−m,t−m+1,...,t}”, i.e.
|     |     |     |     | fm(t)={j|∃i∈{t−m,...,t},s.t.j=f |     |     |     |     | (i)} |     |     |     |
| --- | --- | --- | --- | ------------------------------- | --- | --- | --- | --- | ---- | --- | --- | --- |
|     |     |     |     | T                               |     |     |     |     | T    |     |     |     |

ec3
| e-companionto |     | Bojinov, | Simchi-Levi, | and | Zhao: | SwitchbackExperiments |     |     |     |     |     |     |
| ------------- | --- | -------- | ------------ | --- | ----- | --------------------- | --- | --- | --- | --- | --- | --- |
fm(t)⊆T⊆[T].
such that And fm(t) contains all the time periods whose coin flips determine the
|     |     | T   |     |     | T   |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
distributions of W ,W ,...,W . Denote |fm(t)|=J. We keep in mind that J depends on m,t
|     |     | t−m |     | t−m+1 | t   |     | T   |     |     |     |     |     |
| --- | --- | --- | --- | ----- | --- | --- | --- | --- | --- | --- | --- | --- |
and T, yet they are all omitted for brevity. Since W ,W ,...,W are determined by at least
|     |     |     |     |     |     |     |     | t−m | t−m+1 |     | t   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | ----- | --- | --- | --- |
one randomization point f(t−m), we know that fm(t)(cid:54)=∅ is non-empty, i.e.,
T
|     |     |     |     |     |     | |fm(t)|=J |     | ≥1. |     |     |     | (EC.3) |
| --- | --- | --- | --- | --- | --- | --------- | --- | --- | --- | --- | --- | ------ |
T
Finally, define “overlapping randomization points of periods {t−m,t−m+1,...,t} and {t(cid:48)−
m,t(cid:48)−m+1,...,t(cid:48)}”
|     |     |     | to  | be  |     |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
O (t,t(cid:48))=fm(t)∩fm(t(cid:48))
|     |     |     |     |     |     | T   | T   | T   |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
T,
Denote |O T (t,t(cid:48))|=Jo. We keep in mind that Jo depends on m,t,t(cid:48) and yet they are all omitted
for brevity.
| EC.4.2. |     | Lemma | 1: Adversarial |     | Selection |     | of  | Potential |     | Outcomes |     |     |
| ------- | --- | ----- | -------------- | --- | --------- | --- | --- | --------- | --- | -------- | --- | --- |
EC.4.2.1. Preliminaries. We first introduce two Lemmas for the proof of Lemma 1.
Lemma EC.2. Under Assumptions 2–3, for any t∈[T], let |fm(t)|=J.
T
|     |     | E[12]=(2J−1)Y |     |     | (1  | )2+2Y | (1    | )Y (0 | )+(2J−1)Y |     | (0 )2. | (EC.4) |
| --- | --- | ------------- | --- | --- | --- | ----- | ----- | ----- | --------- | --- | ------ | ------ |
|     |     |               |     | t   | m+1 |       | t m+1 | t     | m+1       |     | t m+1  |        |
t
|     |     |     |     |     | |fm(t)| |     |     |     |     |     | fm(t) |     |
| --- | --- | --- | --- | --- | ------- | --- | --- | --- | --- | --- | ----- | --- |
Proof of Lemma EC.2. Denote T = J. Let the elements be T = {u ,u ,...,u }. Let
|       |            |           |         |            |             |            |             |              |     |           | 1         | 2 J      |
| ----- | ---------- | --------- | ------- | ---------- | ----------- | ---------- | ----------- | ------------ | --- | --------- | --------- | -------- |
| u <u  | <...<u     | .         |         |            |             |            |             |              |     |           |           |          |
| 1     | 2          | J         |         |            |             |            |             |              |     |           |           |          |
| Using | the        | notations | defined | earlier    |             | in Section | EC.4,       |              |     |           |           |          |
|       |            |           |         |            | (cid:8)     |            |             |              |     |           | (cid:9)2  |          |
|       | E[12]=Pr(W |           |         | =1         | )·          | Y (1       | )(2J·1−1)−Y |              | (0  | )(2J·0−1) |           |          |
|       |            | t         | t−m:t   | m+1        |             | t m+1      |             |              | t   | m+1       |           |          |
|       |            |           |         |            |             | (cid:8)    |             |              |     |           | (cid:9)2  |          |
|       |            | +Pr(W     |         | =0         | )·          | Y (1       | )(2J·0−1)−Y |              |     | (0        | )(2J·1−1) |          |
|       |            |           |         | t−m:t      | m+1         | t          | m+1         |              |     | t m+1     |           |          |
|       |            |           |         |            |             |            | (cid:8)     | )(2J·0−1)−Y  |     |           | )(2J·0−1) | (cid:9)2 |
|       |            | +Pr(W     |         | (cid:54)=1 | or          | 0 )·       | Y (1        |              |     |           | (0        |          |
|       |            |           |         | t−m:t      | J           | J          | t           | m+1          |     | t         | m+1       |          |
|       |            |           |         |            |             | (cid:8)    |             |              |     |           | (cid:9)2  |          |
|       |            | =Pr((W    |         | ,...,W     | )=1         | )· (2J−1)Y |             | (1           | )+Y | (0        | )         |          |
|       |            |           |         | u1 uJ      |             | J          |             | t m+1        |     | t m+1     |           |          |
|       |            |           |         |            |             |            | (cid:8)     |              |     |           | (cid:9)2  |          |
|       |            | +Pr((W    |         | ,...,W     | )=0         | )·         | −Y          | (1 )−(2J−1)Y |     | (0        | )         |          |
|       |            |           |         | u1         | uJ          | J          | t           | m+1          |     | t         | m+1       |          |
|       |            | +Pr((W    |         | ,...,W     | )(cid:54)=1 | or         | 0           | )·{−Y (1     | )+Y | (0        | )}2       |          |
|       |            |           |         | u1         | uJ          | J          | J           | t            | m+1 | t         | m+1       |          |
|       |            | =(2J−1)Y  |         |            | )2+2Y       |            |             | )+(2J−1)Y    |     |           | )2        |          |
|       |            |           |         | (1         |             | (1         | )Y (0       |              |     | (0        |           |          |
|       |            |           |         | t m+1      |             | t m+1      | t           | m+1          |     | t         | m+1       |          |
(cid:3)
| which | finishes | the | proof. |     |     |     |     |     |     |     |     |     |
| ----- | -------- | --- | ------ | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Lemma EC.3. Under Assumptions 2–3, for any t<t(cid:48)∈[T], when |O (t,t(cid:48))|=Jo=0,
T
|     |     |     |     |     |     | E[1 | 1   | ]=0. |     |     |     | (EC.5) |
| --- | --- | --- | --- | --- | --- | --- | --- | ---- | --- | --- | --- | ------ |
t t(cid:48)
(t,t(cid:48))|=Jo≥1,
| When | |O T |     |       |           |      |       |                 |     |       |              |      |     |
| ---- | ---- | --- | ----- | --------- | ---- | ----- | --------------- | --- | ----- | ------------ | ---- | --- |
|      |      |     | E[1 1 | ]=(2Jo    |      |       |                 |     |       |              |      |     |
|      |      |     |       | t(cid:48) | −1)Y | (1    | )Y t(cid:48) (1 | )+Y | (1    | )Y t(cid:48) | (0 ) |     |
|      |      |     | t     |           |      | t m+1 |                 | m+1 | t m+1 |              | m+1  |     |
)+(2Jo
|     |     |     |     | +Y  | (0    | )Y (1     |     | −1)Y | (0  | )Y  | (0 ).         | (EC.6) |
| --- | --- | --- | --- | --- | ----- | --------- | --- | ---- | --- | --- | ------------- | ------ |
|     |     |     |     |     | t m+1 | t(cid:48) | m+1 |      | t   | m+1 | t(cid:48) m+1 |        |

ec4 e-companionto Bojinov, Simchi-Levi, and Zhao: SwitchbackExperiments
Proof of Lemma EC.3. Denote |fm(t)|=J, |fm(t(cid:48))|=J(cid:48), and |O (t,t(cid:48))|=Jo. Let the elements
T T T
be fm(t)={u ,u ,...,u }, fm(t(cid:48))={u(cid:48),u(cid:48),...,u(cid:48) }, and O (t,t(cid:48))={uo,uo,...,uo }. Let u <u <
T 1 2 J T 1 2 J(cid:48) T 1 2 Jo 1 2
...<u , u(cid:48) <u(cid:48) <...<u(cid:48) , and uo <uo <...<uo .
J 1 2 J(cid:48) 1 2 Jo
One time period could have different numberings in fm(t), fm(t(cid:48)), and O (t,t(cid:48)). For example,
T T T
u =u(cid:48) =uo, and u =u(cid:48) =uo . See Table EC.1 for an illustrator of the determining ran-
J−Jo+1 1 1 J Jo Jo
domization points and the overlapping randomization points.
TableEC.1 Illustratorofthedeterminingrandomizationpointsandtheoverlappingrandomizationpoints.
u u ... u ... u
1 2 J−Jo+1 J
uo ... uo
1 Jo
u(cid:48) ... u(cid:48) u(cid:48) ... u(cid:48)
1 Jo Jo+1 J(cid:48)
Each columns stands for one time period. The first row stands for the determining randomization points of
f
T
m(t);thesecondrowfortheoverlappingrandomizationpointsofOT(t,t(cid:48));andthethirdrowforthedetermining
randomizationpointsoffm(t(cid:48)).
T
First, when Jo=0, this implies that 1 and 1 are independent. Then E[1 1 ]=E[1 ]E[1 ]=0,
t t(cid:48) t t(cid:48) t t(cid:48)
where the second equality is due to (EC.2).
When Jo≥1, this implies that 1 and 1 are correlated. Using the notations defined above,
t t(cid:48)
(cid:104) (cid:104) (cid:12) (cid:105)(cid:105)
E[1 1 ]=E E 1 1 (cid:12)W ,...,W (EC.7)
t t(cid:48) W uo 1 ,...,W uo Jo t t(cid:48)(cid:12) uo 1 uo Jo
(cid:16) (cid:17) (cid:104) (cid:12) (cid:105)
=Pr (W ,...,W )=1 E 1 1 (cid:12)(W ,...,W )=1
uo 1 uo Jo Jo t t(cid:48)(cid:12) uo 1 uo Jo Jo
(cid:16) (cid:17) (cid:104) (cid:12) (cid:105)
+Pr (W ,...,W )=0 E 1 1 (cid:12)(W ,...,W )=0
uo 1 uo Jo Jo t t(cid:48)(cid:12) uo 1 uo Jo Jo
(cid:16) (cid:17) (cid:104) (cid:12) (cid:105)
+Pr (W ,...,W )(cid:54)=1 or 0 E 1 1 (cid:12)(W ,...,W )(cid:54)=1 or 0
uo 1 uo Jo Jo Jo t t(cid:48)(cid:12) uo 1 uo Jo Jo Jo
Next we go over the three cases of (W ,...,W ) as decomposed above. Note that conditional
uo
1
uo
Jo
on (W ,...,W ), 1 and 1 are independent, i.e.,
uo 1 uo Jo t t(cid:48)
(cid:104) (cid:12) (cid:105) (cid:104) (cid:12) (cid:105) (cid:104) (cid:12) (cid:105)
E 1 1 (cid:12)W ,...,W =E 1 (cid:12)W ,...,W E 1 (cid:12)W ,...,W
t t(cid:48)(cid:12) uo 1 uo Jo t(cid:12) uo 1 uo Jo t(cid:48)(cid:12) uo 1 uo Jo
(1) With probability 1/2Jo, (W ,...,W )=1 , in which case
uo
1
uo
Jo
Jo
(cid:104) (cid:12) (cid:105)
E 1 (cid:12)W ,...,W =Pr(W =1 )· (cid:8) Y (1 )(2J·1−1)+Y (0 ) (cid:9)
t(cid:12) uo 1 uo Jo t−m:t m+1 t m+1 t m+1
(cid:8) (cid:9)
+Pr(W (cid:54)=1 )· Y (1 )(2J·0−1)+Y (0 )
t−m:t m+1 t m+1 t m+1
(cid:0) (cid:1) (cid:8) (cid:9)
=Pr (W ,W ,...,W )=1 · Y (1 )(2J−1)+Y (0 )
u1 u2 uJ−Jo J−Jo t m+1 t m+1
(cid:0) (cid:1)
+Pr (W ,W ,...,W )(cid:54)=1 ·{−Y (1 )+Y (0 )}
u1 u2 uJ−Jo J−Jo t m+1 t m+1
(cid:18) (cid:19)
1 (cid:8) (cid:9) 1
= · Y (1 )(2J−1)+Y (0 ) + 1− ·{−Y (1 )+Y (0 )}
2J−Jo t m+1 t m+1 2J−Jo t m+1 t m+1
=(2Jo
−1)Y (1 )+Y (0 )
t m+1 t m+1

e-companionto Bojinov, Simchi-Levi, and Zhao: SwitchbackExperiments ec5
where the third equality is due to (2). Similarly,
(cid:104) (cid:12) (cid:105) (cid:110) (cid:111)
E 1 (cid:12)W ,...,W =Pr(W =1 )· Y (1 )(2J(cid:48) ·1−1)+Y (0 )
t(cid:48)(cid:12) uo 1 uo Jo t(cid:48)−m:t(cid:48) m+1 t(cid:48) m+1 t(cid:48) m+1
(cid:110) (cid:111)
+Pr(W (cid:54)=1 )· Y (1
)(2J(cid:48)
·0−1)+Y (0 )
t(cid:48)−m:t(cid:48) m+1 t(cid:48) m+1 t(cid:48) m+1
(cid:16) (cid:17) (cid:110) (cid:111)
=Pr (W ,W ,...,W )=1 · Y (1
)(2J(cid:48)
−1)+Y (0 )
u(cid:48) Jo+1 u(cid:48) Jo+2 u(cid:48) J(cid:48) J(cid:48)−Jo t(cid:48) m+1 t(cid:48) m+1
(cid:16) (cid:17)
+Pr (W ,W ,...,W )(cid:54)=1 ·{−Y (1 )+Y (0 )}
u(cid:48) Jo+1 u(cid:48) Jo+2 u(cid:48) J(cid:48) J(cid:48)−Jo t(cid:48) m+1 t(cid:48) m+1
(cid:18) (cid:19)
1 (cid:110) (cid:111) 1
= · Y (1
)(2J(cid:48)
−1)+Y (0 ) + 1− ·{−Y (1 )+Y (0 )}
2J(cid:48)−Jo t(cid:48) m+1 t(cid:48) m+1 2J(cid:48)−Jo t(cid:48) m+1 t(cid:48) m+1
=(2Jo
−1)Y (1 )+Y (0 )
t(cid:48) m+1 t(cid:48) m+1
(2) With probability 1/2Jo, (W ,...,W )=0 , in which case
uo
1
uo
Jo
Jo
(cid:104) (cid:12) (cid:105)
E 1 (cid:12)W ,...,W =Pr(W =0 )· (cid:8) −Y (1 )−Y (0 )(2J·1−1) (cid:9)
t(cid:12) uo 1 uo Jo t−m:t m+1 t m+1 t m+1
(cid:8) (cid:9)
+Pr(W (cid:54)=1 )· −Y (1 )−Y (0 )(2J·0−1)
t−m:t m+1 t m+1 t m+1
(cid:18) (cid:19)
1 (cid:8) (cid:9) 1
= · −Y (1 )−Y (0 )(2J−1) + 1− ·{−Y (1 )+Y (0 )}
2J−Jo t m+1 t m+1 2J−Jo t m+1 t m+1
=−Y (1
)−(2Jo
−1)Y (0 )
t m+1 t m+1
(cid:104) (cid:12) (cid:105) (cid:110) (cid:111)
E 1 (cid:12)W ,...,W =Pr(W =0 )· −Y (1 )−Y (0 )(2J(cid:48) ·1−1)
t(cid:48)(cid:12) uo 1 uo Jo t(cid:48)−m:t(cid:48) m+1 t(cid:48) m+1 t(cid:48) m+1
(cid:110) (cid:111)
+Pr(W (cid:54)=1 )· −Y (1 )−Y (0
)(2J(cid:48)
·0−1)
t(cid:48)−m:t(cid:48) m+1 t(cid:48) m+1 t(cid:48) m+1
(cid:18) (cid:19)
1 (cid:110) (cid:111) 1
= · −Y (1 )−Y (0
)(2J(cid:48)
−1) + 1− ·{−Y (1 )+Y (0 )}
2J(cid:48)−Jo t(cid:48) m+1 t(cid:48) m+1 2J(cid:48)−Jo t(cid:48) m+1 t(cid:48) m+1
=−Y (1
)−(2Jo
−1)Y (0 )
t(cid:48) m+1 t(cid:48) m+1
(3) With probability 1−2·(1/2Jo), (W ,...,W )(cid:54)=1 or 0 , in which case
uo
1
uo
Jo
Jo Jo
(cid:104) (cid:12) (cid:105)
E 1 (cid:12)W ,...,W =−Y (1 )+Y (0 )
t(cid:12) uo 1 uo Jo t m+1 t m+1
(cid:104) (cid:12) (cid:105)
E 1 (cid:12)W ,...,W =−Y (1 )+Y (0 )
t(cid:48)(cid:12) uo 1 uo Jo t(cid:48) m+1 t(cid:48) m+1
Finally, putting all above together into (EC.7), we have
1 (cid:110) (cid:111) (cid:110) (cid:111)
E[1 1 ]= · (2Jo −1)Y (1 )+Y (0 ) · (2Jo −1)Y (1 )+Y (0 )
t t(cid:48) 2Jo t m+1 t m+1 t(cid:48) m+1 t(cid:48) m+1
1 (cid:110) (cid:111) (cid:110) (cid:111)
+ · −Y (1
)−(2Jo
−1)Y (0 ) · −Y (1
)−(2Jo
−1)Y (0 )
2Jo t m+1 t m+1 t(cid:48) m+1 t(cid:48) m+1
(cid:26) (cid:27)
2
+ 1− ·{−Y (1 )+Y (0 )}·{−Y (1 )+Y (0 )}
2Jo t m+1 t m+1 t(cid:48) m+1 t(cid:48) m+1
=(2Jo
−1)Y (1 )Y (1 )+Y (1 )Y (0 )+Y (0 )Y (1
)+(2Jo
−1)Y (0 )Y (0 )
t m+1 t(cid:48) m+1 t m+1 t(cid:48) m+1 t m+1 t(cid:48) m+1 t m+1 t(cid:48) m+1
which finishes the proof. (cid:3)

ec6 e-companionto Bojinov, Simchi-Levi, and Zhao: SwitchbackExperiments
EC.4.2.2. Proof of Lemma 1. The proof of Lemma 1 is through careful expansion of the
risk function, the expected square loss.
Proof of Lemma 1. From Lemma EC.2 and Lemma EC.3, all the terms are quadratic, and
all the coefficients are non-negative. That is, after multiplying the constant (T −m)2, for any
T∈[T],Y∈Y we can express in canonical form the following:
(cid:104) (cid:105)
(T −m)2·E (τˆ (W ,Y)−τ (Y))2
W1:T∼η(·) m 1:T m
T
(cid:88) (cid:8) (cid:9)
= a (11)Y (1 )2+a (10)Y (1 )Y (0 )+a (00)Y (0 )2
t t m+1 t t m+1 t m+1 t t m+1
t=m+1
(cid:88)
+ {b (11)Y (1 )Y (1 )+b (10)Y (1 )Y (0 )
tt(cid:48) t m+1 t(cid:48) m+1 tt(cid:48) t m+1 t(cid:48) m+1
m+1≤t<t(cid:48)≤T
+ b (01)Y (0 )Y (1 )+b (00)Y (0 )Y (0 )}
tt(cid:48) t m+1 t(cid:48) m+1 tt(cid:48) t m+1 t(cid:48) m+1
Combining Lemma EC.2 and inequality (EC.3), a (11),a (10),a (00) are all strictly positive. From
t t t
Lemma EC.3 b (11),b (10),b (01),b (00) are all non-negative.
tt(cid:48) tt(cid:48) tt(cid:48) tt(cid:48)
For the squared terms, y2≤B2, where the inequality is due to convexity. For the cross-product
terms, y ·y ≤ (y2 +y2)/2 ≤ B2 where the first inequality is due to Cauchy-Schwarz, and the
1 2 1 2
second inequality is due to convexity. Combining that fact that all coefficients are non-negative,
r(η ,Y)≤r(η ,Y+)=r(η ,Y−).
T T T
Moreover,foranyY∈Y suchthatY(cid:54)=Y+ orY−,if∃t∈{m+1,...,T}suchthat−B<Y (1 )<
t m+1
B.Thenfrominequality(EC.3),a (11)>0,sotheinequalityisstrict.Similarly,if∃t∈{m+1,...,T}
t
such that −B<Y (0 )<B, then combine a (00)>0, so the inequality is strict. (cid:3)
t m+1 t
EC.4.2.3. Implications of Lemma 1. Lemma 1 simplifies the minimax problem in (6).
Instead of thinking it as a minimax problem, we can now replace Y by either Y+ or Y−, and solve
only a minimization problem.
Here we state Lemma EC.4 that is a direct implication of Lemma 1. It will be frequently used
later on.
Lemma EC.4. When Y=Y+ or Y=Y−, under Assumptions 1–3, for any t∈[T],
E[12]=2J+1B2.
t
For any t<t(cid:48)∈[T], when |O (t,t(cid:48))|=Jo=0,
T
E[1 1 ]=0
t t(cid:48)
When |O (t,t(cid:48))|=Jo≥1,
T
E[1 1 ]=2Jo+1B2
t t(cid:48)
Proof of Lemma EC.4. Replace Y (1 )=Y (0 ) by B or −B, into the expressions in Lem-
t m+1 t m+1
mas EC.2 and EC.3. (cid:3)

e-companionto Bojinov, Simchi-Levi, and Zhao: SwitchbackExperiments ec7
EC.4.3. Structural Results of the Optimal Design
First note that when we focus on the optimal design, we treat T and m both as constants. So the
constant of 1/(T −m) in the expression of the risk function does not affect the optimal design.
EC.4.3.1. Proof of Lemma 2.
Proof of Lemma 2. We prove the two parts separately, both by contradiction.
(1) Suppose there exists an optimal design T={t =1,t ,t ,...,t } such that t ≤m+1. Then
0 1 2 K 1
(cid:12) (cid:12)
we try to construct another design T˜, such that (cid:12)T˜(cid:12)=K =|T|−1. And the K elements are T˜ =
(cid:12) (cid:12)
{t˜ =1,t˜ =t ,t˜ =t ,...,t˜ =t }.
0 1 2 2 3 K−1 K
TableEC.2 AnexampleoftworegularswitchbackexperimentsTandT˜ whenm=4andt =3.
1
1 2 3 4 5 6 ...
T (cid:88) − (cid:88) − − (cid:88) ...
T˜ (cid:88) − − − − (cid:88) ...
Each checkmark beneath a number indicates that this number is within that set; and each dash
beneathanumberindicatesthatthisnumberisnotwithinthatset.Forexample,thecheckmark(cid:88)
beneathnumber3indicatesthat3∈T;andthedash−beneathnumber3indicatesthat3(cid:54)=T˜.
Next we argue that when Y=Y+ or Y=Y−,
r(T,Y)>r(T˜,Y),
which suggests that T is not the optimal design.
First,focusonthesquaredterms.Foranym+1≤t≤t +m−1,t ∈fm(t),t (cid:54)=fm(t).Moreover,
1 1 T 1 T˜
(cid:12) (cid:12)
t−m≤t
1
−1, so that t
0
∈f
T˜
m(t). So f
T
m(t)−{t
1
}=f
T˜
m(t), and (cid:12)f
T˜
m(t)(cid:12)≥1. As a result,
E[1 (T)2]−E[1 (T˜)2]≥(22+1−21+1)B2=4B2.
t t
For any t≥t +m, either (i) f (t−m)=t , in which case f (t−m)=t . This is the only difference
1 T 1 T˜ 0
(cid:12) (cid:12)
between f
T
m(t) and f
T˜
m(t), i.e., f
T
m(t)−{t
1
}=f
T˜
m(t)−{t
0
}. So |f
T
m(t)|=(cid:12)f
T˜
m(t)(cid:12). The second case
is (ii) f (t−m)≥t , in which case fm(t)=fm(t). Both cases suggest that
T 2 T T˜
E[1 (T)2]−E[1 (T˜)2]=0.
t t
So we have
(cid:88) T E(cid:2)1 (T)2 (cid:3) − (cid:88) T E (cid:104) 1 (T˜)2 (cid:105) = t1+ (cid:88) m−1 (cid:16) E(cid:2)1 (T)2 (cid:3) −E (cid:104) 1 (T˜)2 (cid:105)(cid:17) + (cid:88) T (cid:16) E(cid:2)1 (T)2 (cid:3) −E (cid:104) 1 (T˜)2 (cid:105)(cid:17)
t t t t t t
t=m+1 t=m+1 t=m+1 t=t1+m
t1+
(cid:88)
m−1
≥ (4B2)+0
t=m+1
=4(t −1)B2
1
>0

ec8 e-companionto Bojinov, Simchi-Levi, and Zhao: SwitchbackExperiments
Second, focus on the cross product terms. For any t and t(cid:48) such that m+1≤t<t(cid:48)≤t +m−1,
1
t ∈ O (t,t(cid:48)),t (cid:54)= O (t,t(cid:48)). Moreover, t−m ≤ t −1, so that t ∈ O (t,t(cid:48)). So O (t,t(cid:48))−{t } =
1 T 1 T˜ 1 0 T T 1
O (t,t(cid:48)), and |O (t,t(cid:48))|≥1. As a result,
T˜ T˜
E[1 (T)1 (T)]−E[1 (T˜)1 (T˜)]≥(22+1−21+1)B2=4B2>0.
t t(cid:48) t t(cid:48)
Foranym+1≤t<t(cid:48)≤T suchthatt(cid:48)≥t +m,either(i)f (t(cid:48)−m)=t ,inwhichcasef (t(cid:48)−m)=
1 T 1 T˜
t . So O (t,t(cid:48))−{t }=O (t,t(cid:48))−{t }. So |O (t,t(cid:48))|=|O (t,t(cid:48))|. The second case is (ii) f (t(cid:48)−m)≥
0 T 1 T˜ 0 T T˜ T
t , in which case O (t,t(cid:48))=O (t,t(cid:48)). Both cases suggest that
2 T T˜
E[1 (T)1 (T)]−E[1 (T˜)1 (T˜)]=0.
t t(cid:48) t t(cid:48)
So we have
(cid:88) (cid:88) (cid:104) (cid:105)
E[1 (T)1 (T)]− E 1 (T˜)1 (T˜)
t t(cid:48) t t(cid:48)
m+1≤t<t(cid:48)≤T m+1≤t<t(cid:48)≤T
(cid:88) (cid:16) (cid:104) (cid:105)(cid:17) (cid:88) (cid:16) (cid:104) (cid:105)(cid:17)
= E[1 (T)1 (T)]−E 1 (T˜)1 (T˜) + E[1 (T)1 (T)]−E 1 (T˜)1 (T˜)
t t(cid:48) t t(cid:48) t t(cid:48) t t(cid:48)
m+1≤t<t(cid:48)≤t1+m−1 m+1≤t<t(cid:48)≤T
t(cid:48)≥t1+m
≥0
Combine both square terms and cross-product terms we know that
r(T,Y)>r(T˜,Y).
(2) Suppose there exists an optimal design T={t =1,t ,t ,...,t } such that t ≥T −m+1.
0 1 2 K K
(cid:12) (cid:12)
Then we try to construct another design T˜, such that (cid:12)T˜(cid:12)=K =|T|−1. And the K elements are
(cid:12) (cid:12)
T˜ ={t˜ =1,t˜ =t ,t˜ =t ,...,t˜ =t }.
0 1 1 2 2 K−1 K−1
TableEC.3 AnexampleoftworegularswitchbackexperimentsTandT˜ whenm=4and
t =T−2.
K
... T −5 T −4 T −3 T −2 T −1 T
T ... (cid:88) − (cid:88) (cid:88) − −
T˜ ... (cid:88) − (cid:88) − − −
Each checkmark beneath a number indicates that this number is within that set; and each dash
beneathanumberindicatesthatthisnumberisnotwithinthatset.Forexample,thecheckmark(cid:88)
beneathnumberT−2indicatesthatT−2∈T;andthedash−beneathnumberT−2indicatesthat
T−2(cid:54)=T˜.
Next we argue that when Y=Y+ or Y=Y−,
r(T,Y)>r(T˜,Y),
which suggests that T is not the optimal design.

e-companionto Bojinov, Simchi-Levi, and Zhao: SwitchbackExperiments ec9
First focus on the squared terms. For any m+1≤t≤t −1, fm(t)=fm(t) is totally unchanged.
K T T˜
E[1 (T)2]−E[1 (T˜)2]=0.
t t
For any t ≤t≤T, t ∈/ fm(t),t ∈fm(t). And all the other determining randomization points
K K T˜ K T
(cid:12) (cid:12)
are unchanged. So f
T˜
m(t)⊂f
T
m(t) and f
T
m(t)−{t
K
}=f
T˜
m(t) and (cid:12)f
T˜
m(t)(cid:12)≥1.
E[1 (T)2]−E[1 (T˜)2]≥(22+1−21+1)B2=4B2.
t t
So we have
(cid:88) T E(cid:2)1 (T)2 (cid:3) − (cid:88) T E (cid:104) 1 (T˜)2 (cid:105) = t (cid:88)K−1 (cid:16) E(cid:2)1 (T)2 (cid:3) −E (cid:104) 1 (T˜)2 (cid:105)(cid:17) + (cid:88) T (cid:16) E(cid:2)1 (T)2 (cid:3) −E (cid:104) 1 (T˜)2 (cid:105)(cid:17)
t t t t t t
t=m+1 t=m+1 t=m+1 t=tK
T
(cid:88)
≥ (4B2)+0
t=tK
=4(T −t +1)B2
K
>0
Next we focus on the cross-product terms. For any m+1≤t<t(cid:48) ≤T such that t≤t −1,
K
O (t,t(cid:48))=O (t,t(cid:48)) is totally unchanged.
T T˜
E[1 (T)1 (T)]−E[1 (T˜)1 (T˜)]=0.
t t(cid:48) t t(cid:48)
For any t ≤t<t(cid:48)≤T, since t(cid:48)−m≤T −m≤t −1, so f (t(cid:48)−m)<t and |O (t,t(cid:48))|≥1 must
K K T˜ K T˜
contain an element. Moreover, O (t,t(cid:48))⊂O (t,t(cid:48)). So
T˜ T
E[1 (T)1 (T)]−E[1 (T˜)1 (T˜)]≥(22+1−21+1)B2≥4B2>0.
t t(cid:48) t t(cid:48)
So we have
(cid:88) (cid:88) (cid:104) (cid:105)
E[1 (T)1 (T)]− E 1 (T˜)1 (T˜)
t t(cid:48) t t(cid:48)
m+1≤t<t(cid:48)≤T m+1≤t<t(cid:48)≤T
(cid:88) (cid:16) (cid:104) (cid:105)(cid:17) (cid:88) (cid:16) (cid:104) (cid:105)(cid:17)
= E[1 (T)1 (T)]−E 1 (T˜)1 (T˜) + E[1 (T)1 (T)]−E 1 (T˜)1 (T˜)
t t(cid:48) t t(cid:48) t t(cid:48) t t(cid:48)
m+1≤t<t(cid:48)≤T tK≤t<t(cid:48)≤T
t≤tK−1
≥0
Combine both square terms and cross-product terms we know that
r(T,Y)>r(T˜,Y).
(cid:3)

ec10
|           |     |       |     |          |     | e-companionto |     | Bojinov, | Simchi-Levi, |     | and | Zhao: SwitchbackExperiments |     |     |
| --------- | --- | ----- | --- | -------- | --- | ------------- | --- | -------- | ------------ | --- | --- | --------------------------- | --- | --- |
| EC.4.3.2. |     | Proof |     | of Lemma | 3.  |               |     |          |              |     |     |                             |     |     |
Proof of Lemma 3. Recall that we denote t =1 and t =T +1. First, from Lemma 2, t ≥
|     |     |     |     |     |     |     | 0   |     | K+1 |     |     |     |     | 1   |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
m+2,t ≤T −m. So k=1 and k=K cases both hold. Next, when 2≤k≤K−1, we prove by
K
contradiction.
T,
Suppose there exists some optimal design such that ∃2≤k≤K−1,s.t. t −t ≤m−1.
|     |     |     |     |     |     |     |     |     |     |     |     | k+1 | k−1 |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Denote
|     |     |     |     |     | K={k∈{2:K−1}|t |     |     | −t  | ≤m−1}. |     |     |     |     |     |
| --- | --- | --- | --- | --- | -------------- | --- | --- | --- | ------ | --- | --- | --- | --- | --- |
|     |     |     |     |     |                |     |     | k+1 | k−1    |     |     |     |     |     |
Since K(cid:54)=∅, pick j =maxK to be the largest element in K. Apparently j ≤K −1 since j ∈{2:
K,
K −1}. We also know that t ≥ t +m, because otherwise j +1 ∈ which contradicts the
|            |     |       |     |     | j+2 | j   |     |     |     |     |     |     |     |     |
| ---------- | --- | ----- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| maximality |     | of j. |     |     |     |     |     |     |     |     |     |     |     |     |
(cid:12) (cid:12)
We now construct another design T˜ such that (cid:12)T˜(cid:12)=K =|T|−1, and the K elements are T˜ =
(cid:12) (cid:12)
| {t˜ =1,t˜ |     | ,...,t˜ |     |     | ,t˜   | ,...,t˜ |     |     |     |     |     |     |     |     |
| --------- | --- | ------- | --- | --- | ----- | ------- | --- | --- | --- | --- | --- | --- | --- | --- |
|           |     | =t      |     | =t  | =t    |         | =t  | }.  |     |     |     |     |     |     |
| 0         | 1   | 1       | j−1 | j−1 | j j+1 |         | K−1 | K   |     |     |     |     |     |     |
TableEC.4 AnexampleoftworegularswitchbackexperimentsTandT˜ whenm=4andt =t −1=t +2.
|     |     |     |     |     |          |     |     |       |       |     |          | j j+1 | j−1 |     |
| --- | --- | --- | --- | --- | -------- | --- | --- | ----- | ----- | --- | -------- | ----- | --- | --- |
|     |     | ... | t   | j−1 | t j−1 +1 | t   |     | t j+1 | t j+1 | +1  | t j+1 +2 | t j+2 | ... |     |
j
| T   |     | ... | (cid:88) |     | −   | (cid:88) |     | (cid:88) | −   |     | −   | (cid:88) | ... |     |
| --- | --- | --- | -------- | --- | --- | -------- | --- | -------- | --- | --- | --- | -------- | --- | --- |
| T˜  |     |     | (cid:88) |     |     |          |     | (cid:88) |     |     |     | (cid:88) |     |     |
|     |     | ... |          |     | −   | −        |     |          | −   |     | −   |          | ... |     |
Eachcheckmarkbeneathanumberindicatesthatthisnumberiswithinthatset;andeachdashbeneathanumberindicates
that this number is not within that set. For example, the checkmark (cid:88) beneath number t indicates that t ∈T; and the
|                     |     |       |      |                |      |              |     |     |     |     | j   |     | j   |     |
| ------------------- | --- | ----- | ---- | -------------- | ---- | ------------ | --- | --- | --- | --- | --- | --- | --- | --- |
| dash−beneathnumbert |     |       |      | indicatesthatt |      | (cid:54)=T˜. |     |     |     |     |     |     |     |     |
|                     |     |       |      | j              | j    |              |     |     |     |     |     |     |     |     |
| Next                | we  | argue | that | when           | Y=Y+ | or Y=Y−,     |     |     |     |     |     |     |     |     |
r(T,Y)>r(T˜,Y),
T
| which | suggests |     | that | is not | the optimal | design. |     |     |     |     |     |     |     |     |
| ----- | -------- | --- | ---- | ------ | ----------- | ------- | --- | --- | --- | --- | --- | --- | --- | --- |
First focus on the squared terms. When t≤t −1, fm(t)=fm(t) is totally unchanged.
|     |     |     |     |     |     |               | j   |           | T   | T˜  |     |     |     |     |
| --- | --- | --- | --- | --- | --- | ------------- | --- | --------- | --- | --- | --- | --- | --- | --- |
|     |     |     |     |     |     | E[1 (T)2]−E[1 |     | (T˜)2]=0. |     |     |     |     |     |     |
|     |     |     |     |     |     | t             |     | t         |     |     |     |     |     |     |
When t ≤t≤t +m−1, this suggests that t−m≤t −1 so that f ≤t −1. So t ∈/ fm(t),t ∈
|     | j   |     | j   |     |     |     |     |     | J   |     | T˜  | j   | j   | j   |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
T˜
fm(t). And all the other determining randomization points are unchanged. So fm(t)⊂fm(t) and
| T         |     |     |      |               |                 |                           |     |     |     |     |     |     | T˜ T |     |
| --------- | --- | --- | ---- | ------------- | --------------- | ------------------------- | --- | --- | --- | --- | --- | --- | ---- | --- |
|           |     |     |      | (cid:12)      | (cid:12)        |                           |     |     |     |     |     |     |      |     |
| f m(t)−{t |     | }=f | m(t) | and (cid:12)f | m(t)(cid:12)≥1. |                           |     |     |     |     |     |     |      |     |
| T         |     | j   | T˜   |               | T˜              |                           |     |     |     |     |     |     |      |     |
|           |     |     |      | E[1           | (T)2]−E[1       | (T˜)2]≥(22+1−21+1)B2=4B2. |     |     |     |     |     |     |      |     |
|           |     |     |      |               | t               | t                         |     |     |     |     |     |     |      |     |
When t +m≤t≤T, either (i) f (t−m)=t , in which case f (t−m)=t . This is the only
|     | j   |     |     |     | T   |     | j   |     |     | T˜  |     | j−1 |          |          |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | -------- | -------- |
|     |     |     |     |     |     |     |     |     |     |     |     |     | (cid:12) | (cid:12) |
difference between f m(t) and f m(t), i.e., f m(t)−{t }=f m(t)−{t }. So |f m(t)|=(cid:12)f m(t)(cid:12). The
|     |     |     | T   |     | T˜  |     | T   | j   | T˜  |     | j−1 | T   | T˜  |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
second case is (ii) f (t−m)≥t , in which case fm(t)=fm(t). Both cases suggest that
|     |     |     | T   |     | j+1 |     |     | T   |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
T˜
(T˜)2]=0.
|     |     |     |     |     |     | E[1 (T)2]−E[1 |     |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | ------------- | --- | --- | --- | --- | --- | --- | --- | --- |
|     |     |     |     |     |     | t             |     | t   |     |     |     |     |     |     |

e-companionto Bojinov, Simchi-Levi, and Zhao: SwitchbackExperiments ec11
So we have
(cid:88) T E(cid:2)1 (T)2 (cid:3) − (cid:88) T E (cid:104) 1 (T˜)2 (cid:105)
t t
t=m+1 t=m+1
= t (cid:88) j−1 (cid:16) E(cid:2)1 (T)2 (cid:3) −E (cid:104) 1 (T˜)2 (cid:105)(cid:17) + tj+ (cid:88) m−1 (cid:16) E(cid:2)1 (T)2 (cid:3) −E (cid:104) 1 (T˜)2 (cid:105)(cid:17) + (cid:88) T (cid:16) E(cid:2)1 (T)2 (cid:3) −E (cid:104) 1 (T˜)2 (cid:105)(cid:17)
t t t t t t
t=m+1 t=tj t=tj+m
tj+m−1
(cid:88)
≥0+ (4B2)+0
t=tj
=4(m−1)B2
>0
Next we focus on the cross-product terms. Let m+1≤t<t(cid:48)≤T. There are many cases which
we summarize in Table EC.5
TableEC.5 Summaryofthedifferencesbetweencross-producttermsundertworegular
switchbackexperimentsTandT˜.
T T˜
m+1≤t≤t ,t<t(cid:48)≤T unchanged
j−1
t ≤t≤t −1,t<t(cid:48)≤t +m−1 unchanged
j−1 j j
t ≤t≤t −1,t +m≤t(cid:48)≤t +m−1 0 4B2
j−1 j j j+1
t ≤t≤t −1,t +m≤t(cid:48)≤T unchanged
j−1 j j+1
t ≤t<t(cid:48)≤t +m−1 2
|OT(t,t(cid:48))|+1B2
2
|O˜T(t,t(cid:48))|+1B2
j j
t ≤t≤t +m−1,t +m≤t(cid:48)≤T unchanged
j j j
t +m≤t<t(cid:48)≤T unchanged
j
We explain Table EC.5.
Whenm+1≤t≤t ,t<t(cid:48)≤T,alltheoverlappingrandomizationpointsareearlierthant −
j−1 j−1
1, i.e., ∀a∈O (t,t(cid:48)),a≤t −1;∀a∈O (t,t(cid:48)),a≤t −1. So t ∈/ O (t,t(cid:48)), and the overlapping
T j−1 T˜ j−1 j T
randomization points are unchanged, i.e., O (t,t(cid:48))=O (t,t(cid:48)).
T T˜
When t ≤t≤t −1,t<t(cid:48) ≤t +m−1, all the overlapping randomization points are earlier
j−1 j j
than t , i.e., ∀a∈O (t,t(cid:48)),a≤t ;∀a∈O (t,t(cid:48)),a≤t . So t ∈/ O (t,t(cid:48)), and the overlapping
j−1 T j−1 T˜ j−1 j T
randomization points are unchanged, i.e., O (t,t(cid:48))=O (t,t(cid:48)).
T T˜
When t ≤t≤t −1,t +m≤t(cid:48)≤t +m−1, changing from T to T˜ increases the expected
j−1 j j j+1
values. This is because t(cid:48)−m≥t >t. So first, O (t,t(cid:48))=∅. But f (t(cid:48)−m)=t and t ∈fm(t),
j T T˜ j−1 j−1 T˜
which suggests that t ∈O (t,t(cid:48)). Also, ∀a∈fm(t(cid:48)),a≥t ;∀a∈fm(t),a≤t , which suggests
j−1 T˜ T˜ j−1 T j−1
that t is the only overlapping element. So, O (t,t(cid:48))={t }. In this case,
j−1 T˜ j−1
E[1 (T)1 (T)]−E[1 (T˜)1 (T˜)]=(0−21+1)B2=−4B2.
t t(cid:48) t t(cid:48)
When t ≤t≤t −1,t +m≤t(cid:48)≤T, since t(cid:48)−m≥t >t >t, O (t,t(cid:48))=O (t,t(cid:48))=∅.
j−1 j j+1 j+1 j T T˜

ec12 e-companionto Bojinov, Simchi-Levi, and Zhao: SwitchbackExperiments
When t ≤ t < t(cid:48) ≤ t +m−1, t ∈ O (t,t(cid:48)) and t ∈/ O (t,t(cid:48)). And all the other overlapping
j j j T j T˜
randomization points are unchanged, so O (t,t(cid:48))−{t }=O (t,t(cid:48)) and |O (t,t(cid:48))|≥1. In this case,
T j T˜ T˜
E[1 (T)1 (T)]−E[1 (T˜)1 (T˜)]≥(22+1−21+1)B2=4B2.
t t(cid:48) t t(cid:48)
Whent ≤t≤t +m−1,t +m≤t(cid:48)≤T,either(i)fm(t(cid:48)−m)=t ,inwhichcasef (t(cid:48)−m)=t .
j j j T j T˜ j−1
This is the only difference between O (t,t(cid:48)) and O (t,t(cid:48)), i.e., O (t,t(cid:48))−{t }=O (t,t(cid:48))−{t }.
T T˜ T j T˜ j−1
|O (t,t(cid:48))|=|O (t,t(cid:48))|. The second case is (ii) f (t(cid:48)−m)≥t , in which case O (t,t(cid:48))=O (t,t(cid:48)) is
T T˜ T j+1 T T˜
unchanged. Both cases suggest that E[1 (T)1 (T)]−E[1 (T˜)1 (T˜)]=0.
t t(cid:48) t t(cid:48)
When t +m≤t<t(cid:48)≤T, either (i) fm(t(cid:48)−m)=t , in which case f (t(cid:48)−m)=t . This is the
j T j T˜ j−1
only difference between O (t,t(cid:48)) and O (t,t(cid:48)), i.e., O (t,t(cid:48))−{t }=O (t,t(cid:48))−{t }. |O (t,t(cid:48))|=
T T˜ T j T˜ j−1 T
|O (t,t(cid:48))|. The second case is (ii) f (t(cid:48)−m)≥t , in which case O (t,t(cid:48))=O (t,t(cid:48)) is unchanged.
T˜ T j+1 T T˜
Both cases suggest that E[1 (T)1 (T)]−E[1 (T˜)1 (T˜)]=0.
t t(cid:48) t t(cid:48)
So we have
(cid:88) (cid:88) (cid:104) (cid:105)
E[1 (T)1 (T)]− E 1 (T˜)1 (T˜)
t t(cid:48) t t(cid:48)
m+1≤t<t(cid:48)≤T m+1≤t<t(cid:48)≤T
(cid:88) (cid:16) (cid:104) (cid:105)(cid:17) (cid:88) (cid:16) (cid:104) (cid:105)(cid:17)
= E[1 (T)1 (T)]−E 1 (T˜)1 (T˜) + E[1 (T)1 (T)]−E 1 (T˜)1 (T˜)
t t(cid:48) t t(cid:48) t t(cid:48) t t(cid:48)
tj−1≤t≤tj−1 tj≤t<t(cid:48)≤tj+m−1
tj+m≤t(cid:48)≤tj+1+m−1
(cid:88) (cid:0) (cid:1) (cid:88) (cid:0) (cid:1)
≥ −4B2 + 4B2
tj−1≤t≤tj−1 tj≤t<t(cid:48)≤tj+m−1
tj+m≤t(cid:48)≤tj+1+m−1
m(m−1)
=−(t −t )(t −t )4B2+ 4B2
j j−1 j+1 j 2
≥0
where the last inequality is because j∈K, t −t ≤m−1, so (t −t )(t −t )≤ (m−1)2 ≤
j+1 j−1 j j−1 j+1 j 4
m(m−1).
2
Combine both square terms and cross-product terms we know that
r(T,Y)>r(T˜,Y).
(cid:3)
EC.4.4. Proof of Theorem 2
Proof of Theorem 2. Think of E[12] as E[1 1 ], so that r(η ,Y) = (cid:80)T (cid:80)T E[1 1 ].
t t t T t=m+1 t(cid:48)=m+1 t t(cid:48)
Then we can decompose the risk function to be
 
(cid:88) K (cid:88) −1 (cid:88)  (cid:88)
(T −m)2·r(η ,Y)= E[1 1 ]+  E[1 1 ]+ E[1 1 ]
T t t(cid:48)  t t(cid:48)  t t(cid:48)
 
m+1≤t,t(cid:48)≤T k=1 tk≤t,t(cid:48)≤T tK≤t,t(cid:48)≤T
min{t,t(cid:48)}≤t1−1 min{t,t(cid:48)}≤tk+1−1
(EC.8)

ec13
| e-companionto |     | Bojinov, | Simchi-Levi, |     | and | Zhao: SwitchbackExperiments |     |     |     |     |     |     |     |
| ------------- | --- | -------- | ------------ | --- | --- | --------------------------- | --- | --- | --- | --- | --- | --- | --- |
E[1 1
The core of this proof is to carefully count how many values can each ],∀t,t(cid:48)∈{m+1:T}
|       |     |       |      |        |               |     |     |     |     |     | t t(cid:48) |     |     |
| ----- | --- | ----- | ---- | ------ | ------------- | --- | --- | --- | --- | --- | ----------- | --- | --- |
| take. | See | Table | EC.6 | for an | illustration. |     |     |     |     |     |             |     |     |
TableEC.6 IllustratorofthedifferentvaluesofE[1 1 ],whenT=17,m=4,T={1,6,8,13}.
|     |     |             |     |      |          |            |         | t t |            |     |       |     |     |
| --- | --- | ----------- | --- | ---- | -------- | ---------- | ------- | --- | ---------- | --- | ----- | --- | --- |
|     |     | (1 2        | 3   | 4) 5 | 6        | 7 8        | 9 10 11 | 12  | 13 14      | 15  | 16 17 |     |     |
|     |     | ((cid:88) − | −   | −) − | (cid:88) | − (cid:88) | − − −   | −   | (cid:88) − | −   | − −   |     |     |
|     |     |             |     | − 4  | 4        | 4 4        | 4       |     |            |     |       |     |     |
(cid:88)
|     |     |     |     | 4   | 8   | 8 8 | 8 4 4 |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | ----- | --- | --- | --- | --- | --- | --- |
|     |     |     |     | − 4 | 8   | 8 8 | 8 4 4 |     |     |     |     |     |     |
(cid:88)
|     |     |     |     | 4        | 8   | 8 16 | 16 8 8 | 4   | 4 4 | 4   | 4   |     |     |
| --- | --- | --- | --- | -------- | --- | ---- | ------ | --- | --- | --- | --- | --- | --- |
|     |     |     |     | − 4      | 8   | 8 16 | 16 8 8 | 4   | 4 4 | 4   | 4   |     |     |
|     |     |     |     | −        | 4   | 4 8  | 8 8 8  | 4   | 4 4 | 4   | 4   |     |     |
|     |     |     |     | −        | 4   | 4 8  | 8 8 8  | 4   | 4 4 | 4   | 4   |     |     |
|     |     |     |     | −        |     | 4    | 4 4 4  | 4   | 4 4 | 4   | 4   |     |     |
|     |     |     |     | (cid:88) |     | 4    | 4 4 4  | 4   | 8 8 | 8   | 8 4 |     |     |
|     |     |     |     | −        |     | 4    | 4 4 4  | 4   | 8 8 | 8   | 8 4 |     |     |
|     |     |     |     | −        |     | 4    | 4 4 4  | 4   | 8 8 | 8   | 8 4 |     |     |
|     |     |     |     | −        |     | 4    | 4 4 4  | 4   | 8 8 | 8   | 8 4 |     |     |
|     |     |     |     | −        |     |      |        |     | 4 4 | 4   | 4 4 |     |     |
Inthesecondline,eachcheckmarkbeneathnumbertindicatesthatperiodt∈T,i.e.thereisarandom-
ization point at period t. This table illustrates different values of E[1 1 t(cid:48)] when t,t(cid:48)∈{m+1,T}, where
t
|     |     | thezerovaluesareomitted.TheB2 |     |     |     | magnitudesarealsoomitted. |     |     |     |     |     |     |     |
| --- | --- | ----------------------------- | --- | --- | --- | ------------------------- | --- | --- | --- | --- | --- | --- | --- |
First we calculate the first block from equation (EC.8). Because t ≥m+2, for any t,t(cid:48) such
1
that m+1≤min{t,t(cid:48)}≤t −1, m+1≤max{t,t(cid:48)}≤t +m−1, we know that the only overlapping
|     |     |     |     | 1   |     |          |     | 1           |     |     |                        |     |     |
| --- | --- | --- | --- | --- | --- | -------- | --- | ----------- | --- | --- | ---------------------- | --- | --- |
|     |     |     |     |     | E[1 | 1 ]=4B2. |     | t,t(cid:48) |     |     | m+1≤min{t,t(cid:48)}≤t |     |     |
randomization point is t . So t(cid:48) For any such that −1,
|     |     |     |     | 0   |     | t   |     |     |     |     |     |     | 1   |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
t +m≤max{t,t(cid:48)}≤T, there is no overlapping randomization point so E[1 1 ]=0.
| 1   |     |     |     |     |          |     |           |         |          |     | t t(cid:48) |     |     |
| --- | --- | --- | --- | --- | -------- | --- | --------- | ------- | -------- | --- | ----------- | --- | --- |
|     |     |     |     |     | (cid:88) | E[1 | 1 ]=B2    | (cid:0) | −1)2−m2) |     | (cid:1)     |     |     |
|     |     |     |     |     |          |     | t(cid:48) | 4·((t   |          |     |             |     |     |
|     |     |     |     |     |          |     | t         |         | 1        |     |             |     |     |
m+1≤t,t(cid:48)≤T
min{t,t(cid:48)}≤t1−1
Then we calculate the second block from equation (EC.8). For any k∈[K−1], consider t −t
|     |     |     |     |     |     |     |     |     |     |     |     | k   | k−1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
and t −t , which jointly determine the values of E[1 1 ] for any t,t(cid:48), such that t ≤min{t,t(cid:48)}≤
|     | k+1 | k   |     |     |     |     |     | t t(cid:48) |     |     |     | k   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ----------- | --- | --- | --- | --- | --- |
t −1 and t ≤max{t,t(cid:48)}≤T. We will go over each of the four cases below.
| k+1 |     |     | k   |     |     |     |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
(1) When t −t ≥ m,t −t ≥ m. Due to Lemma EC.4, for all t,t(cid:48) ∈ {t : t +m−1},
|     |     |     | k k−1 |     | k+1 | k   |     |     |     |     |     | k k |     |
| --- | --- | --- | ----- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
E[1 1 ] = 8B2, because both t ≤ t−m ≤ t −1 and t ≤ t(cid:48) −m ≤ t −1, and both t
|     | t t(cid:48) |     |     |     | k−1 |     | k   |     | k−1 |     | k   |     | k−1 |
| --- | ----------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
and t are overlapping randomization points. For all t,t(cid:48) such that t ≤min{t,t(cid:48)}≤t −1 and
|     | k   |                  |     |     |     |     |        |     |     | k                |     | k+1 |     |
| --- | --- | ---------------- | --- | --- | --- | --- | ------ | --- | --- | ---------------- | --- | --- | --- |
|     |     | max{t,t(cid:48)} |     |     |     | E[1 | 1 4B2, |     |     | min{t,t(cid:48)} |     |     |     |
t k +m ≤ ≤ t k+1 +m−1, t t(cid:48) ] = because t k ≤ ≤ t k+1 −1 and t k ≤
max{t,t(cid:48)}−m≤t −1 so only t is the overlapping randomization point. For all t,t(cid:48) such that
|     |                     |     | k+1 |     |     | k                      |     |     |             |     |     |     |     |
| --- | ------------------- | --- | --- | --- | --- | ---------------------- | --- | --- | ----------- | --- | --- | --- | --- |
| t   | ≤min{t,t(cid:48)}≤t |     | −1  | and | t   | +m≤max{t,t(cid:48)}≤T, |     | E[1 | 1 ]=0.      |     |     |     |     |
| k   |                     |     | k+1 |     | k+1 |                        |     |     | t t(cid:48) |     |     |     |     |

ec14 e-companionto Bojinov, Simchi-Levi, and Zhao: SwitchbackExperiments
In this case,
(cid:88) E[1 1 ]=B2 (cid:0) 8·m2+4·((m+t −t )2−2m2) (cid:1)
t t(cid:48) k+1 k
tk≤t,t(cid:48)≤T
min{t,t(cid:48)}≤tk+1−1
(2)Whent −t ≥m,t −t <m.DuetoLemmaEC.4,forallt,t’suchthatt ≤min{t,t(cid:48)}≤
k k−1 k+1 k k
t −1,t ≤max{t,t(cid:48)}≤t +m−1,E[1 1 ]=8B2,becausebotht,t(cid:48)≤t +m−1,sot ≤t−m≤
k+1 k k t t(cid:48) k k−1
t −1 and t ≤t(cid:48)−m≤t −1, and both t and t are overlapping randomization points. For
k k−1 k k−1 k
all t,t(cid:48) such that t ≤min{t,t(cid:48)}≤t −1 and t +m≤max{t,t(cid:48)}≤t +m−1, E[1 1 ]=4B2,
k k+1 k k+1 t t(cid:48)
because t ≤min{t,t(cid:48)}≤t −1 and t ≤max{t,t(cid:48)}−m≤t −1 so only t is the overlapping
k k+1 k k+1 k
randomization point. For all t,t(cid:48) such that t ≤min{t,t(cid:48)}≤t −1 and t +m≤max{t,t(cid:48)}≤T,
k k+1 k+1
E[1 1 ]=0.
t t(cid:48)
In this case,
(cid:88) E[1 1 ]=B2 (cid:0) 8·(m2−(m−t +t )2)+4·((m+t −t )2−2m2+(m−t −t )2) (cid:1)
t t(cid:48) k+1 k k+1 k k+1 k
tk≤t,t(cid:48)≤T
min{t,t(cid:48)}≤tk+1−1
(3) When t −t <m,t −t ≥m. Due to Lemma EC.4, for all t,t(cid:48) ∈{t :t +m−1},
k k−1 k+1 k k k−1
E[1 1 ]=16B2, because t−m≤t −1≤t ≤t and t(cid:48)−m≤t −1≤t ≤t(cid:48) so t ,t ,t are
t t(cid:48) k−1 k k−1 k k−2 k−1 k
three determining randomization points. Also t −t ≥m so t ≤min{t,t(cid:48)}−m and t is not
k k−2 k−2 k−3
a determining randomization point. For all t,t(cid:48) such that t ≤min{t,t(cid:48)}≤t +m−1,t +m≤
k k k−1
max{t,t(cid:48)}≤t +m−1, E[1 1 ]=8B2, because min{t,t(cid:48)}−m≤t −1 and t ≤max{t,t(cid:48)}−m≤
k t t(cid:48) k k−1
t −1sot andt aretwodeterminingrandomizationpoint.Forallt,t(cid:48) suchthatt ≤min{t,t(cid:48)}≤
k k−1 k k
t −1,t +m≤max{t,t(cid:48)}≤t +m−1, E[1 1 ]=4B2, because t ≤max{t,t(cid:48)}−m so t is the
k+1 k k+1 t t(cid:48) k k
only determining randomization point. For all t,t(cid:48) such that t ≤min{t,t(cid:48)}≤t −1,t +m≤
k k+1 k+1
max{t,t(cid:48)}≤T, E[1 1 ]=0.
t t(cid:48)
In this case,
(cid:88) E[1 1 ]=B2 (cid:0) 16·(m−t +t )2+8·(m2−(m−t +t )2)
t t(cid:48) k k−1 k k−1
tk≤t,t(cid:48)≤T
min{t,t(cid:48)}≤tk+1−1
(cid:1)
+4·((m+t −t )2−2m2)
k+1 k
(4) When t −t <m,t −t <m. Due to Lemma EC.4, for all t,t(cid:48) ∈{t :t +m−1},
k k−1 k+1 k k k−1
E[1 1 ]=16B2, because t−m≤t −1≤t ≤t and t(cid:48)−m≤t −1≤t ≤t(cid:48) so t ,t ,t
t t(cid:48) k−1 k k−1 k k−2 k−1 k
are three determining randomization points. Also t −t ≥m so t ≤min{t,t(cid:48)}−m and t is
k k−2 k−2 k−3
not a determining randomization point. For all t,t(cid:48) such that t ≤min{t,t(cid:48)}≤t −1,t +m≤
k k+1 k−1
max{t,t(cid:48)}≤t +m−1, E[1 1 ]=8B2, because min{t,t(cid:48)}−m<t −1 and t ≤max{t,t(cid:48)}−m≤
k t t(cid:48) k k−1

e-companionto Bojinov, Simchi-Levi, and Zhao: SwitchbackExperiments ec15
t −1sot andt aretwodeterminingrandomizationpoints.Forallt,t(cid:48)suchthatt ≤min{t,t(cid:48)}≤
k k−1 k k
t −1,t +m≤max{t,t(cid:48)}≤t +m−1, E[1 1 ]=4B2, because t ≤max{t,t(cid:48)}−m so t is the
k+1 k k+1 t t(cid:48) k k
only determining randomization point. For all t,t(cid:48) such that t ≤min{t,t(cid:48)}≤t −1,t +m≤
k k+1 k+1
max{t,t(cid:48)}≤T, E[1 1 ]=0.
t t(cid:48)
In this case,
(cid:88) E[1 1 ]=B2 (cid:0) 16·(m−t +t )2+8·(m2−(m−t +t )2−(m−t +t )2)
t t(cid:48) k k−1 k k−1 k+1 k
tk≤t,t(cid:48)≤T
min{t,t(cid:48)}≤tk+1−1
(cid:1)
+4·((m+t −t )2−2m2+(m−t +t )2)
k+1 k k+1 k
Finally we calculate the third block from equation (EC.8). Observe that T −t ≥m. (1) When
K
t −t ≥ m. Due to Lemma EC.4, for all t,t(cid:48) ∈ {t : t +m−1}, E[1 1 ] = 8B2, because
K K−1 K K t t(cid:48)
both t ≤t−m≤t −1 and t ≤t(cid:48)−m≤t −1, and both t and t are overlapping
K−1 K K−1 K K−1 K
randomization points. For all t,t(cid:48) such that t ≤min{t,t(cid:48)}≤T,t +m≤max{t,t(cid:48)}≤T, E[1 1 ]=
K K t t(cid:48)
4B2, because t ≤max{t,t(cid:48)}−m so t is the only determining randomization point.
K K
In this case,
(cid:88) E[1 1 ]=B2 (cid:0) 8·m2+4·((T +1−t )2−m2) (cid:1)
t t(cid:48) K
tK≤t,t(cid:48)≤T
(2) When t −t <m. Due to Lemma EC.4, for all t,t(cid:48)∈{t :t +m−1}, E[1 1 ]=16B2,
K K−1 K K−1 t t(cid:48)
because t−m ≤ t −1 ≤ t ≤ t and t(cid:48) −m ≤ t −1 ≤ t ≤ t(cid:48) so t ,t ,t are three
K−1 K K−1 K K−2 K−1 K
determining randomization points. Also t −t ≥m so t ≤min{t,t(cid:48)}−m and t is not a
K K−2 K−2 K−3
determining randomization point. For all t,t(cid:48) such that t ≤min{t,t(cid:48)}≤t +m−1,t +m≤
K K K−1
max{t,t(cid:48)}≤t +m−1,E[1 1 ]=8B2,becausemin{t,t(cid:48)}−m≤t −1andt ≤max{t,t(cid:48)}−m≤
K t t(cid:48) K K−1
t −1 so t and t are two determining randomization points. For all t,t(cid:48) such that t ≤
K K−1 K K
min{t,t(cid:48)}≤T,t +m≤max{t,t(cid:48)}≤T, E[1 1 ]=4B2, because t ≤max{t,t(cid:48)}−m so t is the
K t t(cid:48) K K
only determining randomization point.
In this case,
(cid:88) E[1 1 ]=B2 (cid:0) 16·(m−t +t )2+8·(m2−(m−t +t )2)+4·((T +1−t )2−m2) (cid:1)
t t(cid:48) K K−1 K K−1 K
tK≤t,t(cid:48)≤T
Now we combine all above together.
Note that whenever there exists k ∈{2:K} such that (t −t )<m, this suggests that in
k k−1
(cid:80) E[1 1 ] there is a 16(m−t +t )2; but in (cid:80) E[1 1 ] there is a
tk≤t,t(cid:48)≤T t t(cid:48) k k−1 tk−1≤t,t(cid:48)≤T t t(cid:48)
min{t,t(cid:48)}≤tk+1−1 min{t,t(cid:48)}≤tk−1

ec16 e-companionto Bojinov, Simchi-Levi, and Zhao: SwitchbackExperiments
8(−(m−t +t )2). So when we sum them up, we break 16(m−t +t )2 into two 8(m−t +
k k−1 k k−1 k
t )2, which cancels in two sumations. By telescoping,
k−1
 
(cid:88) K (cid:88) −1 (cid:88)  (cid:88)
(T −m)2·r(η ,Y)= E[1 1 ]+  E[1 1 ]+ E[1 1 ]
T t t(cid:48)  t t(cid:48)  t t(cid:48)
 
m+1≤t,t(cid:48)≤T k=1 tk≤t,t(cid:48)≤T tK≤t,t(cid:48)≤T
min{t,t(cid:48)}≤t1−1 min{t,t(cid:48)}≤tk+1−1
=4B2·
(cid:0)
(t −1)2−m2
(cid:1)
+
K (cid:88) −1
B2·
(cid:16)
8m2+4
(cid:16)
(m+t −t )2−2m2+
(cid:0)
(m−t +t )+
(cid:1)2 (cid:17)(cid:17)
1 k+1 k k+1 k
k=1
(cid:0) (cid:0) (cid:1)(cid:1)
+B2· 8m2+4 (T +1−t )2−m2
K
(cid:40) (cid:41)
K K−1
(cid:88) (cid:88)
=B2· 4 (t −t )2+8m(t −t )+4m2K−4m2+4 [(m−t +t )+]2
k+1 k K 1 k+1 k
k=0 k=1
which finishes the proof. (cid:3)
EC.4.5. Optimal Solutions to the Subset Selection Problem in Theorem 3
EC.4.5.1. Proof of Theorem 3.
Proof of Theorem 3. Consider the problem as we have introduced in (6). Due to Lemma 1,
Y+={Y (1 )=Y (0 )=B} and Y−={Y (1 )=Y (0 )=−B} are the
t m+1 t m+1 t∈{m+1:T} t m+1 t m+1 t∈{m+1:T}
only two dominating strategies for the adversarial selection of potential outcomes.
Then due to Lemma 2 and Lemma 3, the optimal design of switchback experiment must satisfy
the following three conditions.
t ≥m+2, t ≤T −m t −t ≥m, ∀k∈[K].
1 K k+1 k−1
Due to Theorem 2, the risk function of the optimal design of experiment is given by
(cid:40) (cid:41)
K+1 K
1 (cid:88) (cid:88)
r(η ,Y)= 4 (t −t )2+8m(t −t )+4m2K−4m2+4 [(m−t +t )+]2 B2
T (T −m)2 k k−1 K 1 k k−1
k=1 k=2
So if we further take minimum over T⊂[T] in the above risk function, we find the optimal
solution to the original problem introduced in (6). Note that B2 is a constant and irrelevant to our
decisions, and that T and m are inputs. So we solve
(cid:40) (cid:41)
K K−1
(cid:88) (cid:88)
min 4 (t −t )2+8m(t −t )+4m2K−4m2+4 [(m−t +t )+]2
k+1 k K 1 k+1 k
T⊂[T]
k=0 k=1
as stated in (8).
In particular, if there exists some constant n∈N,n≥4, such that T =nm, we can explicitly find
the optimal design of experiment. Take the continuous relaxation of this problem, such that for
any K, {1<t <t <...<t <T +1}∈[1,T +1]K.
1 2 K
(cid:40) (cid:41)
K K−1
(cid:88) (cid:88)
min 4 (t −t )2+8m(t −t )+4m2K−4m2+4 [(m−t +t )+]2
k+1 k K 1 k+1 k
K∈N,
{1<t1<t2<...<tK<T+1}∈[1,T+1]K k=0 k=1

e-companionto Bojinov, Simchi-Levi, and Zhao: SwitchbackExperiments ec17
The relaxed problem provides a lower bound to the original subset selection problem as stated in
(8). We will argue later that it is a lucky coincidence that the optimal solution to this relaxed
problem is also an integer solution.
First we argue that t −t =t −t . This is because otherwise if t −t (cid:54)=t −t then
1 0 K+1 K 1 0 K+1 K
denote a= t1−t0+tK+1−tK. We could always pick for any k∈{1:K}, t˜ =t +a−t +1, such that
2 k k 1
t −t is unchanged for any k∈{1:K−1}. The only change in the objective value comes from
k+1 k
(cid:0) (cid:1) (cid:0) (cid:1)
2a2 − (t −t )2+(t −t )2 <0,
1 0 K+1 K
which suggests that t −t (cid:54)=t −t is not optimal.
1 0 K+1 K
Second, similarly, we argue that for any k(cid:48)<k(cid:48)(cid:48)∈[K−1], t −t =t −t This is because
k(cid:48)+1 k(cid:48) k(cid:48)(cid:48)+1 k(cid:48)(cid:48)
otherwiseift −t (cid:54)=t −t thendenoteb= t k(cid:48)+1 −t k(cid:48)+t k(cid:48)(cid:48)+1 −t k(cid:48)(cid:48).Wecouldalwayspickforany
k(cid:48)+1 k(cid:48) k(cid:48)(cid:48)+1 k(cid:48)(cid:48)
2
k∈{k(cid:48)+1:k(cid:48)(cid:48)},t˜ =t +b−(t −t ),suchthatt −t isunchangedforanyk∈{k(cid:48)+1:k(cid:48)(cid:48)−1}.
k k k(cid:48)+1 k(cid:48) k+1 k
The only change in the objective value comes from
(cid:0) (cid:1) (cid:0) (cid:1)
2b2+2((m−b)+)2 − (t −t )2+(t −t )2+((m−t +t )+)2+((m−t +t )+)2 <0,
k(cid:48)+1 k(cid:48) k(cid:48)(cid:48)+1 k(cid:48)(cid:48) k(cid:48)+1 k(cid:48) k(cid:48)(cid:48)+1 k(cid:48)(cid:48)
wherex2+((m−x)+)2 isconvexandtheinequalityholdsduetoJensen’sInequality.Thisinequality
suggests that t −t (cid:54)=t −t is not optimal.
k(cid:48)+1 k(cid:48) k(cid:48)(cid:48)+1 k(cid:48)(cid:48)
Withtheabovetwostructuralresults,wecanassumethatthereexistsa,b>0,suchthatt −t =
1 0
t −t =a, and t −t =b,∀k∈[K−1] Also, it must be satisfied that 2a+(K−1)b=T. Next
K+1 K k+1 k
we replace K−1= T−2a into the relaxed problem, to have
b
(cid:8) (cid:9)
min 4(2a2+(K−1)b2)+8m(K−1)b+4m2(K−1)+4(K−1)((m−b)+)2
a,b>0
(cid:26) (cid:27)
T −2a T −2a
= min 8a2+4(T −2a)b+8m(T −2a)+4m2 +4 ((m−b)+)2
a,b>0 b b
Either when b≥m, the above is to minimize
(cid:26) (cid:27)
T −2a
min 8a2+4(T −2a)b+8m(T −2a)+4m2
a,b>0 b
Note that
T −2a
(cid:18) m2(cid:19)
8a2+4(T −2a)b+8m(T −2a)+4m2 =8a2+8m(T −2a)+4(T −2a) b+
b b
≥8a2+16m(T −2a)
=8(a−2m)2+16mT −32m2
≥16mT −32m2
where the first inequality takes equality if and only if b=
m2
, which suggests b=m; the second
b
inequality takes equality if and only if a=2m.

ec18 e-companionto Bojinov, Simchi-Levi, and Zhao: SwitchbackExperiments
Or when b≤m, the above is to minimize
(cid:26) (cid:27)
T −2a T −2a
min 8a2+4(T −2a)b+8m(T −2a)+4m2 +4 (m−b)2
a,b>0 b b
Note that
T −2a T −2a
(cid:18) m2(cid:19)
8a2+4(T −2a)b+8m(T −2a)+4m2 +4 (m−b)2=8a2+8(T −2a) b+
b b b
≥8a2+16m(T −2a)
=8(a−2m)2+16mT −32m2
≥16mT −32m2
where the first inequality takes equality if and only if b=
m2
, which suggests b=m; the second
b
inequality takes equality if and only if a=2m.
Combining both cases, the optimal solution is when a=2m and b=m, which happens to be
an integer solution, thus optimal for the subset selection problem. Translating into t ,...,t this
1 K
suggests that t =2m+1,t =3m+1,...,t =(n−2)m+1. (cid:3)
1 2 K
EC.4.5.2. Solutions in the Imperfect Cases. It is always worth noting that we are taking
a design of experiments perspective. So when practically we have control of T, we can pick T to
be some multiples of m, which fits our Theorem 3 perfectly. If we do not have control of T, we can
always pick a smaller T(cid:48) such that T(cid:48)=(cid:98)T/m(cid:99)·m is some multiples of m.
Nonetheless, from an optimization perspective, we establish the following optimal structures for
the subset selection problem as in (8). Recall that t =T +1.
K+1
Lemma EC.5. Under Assumptions 1–3, the optimal design of regular switchback experiment
must satisfy the following two conditions,
|(t −t )−(t −t )|≤1, |(t −t )−(t −t )|≤1,∀1≤j,j(cid:48)≤K−1.
1 0 K+1 K j+1 j j(cid:48)+1 j(cid:48)
Proof of Lemma EC.5. Prove by contradiction.
Case 1. Suppose there exists some optimal design T, such that (t −t )−(t −t )≥2. We
1 0 K+1 K
(cid:12) (cid:12)
now construct another design T˜, such that (cid:12)T˜(cid:12)=K=|T|, and the K elements are T˜ ={t˜ =1,t˜ =
(cid:12) (cid:12) 0 1
t −1,t˜ =t −1,...,t˜ =t −1}. Now check the expression as in (8). Note that t˜ −t˜ =t −t
1 2 2 K K k+1 k k+1 k
is unchanged for any k∈[K−1]; t˜ −t˜ =t −t is unchanged; and m−t˜ −t˜ =m−t −t
K 1 K 1 k+1 k k+1 k
in unchanged for any k∈[K−1]. But (t˜ −t˜)2+(t˜ −t˜ )2=(t −t −1)2+(t −t +1)2≤
1 0 K+1 K 1 0 K+1 K
(t −t )2+(t −t )2, because (t −t )−(t −t )≥2 and due to convexity.
1 0 K+1 K 1 0 K+1 K
Similarly, if there exists some optimal design T, such that (t −t )−(t −t ) ≥ 2, then
K+1 K 1 0
construct another design T˜ ={t˜ =1,t˜ =t +1,t˜ =t +1,...,t˜ =t +1}.
0 1 1 2 2 K K

ec19
| e-companionto |     | Bojinov, Simchi-Levi, |     | and | Zhao: | SwitchbackExperiments |     |     |     |     |     |     |
| ------------- | --- | --------------------- | --- | --- | ----- | --------------------- | --- | --- | --- | --- | --- | --- |
T,
Case 2. Suppose there exists some optimal design and there exists 1≤j<j(cid:48)≤K−1 such that
|     |     |     |     |     |     |     |     |     |     | (cid:12) | (cid:12) |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | -------- | -------- | --- |
)≥2.WenowconstructanotherdesignT˜,suchthat(cid:12)T˜(cid:12)=K=|T|,andtheK
| (t  | −t )−(t | j(cid:48)+1 −t | j(cid:48) |     |     |     |     |     |     |          |          |     |
| --- | ------- | -------------- | --------- | --- | --- | --- | --- | --- | --- | -------- | -------- | --- |
| j+1 | j       |                |           |     |     |     |     |     |     | (cid:12) | (cid:12) |     |
elements are T˜ ={t˜ =1,t˜ =t ,...,t˜ =t ,t˜ =t −1,...,t˜ =t −1,t˜ =t ,...,t˜ =t }.
0 1 1 j j j+1 j+1 j(cid:48) j(cid:48) j(cid:48)+1 j(cid:48)+1 K K
Now check the expression as in (8). Note that t˜ −t˜ =t −t is unchanged for any k∈{0:K}
|     |     |     |     |     |     | k+1 | k   | k+1 | k   |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
except j and j(cid:48); t˜ −t˜ =t −t is unchanged; and m−t˜ −t˜ =m−t −t in unchanged for
|     |         | K         | 1           | K 1        |            |                |            | k+1          | k           | k+1       | k      |     |
| --- | ------- | --------- | ----------- | ---------- | ---------- | -------------- | ---------- | ------------ | ----------- | --------- | ------ | --- |
| any | k∈[K−1] | except    | j and       | j(cid:48). | Now focus  | on j and       | j(cid:48). |              |             |           |        |     |
|     | (t˜     | −t˜)2+(t˜ |             | −t˜        | )2+[(m−t˜  | +t˜)+]2+[(m−t˜ |            |              | +t˜         | )+]2      |        |     |
|     |         | j+1 j     | j(cid:48)+1 | j(cid:48)  |            | j+1            | j          |              | j(cid:48)+1 | j(cid:48) |        |     |
|     |         | −1)2+(t   |             |            | +1)2+[(m−t |                |            | +1)+]2+[(m−t |             |           | −1)+]2 |     |
=(t j+1 −t j j(cid:48)+1 −t j(cid:48) j+1 +t j j(cid:48)+1 +t j(cid:48)
|     | ≤(t | −t )2+(t |             | −t        | )2+[(m−t | +t  | )+]2+[(m−t |     | +t          | )+]2      |     |     |
| --- | --- | -------- | ----------- | --------- | -------- | --- | ---------- | --- | ----------- | --------- | --- | --- |
|     |     | j+1 j    | j(cid:48)+1 | j(cid:48) |          | j+1 | j          |     | j(cid:48)+1 | j(cid:48) |     |     |
To see why this inequality holds, define g(x)=x2+[(m−x)+]2 and note that g(x) is a univariate
convex function. The inequality holds due to (t −t )−(t −t )≥2 and convexity.
|     |     |     |     |     |     | j+1 | j   | j(cid:48)+1 | j(cid:48) |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | ----------- | --------- | --- | --- | --- |
T,
Similarly, if there exists some optimal design and there exists 1≤j <j(cid:48) ≤K −1 such that
|     |     |     |     |     |     |     |     | T˜  | ={t˜ | =1,t˜ | ,...,t˜ | ,t˜ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | ---- | ----- | ------- | --- |
(t j(cid:48)+1 −t j(cid:48) )−(t −t )≥2. Then construct another design =t =t =
|         |           | j+1                 | j           |             |            |         |         |     | 0   | 1   | 1 j | j j+1 |
| ------- | --------- | ------------------- | ----------- | ----------- | ---------- | ------- | ------- | --- | --- | --- | --- | ----- |
| t       | +1,...,t˜ | =t +1,t˜            |             | =t          | ,...,t˜    | =t }.   |         |     |     |     |     |       |
| j+1     |           | j(cid:48) j(cid:48) | j(cid:48)+1 | j(cid:48)+1 |            | K K     |         |     |     |     |     |       |
| Combine |           | both cases          | we          | finish      | the proof. | (cid:3) |         |     |     |     |     |       |
| EC.5.   |           | Proofs              | and         | Discussions |            | from    | Section | 4   |     |     |     |       |
In Section 4 we focus on the case when p=m. Throughout this section in the appendix, we use
| only    | m instead | of p.           |     |      |     |            |      |         |     |     |     |     |
| ------- | --------- | --------------- | --- | ---- | --- | ---------- | ---- | ------- | --- | --- | --- | --- |
| EC.5.1. |           | Extra Notations |     | Used | in  | the Proofs | from | Section |     | 4   |     |     |
For any t∈{m+1:T}, we use the notations of 1 as defined in (EC.1). Denote
t
2m
|     |     |     |     | 1¯ (cid:88) | 1   |     |     |     |     |     |     |     |
| --- | --- | --- | --- | ----------- | --- | --- | --- | --- | --- | --- | --- | --- |
=
|     |     |     |     | 0   | t   |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
t=m+1
(k+2)m
(cid:88)
|     |     |     |     | 1¯  |     | 1   |     |     |        |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | ------ | --- | --- | --- |
|     |     |     |     | k = |     | t , |     |     | ∀k∈[K] |     |     |     |
t=(k+1)m+1
(K+3)m
(cid:88)
|     |     |     | 1¯  |     |     | 1   |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|     |     |     | K+1 | =   |     | t   |     |     |     |     |     |     |
t=(K+2)m+1
T/m=n∈N
It is worth noting that under the optimal design as suggested by Theorem 3, when
is an integer, we have K=n−3. So (K+3)m=T. See Example EC.1 below.
Example EC.1 (An Optimal Design and Its 1¯ Notations). When T = 12, p = m = 2,
k
theoptimaldesignofregularswitchbackexperimentisT∗={1,5,7,9},andK=3.The1¯ notations
k
1¯
| are | defined | below. Each |     | spans | m=2 | periods. | See Table | EC.7. | (cid:3) |     |     |     |
| --- | ------- | ----------- | --- | ----- | --- | -------- | --------- | ----- | ------- | --- | --- | --- |
k

ec20 e-companionto Bojinov, Simchi-Levi, and Zhao: SwitchbackExperiments
TableEC.7 AnexampleoftheoptimaldesignT∗ andits1¯ notationswhenT=12andp=m=2.
k
1 2 3 4 5 6 7 8 9 10 11 12
T∗ (cid:88) − − − (cid:88) − (cid:88) − (cid:88) − − −
{1¯ }K+1 − 1¯ 1¯ 1¯ 1¯ 1¯
k k=0 0 1 2 3 4
Using the above notation, we could write
K+1
1 (cid:88)
τˆ −τ = 1¯ ,
m m T −m k
k=0
and so
(cid:32) (cid:33)
K+1
1 (cid:88)
Var(τˆ )= Var 1¯ .
m (T −m)2 k
k=0
EC.5.2. Proof of Theorem 4
TheproofofTheorem4resemblestheproofofLemmasEC.2andEC.3.Thetrickhereistoobserve
that for any k∈[K], the values of all the variables 1 , where (k+1)m+1≤t≤(k+2)m, are all
t
determined by the randomization at time km+1 and (k+1)m+1. Since they are all correlated,
we can use 1¯ to stand for (cid:80)(k+2)m 1 for short.
k t=(k+1)m+1 t
Proof of Theorem 4. First observe that 1¯ has zero mean for each k∈{0:K+1}. So we can
k
decompose the variance into squared terms and cross-product terms,
(cid:32) (cid:33)
K+1 K+1
(T −m)2Var(τˆ )=Var (cid:88) 1¯ = (cid:88) E(cid:2)1¯2 (cid:3) + (cid:88) 2E[1¯ 1¯ ].
m k k k k(cid:48)
k=0 k=0 0≤k<k(cid:48)≤K+1
We focus on the variance of the squared terms first,
Y¯ (1 )2+Y¯ (0 )2+2Y¯ (1 )Y¯ (0 ), if k=0
 0 m+1 0 m+1 0 m+1 0 m+1


E(cid:2)1¯2 (cid:3) = 3Y¯ (1 )2+3Y¯ (0 )2+2Y¯ (1 )Y¯ (0 ), if 1≤k≤K
k k m+1 k m+1 k m+1 k m+1


 Y¯ (1 )2+Y¯ (0 )2+2Y¯ (1 )Y¯ (0 ), if k=K+1
K+1 m+1 K+1 m+1 K+1 m+1 K+1 m+1
This is because when k=0 or k=K +1, then with probability 1/2, 1¯ =Y¯ (1 )+Y¯ (0 );
k 0 m+1 0 m+1
with probability 1/2, 1¯ = −Y¯ (1 ) − Y¯ (0 ). When k ∈ [K], with probability 1/4, 1¯ =
k 0 m+1 0 m+1 k
3Y¯ (1 )+Y¯ (0 ); with probability 1/2, 1¯ =−Y¯ (1 )+Y¯ (0 ); with probability 1/4,
0 m+1 0 m+1 k 0 m+1 0 m+1
1¯ =−Y¯ (1 )−3Y¯ (0 ).
k 0 m+1 0 m+1
Thenforthecross-productterms,ifk(cid:48)−k≥2,then1¯ and1¯ areindependent,i.e.,E[1¯ 1¯ ]=0.
k k(cid:48) k k(cid:48)
If k(cid:48)−k=1, then
E[1¯ 1¯ ]=(Y¯ (1 )+Y¯ (0 ))·(Y¯ (1 )+Y¯ (0 ))
k k+1 k m+1 k m+1 k+1 m+1 k+1 m+1
This is because the values of 1¯ and 1¯ are determined by the realization at 3 ran-
k k+1
domization points, W ,W ,W . With probability 1/8, 1¯ 1¯ = (3Y¯ (1 )+
km+1 (k+1)m+1 (k+2)m+1 k k+1 k m+1

e-companionto Bojinov, Simchi-Levi, and Zhao: SwitchbackExperiments ec21
Y¯ (0 ))·(3Y¯ (1 )+Y¯ (0 )); with probability 1/8, 1¯ 1¯ =(3Y¯ (1 )+Y¯ (0 ))·
k m+1 k+1 m+1 k+1 m+1 k k+1 k m+1 k m+1
(−Y¯ (1 ) + Y¯ (0 )); with probability 1/8, 1¯ 1¯ = (−Y¯ (1 ) + Y¯ (0 )) ·
k+1 m+1 k+1 m+1 k k+1 k m+1 k m+1
(3Y¯ (1 ) + Y¯ (0 )); with probability 1/8, 1¯ 1¯ = (−Y¯ (1 ) + Y¯ (0 )) ·
k+1 m+1 k+1 m+1 k k+1 k m+1 k m+1
(−Y¯ (1 ) + Y¯ (0 )); with probability 1/8, 1¯ 1¯ = (−Y¯ (1 ) + Y¯ (0 )) ·
k+1 m+1 k+1 m+1 k k+1 k m+1 k m+1
(−Y¯ (1 ) + Y¯ (0 )); with probability 1/8, 1¯ 1¯ = (−Y¯ (1 ) + Y¯ (0 )) ·
k+1 m+1 k+1 m+1 k k+1 k m+1 k m+1
(−Y¯ (1 ) − 3Y¯ (0 )); with probability 1/8, 1¯ 1¯ = (−Y¯ (1 ) − 3Y¯ (0 )) ·
k+1 m+1 k+1 m+1 k k+1 k m+1 k m+1
(−Y¯ (1 ) + Y¯ (0 )); with probability 1/8, 1¯ 1¯ = (−Y¯ (1 ) − 3Y¯ (0 )) ·
k+1 m+1 k+1 m+1 k k+1 k m+1 k m+1
(−Y¯ (1 )−3Y¯ (0 )).
k+1 m+1 k+1 m+1
Combining the squared terms and the cross-product terms we finish the proof. (cid:3)
EC.5.3. Discssions and proof of Corollary 1
We first provide the details of the two variance upper bounds here.
(cid:40)
n−3
VarU1(τˆ )= 1 3 (cid:2) Y¯ (1 )2+Y¯ (0 )2 (cid:3) + (cid:88) 6 (cid:2) Y¯ (1 )2+Y¯ (0 )2 (cid:3)
m (T −m)2 0 m+1 0 m+1 k m+1 k m+1
k=1
(cid:41)
n−3
+ 4 (cid:2) Y¯ (1 )2+Y¯ (0 )2 (cid:3) + (cid:88) 2 (cid:2) Y¯ (1 )·Y¯ (1 )+Y¯ (0 )·Y¯ (0 ) (cid:3) ,
n−2 m+1 n−2 m+1 k m+1 k+1 m+1 k m+1 k+1 m+1
k=0
and
(cid:40)
n−3
VarU2(τˆ )= 1 4 (cid:2) Y¯ (1 )2+Y¯ (0 )2 (cid:3) + (cid:88) 8 (cid:2) Y¯ (1 )2+Y¯ (0 )2 (cid:3)
m (T −m)2 0 m+1 0 m+1 k m+1 k m+1
k=1
(cid:41)
+ 4 (cid:2) Y¯ (1 )2+Y¯ (0 )2 (cid:3) .
n−2 m+1 n−2 m+1
We prove Corollary 1 using the basic inequality that 2xy≤x2+y2. Such an inequality is com-
monly used to find a conservative upper bound of the variance.
Proof of Corollary 1. From Theorem 4, the variance of the estimator is given by
(T −m)2Var(τˆ )
m
n−3
≤2 (cid:8) Y¯ (1 )2+Y¯ (0 )2 (cid:9) + (cid:88) 4 (cid:8) Y¯ (1 )2+Y¯ (0 )2 (cid:9) +2 (cid:8) Y¯ (1 )2+Y¯ (0 )2 (cid:9)
0 m+1 0 m+1 k m+1 k m+1 n−2 m+1 n−2 m+1
k=1
n−3
+ (cid:88) 2 (cid:2) Y¯ (1 )+Y¯ (0 ) (cid:3) · (cid:2) Y¯ (1 )+Y¯ (0 ) (cid:3)
k m+1 k m+1 k+1 m+1 k+1 m+1
k=0
n−3
≤2 (cid:8) Y¯ (1 )2+Y¯ (0 )2 (cid:9) + (cid:88) 4 (cid:8) Y¯ (1 )2+Y¯ (0 )2 (cid:9) +2 (cid:8) Y¯ (1 )2+Y¯ (0 )2 (cid:9)
0 m+1 0 m+1 k m+1 k m+1 n−2 m+1 n−2 m+1
k=1
n−3
+ (cid:88)(cid:8) 2Y¯ (1 )Y¯ (1 )+2Y¯ (0 )Y¯ (0 )+Y¯ (1 )2+Y¯ (0 )2+Y¯ (1 )2+Y¯ (0 )2 (cid:9)
k m+1 k+1 m+1 k m+1 k+1 m+1 k m+1 k m+1 k+1 m+1 k+1 m+1
k=0
n−3
≤3 (cid:8) Y¯ (1 )2+Y¯ (0 )2 (cid:9) + (cid:88) 6 (cid:8) Y¯ (1 )2+Y¯ (0 )2 (cid:9) +3 (cid:8) Y¯ (1 )2+Y¯ (0 )2 (cid:9)
0 m+1 0 m+1 k m+1 k m+1 n−2 m+1 n−2 m+1
k=1

ec22 e-companionto Bojinov, Simchi-Levi, and Zhao: SwitchbackExperiments
n−3
+ (cid:88)(cid:8) Y¯ (1 )2+Y¯ (0 )2+Y¯ (1 )2+Y¯ (0 )2 (cid:9)
k m+1 k m+1 k+1 m+1 k+1 m+1
k=0
n−3
=4 (cid:8) Y¯ (1 )2+Y¯ (0 )2 (cid:9) + (cid:88) 8 (cid:8) Y¯ (1 )2+Y¯ (0 )2 (cid:9) +4 (cid:8) Y¯ (1 )2+Y¯ (0 )2 (cid:9)
0 m+1 0 m+1 k m+1 k m+1 n−2 m+1 n−2 m+1
k=1
wherethefirstinequalitysuggestsVar(τˆ )≤VarU1(τˆ ),andthelastinequalitysuggestsVarU1(τˆ )≤
m m m
VarU2(τˆ ).
m
The unbiasedness part is due to the estimator of the variances being Horvitz-Thompson type
estimators, and that regular switchback experiments naturally satisfy Assumption 4. (cid:3)
EC.5.4. Proof of Theorem 5
We prove Theorem 5 by using Lemma EC.1. In particular, we derive B2 , and then construct
n,k,a
some proper ∆ ,K , and L .
n n n
Proof of Theorem 5. In the n-replica experiment, τˆ −τ = 1 (cid:80)n−21¯ , and Var(τˆ ) =
m m (n−1)m k=0 k m
(cid:16) (cid:17)
1 Var (cid:80)n−21¯ . To use the language from Lemma EC.1, denote d = n−1. Denote for
(n−1)2m2 k=0 k
any i ∈ [n−1], X = 1 1¯ so we know that φ = 1, i.e., {X ,X ,...} is a sequence of
n,i (n−1)m i−1 n,1 n,2
1-dependent random variables.
First note that B2 =Var(τˆ ), and we calculate B2 as follows.
n m n,k,a
(cid:32) (cid:33)
a+k−1
1 (cid:88)
B2 = Var 1¯
n,k,a (n−1)2m2 i−1
i=a
(cid:40)
a+k−1
≤ 1 (cid:88) (cid:2) 3Y¯ (1 )2+3Y¯ (0 )2+2Y¯ (1 )Y¯ (0 ) (cid:3)
(n−1)2m2 i−1 m+1 i−1 m+1 i−1 m+1 i−1 m+1
i=a
(cid:41)
a+k−2
(cid:88)
+ 2[Y¯ (1 )+Y¯ (0 )]·[Y¯(1 )+Y¯(0 )]
i−1 m+1 i−1 m+1 i m+1 i m+1
i=a
8km2B2+8(k−1)m2B2
≤
(n−1)2m2
16kB2
≤
(n−1)2
Pick γ=0,δ=1, then ∆ =B3/(n−1)3, K =16B2/(n−1)2, and L =Var(τˆ )/(n−1).
n n n m
We check that all the five conditions from Lemma EC.1 are satisfied.
1. E|X |3≤∆ =B3/(n−1)3, because all the potential outcomes are bounded by B, so that
n,i n
X ≤B/(n−1).
n,i
2. B2 /k≤K =16B2/(n−1)2.
n,k,a n
3. B2/(n−1)≥L =Var(τˆ )/(n−1).
n n m
4. K /L =16B2/(n−1)Var(τˆ )=O(1), where the last equality is due to Assumption 5.
n n m
5. ∆ /L3/2=B3/(n−1)3/2Var(τˆ )3/2=O(1), where the last equality is due to Assumption 5.
n n m

ec23
| e-companionto |     | Bojinov, | Simchi-Levi, |     | and | Zhao: | SwitchbackExperiments |     |         |     |     |     |     |     |     |
| ------------- | --- | -------- | ------------ | --- | --- | ----- | --------------------- | --- | ------- | --- | --- | --- | --- | --- | --- |
| Due           | to  | Lemma    | EC.1,        |     |     |       |                       |     |         |     |     |     |     |     |     |
|               |     |          |              |     |     |       | τˆ −τ                 |     |         |     |     |     |     |     |     |
|               |     |          |              |     |     |       | m                     | m D |         |     |     |     |     |     |     |
|               |     |          |              |     |     |       |                       | −→  | N(0,1). |     |     |     |     |     |     |
(cid:112)
|     |     |     |     |     |     |     | Var(τˆ | )   |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | ------ | --- | --- | --- | --- | --- | --- | --- | --- |
m
(cid:3)
| EC.6. |     | Proofs | and | Discussions |     |     | from | Section |     | 5   |     |     |     |     |     |
| ----- | --- | ------ | --- | ----------- | --- | --- | ---- | ------- | --- | --- | --- | --- | --- | --- | --- |
In Section 5 we discuss the cases when m is misspecified. Throughout this section in the appendix,
we use both p and m. Recall that m is the order of carryover effect, and p is the experimenter’s
| knowledge |     | of m. |     |     |     |     |     |     |     |     |     |     |     |     |     |
| --------- | --- | ----- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
EC.6.1. Unbiasedness of the Horvitz-Thompson Estimator when m is Misspecified
| We  | state | here | the omitted | mathematics |     |     | in Theorem |     | 6.  |     |     |     |     |     |     |
| --- | ----- | ---- | ----------- | ----------- | --- | --- | ---------- | --- | --- | --- | --- | --- | --- | --- | --- |
Under Assumptions 2 and 3, for m>p, at each time t≥m+1, the Horvitz-Thompson estimator
is either unbiased for the lag-m causal effect when f(t−p)≤t−m, i.e.,
|     |     |         | (cid:20) | 1{W  | =1    |     | }     | 1{W  | =0    |     | } (cid:21) |        |       |     |     |
| --- | --- | ------- | -------- | ---- | ----- | --- | ----- | ---- | ----- | --- | ---------- | ------ | ----- | --- | --- |
|     | E   |         |          |      | t−p:t | p+1 |       |      | t−p:t | p+1 |            |        |       |     |     |
|     |     |         | Yobs     |      |       |     | −Yobs |      |       |     | =Y         | (1 )−Y | (0    | ),  |     |
|     |     | W1:T∼ηT | t        | Pr(W | =1    |     | ) t   | Pr(W |       | =0  | )          | t m+1  | t m+1 |     |     |
|     |     |         |          |      | t−p:t | p+1 |       |      | t−p:t | p+1 |            |        |       |     |     |
or conditionally unbiased for the m-misspecified lag-p causal effect when f(t−p)>t−m, i.e.,
|     |     | (cid:20)(cid:26) |      |       |     |       |     |       |     | (cid:27) |     |     |     |     |     |
| --- | --- | ---------------- | ---- | ----- | --- | ----- | --- | ----- | --- | -------- | --- | --- | --- | --- | --- |
|     |     |                  | 1{W  |       | =1  | }     | 1{W |       | =0  | }        |     |     |     |     |     |
| E   |     |                  | Yobs | t−p:t | p+1 | −Yobs |     | t−p:t | p+1 |          | −   |     |     |     |     |
W1:T∼ηT
|         |              |     | t Pr(W     |       | =1  | )            | t Pr(W |            | =0  | )               |              |     |              |          |     |
| ------- | ------------ | --- | ---------- | ----- | --- | ------------ | ------ | ---------- | --- | --------------- | ------------ | --- | ------------ | -------- | --- |
|         |              |     |            | t−p:t | p+1 |              |        | t−p:t      | p+1 |                 |              |     |              |          |     |
|         |              |     |            |       |     |              |        |            |     |                 | (cid:12)     |     |              | (cid:21) |     |
| (cid:8) |              |     |            |       |     |              |        |            |     | (cid:9)(cid:12) |              |     |              |          |     |
| Y       | (wobs        |     | ,1         |       | )−Y | (wobs        |        | ,0         |     | )               | (cid:12)W    |     | =wobs        | =0.      |     |
|         | t            |     | t−f(t−p)+1 |       |     | t            |        | t−f(t−p)+1 |     |                 | t−m:f(t−p)−1 |     |              |          |     |
|         | t−m:f(t−p)−1 |     |            |       |     | t−m:f(t−p)−1 |        |            |     |                 | (cid:12)     |     | t−m:f(t−p)−1 |          |     |
When p+1≤t≤m, the Horvitz-Thompson estimator is either unbiased for the lag-t causal effect
| when | f(t−p)=1, |         | i.e.,    |      |       |     |       |      |       |     |          |           |       |     |     |
| ---- | --------- | ------- | -------- | ---- | ----- | --- | ----- | ---- | ----- | --- | -------- | --------- | ----- | --- | --- |
|      |           |         | (cid:20) | 1{W  |       |     |       | 1{W  |       |     | (cid:21) |           |       |     |     |
|      |           |         |          |      |       | =1  | }     |      |       | =0  | }        |           |       |     |     |
|      |           | E       | Yobs     |      | t−p:t | p+1 | −Yobs |      | t−p:t |     | p+1      | =Y (1 )−Y | (0 ), |     |     |
|      |           | W1:T∼ηT |          | t    |       |     |       | t    |       |     |          | t t       | t t   |     |     |
|      |           |         |          | Pr(W |       | =1  | )     | Pr(W |       | =0  | )        |           |       |     |     |
|      |           |         |          |      | t−p:t |     | p+1   |      | t−p:t |     | p+1      |           |       |     |     |
or conditionally unbiased for the m-misspecified lag-t causal effect when f(t−p)>1, i.e.,
|     |     | (cid:20)(cid:26) | 1{W  |       | =1  | }     | 1{W |       | =0  | } (cid:27) |     |     |     |     |     |
| --- | --- | ---------------- | ---- | ----- | --- | ----- | --- | ----- | --- | ---------- | --- | --- | --- | --- | --- |
| E   |     |                  | Yobs | t−p:t | p+1 | −Yobs |     | t−p:t | p+1 |            |     |     |     |     |     |
−
|     | W1:T∼ηT |       | t Pr(W |       | =1  | )   | t Pr(W |       | =0  | )   |                 |       |     |          |     |
| --- | ------- | ----- | ------ | ----- | --- | --- | ------ | ----- | --- | --- | --------------- | ----- | --- | -------- | --- |
|     |         |       |        | t−p:t | p+1 |     |        | t−p:t | p+1 |     |                 |       |     |          |     |
|     |         |       |        |       |     |     |        |       |     |     | (cid:12)        |       |     | (cid:21) |     |
|     | (cid:8) | (wobs |        |       |     |     | (wobs  |       |     |     | (cid:9)(cid:12) | =wobs |     |          |     |
|     |         | Y     |        | ,1    |     | )−Y |        | ,0    |     | )   | (cid:12)W       |       |     | =0.      |     |
t 1:f(t−p)−1 t−f(t−p)+1 t 1:f(t−p)−1 t−f(t−p)+1 (cid:12) 1:f(t−p)−1 1:f(t−p)−1
Toremovetheconditionalexpectation,wecanfurthertakeanouterloopofexpectationaveraged
over the past assignment paths. So the estimator is estimating a weighted average of lag-p effects.
When t≥m+1,
(cid:88)
|     |     | Pr(W |     |     | =w  |     |     | )(Y (w |     | ,1  |     | )−Y | (w  | ,0  | )), |
| --- | --- | ---- | --- | --- | --- | --- | --- | ------ | --- | --- | --- | --- | --- | --- | --- |
t−m:f(t−p)−1 t−m:f(t−p)−1 t t−m:f(t−p)−1 t−f(t−p)+1 t t−m:f(t−p)−1 t−f(t−p)+1
wt−m:f(t−p)−1

ec24 e-companionto Bojinov, Simchi-Levi, and Zhao: SwitchbackExperiments
and when p+1≤t≤m,
(cid:88)
Pr(W =w )(Y (w ,1 )−Y (w ,0 )).
1:f(t−p)−1 1:f(t−p)−1 t 1:f(t−p)−1 t−f(t−p)+1 t 1:f(t−p)−1 t−f(t−p)+1
w1:f(t−p)−1
We prove Theorem 6 as follows.
Proof of Theorem 6. Focus on any specific t∈{m+1:T}.
When f(t−p)≤t−m, both 0<Pr(W =1 ),Pr(W =0 )<1. With probability
t−p:t p+1 t−p:t p+1
(cid:104) (cid:105)
Pr(W = 1 ) (cid:54)= 0, 1{W =1 } = 1, and Yobs = Y (1 ). So E Yobs 1{Wt−p:t=1p+1} =
t−p:t p+1
(cid:104)
t−p:t p+1
(cid:105)
t t m+1 t Pr(Wt−p:t=1p+1)
Y (1 ). Similarly E Yobs 1{Wt−p:t=0p+1} =Y (0 ). So
t m+1 t Pr(Wt−p:t=0p+1) t m+1
(cid:20)(cid:26) 1{W =1 } 1{W =0 } (cid:27)(cid:21)
E Yobs t−p:t p+1 −Yobs t−p:t p+1 =Y (1 )−Y (0 ).
W1:T∼ηT t Pr(W =1 ) t Pr(W =0 ) t m+1 t m+1
t−p:t p+1 t−p:t p+1
(cid:16) (cid:12) (cid:17)
When f(t − p) > t − m, both 0 < Pr W =1 (cid:12)W =wobs < 1
t−p:t p+1(cid:12) t−m:f(t−p)−1 t−m:f(t−p)−1
(cid:16) (cid:12) (cid:17)
and 0 < Pr W =0 (cid:12)W =wobs < 1. Conditional on W =
t−p:t p+1(cid:12) t−m:f(t−p)−1 t−m:f(t−p)−1 t−m:f(t−p)−1
(cid:16) (cid:12) (cid:17)
wobs , we know that with probability Pr W =1 (cid:12)W =wobs (cid:54)=
t−m:f(t−p)−1 t−p:t p+1(cid:12) t−m:f(t−p)−1 t−m:f(t−p)−1
0, 1{W =1 }=1, and Yobs=Y (wobs ,1 ). So
t−p:t p+1 t t t−m:f(t−p)−1 t−f(t−p)+1
E (cid:20) Yobs 1{W t−p:t =1 p+1 } −Y (wobs ,1 ) (cid:12) (cid:12)W =wobs (cid:21) =0.
W1:T∼ηT t Pr(W =1 ) t t−m:f(t−p)−1 t−f(t−p)+1 t−m:f(t−p)−1 t−m:f(t−p)−1
t−p:t p+1
Similarly, we have
E (cid:20) Yobs 1{W t−p:t =0 p+1 } −Y (wobs ,0 ) (cid:12) (cid:12)W =wobs (cid:21) =0,
W1:T∼ηT t Pr(W =0 ) t t−m:f(t−p)−1 t−f(t−p)+1 t−m:f(t−p)−1 t−m:f(t−p)−1
t−p:t p+1
which finishes the proof. (cid:3)
EC.6.2. Asymptotic Normality when m is Misspecified
TheproofofCorollary2consistsoftwoparts:m<pandm>p.Whenm<pweconsultTheorems4
and 5. When m>p we prove Corollary 2 by using Lemma EC.1. In particular, we derive B2 ,
n,k,a
and then construct some proper ∆ ,K , and L .
n n n
Proof of Corollary 2. The proof consists of two parts: m<p and m>p. First, when m<p, we
know that τˆ =τˆ ,τ =τ ,Var(τˆ )=Var(τˆ ). Due to Theorems 4 we prove part (i) the expression
p m p m p m
in (11). Due to Theorem 5 we know that
τˆ −τ τˆ −τ
p p = m m −→ D N(0,1).
(cid:112) (cid:112)
Var(τˆ ) Var(τˆ )
p m
Second, when m>p, then we follow the same trick as in Theorem 5. In the n-replica exper-
(cid:16) (cid:17)
iment, τˆ −E[τ[m]] = 1 (cid:80)n−21¯ , and Var(τˆ ) = 1 Var (cid:80)n−21¯ . To use the language
p p (n−1)p k=0 k p (n−1)2p2 k=0 k
from Lemma EC.1, denote d=n−1. Denote for any i∈[n−1], X = 1 1¯ . We know that
n,i (n−1)p i−1

ec25
| e-companionto |     | Bojinov, | Simchi-Levi, |           | and Zhao: | SwitchbackExperiments         |     |     |     |     |     |     |     |
| ------------- | --- | -------- | ------------ | --------- | --------- | ----------------------------- | --- | --- | --- | --- | --- | --- | --- |
|               |     |          |              | TableEC.8 |           | Anillustrationofφwhenm=5,p=3. |     |     |     |     |     |     |     |
−−−−−−−−−−−−−−−−−−−−−−−−−−−→
|     |     |          |     |     |          |     |     | carryover | effect |     |          |     |        |
| --- | --- | -------- | --- | --- | -------- | --- | --- | --------- | ------ | --- | -------- | --- | ------ |
|     | ... | 13       | 14  | 15  | 16       | 17  | 18  | 19        | 20     | 21  | 22       | 23  | 24 ... |
| T∗  |     | (cid:88) | −   | −   | (cid:88) | −   | −   | (cid:88)  | −      | −   | (cid:88) | −   | −      |
| {1¯ |     | 1¯       |     |     | 1¯       |     |     | 1¯        |        |     | 1¯       |     |        |
}K+1
| k k=0 |     |     | 3   |     |     | 4   |     |     | 5   |     |     | 6   |     |
| ----- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Inthisexampleφ=(cid:100)m(cid:101)=2.Thearrowabovenumbers17through22meansthattheassignmentonperiod17affectstheoutcome
p
| onperiod22.Sothat1¯ |     |     | and1¯ | arecorrelated,but1¯ |     | and1¯ | areindependent. |     |     |     |     |     |     |
| ------------------- | --- | --- | ----- | ------------------- | --- | ----- | --------------- | --- | --- | --- | --- | --- | --- |
|                     |     |     | 4     | 6                   |     | 3     | 6               |     |     |     |     |     |     |
φ=(cid:100)m(cid:101),
so that {X ,X ,...} is a sequence of φ-dependent random variables. See Table EC.8
|     | p               |     | n,1   | n,2 |     |     |     |     |     |     |     |     |     |
| --- | --------------- | --- | ----- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| for | an illustration |     | of φ. |     |     |     |     |     |     |     |     |     |     |
First note that B2 =Var(τˆ ), and we calculate B2 as follows. Note that k≥φ+1.
|     |     |     | n   | p   |          |          |     | n,k,a |     |     |     |     |     |
| --- | --- | --- | --- | --- | -------- | -------- | --- | ----- | --- | --- | --- | --- | --- |
|     |     |     |     |     | (cid:32) | (cid:33) |     |       |     |     |     |     |     |
a+k−1
|     |       |     | 1   |     | (cid:88) |     |     |     |     |     |     |     |     |
| --- | ----- | --- | --- | --- | -------- | --- | --- | --- | --- | --- | --- | --- | --- |
|     | B2    | =   |     | Var |          | 1¯  |     |     |     |     |     |     |     |
|     | n,k,a |     |     |     |          | i−1 |     |     |     |     |     |     |     |
(n−1)2p2
i=a
|     |     |     |          | (cid:32) a+k−1 |       |     | a+k−2    |     |        | a+k−1+φ  |       |     | (cid:33) |
| --- | --- | --- | -------- | -------------- | ----- | --- | -------- | --- | ------ | -------- | ----- | --- | -------- |
|     |     |     | 1        | (cid:88)       |       |     | (cid:88) |     |        | (cid:88) |       |     |          |
|     |     |     |          |                | E[1¯2 |     | 2E[1¯    |     | 1¯     |          | 2E[1¯ | 1¯  |          |
|     |     | ≤   |          |                |       | ]+  |          |     | ]+...+ |          |       |     | ]        |
|     |     |     | (n−1)2p2 |                |       | i−1 |          | i−1 | i      |          |       | i−1 | i−1+φ    |
|     |     |     |          | i=a            |       |     | i=a      |     |        | i=a      |       |     |          |
Cp2B2
|     |     | ≤   |     | ·(k+(k−1)+...+(k−φ)) |     |     |     |     |     |     |     |     |     |
| --- | --- | --- | --- | -------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
(n−1)2p2
(φ+1)CkB2
≤
(n−1)2
where C is some constant bounding the number of terms in each cross-product expectation
| 2E[1¯ | 1¯       | ],...,2E[1¯ | 1¯      |                 |         |      |                   |      |       |            |     |             |            |
| ----- | -------- | ----------- | ------- | --------------- | ------- | ---- | ----------------- | ---- | ----- | ---------- | --- | ----------- | ---------- |
|       |          |             |         | ];              | and φ+1 | is a | constant          | as   | well. |            |     |             |            |
|       | i−1 i    |             | i−1     | i−1+φ           |         |      |                   |      |       |            |     |             |            |
|       |          |             |         | =B3/(n−1)3,     |         |      | =(φ+1)CB2/(n−1)2, |      |       |            |     |             |            |
| Pick  | γ=0,δ=1, |             | then    | ∆ n             |         |      | K n               |      |       |            | and | L n =Var(τˆ | m )/(n−1). |
| We    | check    | that        | all the | five conditions |         | from | Lemma             | EC.1 | are   | satisfied. |     |             |            |
1. E|X |3≤∆ =B3/(n−1)3, because all the potential outcomes are bounded by B, so that
|     | n,i |           | n   |     |     |     |     |     |     |     |     |     |     |
| --- | --- | --------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|     | X   | ≤B/(n−1). |     |     |     |     |     |     |     |     |     |     |     |
n,i
| 2.  | B2         | /k≤K | =(φ+1)CB2/(n−1)2. |     |          |     |     |     |     |     |     |     |     |
| --- | ---------- | ---- | ----------------- | --- | -------- | --- | --- | --- | --- | --- | --- | --- | --- |
|     | n,k,a      |      | n                 |     |          |     |     |     |     |     |     |     |     |
| 3.  | B2/(n−1)≥L |      | =Var(τˆ           |     | )/(n−1). |     |     |     |     |     |     |     |     |
|     |            |      | n                 | m   |          |     |     |     |     |     |     |     |     |
n
4. K /L =(φ+1)CB2/(n−1)Var(τˆ )=O(1), where the last equality is due to Assumption 5.
|     | n   | n   |     |     |     | m   |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
5. ∆ /L3/2=B3/(n−1)3/2Var(τˆ )3/2=O(1), where the last equality is due to Assumption 5.
|     | n   | n     |       |     | m   |       |     |     |     |     |     |     |     |
| --- | --- | ----- | ----- | --- | --- | ----- | --- | --- | --- | --- | --- | --- | --- |
| Due | to  | Lemma | EC.1, |     |     |       |     |     |     |     |     |     |     |
|     |     |       |       |     |     | τˆ −τ |     |     |     |     |     |     |     |
|     |     |       |       |     |     | p     | p D |     |     |     |     |     |     |
−→ N(0,1).
(cid:112)
|     |     |     |     |     |     | Var(τˆ | )   |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | ------ | --- | --- | --- | --- | --- | --- | --- |
p
(cid:3)