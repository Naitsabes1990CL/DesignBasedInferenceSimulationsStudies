THE
QUARTERLY JOURNAL
OF ECONOMICS
Vol. 138 2023 Issue 1
WHENSHOULDYOUADJUSTSTANDARDERRORSFOR
CLUSTERING?∗
ALBERTOABADIE
SUSANATHEY
GUIDOW.IMBENS
JEFFREYM.WOOLDRIDGE
Clusteredstandarderrors,withclustersdefinedbyfactorssuchasgeography,
arewidespreadinempiricalresearchineconomicsandmanyotherdisciplines.For-
mally,clusteredstandarderrorsadjustforthecorrelationsinducedbysampling
theoutcomevariablefromadata-generatingprocesswithunobservedcluster-level
components.However,thestandardeconometricframeworkforclusteringleaves
importantquestionsunanswered:(i)Whydoweadjuststandarderrorsforclus-
teringinsomewaysbutnotothers,forexample,bystatebutnotbygender,and
inobservationalstudiesbutnotincompletelyrandomizedexperiments?(ii)Isthe
clusteredvarianceestimatorvalidifweobservealargefractionoftheclustersin
thepopulation?(iii)Inwhatsettingsdoesthechoiceofwhetherandhowtocluster
makeadifference?Weaddresstheseandotherquestionsusinganovelframework
forclusteredinferenceonaveragetreatmenteffects.Inadditiontothecommon
samplingcomponent,thenewframeworkincorporatesadesigncomponentthat
accountsforthevariabilityinducedontheestimatorbythetreatmentassignment
mechanism.Weshowthat,whenthenumberofclustersinthesampleisanonneg-
ligiblefractionofthenumberofclustersinthepopulation,conventionalclustered
∗The questions addressed in this article partly originated in discussions
withGaryChamberlain.WearegratefulforquestionsraisedbyChrisBlattman
andseminaraudiences,andforinsightfulcommentsbyColinCameron,Vicente
Guerra, four reviewers, Larry Katz, and Jesse Shapiro. Jaume Vives-i-Bastida
provided expert research assistance. This work was supported by the Office of
NavalResearchundergrantsN00014-17-1-2131andN00014-19-1-2468,andthe
NSFundergrantnumber1756692.
(cid:3) C The Author(s) 2022. Published by Oxford University Press on behalf of the President
and Fellows of Harvard College. All rights reserved. For Permissions, please email:
journals.permissions@oup.com
TheQuarterlyJournalofEconomics(2023),1–35.https://doi.org/10.1093/qje/qjac038.
AdvanceAccesspublicationonOctober6,2022.
1
Downloaded
from
https://academic.oup.com/qje/article/138/1/1/6750017
by
Universidad
de
Chile
user
on
02
July
2026

2 THEQUARTERLYJOURNALOFECONOMICS
standard errors can be severely inflated, and propose new variance estimators
thatcorrectforthisbias.JELCodes:C10,C18,C21.
I. INTRODUCTION
Imagineyouestimatedtheeffectofattendingcollegeonlabor
earnings using linear regression on a cross section of U.S. work-
ers.Howshouldyoucalculatethestandarderror?Empiricalstud-
ies in economics often report heteroskedasticity-robust standard
errors (henceforth “robust”) associated with the work by Eicker
(1963), Huber (1967), and White (1980). A common alternative
is to report cluster-robust standard errors (henceforth “cluster”)
associatedwiththeworkbyLiangandZeger(1986)andArellano
(1987), with clustering often applied to geographic units such as
statesorcounties.Moulton(1986,1987)andBertrand,Duflo,and
Mullainathan(2004)haveshownthatclusteringadjustmentscan
make a substantial difference, and since the 1980s cluster stan-
darderrorshavebecomecommoninempiricaleconomics.
Later in this section, we estimate a log-linear regression of
earnings on an indicator for some college using data from the
2000 U.S. census. We find that standard errors clustered at the
state level are more than 20 times larger than robust standard
errors. Which ones should a researcher report? The conventional
framework for clustering (see Cameron and Miller 2015; MacK-
innon, Ørregaard Nielsen, and Webb forthcoming, for recent re-
views) suggests that if the clustering adjustment matters, in the
sense that the cluster standard errors are substantially larger
thantherobuststandarderrors,oneshouldusetheclusterstan-
darderrors.Inthisarticle,wedevelopanewframeworkforcluster
adjustmentstostandarderrorsthatneststheclusteredsampling
framework(e.g.,Arellano1987)asalimitingcase.Thenewframe-
work suggests novel standard error formulas that can substan-
tiallyimproveoverrobustandclusterstandarderrorsinsettings
liketheearningsregressiondescribedabove.
Ourproposedclusteringframeworkdiffersfromthestandard
ones in that it includes a design component that accounts for
between-clusters variation in treatment assignments. We argue
that this new design component is important because between-
cluster variation in treatment assignments often motivates the
use of cluster standard errors in empirical studies (see, e.g.,
GentzkowandShapiro2008;CohenandDupas2010).Inaddition,
ourframeworkshiftsthefocusofinterestfromfeaturesofinfinite
superpopulations/data-generatingprocessestoaveragetreatment
Downloaded
from
https://academic.oup.com/qje/article/138/1/1/6750017
by
Universidad
de
Chile
user
on
02
July
2026

WHENSHOULDYOUCLUSTERSTANDARDERRORS? 3
effects defined for the finite (but potentially large) population at
hand.Asaresultofthisshift,thesamplingprocessandthetreat-
mentassignmentmechanismsolelydeterminethecorrectlevelof
clustering;thepresenceofcluster-levelunobservedcomponentsof
theoutcomevariablebecomesirrelevantforthechoiceofcluster-
inglevel.Moreover,byfocusingonfinitepopulations(whichcould
beentirelyorsubstantiallysampledinthedata),weobtainstan-
dard errors smaller than those aiming to measure uncertainty
with respect to features of infinite superpopulations. We derive
the large-sample variances for the least-squares and fixed-effect
estimators under our proposed framework and show that they
differ generally from both the robust and the cluster variances.
We propose two estimators for the large-sample variances, one
analyticandonebasedonaresampling(bootstrap)approach.For
theU.S.earningsapplication,ourproposalsproducestandarder-
rorsthataresubstantiallylargerthantherobuststandarderrors,
butsubstantiallysmallerthantheconventionalversionofcluster
standarderrors.
Weuseourframeworktohighlightthreecommonmisconcep-
tionssurroundingclusteringadjustments.Thefirstmisconception
isthattheneedforclusteringhingesonthepresenceofanonzero
correlationbetweenresidualsforunitsbelongingtothesameclus-
ter.Weshowthatthepresenceofsuchcorrelationdoesnotimply
theneedtouseclusteradjustments.Thesecondmisconceptionis
thatthereisnoharminusingclusteringadjustmentswhenthey
arenotrequired,withtheimplicationthatifclusteringthestan-
dard errors makes a difference, one should cluster. To see that
bothclaimsareincorrect,considerthefollowingsimpleexample.
Suppose that, based on a random sample from the population of
interest, we use the sample average of a variable to estimate its
populationmean.Supposethatthepopulationcanbepartitioned
into clusters, such as geographical units. If outcomes are posi-
tively correlated in clusters, the cluster variance will be larger
thantherobustvariance.However,standardsamplingtheorydi-
rectly implies that if the units are sampled randomly from the
population,thereisnoneedtocluster.Theharminclusteringin
thiscaseisthatconfidenceintervalswillbeunnecessarilyconser-
vative, possibly by a wide margin. A third misconception is that
researchers have only two choices: either fully adjust for cluster-
ingandusetheclusterstandarderrors,ornotadjustthestandard
errorsatallandusetherobuststandarderrors.Weproposenew
varianceestimatorsthatcansubstantiallyimproveaccuracyover
bothrobustandclustervarianceestimators.
Downloaded
from
https://academic.oup.com/qje/article/138/1/1/6750017
by
Universidad
de
Chile
user
on
02
July
2026

4 THEQUARTERLYJOURNALOFECONOMICS
The new clustering framework in this article has the advan-
tageofprovidingactionableguidanceonaquestionofsubstantial
consequence for empirical practice in econometrics: when should
standard errors be clustered, and at what level? In the conven-
tionalmodel-based econometric framework, theresearcher takes
a stand on the error component structure of a model for the
outcome variable. For example, suppose that, following Moulton
(1986, 1987), a researcher posits a random effects model, with
random effects at the state level. In this setting, a repeated-
sampling thought experiment entails that for each sample, dif-
ferent values of the state random effects are drawn from their
distributions. This model-based approach implies that if we are
estimatingapopulationmeanusingasampleaverage,oneneeds
toclusterthestandarderrorsatthestatelevelevenifthesample
is a random sample of individuals and not a clustered sample.
A drawback of the model-based econometric framework for clus-
tering is that empirical researchers need to take a stand on the
structureoftheerrorcomponentsoftheirmodels.
A second framework for clustering that is often invoked in
the econometrics literature is motivated by a sampling mecha-
nismthatinafirststageselectsclustersatrandomfromaninfi-
nitepopulation,followedbyasecondstageofrandomsamplingof
unitsfromthesampledclusters(orkeepingallunitsinacluster).
Although this framework is appropriate for some applications in
the analyses of surveys, where it originated (Kish 1995; Thomp-
son 2012), we argue that it is not appropriate for many of the
datasetseconomistsandothersocialscientistsanalyze.Inmany
applications in economics, researchers observe units from all the
clusters they are interested in, for example, all the states in the
United States, and a framework based on randomly sampling a
smallfractionofalargepopulationofclustersdoesnotapply.
Neither of the conventional frameworks for clustered infer-
encedescribedabovefullyincorporatesthedesignaspectofclus-
tering.Thelackofadesigncomponentiswhatmakestheminap-
propriateforinferenceontreatmenteffects.Togaininsightonthe
importanceoftheassignmentmechanismforthestandarderrors
of treatment effects estimators, consider a setting with individu-
als sampled at random from a population, but where treatment
is assigned at the cluster level, with the same treatment value
for all the people in the same cluster. Assume that the quantity
of interest is the population average treatment effect. Clustered
assignment to treatment is equivalent to clustered sampling of
potential outcomes. Because the parameter of interest depends
Downloaded
from
https://academic.oup.com/qje/article/138/1/1/6750017
by
Universidad
de
Chile
user
on
02
July
2026

WHENSHOULDYOUCLUSTERSTANDARDERRORS? 5
on averages of potential outcomes, which are sampled in a clus-
teredmanner,clusteringofthestandarderrorsisrequiredinthis
setting, even when the individual observations are sampled at
random. Our framework for clustered inference in this setting is
closeinspirittothesamplingframeworkdescribedintheprevious
paragraph,butitexplicitlyincorporatesadesigncomponent.
By shifting the attention from parameters of a data-
generating process for the outcomes to the average treatment
effect for the population at hand, a researcher applying our
proposals does not need to take a stand on the error component
structure of a model for the outcome variable to calculate stan-
dard errors. Instead, all the relevant variability of the estimator
with respect to the average treatment effect is generated by the
sampling mechanism, which extracts the sample from the popu-
lation, and the assignment mechanism, which determines which
units are exposed to the treatment. We see this as an intrinsic
advantageoftheframeworkproposedhereinsettingswhereitis
difficulttojustifyaparticularerrorcomponentstructure.
In this article, we make three contributions. The first one is
a novel framework for clustering, building on the one developed
by Abadie et al. (2020) for analyzing regression estimators from
adesignperspective.Weallowforclusteringinthesamplingpro-
cess and in the assignment process. As a result, the framework
nests the traditional case of clustered sampling and the case of
clustered treatment assignment in experiments as special cases.
It also allows for intermediate cases that have not been consid-
eredpreviously.Inparticular,treatmentassignmentmaydepend
on cluster but not perfectly so, and there remains variation in
treatmentswithinclusters.Thisframeworkclarifiestheseparate
roles of clustering in the sampling process and clustering in the
assignment process. It also clarifies what we can learn from the
data about the need to adjust standard errors for clustering. In
our framework, the data are not informative about the need to
adjust for clustering in the sampling process, but they are infor-
mative about the need to adjust for clustering in the assignment
process.
In our second contribution, we derive central-limit theorems
and large-sample variances for the least-squares and the fixed-
effect estimators of average treatment effects that take into ac-
count variation both from sampling and assignment. Comparing
these variances to limit versions of the robust and cluster vari-
ances shows that the robust standard errors can be too small,
Downloaded
from
https://academic.oup.com/qje/article/138/1/1/6750017
by
Universidad
de
Chile
user
on
02
July
2026

6 THEQUARTERLYJOURNALOFECONOMICS
and the cluster standard errors are unnecessarily conservative.
Thesecomparisonsalsohighlighthowheterogeneityintreatment
effects affects inference in the estimation of average treatment
effects. Often researchers specify models that implicitly assume
constant treatment effects without appreciating the implications
forinference.Weshowthatheterogeneityintreatmenteffectsin-
troduces additional variance components that affect the need for
clusteringadjustments.
Inourthirdcontribution,weproposenewvarianceformulas
and bootstrap procedures for treatment effects estimators in the
presence of clustering. We use the term causal cluster variance
(CCV) for the analytic variance formulas. For the case of a least-
squares estimator of average treatment effects, the intuition for
the CCV variance formula is as follows. The error of the least-
squaresestimatorisapproximatelyequaltoasum,overallunits,
of residual terms that involve products of regression errors and
regressors’values.Theapproximatevarianceoftheleast-squares
estimatoristhevarianceofthesumoftheseresidualterms,which
are not independent within clusters and are not identically dis-
tributed. The robust variance estimator is approximately equal
toasum,overallunits,ofthesquaresoftheresidualterms.The
robustvarianceestimatorcanunderestimatethetruevariancebe-
causeitdoesnottakeintoaccountthewithin-clusterdependence
betweenresidualterms.Ontheotherhand,theconventionalclus-
ter variance estimator is approximately equal to a sum, over all
clusters,ofthesquaresofthewithin-clustersumsoftheresidual
terms. The sum over all units of the residual terms has mean
zero. However, the means of the within-cluster sums may not be
zero,inwhichcasethesecondmomentsofthewithin-clustersums
arelargerthantheirvariances.Thisresultsinoverestimationof
the true variance by the conventional cluster formula. For each
clusterinthesample,itispossibletoestimatetheexpectationof
thesumoftheproductsbetweenregressionerrorsandregressors
values.TheCCVformulausestheseestimatestocorrectthebias
oftheconventionalclustervariance.
TheCCVcorrectiondoesnothelpmuchifonlyasmallfraction
ofclustersaresampled.However,whenalargefractionoftheclus-
ters are represented in the sample, the CCV correction can lead
tosubstantialimprovements.Thisadjustmentreliesonestimates
ofcluster-leveltreatmenteffectsandthusrequireswithin-cluster
variationintreatmentassignment.
In addition, we propose a bootstrap version of the variance
estimator.Incontrasttoconventionalbootstrapprocedures,which
Downloaded
from
https://academic.oup.com/qje/article/138/1/1/6750017
by
Universidad
de
Chile
user
on
02
July
2026

WHENSHOULDYOUCLUSTERSTANDARDERRORS? 7
TABLEI
COLLEGEEFFECTSINTHECENSUSSAMPLE
PanelA:Treatment:Stateindicatorforshareofsomecollegegreaterthan0.55
OLS
Coefficient 0.1022
Standarderror:
Robust (0.0012)
Cluster (0.0312)
PanelB: Treatment:Individualindicatorforsomecollege
OLS FE
Coefficient 0.4656 0.4570
Standarderror:
Robust (0.0012) (0.0012)
Cluster (0.0269) (0.0276)
Causalclustervariance(CCV) (0.0035) (0.0014)
Two-stageclusterbootstrap(TSCB) (0.0036) (0.0014)
Notes.Dependentvariable:loglaborearnings.Thistableusesthe5percentPUMSfromthe2000decennial
censuswithPuertoRicoadded.Loglaborearningsarethelogofannualearnings.Thesampleincludesall
individualsbetween20and50yearsofagewithpositiveearnings.Somecollegeisdefinedas13ormore
yearsofeducation.OLSreferstotheleast-squaresestimatorwheretheregressorsincludeaninterceptand
thetreatmentindicator.FEreferstothefixed-effectestimatorwheretheregressionfunctionalsoincludes
indicatorsforeachoftheclusters.
are based on resampling individual units or entire clusters of
units, our proposed two-stage cluster bootstrap (TSCB) conducts
resamplingintwostages.Inthefirststage,thefractiontreatedfor
each cluster is drawn from the empirical distribution of cluster-
specific treatment fractions. In the second stage, the researcher
samplesthetreatedandcontrolunitsfromeachcluster,withtheir
numberofunitsdeterminedinthefirststage.TheCCVandTSCB
variance estimators are designed for applications with a large
number of observations and substantial variation in treatment
assignmentwithinclusters.
To illustrate the empirical relevance of our results, we ana-
lyzeasamplefromthe2000U.S.decennialcensus,whichincludes
2,632,838individuals.Wedefine52clustersaccordingtoresidency
inthe50states,PuertoRico,andtheDistrictofColumbia.Wecon-
sidertwolog-linearregressionsofindividualearningsonatreat-
mentvariablethatencodesinformationoncollegeattendance.In
the first specification, the treatment variable is measured as an
average at the state level. In a second specification, we measure
collegeattendanceattheindividuallevel.
In Table I, Panel A, we report results for a regression where
the only explanatory variable is a binary treatment that takes
value one if the fraction of individuals with at least some college
residinginthestateis0.55orhigher,andzerootherwise(wechose
Downloaded
from
https://academic.oup.com/qje/article/138/1/1/6750017
by
Universidad
de
Chile
user
on
02
July
2026

8 THEQUARTERLYJOURNALOFECONOMICS
the0.55valuetoensuresufficientvariationinthetreatmentover
the 52 clusters). Notice that the treatment is constant within
states. We report the ordinary least squares (OLS) estimate,
as well as robust and cluster standard errors. Since the late
1980s, it has been common practice to report cluster standard
errors in settings where the regressors are constant in a clus-
ter. Clustering at the state level makes a substantial difference
relativetousingrobuststandarderrors,withtheclusterstandard
errors approximately 26 times larger than the robust standard
errors.
In Table I, Panel B, the sole regressor is an individual-level
indicator for at least some college. In addition to OLS, we report
thefixed-effects(FE)estimate(withfixedeffectsforthe50states,
plus Washington, DC, and Puerto Rico) and robust, cluster,
CCV, and TSCB standard errors in parentheses. Like for the
regression of the first panel, clustering at the state level makes
a substantial difference in the standard errors, with the cluster
standard errors approximately 23 times larger than the robust
standard errors for the OLS and the FE regressions. In Panel
B, our proposed CCV and TSCB standard errors for the OLS
estimate are 0.0035 and 0.0036 respectively, in between the
robust standard errors (0.0012) and the cluster standard errors
(0.0269), and substantially different from both. The same holds
for the FE estimator. The cluster standard error is 0.0276, quite
different from the robust standard errors, 0.0012. The CCV and
TSCB standard errors are 0.0014, in between robust and cluster
butmuchclosertorobust.
II. AFRAMEWORKFORCLUSTERING
Inthissection,wedescribehowtoapplytheframeworkpro-
posedinthisarticleinanillustrativesetting.Therearemultiple
components to our setup that are not explicitly modeled in the
usual analysis of the variance of econometric estimators. In gen-
eral,quantifyingtheuncertaintyofparameterestimatesrequires
describing the population and articulating the assumptions that
specify how the sample was generated from that population.
In our framework, there are three distinct sources of sampling
variation that lead to variation in the estimates. First, there is
variation across samples in which units are observed in each
cluster.Second,thereispotentiallyvariationinwhichclustersare
observed. Third, there is variation in the treatment assignment
across units. Whereas the standard framework for clustering
Downloaded
from
https://academic.oup.com/qje/article/138/1/1/6750017
by
Universidad
de
Chile
user
on
02
July
2026

WHENSHOULDYOUCLUSTERSTANDARDERRORS? 9
focuses solely on the first two (sampling) sources of uncertainty,
our proposed framework allows for all three. How much these
threecomponentsmatterforthevarianceoftheleast-squaresand
fixed-effects estimators of the average treatment effect depends
on (i) the sampling process, (ii) the assignment process, and
(iii) the heterogeneity in the treatment effects across clusters.
To facilitate the calculation of asymptotic approximations in a
range of relevant settings for empirical practice, it is convenient
to formally consider a sequence of populations where we can
separately control the fraction of units in the population that is
sampled and the fraction of clusters in the population that is
sampled,aswellastheassignmentmechanism.
II.A. ASequenceofPopulations
We have a sequence of populations indexed by k. The kth
populationhasn units,indexedbyi=1,...,n .Thepopulation
k k
is partitioned into m clusters. Let m ∈ {1, ..., m } denote the
k k,i k
clustertowhichunitiofpopulationkbelongs.Thenumberofunits
in cluster m of population k is n (cid:2) 1. For each unit, i, there
k,m
are two potential outcomes, y (1) and y (0), corresponding to
k,i k,i
treatmentandnotreatment.Thusthepopulationischaracterized
by the set of triples (m , y (0), y (1)), for units 1, ..., n and
k,i k,i k,i k
clusters1,...,m .Theobjectofinterestisthepopulationaverage
k
treatmenteffect,
1
(cid:2)nk (cid:3) (cid:4)
τ k = y k,i (1)−y k,i (0) .
n
k i=1
Thepopulationaveragetreatmenteffectbyclusteris
1
(cid:2)nk
τ
k,m
= 1{m
k,i
=m}(y
k,i
(1)−y
k,i
(0)).
n k,m
i=1
Therefore,
τ =
(cid:2)mk
n k,mτ . k k,m
n
m=1 k
Weassumethatpotentialoutcomes,y (1)andy (0),arebounded
k,i k,i
inabsolutevalue,uniformlyforall(k,i).
Foreachunitinthepopulation,wedefinethestochastictreat-
ment indicator, W ∈ {0, 1}. The realized outcome for unit i in
k,i
Downloaded
from
https://academic.oup.com/qje/article/138/1/1/6750017
by
Universidad
de
Chile
user
on
02
July
2026

10 THEQUARTERLYJOURNALOFECONOMICS
population k is Y = y (W ). For a random sample of the pop-
k,i k,i k,i
ulation, we observe the triple (Y , W , m ). Inclusion in the
k,i k,i k,i
sample is represented by the random variable R , which takes
k,i
value one if unit i belongs to the sample, and zero if not. Next,
we describe the two components of the stochastic nature of the
sample: the sampling process that determines the values of R ,
k,i
andtheassignmentprocessthatdeterminesthevaluesofW .
k,i
II.B. TheSamplingProcess
The sampling process that determines the values of R is
k,i
independent of the potential outcomes and the assignments. It
consists of two stages. First, clusters are sampled with cluster
sampling probability q ∈ (0, 1]. Second, units are sampled from
k
thesubpopulationconsistingofallthesampledclusters,withunit
sampling probability equal to p ∈ (0, 1]. Both q and p may be
k k k
equaltooneorclosetozero.Ifq =1,wesampleallclusters.Ifp =
k k
1,wesampleallunitsfromthesampledclusters.Ifq =p =1,all
k k
unitsinthepopulationaresampled.Thestandardframeworkfor
analyzingclusteringfocusesonthespecialcasewhereq →0,so
k
onlyasmallfractionoftheclustersinthepopulationaresampled.
Thecaseq =1andp →0correspondstotakingarelativelysmall
k k
random sampleofunitsfromthepopulation.Although thisisan
important special case, there are also many applications where
thesampledclustersmakeupalargefractionoftheoverallsetof
clusters. We refer to the case of q = 1 as random sampling and
k
tothecaseofq <1asclusteredsampling.
k
II.C. TheAssignmentProcess
The assignment process that determines the values of W
k,i
also consists of two stages. In the first stage of the assignment
process, for cluster m in population k, an assignment probability
A ∈ [0, 1] is drawn randomly from a distribution with mean
k,m
μ , bounded away from zero and one uniformly in k, and vari- k
anceσ2,independentlyforeachcluster.Thevarianceσ2 iskey.If
k k
σ2 is zero, then A is the same for all m, and W is randomly
k k,m k,i
assigned across clusters. We refer to this case as random assign-
ment.Forpositivevaluesofσ2assignmentprobabilitiesdependon
k
cluster.Because A2 k,m (cid:3) A k,m ,itfollowsthatσ k 2isboundedaboveby
μ (1−μ )andthattheboundisattainedwhenA canonlytake
k k k,m
the values zero or one, so all units in a cluster have the same
valuesforthetreatment.Weusethetermclusteredassignmentto
refer to the case σ2 =μ (1−μ ), when there is no within-cluster
k k k
Downloaded
from
https://academic.oup.com/qje/article/138/1/1/6750017
by
Universidad
de
Chile
user
on
02
July
2026

WHENSHOULDYOUCLUSTERSTANDARDERRORS? 11
variationinW .Weusethetermpartiallyclusteredassignment
k,i
to refer to the case 0<σ2 <μ (1−μ ), where assignment de-
k k k
pendsonclusterbutnotallunitsinthesameclusternecessarily
have the same value of W . In the second stage of the assign-
k,i
mentprocess,eachunitinclustermisassignedtothetreatment
independently,withcluster-specificprobabilityA .
k,m
III. THELEAST-SQUARESESTIMATORANDITSVARIANCE
Let
(cid:2)nk (cid:2)nk
N k,1 = R k,i W k,i and N k,0 = R k,i (1−W k,i )
i=1 i=1
be the number of treated and untreated units in the sample, re-
spectively; these are random variables. The total sample size is
N =N +N .
k k,1 k,0
We first analyze the OLS estimator of a regression of the
outcome Y on an intercept and the treatment indicator W .
k,i k,i
TheOLSestimator(modifiedsoitiswell-definedevenwhenN
k,1
=0orN =0)isequaltothedifferenceinmeans:
k,0
1
(cid:2)nk
1
(cid:2)nk
(1) (cid:5)τ k = N k,1 ∨1
i=1
R k,i W k,i Y k,i − N k,0 ∨1
i=1
R k,i (1−W k,i )Y k,i ,
where N ∨ 1 and N ∨ 1 are the maxima of N and 1 and of
k,1 k,0 k,1
N and1,respectively.
k,0
We make the following assumptions about the sam-
pling process and the cluster sizes: (i) m q → ∞, (ii)
k k
liminf k→∞ p k min m n k,m >0, and (iii) limsup k→∞ m m a in x m m n n k k , , m m <∞.
Thefirstassumptionimpliesthattheexpectednumberofsampled
clustersgoestoinfinityaskincreases.Thesecondassumptionim-
pliesthattheaveragenumberofobservationssampledpercluster,
conditionalontheclusterbeingsampled,doesnotgotozero.The
third assumption restricts the imbalance between the number of
units across clusters. Notice that assumptions (i) and (ii) imply
n p q →∞,sothesamplesizebecomeslargerinexpectationas
k k k
kincreases.
III.A. Large-kDistributionoftheLeast-SquaresEstimator
Our first m(cid:6)ain result derives the large-k distribution of
(cid:5)τ k . Let α k = n 1 k i n = k 1 y k,i (0), u k,i (1) = y k,i (1) − (α k + τ k ), and
Downloaded
from
https://academic.oup.com/qje/article/138/1/1/6750017
by
Universidad
de
Chile
user
on
02
July
2026

12 THEQUARTERLYJOURNALOFECONOMICS
u (0) = y (0) − α . Under additional regularity conditions in
k,i k,i k
theOnlineAppendix,
√
N ((cid:5)τ −τ )
k√k k −→d N(0,1),
v
k
where
(cid:7) (cid:8)
v = 1 (cid:2)nk u2 k,i (1) + u2 k,i (0)
k n μ 1−μ
k i=1 k k
−p k n 1 (cid:2)nk (cid:3) u k,i (1)−u k,i (0) (cid:4) 2 − p k σ k 2 n 1 (cid:2)nk (cid:7) u k μ ,i (1) + 1 u k − ,i ( μ 0) (cid:8) 2
k i=1 k i=1 k k
1
(cid:2)mk (cid:7) (cid:2)nk (cid:3) (cid:4)(cid:8) 2
+p k (1−q k ) 1{m k,i =m} u k,i (1)−u k,i (0)
n
k m=1 i=1
(cid:7) (cid:7) (cid:8)(cid:8)
+p
k
σ
k
2
n
1
(cid:2)mk (cid:2)nk
1{m
k,i
=m} u k
μ
,i (1) +
1
u k
−
,i (
μ
0)
2
.
k m=1 i=1 k k
(2)
Theexpressionforthevariancev hasmultipletermsthatmake
k
itsinterpretationchallenging.Wefirstinterpretv insomespecial
k
casestohighlighttheimplicationsofclusteredsamplingandclus-
tered assignment. In Section III.C, we compare v to the large-k
k
formoftherobustandclustervarianceestimators.
Forthecaseofrandomsampling(q =1)andrandomassign-
k
ment(σ2 =0),thevariancesimplifiesto
k
n 1 (cid:2)nk (cid:7) u2 k μ ,i (1) + 1 u2 k − ,i ( μ 0) (cid:8) − p k n 1 (cid:2)nk (cid:3) u k,i (1)−u k,i (0) (cid:4) 2 .
k i=1 k k k i=1
As we show in Section III.B, the first term in this variance is
estimatedbytherobustvarianceestimator.Thesecondtermisa
finite-samplecorrectionthatisfamiliarfromtheliteratureonran-
domizedexperiments(e.g.,Neyman1923/1990;ImbensandRubin
2015;Abadieetal.2020).Thisfinite-samplecorrectionvanishesif
thereiseithernoheterogeneityinthetreatmenteffects(sou (1)
k,i
− u (0) = y (1) − y (0) − τ = 0), or if the sample is a small
k,i k,i k,i k
fractionofthepopulation(p ≈0).
k
Downloaded
from
https://academic.oup.com/qje/article/138/1/1/6750017
by
Universidad
de
Chile user
on
02
July
2026

WHENSHOULDYOUCLUSTERSTANDARDERRORS? 13
Addingclusteredsampling,q <1,increasesthevarianceby
k
(cid:9) (cid:10)
1
(cid:2)mk (cid:2)nk (cid:3) (cid:4) 2
p k (1−q k ) 1{m k,i =m} u k,i (1)−u k,i (0) ,
n
k m=1 i=1
whichisthesameas
1
(cid:2)mk
p k (1−q k ) n n2 k,m (τ k,m −τ k )2.
k m=1
This term vanishes if there is no heterogeneity in the average
treatmenteffectacrossclusters.Althoughthesampleisinforma-
tiveaboutheterogeneityinclusteraveragetreatmenteffects,itis
notinformativeaboutthevalueofq .Informationabouttheneed
k
toadjustforclusteredsampling(q <1)mustcomefromoutside
k
thesample.
Clustered assignment, σ2 >0, adds two terms to the vari-
k
ance,
(cid:7) (cid:8)
−p σ2 1 (cid:2)nk u k,i (1) + u k,i (0) 2
k kn μ 1−μ
k i=1 k k
(cid:9) (cid:7) (cid:8)(cid:10)
+p
k
σ
k
2
n
1
(cid:2)mk (cid:2)nk
1{m
k,i
=m} u k
μ
,i (1) +
1
u k
−
,i (
μ
0)
2
.
k m=1 i=1 k k
As we explain in more detail in Section III.C, the sign of this ex-
pressiondependsontheamountofvariationinpotentialoutcomes
thatcanbeexplainedbytheclusters.Notethatincontrasttothe
lackofsampleinformationabouttheneedtoadjustforclustered
sampling,thesampleispotentiallyinformativeabouttheneedto
accountforclusteredassignment.
The five terms making up the asymptotic variance v can
k
be of different order. The first term is an average of bounded
termsandunderourassumptionswillbeoforderO(1).Thesecond
and third terms will be at most of the same order as the first
one. If p ≈ 0 so we can think of the sample as small relative to
k
the population of sampled clusters, the first term dominates the
secondandthirdterms.Ifclustersizesareboundedaskincreases,
thefourthandfifthtermsarealsoorderO(1).Ontheotherhand,
ifclustersizesincreasewithk,thesetermscanbeofhigherorder
and dominate the variance. Whether they do so or not depends
onthe(i)magnitudeofp ,(ii)presenceofclusteringinsampling,
k
Downloaded
from
https://academic.oup.com/qje/article/138/1/1/6750017
by
Universidad
de
Chile
user
on
02
July
2026

14 THEQUARTERLYJOURNALOFECONOMICS
(iii) presence of clustering in assignment, and (iv) heterogeneity
inpotentialoutcomes.
III.B. TheRobustandClusterRobustVarianceEstimators
LetU (cid:5) k,i =Y k,i −(cid:5)α k −(cid:5)τ k W k,i betheresidualsfromtheregres-
sionofY onaconstantandW .Here,(cid:5)α istheinterceptofthe
k,i k,i k
regressionand(cid:5)τ isthecoefficientonW (equaltotheexpression
k k,i
inequation(1)withprobabilityapproachingone). √
Therearetwocommonestimatorsofthevarianceof N ((cid:5)τ − k k
τ ). First, the conventional robust variance estimator (Eicker
k
1963;Huber1967;White1980):
(cid:11) (cid:12)
(3) V (cid:5) k robust = W 2 k (1− 1 W k )2 N 1 k (cid:2) i n = k 1 R k,i U (cid:5) k 2 ,i (W k,i −W k )2 ,
where
1
(cid:2)nk
W k = N ∨1 R k,i W k,i .
k i=1
Let
(cid:7) (cid:8)
vrobust = 1 (cid:2)nk u2 k,i (1) + u2 k,i (0) .
k n μ 1−μ
k i=1 k k
(cid:5) Underregularityconditions(seetheOnlineAppendix),Vrobustand
k
vrobust arecloseinthefollowingsense,
k
V (cid:5) robust vrobust
k
v
= k
v
+ Op (1),
k k
motivatingourfocusonthecomparisonofvrobustandv .Ingeneral
k k
thedifferencevrobust−v canbepositiveornegative,sotherobust
k k
varianceestimatorcanbeinvalidinlargesamples.
Thesecondcommonvarianceestimatoristheclustervariance
(LiangandZeger1986;Arellano1987),
V (cid:5)cluster = 1
k W 2 (1−W )2
⎧ k k ⎫
(cid:9) (cid:10)
(4) ×
⎨
⎩N 1
(cid:2)mk (cid:2)nk
1{m k,i =m}R k,i U (cid:5) k,i (W k,i −W k )
2⎬
⎭ .
k m=1 i=1
Downloaded
from
https://academic.oup.com/qje/article/138/1/1/6750017
by
Universidad
de
Chile
user
on
02
July
2026

WHENSHOULDYOUCLUSTERSTANDARDERRORS? 15
Define
vcluster = 1 (cid:2)nk (cid:3) u2 k,i (1) + u2 k,i (0) (cid:4)
k n μ 1−μ
k i=1 k k
1
(cid:2)nk (cid:3) (cid:4)
2
−p k u k,i (1)−u k,i (0)
n
k i=1
(cid:7) (cid:8)
−p σ2 1 (cid:2)nk u k,i (1) + u k,i (0) 2
k kn μ 1−μ
k i=1 k k
(cid:9) (cid:10)
1
(cid:2)mk (cid:2)nk (cid:3) (cid:4) 2
+p k 1{m k,i =m} u k,i (1)−u k,i (0)
n
k m=1 i=1
(cid:9) (cid:7) (cid:8)(cid:10)
+p
k
σ
k
2
n
1
(cid:2)mk (cid:2)nk
1{m
k,i
=m} u k
μ
,i (1) +
1
u k
−
,i (
μ
0)
2
.
k m=1 i=1 k k
Then, V (cid:5) cluster isclosetovcluster inthesensethat
k k
V (cid:5) cluster vcluster
k
v
= k
v
+
Op
(1).
k k
The difference vcluster−v is always nonnegative. Therefore, for
k k
large k, the cluster variance estimator can be conservative but
cannotunderestimatethevarianceof(cid:5)τ forlargek.
k
III.C. Discussion
Fromtheformulasforv ,vrobust,andvcluster,itfollowsthatif
k k k
p issmallenough,thenvrobustandvclusterareapproximatelyequal
k k k
to v . In this case, clustered sampling and clustered assignment
k
donotmattermuchbecausetheprobabilitythattwosampleunits
belongtothesameclusterissmall.
The difference vrobust−v depends on two terms. The first
k k
term,
(cid:19) (cid:20)
1
(cid:2)nk (cid:3) (cid:4)
2
(cid:2)mk
(5) p k
n
u k,i (1)−u k,i (0) −(1−q k ) n2 k,m (τ k,m −τ k )2 ,
k i=1 m=1
is equal to zero when treatment effects are constant (in which
case, u (1) − u (0) = 0 for i = 1, ..., n and τ − τ = 0 for
k,i k,i k k,m k
all m = 1, ..., m ). If all clusters are sampled, so q = 1, and
k k
Downloaded
from
https://academic.oup.com/qje/article/138/1/1/6750017
by
Universidad
de
Chile
user
on
02
July
2026

16 THEQUARTERLYJOURNALOFECONOMICS
treatment effects are heterogeneous, expression (5) is positive.
Whenonlyafractionoftheclustersaresampled,q <1,thesign
k
ofexpression(5)dependsontheextenttowhichheterogeneityin
treatment effects can be explained by the clusters. If there is no
variationinaveragetreatmenteffectsacrossclusters,expression
(5) is nonnegative. However, when clusters explain much of the
variationintreatmenteffects,expression(5)canbenegativeand
very large in magnitude because of the factor n2 . The second
k,m
termofvrobust−v isequalto k k
(cid:21) (cid:7) (cid:8)
p k σ k 2 m (cid:2)m = k 1 n n k, k m n k 1 ,m (cid:2) i n = k 1 1{m k,i =m} u k μ ,i ( k 1) + 1 u k − ,i ( μ 0) k 2
(cid:7) (cid:7) (cid:8)(cid:8) (cid:22)
(6) −n k,m n k 1 ,m (cid:2) i n = k 1 1{m k,i =m} u k μ ,i ( k 1) + 1 u k − ,i ( μ 0) k 2 .
Thistermisequaltozeroifthereisnoclusteredassignment,that
is, σ2 =0. If σ2 >0, the sign of expression (6) depends on how
k k
much of the heterogeneity in potential outcomes is explained by
the clusters. Expression (6) is close to zero when there is little
heterogeneityinpotentialoutcomes,sou (1)andu (0)areclose
k,i k,i
tozero.Ifthereisheterogeneityinpotentialoutcomesbutaverage
potentialoutcomesarenearlyconstantacrossclusters,expression
(6)ispositive.Whentheclustersexplainenoughheterogeneityin
potentialoutcomes,expression(6)canbenegativeandpotentially
verylargeinmagnitudebecauseofthefactorn multiplyingthe
k,m
secondtermofthesum.Thatis,therobustvarianceformulacan
severelyunderestimatethevarianceof(cid:5)τ .
k
Cluster standard errors are conservative in general, that is,
vcluster (cid:2)v .Inparticular,thedifferencevcluster−v is
k k k k
(cid:9) (cid:10)
1 (cid:2)mk (cid:2)nk (cid:3) (cid:4) 2
v k cluster−v k = p k q k n 1{m k,i =m} u k,i (1)−u k,i (0) , k m=1 i=1
whichcanberewrittenas
(cid:7) (cid:8) (cid:11) (cid:7) (cid:8) (cid:12)
(7) v k cluster−v k = p m k n k q k m 1 (cid:2)mk n k, n m m k 2 (τ k,m −τ k )2 .
k k m=1 k
Whentheexpectedfractionofclustersinthesample,q ,issmall,
k
or when the average treatment effect is nearly constant between
clusters,thenvcluster ≈v .Asidefromthesespecialcases,the pknk
k k mk
Downloaded
from
https://academic.oup.com/qje/article/138/1/1/6750017
by
Universidad
de
Chile
user
on
02
July
2026

WHENSHOULDYOUCLUSTERSTANDARDERRORS? 17
factor in equation (7) indicates that cluster standard errors can
beextremelyconservativeingeneral.
IV. TWONEWVARIANCEESTIMATORS
Estimation of the variance of (cid:5)τ is challenging because the
k
different terms in v can be of different orders of magnitude.
k
In this section, we propose two estimators of the variance of
(cid:5)τ that allow us to correct the bias of the cluster variance
k
estimator, one analytic, and one based on resampling. As the
expression for the bias of the cluster variance in equation (7)
shows,theclustervarianceisheavilybiasedifthefractionofthe
sampledclustersislargeandthereissubstantialvariationinthe
cluster-specifictreatmenteffects.Althoughtheproposedanalytic
variance estimator is defined irrespective of the value of σ2, for
k
the correction to be effective we need to be able to estimate the
cluster-specific treatment effects, and thus we need σ2 to be less
k
thanitsmaximumvalueofμ (1−μ )toensurethereisvariation
k k
inthetreatmentassignmentwithinclusters.Oneoftheproposed
(cid:5)
variance estimators is based on a correction to Vcluster, and the
k
other is based on resampling methods. An alternative would be
to directly estimate the bias term in equation (7) and subtract
that from the cluster variance. A challenge with this approach
is that the estimation error for the adjustment term is large
(often leading to negative variance estimates) because the order
ofmagnitudeofthecorrectionisitselflarge.Wedonotreportfor-
mal results for the variance estimators in the current paper. We
demonstratetheirperformanceinthesimulationsinSectionVI.
If q is close to zero, the proposed variance estimators are
k
closetoV (cid:5) cluster,whichhaslittlebiasinthatcase.Ifσ2 =μ (1−μ )
k k k k
(that is, when W is constant within clusters), the proposed re-
k,i
sampling variance estimator is not defined. To be effective, both
varianceestimatorsrelyonestimatingthevariationintreatment
effectsacrossclustersandthereforerequireasubstantialnumber
ofbothtreatedandcontrolobservationspercluster.Theproposed
(cid:5)
varianceestimatorsleadtosubstantialimprovementsoverVcluster
k
(cid:5)
in cases where Vcluster has a large upward bias. The downside of
k
theproposedvarianceestimatorsisthattheycanbeconservative
when there is no need to cluster because there is no heterogene-
ity in treatment effects or when there are too few treated and
control observations per cluster to estimate the heterogeneity in
thetreatmenteffectsprecisely.
Downloaded
from
https://academic.oup.com/qje/article/138/1/1/6750017
by
Universidad
de
Chile
user
on
02
July
2026

18 THEQUARTERLYJOURNALOFECONOMICS
We first consider the case with q = 1 so we have random
k
sampling. Then, we consider the case with clustered sampling
q < 1. In Section IV.C we propose a bootstrap procedure for es-
k
timatingthevariance.Theproposedvarianceestimatorsperform
verywellinthesimulationstudyofSectionVI.Thederivationof
theirformalpropertiesisleftforfuturework.
IV.A. TheCasewithAllClustersObserved
Firstwefocusonthecasewithq =1(allclustersobserved) k
butallowingforgeneralp .LetU =W u (1)+(1−W )u (0).
k k,i k,i k,i k,i k,i
Thefirststepistoapproximatethenormalizederroroftheleast-
squares estimator(cid:5)τ by a normalized sample average over clus-
k
ters,
√
N ((cid:5)τ −τ ) 1 (cid:2)mk
(8) k√ v k k = √ n p v μ (1−μ ) C k,m + Op (1),
k k k k k k m=1
wheretheterms
(cid:2)nk
C k,m = 1{m k,i =m}R k,i (W k,i −μ k )U k,i
i=1
are independent across clusters. In the Online Appendix, we
show
(cid:7) (cid:8)
V
(cid:5)
cluster 1 1
2(cid:2)mk
(9) k v = n p v μ (1−μ ) C k 2 ,m + Op (1).
k k k k k k m=1
TheexpectationofC is
m,k
E[C k,m ]=n k,m p k μ k (1−μ k )(τ k,m −τ k ),
withsumoverclusters
(cid:2)mk (cid:2)mk
(10) E[C k,m ]= p k μ k (1−μ k ) n k,m (τ k,m −τ k )=0.
m=1 m=1
That is, although the sum of the expectations of C over clus-
k,m
ters is zero, these expectations are not equal to zero in general
for each cluster separately. Because var(C k,m )(cid:3) E[C k 2 ,m ], the first
term on the right-hand side of equation (9) is conservative in
√
expectation relative to the variance of Nk√((cid:5)τ k −τ k), which explains
v
(cid:5) k
theconservativenessof Vcluster.
k
Downloaded
from
https://academic.oup.com/qje/article/138/1/1/6750017
by
Universidad
de
Chile
user
on
02
July
2026

WHENSHOULDYOUCLUSTERSTANDARDERRORS? 19
Because of equation (10), we can replace the terms C in
k,m
equation(8)byC −E[C ]=C +C ,where
k,m k,m k,m,1 k,m,2
(cid:2)nk
C k,m,1 = 1{m k,i =m}(R k,i − p k )(τ k,m −τ k )μ k (1−μ k ),
i=1
and
(cid:2)nk (cid:3) (cid:4)
C k,m,2 = 1{m k,i =m}R k,i (W k,i −μ k )U k,i −(τ k,m −τ k )μ k (1−μ k ) .
i=1
Therefore,
√ (cid:9) (cid:10)
N ((cid:5)τ −τ ) 1 (cid:2)mk (cid:2)mk
k√ v k k = √ n p v μ (1−μ ) C k,m,1 + C k,m,2 + Op (1).
k k k k k k m=1 m=1
(11)
ItcanbeshownthatC andC havemeansequaltozeroand
k,m,1 k,m,2
are uncorrelated. In addition, C and C are uncorrelated
k,(cid:6)m,1 k,m,2
acrossclusters.Thevarianceof √ m m k =1 Ck,m,1 is
nkpk μ k(1−μ k)
(1− p k )
(cid:2)mk
n k,m (τ k,m −τ k )2.
n
m=1 k
Let(cid:5)τ k,m bethedifference between thesampleaverage oftheout-
comefortreatedandnon(cid:6)treatedunitsinclusterm.Adirectesti-
matorofthevarianceof m m k =1 C k,m,2 is
(12)(cid:9) (cid:10)
(cid:2)mk (cid:2)nk (cid:3) (cid:4) 2
1{m k,i =m}R k,i (W k,i −W k )U (cid:5) k,i −((cid:5)τ k,m −(cid:5)τ k )W k (1−W k ) ,
m=1 i=1
In practice, the estimator in expression (12) is biased from the
correlationsbetweentheestimationerrorsofitscomponents.We
applysamplesplittingtoaddressthisbias.Wefirstsplitthesam-
plerandomlyintotwosubsamples.LetZ ∈{0,1}betheindicator
k,i
thatunitibelongstothesecondsubsample,andletZ bethemean
k
ofZ .UsingthesubsamplewithZ =0,weobtainestimates(cid:5)τ∗ ,
k,i k,i k,m
(cid:5)α∗,and(cid:5)τ∗ ofτ ,α ,andτ ,respectively.Next,forobservations
k k k,m k k
withZ k,i =1,wecalculatetheresidualsU (cid:5) k ∗ ,i =Y k,i −(cid:5)α k ∗−(cid:5)τ k ∗W k,i .
Finally, we estimate the normalized variance for the case with
Downloaded
from
https://academic.oup.com/qje/article/138/1/1/6750017
by
Universidad
de
Chile
user
on
02
July
2026

20
THEQUARTERLYJOURNALOFECONOMICS
q =1as
k
|         |     |     |     | (cid:21)   | (cid:7)     |     |     |     |
| ------- | --- | --- | --- | ---------- | ----------- | --- | --- | --- |
|         |     |     |     | (cid:2)m k | (cid:2) n k |     |     |     |
| (cid:5) |     |     | 1   |            | 1           |     |     |     |
V CCV(1)= 1{m k,i =m}R k,i Z k,i Downloaded from https://academic.oup.com/qje/article/138/1/1/6750017 by Universidad de Chile user on 02 July 2026
| k   |     | 2       |       |                      | 2             |      |                |     |
| --- | --- | ------- | ----- | -------------------- | ------------- | ---- | -------------- | --- |
|     | N   | W (1    | −W )2 |                      | Z             |      |                |     |
|     |     | k k     | k     | m = 1                | k i = 1       |      |                |     |
|     |     | (cid:3) |       |                      |               |      | (cid:4)(cid:4) |     |
|     | ×   |         | −W    | (cid:5) ∗ −((cid:5)τ | ∗ −(cid:5)τ ∗ | (1−W |                | 2   |
|     |     | (W k,i  | )U    |                      | )W            |      | )              |     |
|     |     |         | k     | k ,i                 | k ,m k        | k    | k              |     |
(cid:3)
|     |     | 1−  | (cid:2)nk |          |           |        |       |           |
| --- | --- | --- | --------- | -------- | --------- | ------ | ----- | --------- |
|     |     | Z   | k         |          |           |        |       | (cid:5) ∗ |
|     | −   |     | 1{m       | k,i =m}R | k,i Z k,i | (W k,i | −W )U |           |
|     |     | 2   |           |          |           |        | k     | k ,i      |
Z
|     |     | k   | i=1 |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
(cid:22)
(cid:4)
2
|     | −((cid:5)τ∗ | −(cid:5)τ∗ | )W  | (1−W | )   |     |     |     |
| --- | ----------- | ---------- | --- | ---- | --- | --- | --- | --- |
|     |             | k,m        | k   | k    | k   |     |     |     |
(cid:2)mk
N k,m
| (13) | +(1− | p   | )   | ((cid:5)τ | −(cid:5)τ )2, |     |     |     |
| ---- | ---- | --- | --- | --------- | ------------- | --- | --- | --- |
|      |      |     | k   | k,m       | k             |     |     |     |
N k
m=1
| whereN k,m | isthesizeofthesampleinclusterm.Forclusterswith |     |     |     |     |     |     |     |
| ---------- | ---------------------------------------------- | --- | --- | --- | --- | --- | --- | --- |
novariationinthetreatmentvariable,wereplace(cid:5)τ inequation
k,m
(13)with(cid:5)τ
k .Forclusterswithnovariationinthetreatmentvari-
replace(cid:5)τ∗
| able for a | particular | subsample, |     | we  |     | in  | equation | (13) |
| ---------- | ---------- | ---------- | --- | --- | --- | --- | -------- | ---- |
k,m
with(cid:5)τ∗. We derive the form of the CCV estimator in the Online
k
(cid:5)
Appendix. To improve the precision of VCCV(1), we reestimate it
k
multiple times with new sample splits (new values for Z ) and
k,i
then average the corresponding variance estimators. In our sim-
ulationsinSectionVI,wereestimatethevarianceestimatorfour
times,andusesamplesplitswithinexpectationanequalnumber
| ofunitsineachsubsample,so |     |     |     | E[Z ]= | 1.  |     |     |     |
| ------------------------- | --- | --- | --- | ------ | --- | --- | --- | --- |
k 2
IV.B. TheCaseWhenNotAllClustersAreSampled
| To motivate           |     | the               | modification |     | of the | variance | estimator |     |
| --------------------- | --- | ----------------- | ------------ | --- | ------ | -------- | --------- | --- |
| (cid:5) CCV(1)fortheq |     | <1case,noticethat |              |     |        |          |           |     |
| V                     |     | k                 |              |     |        |          |           |     |
k
|     |     |            |     | (cid:3) |                | (cid:4) |     |     |
| --- | --- | ---------- | --- | ------- | -------------- | ------- | --- | --- |
|     | v   | )−vcluster | =q  | ×       | v (1)−vcluster |         | ,   |     |
|     | k   | (q k       |     | k       | k              |         |     |     |
|     |     |            | k   |         | k              |         |     |     |
where v (q ) denotes the value of the true variance v evaluated
| k   | k   |     |     |     |     |     | k   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
at q k . That is, the variance for the general q k case is a con-
vex combination of the true variance at q = 1 and the cluster
k
variance,
|     | v   | )=q  | ×v  | (1)+(1−q | )×vcluster. |     |     |     |
| --- | --- | ---- | --- | -------- | ----------- | --- | --- | --- |
|     | k   | (q k | k k |          | k           |     |     |     |
k

WHENSHOULDYOUCLUSTERSTANDARDERRORS? 21
Let(cid:5)q betheratiobetweenthenumberofsampledclustersandthe
k
totalnumberofclustersinthepopulation.Theproposedvariance
(cid:5) (cid:5) (cid:5)
estimator, VCCV, is a convex combination of VCCV(1) and Vcluster
k k k
withweights(cid:5)q and1−(cid:5)q ,
k k
(14) V (cid:5)CCV =(cid:5)q ×V (cid:5)CCV(1)+(1−(cid:5)q )×V (cid:5)cluster.
k k k k k
Computing(cid:5)q requiresknowledgeofm ,thetotalnumberofclus-
k k
tersinthepopulation.
IV.C. ABootstrapVarianceEstimator
Intheprevioussections,wehavediscussedananalyticvari-
anceestimator.Herewesuggestaresampling-basedvariancees-
timator,initiallyforthecasewithq =1.Likethecausalbootstrap
k
in Imbens and Menzel (2021), the proposed bootstrap procedure
takesintoaccountthecausalnatureoftheestimandandcreates
bootstrap samples where units (in this case clusters) have dif-
ferent assignments and assignment probabilities than they have
in the original sample. It differs from earlier bootstrap variance
estimators for clustered settings (e.g., Cameron and Miller 2015;
Menzel2021)inthatitallowsforthepossibilitythatalargefrac-
tionofclustersareobserved.
The specific resampling procedure, which we call the two-
stageclusterbootstrap(TSCB),consistsoftwostages.Foreachof
the clusters, let N k,m be the cluster-level sample size and W k,m =
Nk,m,1 thecluster-levelfractionoftreatedunits.Inthefirststage
Nk,m ∨1
b
of the bootstrap procedure, for each cluster we draw W with
k,m
replacement from the empirical distribution of the cluster-level
fractionsoftreatedunits,thatis,withprobability 1 fromtheset
mk
{W k,1 ,...,W k,mk }. In the second stage, we draw N k,m W k b ,m units
with replacement from the set of treated units in cluster m and
N k,m (1−W k b ,m ) units with replacement from the set of untreated
units in cluster m. For the TSCB variance estimator to be well-
defined,weneedallthe W k,m tobestrictlybetweenzeroandone,
because it is not possible to draw untreated units from clusters
withW k,m =1ortreatedunitsfromclusterswithW k,m =0.Wedo
this for all clusters to create the bootstrap sample and calculate
the bootstrap standard errors as the standard deviation of the
treatmenteffectestimatesacrossbootstrapiterations.
Next consider the case with q < 1. We need to take into
k
account the fact that we see a fraction of the clusters in the
Downloaded
from
https://academic.oup.com/qje/article/138/1/1/6750017
by
Universidad
de
Chile
user
on
02
July
2026

22
THEQUARTERLYJOURNALOFECONOMICS
| population.     | We  | follow | the approach |         | proposed | in           | Chao | and Lo |
| --------------- | --- | ------ | ------------ | ------- | -------- | ------------ | ---- | ------ |
|                 |     | = 1,   |              |         |          |              |      |        |
| (1985). Suppose |     | q k    | so we        | observe | half     | the clusters |      | in the |
2
| population. | The | bootstrap | procedure |     | first | creates | a   | pseudo |
| ----------- | --- | --------- | --------- | --- | ----- | ------- | --- | ------ |
population consisting of the original population of clusters, plus Downloaded from https://academic.oup.com/qje/article/138/1/1/6750017 by Universidad de Chile user on 02 July 2026
one additional replica of each cluster. Then, to get a bootstrap
| sample, | we sample | randomly, |     | without | replacement, |     | from | the |
| ------- | --------- | --------- | --- | ------- | ------------ | --- | ---- | --- |
clusters in this pseudo population. Given the clusters in the
bootstrap sample, we proceed as before and ultimately calculate
| the bootstrap |     | variance | as the | variance | of  | the estimator |     | over |
| ------------- | --- | -------- | ------ | -------- | --- | ------------- | --- | ---- |
the bootstrap samples. Chao and Lo (1985) provide details and
| extensionsforthecasewhere |     |     | 1   | isnotaninteger. |     |     |     |     |
| ------------------------- | --- | --- | --- | --------------- | --- | --- | --- | --- |
qk
ThealgorithmfortheTSCBissummarizedhere.
Algorithm1.Two-StageClusterBootstrap
Input:
| Sample(Y | k,i | ,W k,i ,m | k,i ) |     |     |     |     |     |
| -------- | --- | --------- | ----- | --- | --- | --- | --- | --- |
Fractionsampledclustersq
k
NumberofbootstrapreplicationsB
Stage1:
| 1a: | Create | pseudo | population | by  | replicating | each | cluster | 1   |
| --- | ------ | ------ | ---------- | --- | ----------- | ---- | ------- | --- |
qk
times
| 1b:                   | For each | cluster | in the | pseudo | population, |     | calculate | the |
| --------------------- | -------- | ------- | ------ | ------ | ----------- | --- | --------- | --- |
| assignmentprobability |          |         | W      |        |             |     |           |     |
k,m
1c:Createabootstrapsampleofclustersbyrandomlydrawing
| clusters                          | from | the pseudo |     | population | from | Stage | 1a, | where |
| --------------------------------- | ---- | ---------- | --- | ---------- | ---- | ----- | --- | ----- |
| clustermissampledwithprobabilityq |      |            |     |            | k    |       |     |       |
1d:Foreachsampledcluster,drawanassignmentprobability
| A   | from | the empirical |     | distribution |     | of the | W   | from |
| --- | ---- | ------------- | --- | ------------ | --- | ------ | --- | ---- |
| k,m |      |               |     |              |     |        | k,m |      |
Stage1b
Stage2:
| 2a: | Randomly | draw | from the | set | of treated | units | in  | cluster |
| --- | -------- | ---- | -------- | --- | ---------- | ----- | --- | ------- |
m, (cid:10)N A (cid:11) units with replacement, where (cid:10)N k,m A k,m (cid:11)
k,m k,m
| meansthelargestintegersmallerthanorequalto |          |                               |      |         |            |       | N   | A       |
| ------------------------------------------ | -------- | ----------------------------- | ---- | ------- | ---------- | ----- | --- | ------- |
|                                            |          |                               |      |         |            |       |     | k,m k,m |
| 2b:                                        | Randomly | draw                          | from | the set | of control | units | in  | cluster |
| m,(cid:10)N                                | (1−A     | )(cid:11)unitswithreplacement |      |         |            |       |     |         |
k,m k,m
Calculations:
| For   | the units  | in  | the bootstrap |        | sample  | constructed |               | in  |
| ----- | ---------- | --- | ------------- | ------ | ------- | ----------- | ------------- | --- |
| Stage | 2, collect | the | values        | for (Y | , W ,   | m )         | and calculate |     |
|       |            |     |               |        | k,i k,i | k,i         |               |     |
theleast-squaresorfixed-effectestimator
| Calculate    |     | the standard | deviation |     | of the     | least-squares |      | or    |
| ------------ | --- | ------------ | --------- | --- | ---------- | ------------- | ---- | ----- |
| fixed-effect |     | estimator    | (defined  |     | in Section | V)            | over | the B |
bootstrapsamples

WHENSHOULDYOUCLUSTERSTANDARDERRORS? 23
V. THEFIXED-EFFECTSESTIMATOR
In this section, we report results for the fixed-effect estima-
tor often used in empirical research in economics. While Arel-
lano(1987),Bertrand,Duflo,andMullainathan(2004),Cameron
andMiller(2015),andMacKinnon,ØrregaardNielsen,andWebb
(forthcoming)havepointedoutthatclusteradjustmentsmaystill
benecessaryinfixed-effectsregressions,aviewofclusteringbased
on models with cluster-specific variance components creates am-
biguity in the role of clustered standard errors for estimators
with cluster fixed effects, which are specifically intended to ab-
sorbcluster-levelvariation.
Wefirstcharacterizethefixed-effectestimatorandderiveits
large-k distribution. Then, we discuss the properties of the two
conventional variance estimators, the robust and cluster robust
varianceestimators.Asintheleast-squarescase,wefindthatthe
robuststandarderrorsmaybetoosmallandtheclusterstandard
errors may be unnecessarily large, especially in cases when the
numberofobservationsperclusterislarge.WeproposeCCVand
TSCB variance estimators. The CCV estimator for fixed effects
hasadifferentformthantheoneforleastsquaresinSectionIV.
The fixed-effects estimator is based on a regression of the
outcome on the treatment indicator and indicators for each of
the clusters in the sample. It can be written as the least-squares
estimate for a regression of the outcome on the treatment, with
bothvariablesmeasuredindeviationfromclustermeans,
(cid:6) (cid:6)
(15) (cid:5)τfixed = (cid:6) m m k =1(cid:6)i n = k 1 1{m k,i =m}R k,i Y k,i (W k,i −W k,m ) .
k m m k =1 i n = k 1 1{m k,i =m}R k,i W k,i (W k,i −W k,m )
Like in Section III, we assume that potential outcomes are
bounded, m q → ∞, and limsup maxmnk,m <∞. In addition,
weassume( k i) k (cid:23)mkqk (cid:24) →0,and(ii)th k e → s ∞ up m p in o m r n t k s ,m oftheclusterprob-
pknk
mk
abilities,A ,areboundedawayfromzeroandone(uniformlyin k,m
kandm).Assumption(i)restrictsthefocusofouranalysisinthis
sectiontosettingswheretheexpectednumberofsampledclusters
issmallrelativetotheexpectednumberofsampledobservations
persampledcluster.Togetherwiththepreviousassumptions,as-
sumption(i)implies pknk →∞,n p q →∞,andp min n →
mk k k k k m k,m
∞.Thislastresult,alongwithassumption(ii),ensuresthat(cid:5)τfixed
k
inequation(15)iswell-definedwithprobabilityapproachingone.
Downloaded
from
https://academic.oup.com/qje/article/138/1/1/6750017
by
Universidad
de
Chile
user
on
02
July
2026

24 THEQUARTERLYJOURNALOFECONOMICS
(cid:6)
Let α k,m = nk 1 ,m i n = k 1 1{m k,i =m}y k,i (0). For an observation, i,
with m = m, we define the within-cluster residuals e (0) =
k,i k,i
y (0)−α ande (1)=y (1)−τ −α .Let
k,i k,m k,i k,i k,m k,m
f
(16) v˜ = (cid:3) k (cid:4) ,
k 2
μ (1−μ )−σ2
k k k
where
(cid:25) (cid:26)
1
(cid:2)nk (cid:25) (cid:26)
1
(cid:2)nk
f k =E A k,m (1− A k,m )2 n e k 2 ,i (1)+E A2 k,m (1− A k,m ) n e k 2 ,i (0)
k i=1 k i=1
(cid:25) (cid:26)
1
(cid:2)nk
− p k E A2 k,m (1− A k,m )2
n
(e k,i (1)−e k,i (0))2
k i=1
(cid:3) (cid:25) (cid:26)
+ E[A k,m (1− A k,m )]−(5+ p k )E A2 k,m (1− A k,m )2
+ 2q k (E[A k,m (1− A k,m )])2
(cid:4)(cid:2)mk
n k,m (τ k,m −τ k )2
n
m=1 k
(cid:3)
+ p k E[A2 k,m (1− A k,m )2]
(cid:4)(cid:2)mk
n2
− p k q k (E[A k,m (1− A k,m )])2 k,m(τ k,m −τ k )2.
n
m=1 k
Underadditionalregularityconditions,whicharedescribedinthe
Online Appendix, we obtain the large-k distribution of the fixed-
effectsestimator,
√
N ((cid:5)τfixed−τ )
(17) k √k k −→d N(0,1).
v˜
k
Let U (cid:27) k,i =Y (cid:27) k,i −(cid:5)τ k fixedW (cid:27) k,i , where Y (cid:27) k,i =Y k,i −Y k,mk,i , W (cid:27) k,i =
√ (W k,i −W k,mk,i ). The robust estimator of the variance of
N ((cid:5)τfixed−τ )is
k k k
(cid:6)
(18) V (cid:27)robust = (cid:3)N 1 k i n = k 1 R k,i W (cid:27) k 2 ,i U (cid:27) (cid:4) k 2 ,i.
k N 1 k (cid:6) i n = k 1 R k,i W (cid:27) k 2 ,i 2
Downloaded
from
https://academic.oup.com/qje/article/138/1/1/6750017
by
Universidad
de
Chile
user
on
02 July
2026

25
WHENSHOULDYOUCLUSTERSTANDARDERRORS?
Nowlet
frobust
Downloaded from https://academic.oup.com/qje/article/138/1/1/6750017 by Universidad de Chile user on 02 July 2026
|     |     | v˜robust | =   | (cid:23) | k    | (cid:24) , |     |     |
| --- | --- | -------- | --- | -------- | ---- | ---------- | --- | --- |
|     |     | k        |     |          |      | 2          |     |     |
|     |     |          |     | μ (1−μ   | )−σ2 |            |     |     |
|     |     |          |     | k        | k    | k          |     |     |
with
(cid:2)nk
1
|     | f robust | = E[A | (1− | A )2] |     | e 2 (1) |     |     |
| --- | -------- | ----- | --- | ----- | --- | ------- | --- | --- |
|     | k        |       | k,m | k,m   |     | k ,i    |     |     |
n k
i=1
(cid:2)nk
1
|     |     | +E[A2 | (1− |       |     | 2        |     |     |
| --- | --- | ----- | --- | ----- | --- | -------- | --- | --- |
|     |     |       | k,m | A k,m | )]  | e ,i (0) |     |     |
|     |     |       |     |       | n   | k        |     |     |
k i=1
|     |     | +E[A | (1− | A   | )(1−3A | (1− | A ))] |     |
| --- | --- | ---- | --- | --- | ------ | --- | ----- | --- |
|     |     |      | k,m | k,m |        | k,m | k,m   |     |
(cid:2)mk
n
|     |     | ×   | k,m | (τ −τ | )2. |     |     |     |
| --- | --- | --- | --- | ----- | --- | --- | --- | --- |
|     |     |     |     | k,m   | k   |     |     |     |
n
|     |     |     | m=1 k |     |     |     |     |     |
| --- | --- | --- | ----- | --- | --- | --- | --- | --- |
frobust
| Notice | that | all terms | of  | are | bounded. | In  | the Online | Ap- |
| ------ | ---- | --------- | --- | --- | -------- | --- | ---------- | --- |
k
pendix,weshowthat
(cid:27)
|     |     |     | V robust | =v˜ robust+ | Op (1). |     |     |     |
| --- | --- | --- | -------- | ----------- | ------- | --- | --- | --- |
|     |     |     | k        | k           |         |     |     |     |
Theclustervarianceestimatorforfixedeffectsis
|      |                   |     | (cid:6) | (cid:3) (cid:6) |           |          |                   | (cid:4) |
| ---- | ----------------- | --- | ------- | --------------- | --------- | -------- | ----------------- | ------- |
|      |                   |     |         |                 |           |          | (cid:27) (cid:27) | 2       |
|      |                   |     | 1 m k   | n k             | 1{m =m}R  |          | W U               |         |
|      |                   |     | m =1    | i = 1           | k,i       |          | k,i k,i           | k,i     |
| (19) | V (cid:27)cluster | = N | k       | (cid:3)         |           | (cid:4)  |                   | .       |
|      | k                 |     |         | (cid:6)         |           |          |                   |         |
|      |                   |     |         |                 |           | (cid:27) | 2                 |         |
|      |                   |     |         | 1               | n k R     | W 2      |                   |         |
|      |                   |     |         | N               | i = 1 k,i | k ,i     |                   |         |
k
Let
fcluster
|     |     | v˜cluster | =   | (cid:23) | k   | (cid:24) . |     |     |
| --- | --- | --------- | --- | -------- | --- | ---------- | --- | --- |
k
|     |     |     |     | μ (1−μ | )−σ2 | 2   |     |     |
| --- | --- | --- | --- | ------ | ---- | --- | --- | --- |
|     |     |     |     | k      | k    | k   |     |     |

26 THEQUARTERLYJOURNALOFECONOMICS
with
1
(cid:2)nk
f k cluster = E[A k,m (1− A k,m )2] n e k 2 ,i (1)
k i=1
(cid:25) (cid:26)
1
(cid:2)nk
+E A2 k,m (1− A k,m ) n e k 2 ,i (0)
k i=1
(cid:25) (cid:26)
1
(cid:2)nk
− p k E A2 k,m (1− A k,m )2
n
(e k,i (1)−e k,i (0))2
k i=1
+(E[A k,m (1− A k,m )]
−(5+ p k )E
(cid:25)
A2 k,m (1− A k,m )2
(cid:26)
)
(cid:2)mk
n
n
k,m (τ k,m −τ k )2
m=1 k
(cid:2)mk n2
+ p k E[A2 k,m (1− A k,m )2]
n
k,m(τ k,m −τ k )2.
m=1 k
WeobtainintheOnlineAppendix,
V (cid:27) cluster v˜cluster
k
v˜
= k
v˜
+
Op
(1).
k k
Similar to the least-squares case, the robust variance can
underestimatethetruevariance,andtheclustervarianceisgen-
erallytoolarge.Ourproposedvarianceestimatorisaconvexcom-
(cid:27) (cid:27)
binationofVclusterandVrobust,withtheweightsselectedtocorrect
k k
the bias of the cluster variance estimator as k increases (see the
OnlineAppendixfordetails):
(20) V
(cid:27)CCV =(cid:5)λ
V
(cid:27)cluster+(1−(cid:5)λ
)V
(cid:27)robust,
k k k k k
wheretheestimatedweightfortheclustervarianceis
(cid:9) (cid:10)
1
(cid:2)mk 2
Q k,m W k,m (1−W k,m )
M
(cid:5)λ =1−(cid:5)q k m=1 ,
k k
M
1
(cid:2)mk
Q k,m W 2 k,m (1−W k,m )2
k m=1
Downloaded
from
https://academic.oup.com/qje/article/138/1/1/6750017
by
Universidad
de
Chile
user
on
02
July
2026

27
WHENSHOULDYOUCLUSTERSTANDARDERRORS?
where Q is an indicator that ta(cid:6)kes value one if cluster m of
k,m
|                          |     |     |     | = m  |                        |     |     |
| ------------------------ | --- | --- | --- | ---- | ---------------------- | --- | --- |
| populationkissampled,and |     |     | M k | k =1 | Q k,m isthetotalnumber |     |     |
m
ofsampledclusters.Thesecondfactorinthesecondtermapproxi-
mately(thatis,ignoringthevarianceofW conditionalonA ) Downloaded from https://academic.oup.com/qje/article/138/1/1/6750017 by Universidad de Chile user on 02 July 2026
|     |     |     |     |     | k,m |     | k,m |
| --- | --- | --- | --- | --- | --- | --- | --- |
−
| estimates | the variance |     | of A (1 | A   | ) divided | by its | second |
| --------- | ------------ | --- | ------- | --- | --------- | ------ | ------ |
|           |              |     | k,m     | k,m |           |        |        |
moment,sothat
(1−
|                         |     | (cid:5)λ | V(A                             | k,m | A k,m )) |     |     |
| ----------------------- | --- | -------- | ------------------------------- | --- | -------- | --- | --- |
|                         |     | ≈1−q     |                                 |     | .        |     |     |
|                         |     | k        | k                               | (1− | ))2]     |     |     |
|                         |     |          | E[(A k,m                        |     | A k,m    |     |     |
| IfthereisnovariationinW |     |          | withinanyoftheclustersthefixed- |     |          |     |     |
k,i
effects estimator is not defined, and neither is this variance esti-
mator.Inallothercasesthevarianceestimatoriswell-defined.
| We consider |     | a bootstrap | standard |     | error, based | on  | the same |
| ----------- | --- | ----------- | -------- | --- | ------------ | --- | -------- |
resamplingproceduredescribedinSectionIV.C.
|     |     |     | VI. SIMULATIONS |     |     |     |     |
| --- | --- | --- | --------------- | --- | --- | --- | --- |
We next report simulation results that illustrate the perfor-
mance of the proposed variance estimators relative to existing
alternatives. To operate in an empirically relevant setting, we
create an artificial population based on the census data briefly
described in the introduction, which contains information on log
earnings,anindicatorforcollegeattendance,andanindicatorfor
thestateofresidencefor2,632,838individuals.
Foreachpersoninthispopulationof2,632,838,wedefinem
k,i
using the state of residence (plus Washington, DC, and Puerto
Rico), for a total of 52 clusters. We assign potential outcomes as
| (0)=Y | −(cid:5)τ |           | (1)=Y     |     | +(cid:5)τ (1−W |        |           |
| ----- | --------- | --------- | --------- | --- | -------------- | ------ | --------- |
| y k,i | k,i       | k,m W k,i | and y k,i | k,i | k,m            | k,i ), | so treat- |
ment effects are constant within clusters. We repeatedly create
samples from this population. Creating a sample requires fixing
p , q , and fixing the distribution of A and then drawing from
| k k                        |     |     |      | k,m |                       |     |     |
| -------------------------- | --- | --- | ---- | --- | --------------------- | --- | --- |
| theimplieddistributionforR |     |     | andW |     | togenerateoutcomesfor |     |     |
|                            |     |     | k,i  | k,i |                       |     |     |
= =
all sampled units. In the baseline design, we set p k q k 1, so
| wesampleallm       |     | =52clustersandalln |                |     | =2,632,838individuals |     |           |
| ------------------ | --- | ------------------ | -------------- | --- | --------------------- | --- | --------- |
|                    |     | k                  |                |     | k                     |     |           |
| in the population. |     | For                | the assignment |     | mechanism             | in  | the base- |
line design, we convert cluster means of the treatment variable
|               | (cid:5)(cid:6) | =ln( | W k,m ).Let((cid:5)μ | ,(cid:5)σ |                            |     |     |
| ------------- | -------------- | ---- | -------------------- | --------- | -------------------------- | --- | --- |
| intolog-odds, | k,m            |      |                      | (cid:6)   | (cid:6))betheaverageandthe |     |     |
1− W k,m
(cid:5)(cid:6)
s a m p le s ta nd a r d d e v ia t i o n o f .W e d ra w ln ( A k ,m ) f o r cl u s t e r m
|     |     |     | k ,m |          | 1− A |     |     |
| --- | --- | --- | ---- | -------- | ---- | --- | --- |
|     |     |     |      | (cid:5)μ |      | k,m |     |
fr o m a n o rm a l d is t r ib u t i o n w i t h m ea n (cid:6) an d s t a n d a r d d e v i a t io n
(cid:5)σ (cid:6). Given the cluster assignment probability A , we assign the
k,m

28 THEQUARTERLYJOURNALOFECONOMICS
treatment in cluster m by drawing from a Bernoulli distribution
withparameterA .
k,m
Wecalculatethestandarddeviationoftheleast-squaresand
fixed-effe√ctestimators,normalizedbythesquarerootofthesam-
ple size, N s.d., across 10,000 samples drawn according to the
k
procedure outlined above. This is the benchmark for comparing
the various estimates of standard errors. For the least-squares
andthefixed-effectsestimators,respe
√
ctively,w√ecalculatethe(in-
feasible) asymptotic standard errors v and v˜ to benchmark
k k
theperformanceofthefeasiblevarianceestimators.Next,wecal-
culatetheaveragesacross10,000simulationsoftherobust,clus-
ter,CCV,andTCSBstandarderrors,whereweuse100bootstrap
replications in each simulation. Table II reports the results. Ta-
bleIIIreportscoverageratesfor95%confidenceintervals.Inthe
design column of the tables, σ τ is the standard deviation of the
k
clusteraveragetreatmenteffect.
For the baseline design, the normalized standard deviation
of the least-squares estimator is 5.91. This is well approximated
by the asymptotic standard error, 5.90. The robust standard er-
ror is on average over the simulations 1.90, less than one-third
of the normalized standard deviation of the estimator. The clus-
ter standard error is far too large, on average 44.86, more than
seventimesthevalueofthenormalizedstandarddeviation.CCV
improvesconsiderablyoverrobustandcluster.TheaverageCCV
standarderroris6.32,about7%higherthanthenormalizedstan-
darddeviation.TheTSCBstandarderroristhemostaccurate,on
averageequalto5.80.Forthefixed-effectsestimator,theasymp-
toticstandarderrorisagainaccurate.Therobuststandarderror
isabout19%toosmall,leadingtoacoveragerateforthenominal
95%confidenceintervalof0.89inTableIII.Theclusterstandard
erroristoolargebyafactorof20.CCVandTSCBstandarderrors
closelyapproximatethenormalizedstandarderror.
It is also interesting to consider the variation in the dif-
ferent variance estimators over the repeated samples relative
to the true value of the standard deviation of the estimator.
As we mentioned earlier, the normalized standard deviation
is 5.91 in the baseline design. The robust standard error is
very precisely estimated, with a standard deviation of the
normalized robust standard error over the 10,000 simula-
tions equal to 0.005. The standard deviation of the cluster
standard error is much larger, 1.48. For the CCV standard
Downloaded
from
https://academic.oup.com/qje/article/138/1/1/6750017
by
Universidad
de
Chile
user
on
02
July
2026

WHENSHOULDYOUCLUSTERSTANDARDERRORS? 29
IIELBAT
SNOITALUMISSSORCASRORREDRADNATSEGAREVA
rorredradnatsdezilamroN
√
√
√
BCST
VCC
retsulC
tsuboR
k v˜
k v
.d.skN
:ngisedenilesaB
08.5
23.6
68.44
09.1
09.5
19.5
SLO
,1= kq,1=
kp
92.2
13.2
36.44
09.1
23.2
43.2
EF
750.0=
k σ,021.0=
k τ σ
:ngiseddnoceS
06.2
87.3
82.41
09.1
95.2
16.2
SLO
,1=
kq,1.0=
kp
49.1
59.1
12.41
09.1
59.1
59.1
EF
750.0=
k σ,021.0=
k τ σ
:ngiseddrihT
33.41
07.31
64.65
89.1
71.41
05.41
SLO
,1=
kq,1.0=
kp
70.21
16.11
97.65
31.2
98.11
41.21
EF
602.0=
k σ,084.0=
k τ σ
:ngisedhtruoF
73.9
91.9
02.8
09.1
93.9
93.9
SLO
,1=
kq,1.0=
kp
90.2
40.2
79.1
40.2
40.2
40.2
EF
602.0=
k σ,0=
k τ σ
:ngisedhtfiF
40.2
35.4
24.65
79.1
79.1
59.1
SLO
,1=
kq,1.0=
kp
09.1
69.1
24.65
49.1
49.1
19.1
EF
0=
k σ,084.0=
k τ σ
√
(cid:28)
citotpmysaehtfotoorerauqsehtsik
v
.eziselpmasehtfotoorerauqsehtybdeilpitlum,snoitalumisehtrevosrotamitseehtfonoitaiveddradna√tsehtsi.d.skN
.setoN
foseulavegarevatropersnmulocruofgniniamerehT.)61(noitauqenirotamitsetceffe-dexfi(cid:28)ehtfoecnairavcitotpmysaehtfotoorerauqsehtsik
v˜ .)2(noitauqeniecnairav
dradnatsehtsi
kτσ.ylevitcepser,seitilibab
. o s r e p it
g il n ib il a p b m or
a p s
t r n e e ts m u
n lc
g d is
n s a a
t t i n n e u m
e t h a t e e rt ra
eh
k t q
f d o n s a re
k t p su
.) l k c N ssor
y c b a
d n e o i i l t p a i i t v lu e m dd
( r s a n
d o n it
a a t l s um
eh
i t s
s s i so
k r σ ca .t s c r e o ff r e re
tn
d e r m ad
ta n e a r t t s
e B g C a S re T va dn
r a et , s V u C lc C e , h re
t t f s o u
n lc o , i t t s a u iv b e o d r
Downloaded
from
https://academic.oup.com/qje/article/138/1/1/6750017
by Universidad
de
Chile
user
on
02 July
2026

30
THEQUARTERLYJOURNALOFECONOMICS
TABLEIII
COVERAGERATESACROSSSIMULATIONS
Coverageof95%confidenceinterval
Downloaded from https://academic.oup.com/qje/article/138/1/1/6750017 by Universidad de Chile user on 02 July 2026
|     |     |     | √ √   |        |         |          |
| --- | --- | --- | ----- | ------ | ------- | -------- |
|     |     |     | v v˜k |        |         |          |
|     |     |     | k     | Robust | Cluster | CCV TSCB |
Baselinedesign:
| pk =1,qk     | =1,    | OLS | 0.949 | 0.467 | 1.000 | 0.971 0.947 |
| ------------ | ------ | --- | ----- | ----- | ----- | ----------- |
| σ τ =0.120,σ | =0.057 | FE  | 0.950 | 0.893 | 1.000 | 0.947 0.942 |
| k            | k      |     |       |       |       |             |
Seconddesign:
| pk =0.1,qk   | =1,      | OLS | 0.951 | 0.846 | 1.000 | 0.996 0.952 |
| ------------ | -------- | --- | ----- | ----- | ----- | ----------- |
| σ τ =0.120,σ | k =0.057 | FE  | 0.950 | 0.944 | 1.000 | 0.950 0.948 |
k
Thirddesign:
| =0.1,qk    | =1,    |     |       |       |       |             |
| ---------- | ------ | --- | ----- | ----- | ----- | ----------- |
| pk         |        | OLS | 0.947 | 0.208 | 1.000 | 0.960 0.950 |
| σ =0.480,σ | =0.206 |     |       |       |       |             |
| τ          | k      | FE  | 0.941 | 0.284 | 1.000 | 0.918 0.948 |
k
Fourthdesign:
| pk =0.1,qk | =1,    | OLS | 0.952 | 0.308 | 0.905 | 0.966 0.952 |
| ---------- | ------ | --- | ----- | ----- | ----- | ----------- |
| σ =0,σ     | =0.206 | FE  | 0.952 | 0.951 | 0.932 | 0.951 0.955 |
| τ k        | k      |     |       |       |       |             |
Fifthdesign:
| pk =0.1,qk   | =1, | OLS | 0.952 | 0.953 | 1.000 | 1.000 0.959 |
| ------------ | --- | --- | ----- | ----- | ----- | ----------- |
| σ τ =0.480,σ | =0  | FE  | 0.954 | 0.955 | 1.000 | 0.957 0.949 |
| k            | k   |     |       |       |       |             |
Notes.Averagecoverageratesacrosssimulationsfornominal95%confidenceintervalsbasedonthestan-
darderrorsofTableII.
errorthestandarddeviationis1.21,andfortheresampling-based
TSCBthestandarddeviationisconsiderablylowerat0.69.
Wevarythedesignfromthebaselinecasebychanging(i)the
fraction of sampled units p , (ii) the amount of treatment effect
k
σ
heterogeneity across clusters, τ , and (iii) the cross-cluster stan-
k
dard deviation of the assignment probability, σ . In the second
k
=0.1istheonlychangerelativetothebaselinedesign.
| design,p | k   |     |     |     |     |     |
| -------- | --- | --- | --- | --- | --- | --- |
Thismakestherobuststandarderrorslessbiaseddownward,and
the cluster standard errors less biased upward. The result of de-
creasing the fraction of sampled units (and thus decreasing the
samplesize)isthattheperformanceoftheanalyticCCVvariance
estimatordeclines,whereasthebootstrappingvarianceestimator
| TSCB continues | to  | perform | well. We | keep | p = | 0.1 for the re- |
| -------------- | --- | ------- | -------- | ---- | --- | --------------- |
k
maining three designs. In the third design, we increase both the
treatmenteffectheterogeneityandthewithin-clustercorrelation
ofthetreatmentbyincreasingthedifferencesintreatmenteffects
| τ − τ |         |             |        |          |       | (cid:6) − (cid:6) |
| ----- | ------- | ----------- | ------ | -------- | ----- | ----------------- |
| k,m k | and the | differences | of the | log odds | ratio | k,m k by a        |
factoroffour.Theresultingincreaseinσ2makestheperformance
k
of the robust standard error substantiallyworse, consistent with

WHENSHOULDYOUCLUSTERSTANDARDERRORS? 31
equation(6).Inthisdesign,thebiasoftherobuststandarderror
is substantial, also for the fixed-effects estimator. The difference
between the cluster variance and the true variance for the least-
squares estimator is proportional to the variation in the cluster
average treatment effects, implying that the bias will increase
for this design relative to the second design, as we observe in
TableII.Inthefourthdesign,weremovetheheterogeneityinthe
treatmenteffectbutkeepthecorrelationinthetreatmentassign-
ment the same as in the third design. Now the cluster variance
performs well, but the robust variance remains poor. In the fifth
design, the assignment probabilities are identical in all clusters,
andthetreatmenteffectheterogeneityisthesameasinthethird
design. In this case the robust standard errors perform well, but
the cluster standard errors substantially overestimate the un-
certainty,asexpected. Inalldesigns,theCCVandespecially the
TSCBstandarderrorsoutperformtherobustandclusterstandard
errors.
VII. IMPLICATIONSFORPRACTICE
The analysis in this article has several implications for how
to compute and, most importantly, interpret standard errors in
a variety of empirical settings. Some settings are clear-cut and
others are more subtle. First, we discuss the case where there is
no cluster sampling. If one has a random sample of units from a
large population with randomized treatment assignment at the
unit level, there is no reason to cluster the standard errors of
the least-squares estimator. Doing so can be harmful, resulting
in unnecessarily wide confidence intervals. In this case, cluster-
ing is not appropriate even if there is within-cluster correlation
in outcomes (however those clusters are defined) and thus even
if clustering makes a substantial difference in the magnitude of
thestandarderrors.Forexample,ifworkersaresampledatran-
domfromsomepopulationofinterestandthenrandomlyassigned
to a job-training program, clustering the standard errors at, say,
the industry, county, or state level can result in standard errors
thatareunnecessarilyconservative,oftenbyawidemargin.Sim-
ilarly,inajudgeleniencydesign—wheredefendantsarerandomly
assignedtojudges—standarderrorsshouldnotbeclusteredatthe
level of the judge (Chyn, Frandsen, and Leslie 2022). If the sam-
ple represents a large fraction of the population and treatment
effectsareheterogeneousacrossunits,robuststandarderrorsare
Downloaded
from
https://academic.oup.com/qje/article/138/1/1/6750017
by
Universidad
de
Chile
user
on
02
July
2026

32 THEQUARTERLYJOURNALOFECONOMICS
also conservative. If the data contain information on attributes
of the units that are correlated with unit-level treatment effects,
the methods in Abadie et al. (2020) can be applied to obtain less
conservativestandarderrors.
Nextconsiderthecaseofclusteredassignmentandwherewe
either have random sampling or observe the entire population.
Thisisonecasewhereclusteringbecomesrelevant,althoughcon-
ventional cluster standard errors can be extremely conservative.
Ifassignmentisperfectlyclusteredsothatunitsthatbelongtothe
sameclusterhavethesametreatmentassignment,thereisnoim-
provement from using the CCV variance and the TSCB variance
estimatorisnotapplicable.Ifassignmentispartiallyclustered—
so there is variation in treatment assignment in clusters—and
cluster sizes are large, the CCV and TSCB can be applied and
canproducestandarderrorsconsiderablysmallerthantheusual
clusteredstandarderrors.
Anotherreasontoclusterstandarderrorsisclustersampling.
The case with q close to zero is sometimes relevant, especially
k
whenthesampleispaneldataonindividualsoracrosssectionof
families,andtheindividualsorfamiliesinthesampleareasmall
fractionofthepopulation.Then,theclusteredvarianceestimator
oftheleast-squaresestimatorisasymptoticallycorrectregardless
ofwhetherthetreatmentassignmentisclustered.Thesameresult
holds when clusters are large (e.g., states), q is a substantial
k
fraction of the clusters in the population, but p is small—so the
k
sample includes only a small number of units from each cluster.
Inothercases,clusterstandarderrorscanbeconsiderablylarger
than necessary. If cluster sizes are large and there is treatment
variationwithinclusters,CCVandTSCBcansubstantiallyreduce
themagnitudeofstandarderrors.
Theinsightsinthisarticlearerelevantinothercommonset-
tings of empirical economics. Consider a setting with unit-level
panel data on outcomes and a treatment that is implemented on
thesameperiodforallunitsinthetreatmentgroup.Inthiscase,
the difference-in-differences estimator is equal to the coefficient
onthetreatmentvariableinaregressionofthechangeinaverage
outcomesbetweenthepost-treatmentandthepretreatmentperi-
odsonaconstantandatreatmentindicator.Iftreatmentassign-
ment is random across units, and the sample includes a random
subsetofthepopulationortheentirepopulation,robuststandard
error provide inference that is generally conservative when the
sample is large relative to the population and treatment effects
Downloaded
from
https://academic.oup.com/qje/article/138/1/1/6750017
by
Universidad
de
Chile
user
on
02
July
2026

WHENSHOULDYOUCLUSTERSTANDARDERRORS? 33
are heterogeneous. Here too, the methods in Abadie et al. (2020)
canbeappliedtocorrectthebiasofrobuststandarderrors.With
clustered assignment, one should cluster the standard errors at
theleveloftheassignment.Underpartiallyclusteredassignment,
addinggroup-levelfixedeffectstothisregressionallowsforgroup-
specificlineartrendsintheunderlyingpotentialoutcomesseries,
butdoesnotchangetheanswertothequestionwhetheroneneeds
toadjustforclustering.Inthiscase,CCVandTSCBstandarder-
rors can continue to provide substantial improvements over con-
ventionalclusterstandarderrorsforthefixed-effectestimator.
VIII. CONCLUSION
Thisarticleproposesaresearchframeworkaimedtoaddress
a question of central relevance for empirical practice: when and
how we should cluster standard errors. Like in Abadie et al.
(2020),weshifttheattentionfromestimationoffeaturesofadata-
generating process (i.e., infinite superpopulation) to estimation
of average treatment effects of the finite population at hand. We
showthatinthisframework,thedecisiononwhenandhowtoclus-
terstandarderrorsdependsonthenatureofthesamplingandthe
assignment processes only, not on the presence of within-cluster
errorcomponentsintheoutcomevariable.Wederiveexpressions
of the large-sample variances of the OLS and FE estimators of
theaveragetreatmenteffectforasettingwithclusteredsampling
and where assignment is random in clusters with assignment
probabilities that may vary across clusters. For this setting, we
demonstratethatrobuststandarderrorscanbetoosmallandcon-
ventional cluster standard errors can be unnecessarily large. We
propose two novel procedures, CCV and TSCB, that can be used
to calculate more precise standard errors in settings with large
clustersandsufficientvariationintreatmentassignmentinclus-
ter(sothataveragetreatmenteffectsinclusterscanbeprecisely
estimated).WhileCCVandTSCBaredesignedforthisparticular
setting, the general principles of the framework remain valid for
other settings and estimators. If sampling is not clustered, stan-
darderrorsshouldbeclusteredatthetreatmentassignmentlevel
because the estimand of interest depends on potential outcomes
andthesamplingofpotentialoutcomesisdeterminedonlybythe
assignment mechanism. When the fraction of sampled clusters
is nonnegligible and there is variation in average treatment
effects across clusters, conventional clustered standard errors
may be off, and we provide an analytical framework that can be
Downloaded
from
https://academic.oup.com/qje/article/138/1/1/6750017
by
Universidad
de
Chile
user
on
02
July
2026

34 THEQUARTERLYJOURNALOFECONOMICS
applied to derive appropriate standard errors. When sampling
and assignment are random, clustering standard errors is not
appropriate regardless of the structure of the covariance of the
outcomes across the units in the population. In this setting, if
there is substantial treatment effect heterogeneity and the sam-
plerepresentsalargefractionofthepopulationofinterest,robust
standard errors are conservative in large samples. This bias can
be corrected using the methods in Abadie et al. (2020). Deriving
standard error formulas for sampling and assignment processes
other than the ones featured in this article is an important av-
enueforfutureresearch.RambachanandRoth(2022)isarecent
contribution in this direction. In addition, in the present article
wehaverestrictedtheanalysistolinearestimators(leastsquares
andfixedeffects).Xu(2019)usestheideasandframeworkofthis
articletostudyclusteringinthecontextofnonlinearestimation.
MASSACHUSETTSINSTITUTEOFTECHNOLOGY,UNITEDSTATES
STANFORDUNIVERSITY,UNITEDSTATES
STANFORDUNIVERSITY,UNITEDSTATES
MICHIGANSTATEUNIVERSITY,UNITEDSTATES
SUPPLEMENTARYMATERIAL
Supplementary material is available at The Quarterly
JournalofEconomicsonline.
DATAAVAILABILITY
Data and code replicating the tables in this article can
be found in Abadie et al. (2022) in the Harvard Dataverse,
https://doi.org/10.7910/DVN/27VMOT.
REFERENCES
Abadie, Alberto, Susan Athey, Guido W. Imbens, and Jeffrey M. Wooldridge,
“Sampling-BasedversusDesign-BasedUncertaintyinRegressionAnalysis,”
Econometrica,88(2020),265–296.https://doi.org/10.3982/ECTA12675.
———,“ReplicationDatafor:‘WhenShouldYouAdjustStandardErrorsforClus-
tering?’,”(2022),HarvardDataverse.https://doi.org/10.7910/DVN/27VMOT.
Arellano,Manuel,“PractitionersCorner:ComputingRobustStandardErrorsfor
Within-GroupsEstimators,”OxfordBulletinofEconomicsandStatistics,49
(1987),431–434.https://doi.org/10.1111/j.1468-0084.1987.mp49004006.x.
Bertrand,Marianne,EstherDuflo,andSendhilMullainathan,“HowMuchShould
We Trust Differences-in-Differences Estimates?,” Quarterly Journal of Eco-
nomics,119(2004),249–275.https://doi.org/10.1162/003355304772839588.
Downloaded
from
https://academic.oup.com/qje/article/138/1/1/6750017
by
Universidad
de
Chile
user
on
02
July
2026

WHENSHOULDYOUCLUSTERSTANDARDERRORS? 35
Cameron, A. Colin, and Douglas L. Miller, “A Practitioner’s Guide to Cluster-
Robust Inference,” Journal of Human Resources, 50 (2015), 317–372.
https://doi.org/10.3368/jhr.50.2.317.
Chao, Min-Te, and Shaw-Hwa Lo, “A Bootstrap Method for Finite Population,”
Sankhya¯:TheIndianJournalofStatistics,SeriesA(1985),399–405.
Chyn,Eric,BrighamFrandsen,andEmilyLeslie,“ExaminerandJudgeDesigns
in Economics: A Practitioner’s Guide,” Brigham Young University Working
paper,2022.
Cohen, Jessica, and Pascaline Dupas, “Free Distribution or Cost-Sharing? Evi-
dencefromaRandomizedMalariaPreventionExperiment,”QuarterlyJour-
nalofEconomics,125(2010),1–45.https://doi.org/10.1162/qjec.2010.125.1.1.
Eicker,F.,“AsymptoticNormalityandConsistencyoftheLeastSquaresEstima-
torsforFamiliesofLinearRegressions,”AnnalsofMathematicalStatististics,
34(1963),447–456.10.1214/aoms/1177704156.
Gentzkow, Matthew, and Jesse M. Shapiro, “Preschool Television View-
ing and Adolescent Test Scores: Historical Evidence from the Cole-
man Study,” Quarterly Journal of Economics, 123 (2008), 279–323.
https://doi.org/10.1162/qjec.2008.123.1.279.
Huber,PeterJ.,“TheBehaviorofMaximumLikelihoodEstimatesunderNonstan-
dardConditions,”inProceedingsoftheFifthBerkeleySymposiumonMath-
ematicalStatisticsandProbability(Berkeley:UniversityofCaliforniaPress
1967),1:221–233.
Imbens,Guido,andKonradMenzel,“ACausalBootstrap,”AnnalsofStatistics,49
(2021),1460–1488.https://doi.org/10.1214/20-AOS2009.
Imbens,GuidoW.,andDonaldB.Rubin,CausalInferenceforStatistics,Social,
and Biomedical Sciences (Cambridge: Cambridge University Press, 2015).
https://doi.org/10.1017/CBO9781139025751.
Kish,Leslie,SurveySampling(Hoboken,NJ:Wiley-Interscience,1995).
Liang, Kung-Yee, and Scott L. Zeger, “Longitudinal Data Analysis Us-
ing Generalized Linear Models,” Biometrika, 73 (1986), 13–22.
https://doi.org/10.1093/biomet/73.1.13.
MacKinnon, James G., Morten Ørregaard Nielsen, and Matthew D. Webb,
“Cluster-RobustInference:AGuidetoEmpiricalPractice,”JournalofEcono-
metrics(forthcoming).https://doi.org/10.1016/j.jeconom.2022.04.001.
Menzel, Konrad, “Bootstrap with Cluster-Dependence in Two or More
Dimensions,” Econometrica, 89 (2021), 2143–2188. https://doi.org/
10.3982/ECTA15383.
Moulton, Brent R., “Random Group Effects and the Precision of Re-
gression Estimates,” Journal of Econometrics, 32 (1986), 385–397.
https://doi.org/10.1016/0304-4076(86)90021-7.
———,“DiagnosticsforGroupEffectsinRegressionAnalysis,”JournalofBusiness
&EconomicStatistics,5(1987),275–282.https://doi.org/10.2307/1391908.
Neyman, Jerzy, “On the Application of Probability Theory to Agricultural Ex-
periments.EssayonPrinciples.Section9,”StatisticalScience,5(1923/1990),
465–472.https://doi.org/10.1214/ss/1177012031.
Rambachan,Ashesh,andJonathanRoth,“Design-BasedUncertaintyforQuasi-
Experiments,” Working Paper, 2022. https://doi.org/10.48550/arXiv.2008.
00602.
Thompson, Steven K., Sampling (New York: John Wiley & Sons, 2012).
https://doi.org/10.1002/9781118162934.
White, Halbert, “A Heteroskedasticity-Consistent Covariance Matrix Estimator
andaDirectTestforHeteroskedasticity,”Econometrica,48(1980),817–838.
Xu,Ruonan,“AsymptoticPropertiesofM-estimatorswithFinitePopulationsun-
derClusterSamplingandClusterAssignment,”RutgersUniversityWorking
paper,2019.
Downloaded
from
https://academic.oup.com/qje/article/138/1/1/6750017
by
Universidad
de
Chile
user
on
02
July
2026

CALL FOR NOMINATIONS
$300,000 Nemmers Prize in Economics
Northwestern University invites nominations for the Erwin Plein Nemmers Prize in Economics, to be
awarded during the 2026–27 academic year. The prize pays the recipient $300,000. Recipients of the
Nemmers Prize present lectures, participate in department seminars, and engage with Northwestern faculty
and students in other scholarly activities.
Details about the prize and the nomination process can be found at nemmers.northwestern.edu. Candidacy
for the Nemmers Prize is open to those with careers of outstanding achievement in their disciplines as
demonstrated by major contributions to new knowledge or the development of significant new modes of
analysis.Individuals of all nationalities and institutional affiliations are eligible except current or recent
members of the Northwestern University faculty and past recipients of the Nemmers or Nobel Prize.
Nominations will be accepted until January 14, 2026.
The Nemmers prizes are made possible by a generous gift to Northwestern University by the late Erwin Esser
Nemmers and the late Frederic Esser Nemmers.
Nemmers Prizes • Office of the Provost • Northwestern University • Evanston, Illinois 60208
nemmers.northwestern.edu