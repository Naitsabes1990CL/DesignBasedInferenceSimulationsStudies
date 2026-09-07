From Sampling to Design:
The Econometrics of Heavy-Asset Operations
RAIMUNDOCONTRERAS a,*,GUILHERMEMARTHE b,ANDSEBASTIÁNORELLANA-MONTINI a
aLATAMAirlines
aThoughtworks
*Correspondingauthor:raimundo.contreras@latam.com.Theviewsexpressedarethoseoftheauthorsanddonot
necessarilyreflectthepositionofLATAMAirlinesandThoughtworks.
August13,2026
Abstract
Empirical evaluations in heavy-asset operations—airlines, rail, shipping, and utilities—observe ev-
ery asset in the managed pool. In these full-enumeration settings (n/N = 1), conventional sampling-
basedstandarderrorstargetanunobservedsuperpopulationfiction. Design-basedinferenceoffersthe
natural alternative, grounding uncertainty directly in the known, logged assignment mechanism. Be-
cause operational rollouts are physically constrained by network topologies (hubs, routes, tail num-
bers),randomizationgenericallyproducesclusteredorpartiallyclusteredassignmentstructure.Usinga
closed-worldfinite-populationsimulationwherethetruedesignstandarddeviationiscomputablebyre-
randomization,wedemonstratethestarkcalibrationcostsofconventionaldefaults. Ignoringclustered
assignmentcausescatastrophicoverconfidence,collapsingnominal95%coverageto53–57%.Conversely,
reflexivecoarseclusteringinflatesconfidenceintervalsby30–50%anddegradespower.Design-matched
estimatorsforpartialclustering—theCausalClusterVarianceandTwo-StageClusterBootstrap—thread
theneedle,maintainingnominal95%coveragewhilerecovering10–30%inprecision. Furthermore,ab-
sorbingclusterlabelsasfixedeffectsdirectlyeliminatescluster-levelassignmentnoise,shrinkingthetrue
designstandarddeviationbyupto55%. Wesynthesizetheseinsightsintoapractitionerprotocolthat
transformsdesign-basedinferencefromatheoreticalrefinementintoanauditableoperationaldefault.
Keywords: design-based inference; randomized experiments; potential outcomes; heavy-asset opera-
tions;finitepopulations;causalinference.
JELClassification:C13,C21,C93,L93,M11.
1

FromSamplingtoDesign Contreras,Marthe&Orellana-Montini
1 Introduction
Heavy-asset operations occupy a peculiar corner of the empirical map. The analyst sees every asset in
her managed pool. She writes the code that assigns treatments, and every choice is logged. Yet her
randomization is fundamentally constrained by the structure of the physical network: a fixed fleet of
aircraft, afinitesetofmarkets, afewdozentailnumbers. Bothfacts—fullenumerationandconstrained
assignment—matterforwhatfollows,andtheydodifferentwork.
Thefirstfactisstructural. Wheredoesastandarderrorcomefrom? Thetextbookanswerisfamiliar:
thedataarearandomsamplefromalargerpopulation,andadifferentdrawwouldhaveproducedadif-
ferentestimate. Thissampling-basedviewhasservedempiricaleconomicswellfordecades. Itistheright
accountforsurveys,cross-sections,andmostsettingsinwhichthemoderneconometricsofcausalinfer-
encewasbuilt. Butitsitsawkwardlywithenvironmentswherethepopulationisthedata: airlines, rail,
shipping,utilities. Anoperationsteamevaluatinganewflightprocedureobserveseveryflightoperated
underit. Arevenueteamtestingapricingalgorithmdeploysitacrossthefullnetwork. Amaintenance
teampilotingasoftwareupdateappliesittoeverytailnumberinthefleet.Takenliterally,thesamplingac-
countthensayseverystandarderrorshouldbezero.Noanalystacceptsthat;theestimatesplainlyremain
uncertain. Theuncertaintymustcomefromsomewhere. Notfromthedrawingofunits,sincetherewas
nodrawing. Itcomesfromtheassignment: theoperatorcouldhaverandomizeddifferently,andwould
havegottendifferentnumbers.Theframeworkthatbuildsastandarderroragainsttheassignment,rather
thanagainstasuperpopulationthatisnotthere,isdesign-based. Thisisthestructuralargumentforthe
switch. Itholdswhetherthefleetistwentyaircraftortwentythousand.
Thesecondfact—thatassignmentisconstrainedacrossafixedsetofphysicalassetsorclusters—does
notselecttheframework. Itraisesthestakesoftheselection. Whenrandomizationoperatesatthecluster,
hub,orassetlevel,thewrongstandarderrorisexpensive: itunder-coversdramaticallywhenassignment
structureisignored,orover-hedgesandhidesdetectionswhencoarse,arbitraryclusteringisapplied.
ThinkaboutwhatmakesY(0),thefueltheaircraftwouldhaveburnedundercontrol,unobservable.
i
It is not that the population was too large to enumerate; the analyst did enumerate it. It is that the
assignmentpicked,foreachaircraft,whichofthetwopotentialoutcomestoreveal. Thisdistinctionruns
throughout the paper. The sampling-based view (Section 2) attributes all uncertainty to the drawing of
units from a larger population. The design-based view attributes it to the randomization of treatments
acrossafixedsetofunits. Forheavy-assetoperationswheren/N ≈ 1byconstruction,thedesign-based
view is not an alternative to the sampling-based one. It is the framework that matches the actual data-
generatingprocess.
Whereoutcomesarephysicallydeterminate,asinfuelburn,thismatchisobvious. Whereoutcomes
are stochastic conditional on operating conditions, it is less obvious. RASK on a given leg depends on
demand, competitor pricing, and the booking curve. But the argument still holds: what makes the po-
tentialoutcomeunobservedistheassignment,notthesampling. Section2showsexactlywherethetwo
paradigmsconvergeandwheretheydiverge,usingtheframeworkofAbadieetal.(2020).
Acceptingthedesign-basedframechangestwothingsabouttheinference.
First, inference stops depending on assumptions about the data-generating process. Design-based
standarderrorsneednofunctionalform,nohomoskedasticity,nodistributionalmodel. Alltheyneedis
theassignmentmechanismtheanalystwrotedown. Foranindustrywhoseoutcomeprocessesarenoto-
riously hard to model (turbulent fuel burn, competitively contested prices), this is an unusually secure
foundation. Thevariancerestsonaknownmechanism,notonanassumedmodel.
Second, the reported variance targets the right estimand. The design-based variance is for the effect
on the fleet at hand. It is weakly smaller than the conventional robust variance, which turns out to be
an identified upper bound rather than a competitor. How much smaller depends on effect heterogene-
ity, covariate adjustment, and tail behavior; for raw level metrics in heavy-asset operations the gap can
be modest. But the design-based variance is the correct object in every case, and the conventional one
2

FromSamplingtoDesign Contreras,Marthe&Orellana-Montini
overstatesitineverycase.
Section 3 argues that heavy-asset operations are where this literature stops being a refinement and
becomestherightdefault. Wepayacomputationalcost—exactcalculationsinsteadofasymptotics—and
wegaincalibrationandinferentialsecurityinreturn.
None of this machinery is new. The design-based perspective runs from Neyman (1990) and Fisher
(1935) through Rubin (1974) to Imbens and Rubin (2015), Athey and Imbens (2017), and Ding (2024).
Abadie et al. (2020) show how sampling and design uncertainty relate. Wooldridge (2023) reaches the
same conclusion from the regression side. Abadie et al. (2023) recast “should I cluster?” as a question
aboutthedesign, nottheresiduals. AronowandMiddleton(2013)givethemodernunbiased-estimator
formulationundergeneralassignmentmechanisms.
Our contribution is a translation with four parts. First, we identify heavy-asset operations as the
empiricalregimewheretheinterpolationofAbadieetal.(2020)degeneratestothedesign-basedextreme.
Atn/N =1thecorrectiontheyidentifyisnotaminorfootnote;itistheentirewedgebetweenthereported
variance and the truth about the fleet at hand. Second, we identify partial clustering and cluster-label
absorption(Abadieetal.,2023)asthepervasivestructuralrealitiesofindustrialrollouts, demonstrating
how design-matched variance estimators unlock substantial precision gains over conventional defaults.
Third,wegroundtheargumentinaclosed-worldsimulation(Section4)inwhichthetruedesignstandard
deviationiscomputablebyre-randomizationandeveryreportedstandarderrorcanbegradedagainstit.
Fourth,wetranslatetheframeworkintoanine-stepoperationalprotocol(Section5)thatoperationsteams
canadoptasastandard,withoutnewsoftwareornewmathematics.
Whatisnewisnotthemachinery. Itistheargumentthatindustrialoperations,notsurveysettings,is
theenvironmentwherethismachineryceasestobearefinementandbecomesthenaturaldefault.
AwordonWooldridge(2023),whomweinvokeoften. Wooldridgeshowsthatthesamerobuststan-
dard error is interpretable under both sampling and design frameworks, as estimates of different vari-
ancestargetingdifferentestimands. Inmostempiricalsettingsthechoicebetweenthemisnotanumeri-
caldisputebutaquestionaboutthetargetofinference. Wedonotdisputethisreconciliation. Butwhen
n/N = 1,thesampling-basedtargetlacksaphysicalreferentforthetrialathand,andthereconciliation
degenerates. Onlythedesign-basedtargetdirectlydescribeswhattheexperimentaldatareveal.
Theargumentisbounded. Wedonotclaimsamplinglogicisalwayswrong. Weclaimtheprobability
modelshouldmatchtheactualsourceofrandomness. Withinoneexperimentonacensusofassets,that
sourceistheassignment,yieldingexactinternalcausalvalidityforthefleetduringthetrial.Whenthegoal
isforward-lookingextrapolationtofuturefleetsorupcomingoperatingseasons,theanalystmustlayeron
explicitstabilityorengineeringassumptions. Design-basedinferenceprovidestheuncorruptedbaseline
from which such forecasting begins. The same structure carries the argument beyond aviation to other
heavy-asset industries—rolling stock, utilities, shipping—wherever the analyst controls the assignment
andn/N ≈1.
Thepaperisorganizedasfollows. Section2drawstheconceptualdistinctionbetweensamplingand
design sources of uncertainty and maps where each paradigm is exact. Section 3 makes the central
claim: heavy-asset operations satisfy the conditions for design-based inference almost by construction,
and marks the boundaries at which the claim stops. Section 4 demonstrates the framework on a suite
of simulation designs and estimation approaches, showing where design-matched inference delivers its
promised gains and where convergence with alternatives is close. Section 5 outlines a practical proto-
col,discusseswhenoperationsarenotexperiments,andconnectstheguidancebacktothefoundational
concepts. Supportingmachineryisintheappendices.
3

| FromSamplingtoDesign |      |            |            |       | Contreras,Marthe&Orellana-Montini |     |
| -------------------- | ---- | ---------- | ---------- | ----- | --------------------------------- | --- |
| 2 Two                | Ways | to Justify | a Standard | Error |                                   |     |
2.1 Setup
=
Considerafinitepopulationofnunitsindexedbyi 1,...,n: aircraftinamanagedfleet,flightlegsina
networkschedule,ortimeperiodsoverwhichanassetpoolisobserved. Eachunithasapairofpotential
|     | (cid:0) | (cid:1) |     |     |     |     |
| --- | ------- | ------- | --- | --- | --- | --- |
outcomes Y(0),Y(1) i i : the outcome under control, and the outcome under treatment. In a physical-
asset setting these are not statistical abstractions. Y(0) is the fuel the aircraft would have burned under
i
the control procedure on a given flight. That quantity is determined by atmospheric conditions, load,
and engine thermodynamics. It is a fact about the physical system, not a draw from an unobserved
superpopulationlaw.
We accordingly treat the potential outcomes as fixed, non-stochastic attributes of the units, like the
covariates X. The only random object is the assignment vector W = (W ,...,W ) ∈ {0,1}n. Its distri-
|     | i          |            |     |     | 1 n |     |
| --- | ---------- | ---------- | --- | --- | --- | --- |
|     | assignment | mechanism, |     |     |     |     |
bution, the is known to the analyst; in fact, she wrote it. The realized outcome is
Y = WY(1)+(1−W)Y(0),whichpresumesthestableunittreatmentvalueassumption(SUTVA):no
| i   | i i | i i |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- |
interferenceacrossunits,nohiddentreatmentversions(ImbensandRubin,2015). Thenaturalestimand
isthefinite-populationaveragetreatmenteffect,
n
|     |     |     | 1    | ∑ (cid:0) | (cid:1) |     |
| --- | --- | --- | ---- | --------- | ------- | --- |
|     |     |     | τ =  | Y(1)−Y(0) | ,       | (1) |
|     |     |     | fp n | i i       |         |     |
i=1
theaverageeffectforthesenassets—thiscarrier’sfleetontheseroutes—notforahypotheticalsuperpop-
ulationfromwhichtheywerenotionallydrawn.
RemarkonMeasurementNoise. Inphysicalsettings,telemetryandsensorreadingscontain
instrument error (Y(cid:101)i = Y +ε ). Provided this error is mean-zero and independent of the
|     |     | i   | i   |     |     |     |
| --- | --- | --- | --- | --- | --- | --- |
assignment mechanism W, classical measurement error simply inflates the baseline within-
|     |     | S2 S2. |     |     |     |     |
| --- | --- | ------ | --- | --- | --- | --- |
arm variances 0 and It alters the scale of noise but does not bias the point estimator or
1
invalidatethedesign-basedvarianceformulas.
RemarkonthechoiceofHC2. WeusetheHC2variantoftheEicker–Huber–Whiteestimator
throughout, andthechoiceisnotstylistic. Thesandwichformitselfhasalineageolderthan
itseconometricusage: itistheempiricalGodambeinformation,thevariancedeliveredbythe
theory of estimating equations (Godambe, 1960; Godambe and Thompson, 1974), of which
least squares and maximum likelihood are special cases. Within the sandwich family, the
variantsHC0–HC4differbyfinite-sampleleveragecorrections(MacKinnonandWhite,1985;
Cribari-Neto et al., 2000). HC2 is singled out here by a design-based fact rather than by an
asymptoticrefinement: intheregressionofYon{1,W}undercompleterandomization,HC2
reproducesthefeasibleNeymanvariances2/n +s2/n exactly,atanyn(Abadieetal.,2020).
|     |     |     |     | 1 1 0 0 |     |     |
| --- | --- | --- | --- | ------- | --- | --- |
HC0andHC1areanti-conservativerelativetotheNeymanboundinunbalanceddesigns;HC3
over-corrects.HC2isthememberofthefamilywhosefinite-samplealgebracoincideswiththe
design-basedobjectthispapercertifies.Whenclustersizesarefeworleverageisconcentrated,
thebias-correctedestimatorsofCribari-Netoetal.(2000)supplytheanalogousrepairwithin
theclusteredfamily;wereturntothisintheprotocolofSection5.
2.2 Twoframeworks,oneregressionoutput
Thesameleast-squarescoefficient,andthesamereportedstandarderror,canbejustifiedintwodistinct
ways. The difference between them is not stylistic. Each framework fixes different objects, randomizes
different objects, and appeals to a different kind of argument when it claims that the reported standard
error means anything at all. Wooldridge (2023) sets the two side by side; Table 1 adapts that taxonomy
4

FromSamplingtoDesign Contreras,Marthe&Orellana-Montini
tooursetting,inthespiritofthesampling-versus-assignmentdecompositionsofAbadieetal.(2020)and
Abadieetal.(2023).
Table1:Twoframeworksforthesamestandarderror.Thefinaltworowscarrythepracticalweight:whatargument
certifiesthereportedvariance,andwhattheanalystmustbelieveforthecertificationtohold.
Sampling-based Design-based
Randomobject theunitsdrawn theassignmentW
Fixedobjects superpopulationlaw units,potentialoutcomes,covariates
Estimand superpopulationeffectτsp finite-populationeffectτ
fp
Thoughtexperiment redrawthesample re-randomizethetreatment
WhatcertifiestheSE asymptoticapproximationasn→∞ theknownassignmentmechanism,
exactly,attherealizedn
Whatcanfail thesuperpopulationisafiction;n/N SUTVA;theloggedmechanism
notsmall differsfromtheexecutedone
TherowofTable1thatorganizesthispaperisthecertificationrow. Underthesamplingframework,
the variance of the estimator is a feature of something unknown, the superpopulation law. It must be
estimated. Theestimateistrustedthroughanasymptoticargument: asngrows,thelawoflargenumbers
andthecentrallimittheoremmaketheapproximationgood. Underthedesignframeworkthesituation
isinverted. ThedistributionofW isnotunknown;theanalystwroteit. Theexact,finite-sampledistribu-
tionofanystatisticunderthenull,andtheexactvarianceofthedifferenceinmeans,arecomputableby
enumeratingtheassignmentsthemechanismcouldhaveproduced. Inpracticeonesimulatesratherthan
enumerates,buttheargumentisthesame.
Nothingisasymptoticaboutthedesignjustification. Asymptoticsenteronlyasacomputationalcon-
venience, when one prefers a normal approximation to a permutation loop (Li and Ding, 2017). The
design-based standard error rests on knowledge; the sampling-based one rests on approximation. The
samplingframeworkcharacterizesvariationthroughlimitsofhypotheticalprocesses. Thedesignframe-
workcharacterizesitthroughamechanismsittinginthedispatchlogs.
As Athey and Imbens (2017) emphasize, the design framework is essentially assumption-free given
thedesign: nofunctionalform,nohomoskedasticity,nodistributionalmodelforoutcomes. Thepriceis
locality. Theestimandistheeffectontheunitsathand. Butinanasset-intensivesetting, thatlocalityis
exactly what the operator wants. The question is whether the procedure works on this fleet, not on an
imaginedensembleoffleets.
2.3 TheAbadie–Athey–Imbens–Wooldridgeinterpolation
Doesthedistinctionmatternumerically,ordotheframeworksreassuringlygivethesamestandarderrors?
Abadieetal.(2020)answerthiscompletelyinaframeworkthatnestsboth. Asampleofsizenisdrawn
from a finite population of size N. Treatments are then assigned by a random mechanism. The analyst
computesleast-squaresestimates. Twoconclusionsorganizeeverythingthatfollows.
First, the estimand matters. For a purely descriptive estimand—say the difference in average fuel burn
betweentwofixedgroupsofaircraft—thereisnodesignuncertainty. Asthesamplingfractionn/N → 1,
theuncertaintyvanishes: withthewholefleetinhand,adescriptionofitisjustaknownnumber. Fora
causalestimandsuchas(1),uncertaintydoesnotvanishasn/N →1. Evencompleteenumerationreveals
onlyonepotentialoutcomeperaircraft. Thestandarderrorofanumbercomputedonthefullpopulation
iszeroifthenumberisdescriptive,andstrictlypositiveifitiscausal. Conventionalpracticeignoresthe
distinctionandhasnowaytoexpressit.
Second, conventional robust standard errors are generally conservative for causal estimands. The Eicker–
5

FromSamplingtoDesign Contreras,Marthe&Orellana-Montini
Huber–Whiteestimatorisconsistentforthesampling-basedvariance. Thetruedesign-basedvarianceof
the same coefficient is weakly smaller. The gap is governed by the sampling fraction n/N and by the
populationvarianceoftheunit-leveleffects(thetermS2 below,unidentifiedbecausenounitrevealsboth
τ
potential outcomes). When n/N is negligible the two coincide, which is why the distinction could be
safelyignoredinclassicalsurveysettings. Whenn/N =1,theconventionalstandarderrorcanoverstate
uncertaintysubstantially,andthehoneststatementisanidentifiedupperboundonthedesignvariance.
Forabinarytreatment,thewholediscussioncompressesintooneformula. Supposenunitsaredrawn
bysimplerandomsamplingfromapopulationofN,andn ofthemareassignedtotreatmentbycomplete
1
randomization. LetS2,S2,andS2 denotethevariancesofY(1),Y(0),andτ =Y(1)−Y(0)acrosstheN
| 1 0 | τ   |     | i   | i   | i i | i   |     |
| --- | --- | --- | --- | --- | --- | --- | --- |
populationunits,andletτˆdmbethedifferenceinsamplemeans.
Proposition1(Sampling–designinterpolation; Abadieetal.,2020). Thevarianceof τˆdm aroundthepopula-
| 1 ∑N |     |     |     |     |     |     |     |
| ---- | --- | --- | --- | --- | --- | --- | --- |
tionaveragetreatmenteffect i=1 τ i is
N
|     |                     | S 2 | S 2 n | S 2 |     |     |     |
| --- | ------------------- | --- | ----- | --- | --- | --- | --- |
|     | (cid:0) τˆdm(cid:1) | 1   | 0     | τ   |     |     |     |
|     | Var                 | = + | −     | · . |     |     | (2) |
|     |                     | n   | n N   | n   |     |     |     |
1 0
Theproofisanapplicationofthelawoftotalvariance(AppendixA).TheEicker–Huber–Whiteestimator
consistently estimates the first two terms; the correction is the sampling fraction times the unidentified
heterogeneityterm. Equation(2)placeseveryempiricalsettingonasingledial. Atn/N →0—thesurvey
regime in which the field’s inferential habits were formed—the correction vanishes and conventional
standard errors are exact. At n/N = 1—the fleet census regime—the correction is maximal, and (2)
reducestoNeyman’sformula(3)below.
(n/N =
Two features of heavy-asset settings are often conflated: the structural condition 1) and the
practicalexecutionconstraints(randomizationisoftenrestrictedtoafixedsetofclustersorroutes). The
=1)deprivesthesampling-basedvarianceofitsphysicalreferent,selectingthe
structuralargument(n/N
design-basedframeworkastheonewhosetargetexists. Thisselectionholdsregardlessofscale: whether
n representsfiftyaircraftorfiftythousandflights, samplingfromanexternalpopulationisnotthedata-
generating process. The practical constraint—that assignment must often operate over coarse clusters
or limited units—does not select the framework, but it sharpens the operational cost of miscalibrated
varianceformulas.
Table2: Tworegimesasdatasets. Left: survey(n/N = 0.05)—mostunitsyieldnoobservation. Right: fleet(n/N =
1)—every unit contributes for its assigned arm. Unobserved potential outcomes are shown as “–”; unknowable
outcomesofunsampledunitsare“?”.
| Surveyregime:n/N=0.05 |               |      | Fleetregime:n/N=1 |           |           |     |     |
| --------------------- | ------------- | ---- | ----------------- | --------- | --------- | --- | --- |
| i Ri Wi               | Yi (0) Yi (1) | Yi   | i Ri              | Wi Yi (0) | Yi (1) Yi |     |     |
| 1 0                   | – ? ?         | –    | 1 1               | 1 –       | 42.8 42.8 |     |     |
| 3 1                   | 1 – 45.2      | 45.2 | 2 1               | 0 39.5    | – 39.5    |     |     |
| 5 1                   | 0 38.1 –      | 38.1 | 3 1               | 1 –       | 45.2 45.2 |     |     |
| . . . .               | . . . . . .   | . .  | 4 1               | 0 36.1    | – 36.1    |     |     |
| . .                   | . . .         | .    | 5 1               | 1 –       | 40.9 40.9 |     |     |
| 100 0                 | – ? ?         | –    |                   |           |           |     |     |
In the survey regime, uncertainty is about which units entered the sample. In the fleet regime, ev-
ery unit is observed; uncertainty comes only from which arm each unit was assigned to. Each treated
unit reveals Y(1) but not Y(0); each control unit reveals the reverse. Sampling dominates on the left.
i i
Assignmentdominatesontheright.
6

FromSamplingtoDesign Contreras,Marthe&Orellana-Montini
2.4 Clusteringisadesigndecision,notaresidualdiagnostic
Proposition 1 concerns one dimension of design: whether the population is sampled or enumerated. A
second dimension—whether and at what level to cluster standard errors—is settled by the same logic,
worked out in full by Abadie et al. (2023). Their reframing replaces a notoriously vexed judgment call
withafactabouttheassignmentmechanismtheanalystherselfdesigned.
Theconventionalrationaleforclusteredstandarderrorsiswithin-groupoutcomecorrelation. Abadie
et al. (2023) show this rationale is neither necessary nor sufficient. The real question concerns design in
two separable senses. Clustering is a sampling issue when whole clusters are drawn: some clusters in
thepopulationareneverobserved. Itisanassignmentissuewhentreatmentiscorrelatedwithinclusters:
all aircraft at a hub treated alike. Their framework nests both through a cluster sampling probability, a
unitsamplingprobability,andacross-clustervariance σ2 inassignmentprobabilities. Thislastvariance
ranges from zero (assignment independent of cluster) to a maximum (assignment perfectly determined
bycluster).
Two consequences cut against reflexive practice. First, the data cannot tell you whether to cluster for
sampling reasons. That is a fact about how the data were collected, supplied from outside. What the
data are informative about is clustered assignment: within-cluster variation in W is observable. For an
i
operations analyst this is clarifying rather than limiting. She knows both quantities because she wrote
theprotocol. Ifsherandomizedatthetail-numberlevel(σ2 = 0)anddidnotsamplewholeclusters,no
clusteringiswarranted—howevercorrelatedfuelburnisacrossaircraftsharingaroute. Ifsherolledthe
procedureouthubbyhub,assignmentisclusteredandstandarderrorsmustbetoo.
Second,clusteringisnotafreeprecaution. Conventionalclusterstandarderrorscanbeextravagantly
conservative when applied unnecessarily, or badly anti-conservative when applied at the wrong level.
Betweenunit-levelandperfectlyclusteredassignmentliespartialclustering,whereassignmentdepends
ontheclusterbutretainswithin-clustervariation. Ahubtreatsagrowingfractionofitsaircraft;apricing
testisassignedmostlybutnotwhollyatthemarketlevel. Conventionalclusterstandarderrorsimplicitly
assume assignment is constant within clusters, and are badly conservative here. The authors’ causal
cluster variance and two-stage cluster bootstrap exploit the within-cluster variation to recover a much
tightervariance. Within-clustervariationintreatmentisnotanuisancetobecleanedawaybyclustering.
Itisinformationtobespent.
For the design-based operator, clustering ceases to be a diagnostic performed on residuals after the
fact. Itbecomesabookkeepingconsequenceoftheassignmentmechanismrecordedinthedispatchlogs.
Table3summarizestheresultingdecisions.
2.5 Theestimatorswecarryforward
Theframeworksofthissectionbecomeoperationalthroughestimators.Wecollectherethefourthatrecur
inthesimulationofSection4,eachwithitsexactdesignvarianceanditsfeasiblecounterpart.Throughout,
the n units and their potential outcomes are fixed. All expectations and variances are taken over the
assignment W. We write Y(w) = n−1∑ Y(w), S2 = (n−1)−1∑ (Y(w)−Y(w))2, and S2 = (n−
i i w i i τ
1)−1∑ (τ −τ )2.
i i fp
Differenceinmeansundercompleterandomization
Withn treatedandn = n−n controlsdrawnwithequalprobabilityfrom(n)assignments,thediffer-
1 0 1 n1
enceinmeansτˆdm = n −1∑ Y −n −1∑ Y isexactlyunbiasedforτ ,withexactdesignvariance
1 i:Wi =1 i 0 i:Wi =0 i fp
(Neyman,1990;ImbensandRubin,2015)
Var (cid:0) τˆdm(cid:1) = S 1 2 + S 0 2 − S τ 2 , (3)
n n n
1 0
7

FromSamplingtoDesign Contreras,Marthe&Orellana-Montini
Table3: Whentocluster,followingAbadieetal.(2023),specializedtooperationalsettings. Thecorrectlevelfollows
fromthedesign,notfromthecorrelationstructureofoutcomes.
| Designsituation |     | Cluster? |     | Operationalexample |     |
| --------------- | --- | -------- | --- | ------------------ | --- |
Assignmentandsampling No,evenifoutcomesare Proceduresrandomizedacross
bothatunitlevel within-groupcorrelated;robust individualtailnumbers;
|     |     | SE,withtheNeymancorrection |     | wholefleetobserved |     |
| --- | --- | -------------------------- | --- | ------------------ | --- |
Clusteredassignment, Yes,attheassignmentlevel; Procedurerolledouthubby
constantwithincluster conventionalclusterSEvalid hub,allaircraftatahub
|     |     | butconservative |     | treatedalike |     |
| --- | --- | --------------- | --- | ------------ | --- |
Partiallyclusteredassignment Yes,butconventionalclusterSE Staggeredhubrolloutwitha
|     |     | badlyconservative;usecausal |     | growingtreatedfractionper |     |
| --- | --- | --------------------------- | --- | ------------------------- | --- |
|     |     | clustervarianceortwo-stage  |     | hub                       |     |
clusterbootstrap
Clusteredsampling Yes,atthesamplinglevel;not Apanelobservingonlysome
|     |     | detectablefromthedata,must |     | regionsofalargernetwork |     |
| --- | --- | -------------------------- | --- | ----------------------- | --- |
beknownfromthedesign
the n/N = 1 limit of Proposition 1. The first two terms are estimable by their sample analogues. The
thirdisunidentified.ThefeasibleNeymanvarianceVˆN
|     |     |     | = s2/n | +s2/n isthereforeaconservativeupper |     |
| --- | --- | --- | ------ | ----------------------------------- | --- |
|     |     |     |        | 1 1 0 0                             |     |
bound,tightonlyunderconstanteffects. Twofactsdrivethesimulation. First,VˆN coincidesnumerically
withtheHC2robustvariancefromOLSofYon{1,W}. Standardrobustregressionisdesign-validatthis
Second,theomittedS2/ntermistheexactwedgeby
benchmark,albeitconservative(Abadieetal.,2020). τ
whichtheconventionalvarianceoverstatesthedesignone.
Agnosticregressionadjustment(Lin)
Pre-assignment covariates X sharpen precision without new assumptions, provided the adjustment is
i
done right. Freedman (2008) showed that adding X additively can degrade design-based precision. Lin
i
(2013) showed that adding treatment-by-covariate interactions restores the asymptotic guarantees. Run
Y ∼ α+τW +β′X˙ +γ′(cid:0) WX˙ (cid:1) withX˙ = X −X,andreadoffτˆintwithHC-robuststandarderrors.
| i i | i i | i i i |     |     | This |
| --- | --- | ----- | --- | --- | ---- |
estimator is consistent for τ under the design, asymptotically no less precise than τˆdm, and conserva-
fp
| tivelyvalidinvariance. | Writinge(w) | =Y(w)−Y(w)−β′          |             | X˙ ,        |     |
| ---------------------- | ----------- | ---------------------- | ----------- | ----------- | --- |
|                        |             | i i                    |             | w i         |     |
|                        |             | S2                     | S2          | S2          |     |
|                        |             | (cid:0) τˆint(cid:1) ≈ | e(1) + e(0) | − e(1)−e(0) |     |
|                        |             | Var                    |             | ,           | (4) |
|                        |             |                        | n n         | n           |     |
1 0
i.e.,theNeymanformulawithresidualizedingredients. Covariatesthatpredictoutcomesshrinkthefirst
twoterms;covariatesthatpredicteffectheterogeneityshrinktheunidentifiedgap.
Cluster-randomizedNeymananalysis
When treatment operates at a group level—hubs, markets, maintenance bases—the analyst randomizes
andanalyzesatthatlevel. ForGclusters,cluster-meanNeymanapplieswithGreplacingn. Theestima-
tor contrasts treated and control cluster means, and its design variance is the across-cluster variance of
thosemeans. Theeffectivesamplesizeis G, nottheunderlyingunitcount. Fullyclustereddesignsbuy
robustnessatthepriceofthatreduction. AnOLSwithunit-levelfixedeffectsthatignorestheclusteredas-
signmentyieldsstandarderrorscalibratedtonratherthanG,renderinginferencebadlyanti-conservative.
Designvarianceforpartialclustering: CCVandthetwo-stageclusterbootstrap
Betweenfullunit-levelandfullclusterrandomizationliespartialclustering, whereassignmentprobabili-
tiesvarybetweenclustersbutretainwithin-clustervariation. Abadieetal.(2023)showthattheconven-
8

FromSamplingtoDesign Contreras,Marthe&Orellana-Montini
tional Liang–Zeger (LZ) cluster-robust variance is disastrously conservative here. It implicitly assumes
uniform within-cluster assignment, inflating the variance by a factor proportional to cluster size. They
derivetheexactdesign-basedvarianceandproposetwofeasibleestimators:
Thecausalclustervariance(CCV)isananalyticalbias-adjustmenttotheLZestimatorsatisfying
Var (cid:0) τˆ (cid:1) ≈VˆLZ−∆ , (5)
ccv
where∆ capturesthewithin-clustervarianceofassignmentandpotentialoutcomesviaadesign-consistent
ccv
plug-inestimator.
The two-stage cluster bootstrap (TSCB) targets the same design variance nonparametrically. Given G
clusters, TSCB (i) draws G clusters with replacement; (ii) within each selected cluster, resamples units
to preserve within-cluster assignment structure; and (iii) computes τˆ across B bootstrap replicates. The
empiricalvarianceofthesereplicatesestimatesthedesignvarianceofτˆ.
Bothestimatorsformalizethecoredesignprinciple: within-clustervariationintreatmentisstructural
informationtobespent,notanuisancetobepenalized.
Regressionadjustmentbeyondlinearity: thegeneralizedOaxaca–Blinderestimator
The Lin estimator is linear machinery. Operational outcomes are frequently not: dispatch delays are
counts, component failures are binary, turbulence-related fuel excess is heavy-tailed and non-negative.
The design-based frame does not require abandoning these outcome shapes, but it does discipline how
anonlinearmodelmaybeused. TheresolutionisthegeneralizedOaxaca–BlinderestimatorofGuoand
Basse(2023),extendingthelinearimputationlogicofKline(2011)andLin(2013).
Theconstructionisimputation,notcoefficient-reading.Fitaworkingoutcomemodelµˆ (·)separately
w
withineacharmw ∈ {0,1}—aPoissonregressionforcounts,alogitforfailures,aGammaGLMforheavy-
tailedburn—thenimputebothpotentialoutcomesforeveryunitandaveragetheimputedcontrasts:
τˆgob = 1 ∑ n (cid:16) µˆ (X)−µˆ (X) (cid:17) . (6)
1 i 0 i
n
i=1
Theestimandisstillτ : afactaboutthenassets,ontheoutcome’snaturalscale. Theworkingmodelisa
fp
deviceforprecision,neveraclaimaboutthedata-generatingprocess.
Guo and Basse (2023) show that τˆgob is design-consistent for τ , and asymptotically no less precise
fp
than the difference in means, provided the working model satisfies prediction unbiasedness: within each
arm, the fitted values average to the arm’s observed mean, ∑ (cid:0) Y −µˆ (X) (cid:1) = 0. The condition is
i:Wi =w i w i
where the estimating-equations lineage stops being historical garnish and does load-bearing work. For
anyGLMwithcanonicallinkandanintercept,thescoreequationsarethestatementthatresidualssumto
zerowithinthefittedsample(Godambe,1960).Poissonwithloglink,logitforbinaryoutcomes,Gaussian
withidentitylink: eachsatisfiespredictionunbiasednessbyconstructionofitsownfirst-orderconditions.
The analyst need not verify the condition; the fitting algorithm enforces it. Non-canonical links (probit,
Gamma withlog link)do not enforceit automatically, and Guoand Basse (2023)supply aone-step cali-
brationthatrestoresit.
Theresultroundsoutaclaimmadelooselyinoperationaldata-sciencepracticeandmadeprecisehere:
flexible outcome modeling is compatible with design-based inference. What certifies the standard error
isneverthemodel. Itisthemechanism, withthemodeldemotedtoavariance-reductiondevicewhose
failurecostsprecision,notvalidity. MisspecifythePoissonregressionbadlyandτˆgob remainsconsistent
for τ underthedesign; theonlycasualtyistheprecisiongain. Thisisthenonlinearcounterpartofthe
fp
guarantee Lin (2013) established for interacted least squares, and it fails for the tempting shortcut the
construction exists to replace: reading a treatment coefficient off a nonlinear model and interpreting it
causallyrequiresexactlythedistributionalassumptionsthedesign-basedframewasbuilttoavoid.
9

FromSamplingtoDesign Contreras,Marthe&Orellana-Montini
3 Why Operations and Industry Are Design-Based Environments
Thedesign-basedparadigmisnotmerelyadmissibleinoperationalsettings;itisthenaturaldefault. The
frictions that historically pushed microeconometrics toward superpopulation modeling—convenience
samples from unobserved populations, hidden assignment mechanisms, retrospective studies—are ab-
sentinmodernindustrialassetmanagement. Theelementsdesign-basedinferencerequiresarenatively
generated by corporate infrastructure. We organize the alignment through four reinforcing operational
realities. Each is defensible from theory (Section 2) and, in every case that follows, backed by a specific
result in Section 4. Where the framework promises more than we can demonstrate here—interference-
awareinferenceinrichlynetworkedoperations,design-basedstaggered-adoptioninference—wedeferto
Section5ratherthanoverstatethecase.
Thefleetisthepopulation(n/N =1)
Whenanairlineevaluatesacontinuous-descentprotocol,arailoperatorpilotsapredictivemaintenance
protocol,oralogisticsfirmtestsahullcoating,thedataanalyzeddonotconstituteasample. Theanalyst
observes every asset in the managed pool over the duration of the trial. In the language of Section 2.3,
n/N =1exactly.Thisispreciselywheresampling-basedanddesign-basedframeworksdivergemostcon-
sequentially: thecorrectionterm−(n/N)·S2/ninProposition1ismaximal,andconventionalvariances
τ
omitit.
Theprimarycausalestimandis τ onthisfleetonthisnetworkduringthetrial. Superpopulationar-
fp
guments are sometimes invoked to generalize to “future periods” or upcoming operating seasons. But
treatingfutureflightsasexchangeabledrawsfromanidenticaldistributionignoresthenon-stationarityof
industrialnetworks: seasonalweather,fleetcompositionshifts,andcompetitiveresponse. Extrapolation
isavitalbusinessexercise,butitisfundamentallyaforecastingexercise. Itreliesonstabilityassumptions
thatmustbedefendedonengineeringoreconomicgrounds. Smugglingthatextrapolationintoareflex-
ive robust option obscures the actual uncertainty. The design-based standard error provides the exact,
assumption-free measure of what happened during the trial, serving as the clean baseline from which
forecastingbegins.
Theassignmentmechanismsitsinthedispatchlogs
Observational econometrics recovers the assignment mechanism painstakingly, through structural as-
sumptions,instruments,ordiscontinuities. Inindustrialoperations,themechanismisanexplicit,logged
softwareartifact. Theanalyst(ortheautomatedexperimentationplatformintegratedintotheOperations
ControlCenter)wrotethecodethatgeneratedW.
Thisclarityresolvestheclusteringquestionsthatparalyzeretrospectivework. FollowingAbadieetal.
(2023), clustering ceases to be an ad-hoc diagnostic on residuals. The analyst knows whether treatment
was randomized at the tail number (σ2 = 0), the departure wave, or the regional sub-network, because
she wrote the protocol. Matching the inferential model to the physical assignment log avoids both anti-
conservativeunit-levelmodelsandtheseverepowerpenaltiesofarbitrarycoarseclustering. Oursimula-
tion(Section4.2)priceseachmistakeinminiature: ignoringclusteredassignmentcollapsesnominal95%
coverageto53–57%,andwrong-levelclusteringinflatesconfidenceintervalsby30–50%underheteroge-
neouseffects. Neitherfailurerequiresaresidualdiagnostictoforesee;thevulnerabilityiswrittendirectly
intheassignmentlogs.
Clusterlabelsandpre-assignmentcovariatesyieldhonestvariancereduction
Thedesign-basedframeaccommodatesandrewardsthepre-assignmentcovariatesandclusterlabelsthat
industrialsystemsproduceasaby-productofoperation.Twochannelsofvariancereductionareavailable
withoutnewdistributionalassumptions.
First, absorbing the cluster labels themselves as fixed effects at the assignment level shrinks the true
10

FromSamplingtoDesign Contreras,Marthe&Orellana-Montini
designvarianceunderclusteredandpartiallyclustereddesigns. Themechanismistheeliminationofan
interactionbetweencluster-levelassignmentnoiseandcluster-leveloutcomeheterogeneity. Oursimula-
tion confirms this directly (Section 4.2, Result 6): under partial and temporal cluster designs, absorbing
theassignment-carryinglevelasafixedeffectreducesthetruedesignSDbyroughly25%and55%respec-
tively.
Second, agnostic covariate adjustment via the interacted regression of Lin (2013) shrinks the within-
armvariancesS2 inproportiontothecovariates’explanatorypower.Baselineattributeslikehistoricalfuel
w
burn,enginethermalefficiency,orprior-periodmarketdemand,whichareabundantinmoderntelemetry,
canyieldsubstantialgains. WedonotsimulatetheLinadjustmentdirectly—oursimulationisolatesthe
cluster-structurechannel—butthemechanismisidentical. Precisionisearnedbymatchingtheestimator
notonlytothemechanism,buttothephysicalstructureoverwhichthemechanismoperated.
Partialclusteringisthepervasiveoperationalpattern
Operational changes in asset-heavy industries are rarely executed via a global switch or pure unit-level
randomization. Safety regulation, labor constraints, and software deployment risk dictate a mixture of
localrollouts,opt-incohorts,andhub-by-hubphasing. Theresultingassignmentvectorsare,generically,
partial. Somehubstreatafractionoftheiraircraft,othersnone. Apricingtestisassignedmostlybutnot
whollyatthemarketlevel.
This is the regime Abadie et al. (2023) identify as common and poorly served by convention. Con-
ventionalLiang–Zegerclusterstandarderrorsareextravagantlyconservativehere,refusingtocreditthe
estimator for the within-cluster variation the design created. Deploying the causal cluster variance (5)
or the two-stage cluster bootstrap exploits that variation. Our simulation (Table 4) shows the resulting
confidence intervals are 10–30% narrower than the coarse-clustering hedge, while maintaining nominal
coverage. Because operational production almost always yields partial rather than pure cluster assign-
ment,thisistheregimeinwhichdesign-basedestimatorsmostvisiblyandconsistentlyoutperformcon-
ventionaldefaults.
4 Simulation Evidence
TheclaimsofSections2and3areclaimsaboutcalibration. Conventionalrobuststandarderrorsareexact
underunit-levelrandomizationonacensus. Theyarecatastrophicallyanti-conservativewhenclustered
assignmentisignored. Theyarewastefullyconservativewhenclusteringisimposedatthewronglevel
orinthewrongregime. Andestimatorsmatchedtotheassignmentmechanismrecoverbothhonestyand
power.
Calibrationclaimscanbesettledinaclosedworld. Wethereforebuildone: afixedfinitepopulation
ofpotentialoutcomes,drawnonce,overwhichtheonlyrandomobjectistheassignmentvectorW. This
isexactlythethoughtexperimentofSection2.1. Becausewecompletelyspecifythepopulation,thetrue
design standard deviation of every point estimator is knowable by brute force. We re-randomize W
thousandsoftimesoverthesamefixedunits,andgradeeveryreportedstandarderroragainsttheresult.
Thisoraclecolumndoesnotexistinanyrealdataset;hereitisthearbiteroftruth.
4.1 Designofthestudy
Afixedpopulationwithoperationalstructure
Thepopulationmimicsastylizedregionalnetwork:15markets,eachcontaining4routes,eachrouteflying
6flights,observedover4periods. ThatgivesafullyenumeratedcensusofN =1,440unit-periodsnested
market→route→flight. Apre-treatmentcovariateX (prior-periodfuelburn,intonnes)carriesmarket-
i
androute-levelrandomeffects. Thecontrolpotentialoutcomeislinearinit,Y(0) = β +β (X −X¯)+ε .
i 0 2 i i
11

FromSamplingtoDesign Contreras,Marthe&Orellana-Montini
The cluster structure in X propagates to outcomes, producing a within-market intraclass correlation of
0.23andcorr(X,Y ) =0.90. Clusteringmattersinthisworld,andcovariatesaregenuinelyinformative.
0
Two outcome models span the axis along which robust and cluster standard errors diverge (Abadie
etal.,2023;Wooldridge,2023). Theconstant-effectmodelsets τ = 5foreveryunit(S = 0, theregime
i τ
wheretheNeymanboundistight). Theheterogeneousmodeladdsmarket-levelandidiosyncraticeffect
components: τ = 5+δ +ξ ,yieldingS = 4.63againstwithin-armstandarddeviationsofS = 18.3
i g(i) i τ 0
andS =18.6,withfinite-populationestimandτ =5.34.
1 fp
Theexperimentalcross
Ontoeachfixedpopulationwecrossfourassignmentmechanismswithfourstandard-errorspecifications.
WeestimatebyOLSofYonW (thedifferenceinmeans)andbyOLSabsorbingthedesign’sclusterlevel
asafixedeffect. Themechanismsspantherangeofbetween-clusterassignmentvarianceofAbadieetal.
(2023):
• Simple(complete)randomizationofhalftheunits.
• Fullclusterrandomization: halfofthe60routestreatedwholesale.
• Partialclusterrandomization:everyroutedrawsitsowntreatmentprobability,uniformon[0.25,0.75],
andunitsareassignedBernoulliwithin. Thisgeneratesbothbetween-andwithin-clustervariation
intreatment.
• Temporalclusterrandomizationonmarket×periodblocks. Thismirrorsthedesignusedinswitch-
backexperiments(Bojinovetal.,2023),butweinterpretitherestrictlyasablock-randomizedcluster
designatthemarket-periodlevel.
Thestandard-errorspecificationsaretheanalyst’smenu. HC2(Eicker–Huber–White)equalstheNey-
man bound of Section 2.5 in the plain regression. Liang–Zeger clustering at the correct level is the level
treatmentwasactuallyassigned. Liang–Zegeratawronglevelistypicallythecoarser“clustertobesafe”
habit. The design-based estimator is matched to the mechanism: Neyman for simple randomization; the
causalclustervariance(CCV)andtwo-stageclusterbootstrap(TSCB)ofAbadieetal.(2023)fortheclus-
tereddesigns.
Eachcellissimulated10,000times.TheoracledesignSDpercelliscomputedfrom5,000additionalre-
randomizations. Wegradeeveryspecificationonfourmetrics. Theheadlinediagnosticisthecalibration
ratio: mean reported SE divided by oracle SD. A ratio ≈ 1 is honest, > 1 conservative (wasted power),
<1anti-conservative(overconfidence,thedangerousfailure).Coverageofnominal95%intervalsagainst
τ ,meanCIwidth,andpoweragainstH : τ =0completethescorecard.
fp 0
4.2 Results
Table4reportsthefullcrossfortheheterogeneousmodelandthedifference-in-meansestimand,thecon-
figurationwherethespecificationsdivergemostsharply. Figure1plotsthecalibrationratioandcoverage
foreverycell. Sixresultsorganizetheevidence.
Result1: thepointestimateisnevertheproblem
Acrossallsixteenmodel×mechanism×estimandcells,themeanofτˆ fallswithin0.3%ofτ . Random-
fp
izationdeliversunbiasednessundereverymechanism,exactlyasthedesignguarantees,andnothingthat
followsinvolvesthepointestimateatall. Theentirecontestbetweenspecificationsisacontestoverthe
standard error. This is the paper’s premise made visible: the same coefficient, printed with four differ-
ent standard errors, supports four different inferential claims. At most one of them is calibrated to the
mechanismthatactuallygeneratedthedata.
12

| FromSamplingtoDesign |     |     |     | Contreras,Marthe&Orellana-Montini |     |     |
| -------------------- | --- | --- | --- | --------------------------------- | --- | --- |
Table4:Mainsimulationresults:heterogeneoustreatmenteffects,difference-in-meansestimand,5,000iterationsper
cell. The oracle SD is the true design standard deviation of τˆ under each mechanism (5,000 re-randomizations of
thefixedpopulation). Ratio=meanreportedSE/oracleSD;coveragetargets0.95. TSCBisundefinedunderfull
clustering,whichadmitsnowithin-clustervariationtoresample.
Mechanism(oracleSD) SEspecification MeanSE Ratio Coverage CIwidth Power
| Simple(0.95)          |                          | HC2=Neyman        | 0.97 1.02      | 0.958 | 3.82         | 1.000 |
| --------------------- | ------------------------ | ----------------- | -------------- | ----- | ------------ | ----- |
|                       |                          | LZmarket(wrong)   | 1.45 1.52      | 0.997 | 6.23         | 0.983 |
| Cluster,full(2.66)    |                          | HC2               | 0.97 0.36      | 0.532 | 3.82         | 0.908 |
|                       |                          | LZroute(correct)  | 2.67 1.00      | 0.953 | 10.68        | 0.491 |
|                       |                          | LZmarket(wrong)   | 2.74 1.03      | 0.959 | 11.75        | 0.425 |
|                       |                          | CCV               | 2.64 0.99      | 0.948 | 10.37        | 0.513 |
| Cluster,partial(1.20) |                          | HC2               | 0.97 0.81      | 0.884 | 3.83         | 0.999 |
|                       |                          | LZroute(correct)  | 1.30 1.09      | 0.965 | 5.21         | 0.990 |
|                       |                          | LZmarket(wrong)   | 1.59 1.33      | 0.989 | 6.83         | 0.931 |
|                       |                          | CCV               | 1.17 0.98      | 0.936 | 4.59         | 0.996 |
|                       |                          | TSCB              | 1.20 1.00      | 0.948 | 4.72         | 0.994 |
| Temporalcluster(2.41) |                          | HC2               | 0.98 0.41      | 0.568 | 3.85         | 0.924 |
|                       |                          | LZmarket(correct) | 2.50 1.04      | 0.967 | 10.74        | 0.521 |
|                       |                          | CCV               | 2.12 0.88      | 0.875 | 8.32         | 0.685 |
|                       |                          | TSCB              | 2.27 0.94      | 0.938 | 8.91         | 0.646 |
|                       | anti-conservative        |  conservative     |                |       |              |       |
|                       | (a) SE calibration ratio |                   |                |       | (b) Coverage |       |
| Simple                |                          |                   | Simple         |       |              |       |
| Cluster (full)        |                          |                   | Cluster (full) |       |              |       |
HC2 (robust)
| Cluster (partial) | LZ, correct level |     | Cluster (partial) |     |     |     |
| ----------------- | ----------------- | --- | ----------------- | --- | --- | --- |
LZ, wrong level
CCV
TSCB
Switchback Switchback
|     | 0.35 0.5 | 0.7 1.0 | 1.5 | 0.5 0.6 | 0.7 0.8 | 0.9 1.0 |
| --- | -------- | ------- | --- | ------- | ------- | ------- |
mean reported SE / true design SD (log scale) coverage of nominal 95% intervals
Figure 1: Design-matched estimators hug the calibration line; conventional defaults fail in opposite directions.
Everyspecification,everymechanism(heterogeneousmodel,differenceinmeans). Panel(a):calibrationratio,mean
reported SE over the true design SD, log scale; 1 is exact. Panel (b): coverage of nominal 95% intervals. Ignoring
clustered assignment (HC2 under full and temporal cluster designs) sits far left and covers barely half the time;
wrong-levelclusteringsitsfarright;design-matchedestimatorshugthelinewherevertheyaredefined.
Result2:onacensuswithunit-levelrandomization,theconventionalrobuststandarderroristhedesign
standarderror,and“clusteringtobesafe”isnotsafe
Undersimplerandomization,theHC2standarderrorcoincideswiththefeasibleNeymanbound,asSec-
tion 2.5 promised. Both are essentially exact: calibration ratio 1.00 under constant effects and 1.02 un-
der heterogeneouseffects, coverage 0.95–0.96. Thetheoretical conservatismof theNeyman bound—the
|     | S2/n |     |     | S2  |     |     |
| --- | ---- | --- | --- | --- | --- | --- |
unidentified wedge of Proposition 1—is present but invisible. With = 21.5 and n = 1,440, the
|     | τ   |     |     | τ   |     |     |
| --- | --- | --- | --- | --- | --- | --- |
omittedtermis1.6%ofthetruevariance,underonepercentofthestandarderror. Thisisthehonestsmall
13

FromSamplingtoDesign Contreras,Marthe&Orellana-Montini
printofSection2confirmedbyconstruction. Thedesign-basedcritiqueoftheconventionaldefaultisnot,
inthisregime,thatitsnumberisbadlywrong. Itisthatitswarrantisborrowed. Thenumberhappensto
agreewiththemechanism’s.
Thesamecellcontainsthestudy’sfirstcautionaryresult. Clusteringthesimple-randomizationdesign
at the market level—the reflexive coarse hedge—is roughly harmless under constant effects (ratio 0.98).
Butitinflatesthestandarderrorby52%andtheconfidenceintervalby63%onceeffectscarryamarket-
levelcomponent(ratio1.52,coverage0.997). Nothingabouttheoutcomes’correlationstructurechanged
betweenthetwodesigns. Whatthewrongclusteringpicksupiseffectheterogeneityattheclusterlevel,
preciselythetermAbadieetal.(2023)identify. Itconvertsadecisiveexperimentintoaneedlesslyhedged
one. TheCensusillustrationofSection2.4—atwenty-six-foldinflation—isthisphenomenonatnational
scale. Oursimulatednetworkreproducesitslogicexactly.
Result3: ignoringclusteredassignmentiscatastrophic,andthefailureispredictablefromthelogsalone
Under full route-level clustering, and under the temporal cluster design, the unclustered HC2 standard
error reports roughly 0.97 against true design SDs of 2.66 and 2.41. Calibration ratios of 0.36 and 0.41.
Coverageof53%and57%againstanominal95%.Thisisthedangerousfailuredirection—overconfidence,
not waste—and it required no diagnostic to foresee. The assignment mechanism induces correlation in
W within routes and within market-periods by construction, so the variance calibrated to independent
assignmentiswrongbeforeasingleoutcomeisobserved.
Clustering at the level treatment was assigned repairs coverage completely (ratios 1.00 and 1.04). It
alsorevealsthehonestpriceofthedesign. Withassignmentoperatingon60routesor60market-period
blocks,theeffectivesamplesizeisthenumberofclusters,notn = 1,440. Confidenceintervalswidenby
afactorof2.8. Powerfallsfromaspurious0.91toatruthful0.49. Thedesign-basedframedoesnotmake
thiscostdisappear. Itmakesitvisibleatthedesignstage, whereitcaninformthechoiceofmechanism,
ratherthansurprisetheanalystattheanalysisstage.
Thefixed-effectsarmaddsamechanicalcoda. Absorbingtheassignmentlevelasafixedeffectunder
full clustering leaves the treatment coefficient unidentified, because W is constant within every cluster.
i
Identification,notmerelyvariance,livesattheleveloftheassignmentmechanism.
Result4: partialclusteringiswheredesign-basedestimatorsearntheirkeep
Thepartiallyclustereddesign—eachroutedrawingitsowntreatmentprobabilitywithBernoulliassign-
mentwithin—isthestudy’scenterpiece. Itistheregimeofthestaggeredrolloutsandmixed-levelpricing
testsofSection3,andeveryconventionaloptionfailshereinadifferentdirection. TheunclusteredHC2
isanti-conservative(ratio0.81,coverage0.88): thereisgenuinebetween-routeassignmentvariationitig-
nores. Liang–Zegeratthecorrectlevelisconservative(ratio1.09),andatthemarketlevelbadlyso(ratio
1.33,coverage0.99,powerdownto0.93). TheLZformulaimplicitlytreatsassignmentasconstantwithin
clustersandrefusestocredittheestimatorforthewithin-routevariationthedesigndeliberatelycreated.
Thetwodesign-matchedestimatorsthreadtheneedle. CCVattainsaratioof0.98withcoverage0.936.
TSCBisnearlyexact: ratio1.00,coverage0.948. Bothdeliverconfidenceintervalsroughly10%narrower
thancorrect-levelclusteringandmorethan30%narrowerthanthecoarsehedge,atpower0.99orbetter
againstthewrong-levelspecification’s0.93(Figure3). Figure2showsthefullsamplingdistributionsof
the reported standard errors against the oracle. The conventional options bracket the truth from below
and above. TSCB concentrates tightly on it. Within-cluster variation in treatment is not a nuisance to
bepenalizedbutinformationtobespent, andonlytheestimatorswrittenagainsttheactualmechanism
spendit.
Result5: matchingisnotaslogan,andmismatchescutbothways
The design-based estimators are matched to specific mechanisms. Using them off-label inherits approx-
imation error. Applied to the temporal cluster design, whose assignment law (coin flips on market-
14

| FromSamplingtoDesign |                                    |     |     |                                            |     | Contreras,Marthe&Orellana-Montini |     |     |     |
| -------------------- | ---------------------------------- | --- | --- | ------------------------------------------ | --- | --------------------------------- | --- | --- | --- |
|                      | Reported SE vs the true design SD  |     |     |  partial clustering, heterogeneous effects |     |                                   |     |     |     |
10
|     |     |     | true design SD = 1.20 |     |     |     | HC2 (robust) |     |     |
| --- | --- | --- | --------------------- | --- | --- | --- | ------------ | --- | --- |
LZ, correct level
HC2 concentrates at 0.97
LZ, wrong level
|     | 8   |     | (peak clipped) |     |     |     |     |     |     |
| --- | --- | --- | -------------- | --- | --- | --- | --- | --- | --- |
CCV
TSCB
6
ytisned
4
2
0
|     |     | 1.0 |     | 1.5 | 2.0 |     | 2.5 |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
reported standard error
Figure2: TSCBconcentratesonthetruth; conventionaloptionsbracketitfromaboveandbelow. Samplingdis-
tributionsofthereportedstandarderroracross5,000assignmentsofthepartiallyclustereddesign(heterogeneous
model). ThedashedlineisthetruedesignSD.HC2concentratesbelowthetruth;wrong-levelclusteringscattersfar
aboveit;correct-levelLZismoderatelyconservative;CCVcentersnearthetruthandTSCBconcentratesonit.
|                   | The price of each specification  |                    |                  |  partial clustering, heterogeneous effects |       |                          |             |       |             |
| ----------------- | -------------------------------- | ------------------ | ---------------- | ------------------------------------------ | ----- | ------------------------ | ----------- | ----- | ----------- |
|                   |                                  | (a) Interval width |                  |                                            |       |                          | (b) Power   |       |             |
| HC2 (robust)      |                                  |                    | 3.83  (cov 0.88) |                                            |       |                          |             |       | 0.999       |
| LZ, correct level |                                  |                    | 5.21  (cov 0.96) |                                            |       |                          |             |       | 0.990       |
| LZ, wrong level   |                                  |                    |                  | 6.83  (cov 0.99)                           |       |                          | 0.931       |       |             |
|                   | CCV                              |                    | 4.59  (cov 0.94) |                                            |       |                          |             |       | 0.996       |
|                   | TSCB                             |                    | 4.72  (cov 0.95) |                                            |       |                          |             |       | 0.994       |
|                   | 0                                | 2                  | 4                | 6 8                                        | 0.850 | 0.875 0.900              | 0.925 0.950 | 0.975 | 1.000 1.025 |
|                   |                                  | mean 95% CI width  |                  |                                            |       | power: share rejecting H |             | 0:    | =0          |
Figure3: CCVandTSCBdeliverbothnominalcoverageandnarrowerintervals;everyconventionaloptionbuys
oneatthecostoftheother. Partial-clusteringdesign, heterogeneousmodel. Panel(a): mean95%CIwidth, with
realized coverage in parentheses. Panel (b): power against H : τ = 0. HC2 buys narrow intervals with under-
0
coverage; wrong-level clustering buys coverage with the widest intervals and the lowest power; CCV and TSCB
delivernominalcoverageatintervals10–30%narrowerthantheclusteredalternatives.
period blocks) differs from the cluster-probability model under which CCV is derived, CCV is mildly
anti-conservative (ratio 0.88, coverage 0.875). The resampling-based TSCB imposes less structure and
degradesmoregracefully(ratio0.94,coverage0.938). Liang–Zegerattheblock-carryingmarketlevelre-
mainsthecalibratedchoice(ratio1.04). Thelessonissymmetricwiththepaper’sthesis: inferenceshould
bematchedtothemechanism,andthatdisciplinebindsdesign-basedestimatorstoo.
15

FromSamplingtoDesign Contreras,Marthe&Orellana-Montini
Result6: clusterlabelsarevariancereduction,notjustclusteringtargets
Thefixed-effectsarmrevealsadistinctprecisionchannel. Underpartialclusterrandomizationandunder
the temporal cluster design, absorbing the assignment-carrying level as a fixed effect shrinks the true
designstandarddeviationofτˆitself:from1.20to0.88underpartialclustering,andfrom2.41to1.10under
temporal clustering. The mechanism is elimination of the interaction between cluster-level assignment
noise and cluster-level outcome heterogeneity. On the within-cluster estimator, the plain HC2 standard
erroristhenapproximatelydesign-calibrated(ratios0.99and0.91). Thisisthesamelogicasthecovariate
adjustmentofLin(2013),exercisedonstructuretheanalystalreadyowns:theclusterlabelsinthedispatch
logs,ratherthananynewdistributionalassumption.
4.3 Whattheclosedworldestablishes
The simulations do not, and cannot, establish that operational data in any specific industry behave like
ourdata-generatingprocess. Whattheyestablishisthecalibrationlogicitself,inaworldwherethetruth
iscomputable.
(i) Theconventionalrobuststandarderrorisdesign-validexactlywhereSection2saiditwouldbe: on
acensuswithunit-levelassignment. Itstheoreticalconservatismisnegligibleforlevelmetricswith
modesteffectheterogeneity.
(ii) Both failure modes of conventional practice—under-coverage from ignoring clustered assignment
and over-coverage from wrong-level clustering—are large, opposite in sign, and fully predictable
fromtheassignmentlogswithoutinspectingasingleresidual.
(iii) Inthepartial-clusteringregimethatoperationalrolloutsgenericallyinhabit,theestimatorsofAbadie
etal.(2023)recoverbothnominalcoverageanda10–30%precisiongainoveranyconventionalal-
ternative.
(iv) Absorbing cluster labels as fixed effects at the assignment level directly shrinks the true design
standarddeviationofτˆ. Thisisachannelofvariancereductionearnedfromstructurealreadyinthe
dispatchlogs.
(v) Thedisciplineofmatchinginferencetomechanismappliestodesign-basedtoolsthemselves.
Everyoneofthesefactswasknowablefromthedesignbeforethefirstsimulatedoutcomewasdrawn.
That is the paper’s argument in miniature: the standard error is a property of the mechanism, and the
mechanismisinthelogs.
5 Discussion and Conclusion
Heavy-asset operations present a setup that is standard in industry but structurally distinct from the
surveysettingsthatshapedconventionaleconometrics. Theanalystobserveseveryassetinhermanaged
pool (n/N = 1), controls the code that assigns treatments, and operates within the physical constraints
ofafixedfleetornetworktopology. Atfullenumeration, thetraditionalsampling-basedstandarderror
lacksaphysicalreferentforthetrialathand. Theuncertaintypresentinthedataarisesnotfromdrawing
asamplefromanunobservedpopulation,butfromtheassignmentmechanismitself. Thestandarderror
belongstothere-randomizationstheoperatorcouldhaveproduced.
Recognizing this structural reality changes how experimentation is conducted and evaluated. The
closed-worldevidenceofSection4demonstratesthatmiscalibratedstandarderrorsarenotabstractthe-
oretical defects; they carry direct operational costs. Ignoring clustered assignment creates dangerous
overconfidence, collapsing nominal 95% coverage to barely 50%. Conversely, applying reflexive, coarse
clusteringtosafe-guardagainstresidualcorrelationimposesseverepowerpenalties,inflatingconfidence
16

FromSamplingtoDesign Contreras,Marthe&Orellana-Montini
intervalsbyupto50%andhidinggenuineoperationalgains. Inthepartial-clusteringregimethatindus-
trial rollouts generically inhabit, matching the variance estimator to the logged assignment mechanism
viathecausalclustervarianceortwo-stageclusterbootstrap(Abadieetal.,2023)deliversnominalcover-
agewhilerecovering10–30%inprecisionoverconventionaldefaults. Thestandarderrorisapropertyof
theassignmentmechanism,andthatmechanismisrecordedinthedispatchlogs.
5.1 Estimandsthatdecideandestimandsthattravel
The locality of design-based inference, defended throughout as a virtue, has a sharp edge that surfaces
only when experiments accumulate. The finite-population τ is defined on the outcome’s natural scale
fp
for the units at hand. On a nonlinear scale, that quantity is not a structural constant: it depends on the
covariatecompositionofthepopulationitiscomputedover. Twotrialsofthesameprocedureonfleets
withdifferentbaselinecovariatemixeswillestimategenuinelydifferent τ ’s—ondifferentvalues, with
fp
neitherwrong—eveniftheunderlyingphysicalresponseisidentical(BatteyandEdgar,2026). Thepoint
mattersoperationallybecauseitexplainsaphenomenonanalystsotherwiseattributetofragility: effects
that“move”betweenre-testswhennothingstructuralchanged. Onanonlinearscale, compositiondrift
isenough.
The resolution is not to choose between a local and a transportable estimand but to report both, be-
cause they answer different questions. The finite-population τ (for counts, the difference in rates) is
fp
the decision object: it prices the intervention on this fleet during this trial, with the design-based war-
rant. ThecanonicalparameteroftheworkingGLMfromSection2.5—alograteratio,alogoddsratio—is
the accumulation object: to the extent the link is well chosen, it is the quantity stable across covariate
compositions, hence the one worth carrying between experiments, meta-analyzing, and handing to the
engineeringmodel. Thedualreportcostsnothingbeyondhonestyaboutwhichclaimeachnumbercerti-
fies,mirroringthelabellingdisciplineofSection5.2.
The distinction has its own lineage. Godambe and Thompson (1986) formalized the relationship
between superpopulation parameters and their survey-population counterparts within the estimating-
equations framework: the finite-population quantity is the census solution of the same equations that
definethesuperpopulationparameter. Inthatlanguage,τ isthecensusestimandthatdecides,andthe
fp
canonicalparameteristheequation-definedobjectthattravels. Thedesign-basedframesuppliesthefirst
exactly;theseconditsuppliesconditionally,pricedbythestabilityofthelink—anassumptiontobestated,
exactlyastheextrapolationdisciplineofSection5.3demands.
5.2 TranslatingTheoryintoOperationalPractice
Bringing design-based inference into production requires shifting analytical effort upstream, from post-
hocstatisticalmodelingtoex-anteexperimentaldesign. Foroperationsteamsbuildingorauditingexper-
imentationprograms,thistranslationcondensesintosixcoreprinciples:
1. Declarethetargetestimandexplicitly.Distinguishthefinite-populationcausaleffectτ onthefleet
fp
duringthetrial(Eq.1)fromforward-lookingforecastingclaims. Design-basedinferenceguarantees
exact internal validity for the trial at hand; extrapolating those results to future operating seasons
requiresseparateengineeringoreconomicstabilityassumptionsthatshouldbestatedopenlyrather
thansmuggledintoagenericrobuststandarderror.
2. Treattheassignmentmechanismasaprimarysoftwareartifact. Randomizeatthefinestphysical
leveloperationallyfeasible. Theloggedassignmentcode,randomseeds,andclusterschedulesde-
finetheinferentialmodel.Analysismodulesshouldreaddirectlyfromthesedispatchlogstoensure
estimationneverdriftsfromtheexecuteddesign.
3. Powertheexperimentoffassignmentunits, notrowcounts. Statisticalpowerisboundedbythe
17

FromSamplingtoDesign Contreras,Marthe&Orellana-Montini
numberofindependentrandomizations—thetailnumbers,hubs,ormarket-blocks—notthevolume
ofhigh-frequencytelemetryrowscollectedwithinthem. Millionsofflight-datarowscannotrescue
atrialrandomizedacrossahandfulofregionalbases.
4. Applyvariancereductionthroughdesign-matchedstructure.Incorporatepre-treatmentcovariates
viatheinteractedregressionofLin(2013)ratherthanadditivecontrols,whichcaninadvertentlyde-
grade precision (Freedman, 2008). Where randomization operates across clusters, absorbing the
assignment-level labels as fixed effects directly shrinks the true design variance by eliminating
cluster-levelassignmentnoise.
5. Match clustering strictly to the randomization level. Do not cluster finer than the assignment
level(whichyieldsinvalidinference)orcoarser(whichneedlesslysacrificespower). Underpartial
clustering,deployestimatorsthatexploitwithin-clustertreatmentvariationratherthanpenalizing
it.
6. Audit constrained designs with randomization inference. For heavy-tailed metric distributions
or complex network rollouts, run exact Fisher permutation tests using the platform’s logged as-
signmentgenerator. Permutation p-valuesprovideassumption-freetestvalidityanddoubleasan
automatedpipelineaudit.
Labellingreportedintervalsbytheirsourceofcertification—design-based(backedbytheloggedmech-
anism), sampling-based (backed by a superpopulation assumption), or model-based (backed by functional
specification)—ensuresthatdownstreamdecisionsystemspriceexperimentalinputscorrectly.Inanauto-
matedplatformarchitecture,design-basedreportingconvertsstandarderrorsfromsubjectivediagnostic
decisionsintoverifiableaccountingstatements.
5.3 Boundaries,ObservationalRollouts,andFutureDirections
Thedesign-basedframeworkisnotauniversalreplacementforalleconometricmodeling;itsstrengthlies
initsexplicitboundaries.Designguaranteesbuyassumption-freenessthroughlocality.Whenanoperator
mustevaluatebroadstrategicquestions,suchaslong-runnetworkre-fleetingorstructuralpricingshifts
wheregeneralizabilityisthecentralobjective,design-basedinferenceservesastheuncorruptedhistorical
baselinefromwhichforecastingmodelstakeoff.Similarly,wherethesamplingfractionn/N →0oreffect
heterogeneity is negligible (S2 = 0), conventional robust standard errors and design-based variances
τ
numericallyconverge,makingthepracticalstakesoftheframeworkchoicemodest.
A distinct practical challenge arises when operations are not designed experiments. Operational
changesarefrequentlydictatedbyregulatorymandates,fixedmaintenanceschedules,orfleet-widesoft-
wareupdates.Intheseobservationalsettings,theoperatorlacksacontrolledassignmentmechanism.The
manageriallyrelevantestimandremainsthefinite-populationeffect(1),butthedesignvariancecannotbe
computeddirectlyfromlogs. Here,thehonestpostureistodeclaretheidentifyingvariationexplicitly—
such as parallel trends or as-if-random timing—and price the resulting intervals under those specific
observationalassumptions. Where feasible, operations teamsshouldintroducesmall, low-costrandom-
izationsintoplannedrollouts,suchasstepped-wedgetimingorrandomizedtie-breakers,torecoverthe
design-basedwarrant.
Connectingfinite-populationinferencetoindustrialoperationsopensseveralproductiveresearchav-
enues. First, whiletheNeymanvarianceisinherentlyconservativeduetotheunidentifiedunit-levelef-
fectheterogeneityS2,incorporatingoperatorpriorsandrichcovariatetelemetryintoidentifiedvariance
τ
bounds (Aronow et al., 2014; Ding et al., 2019) could yield strictly tighter confidence intervals without
abandoning design guarantees. Second, extending these framework guarantees to adaptive and bandit-
driven assignment algorithms (Hadad et al., 2021; Johari et al., 2022) will align finite-population theory
with modern continuous-experimentation platforms. Third, developing design-based approaches for
18

FromSamplingtoDesign Contreras,Marthe&Orellana-Montini
structurednetworkinterference—suchashub-and-spokeflightschedulesorrailroutinggraphs(Ugander
etal.,2013;AronowandSamii,2017)—remainsessentialforasset-heavyindustries. Finally,establishing
howdesign-baseduncertaintypropagatesintodownstreamstochasticoptimizationroutines,suchasfleet
assignmentandrevenuemanagementalgorithms,representsacruciallinkbetweencausalinferenceand
operationaldecision-making.
By building inference on the assignment mechanism rather than an imagined superpopulation, ana-
lystsmatchtheirprobabilitymodelstotheactualphysicsofthemanagedsystem. Theresultisaninferen-
tialstandardthatclaimslessonassumptions,butdeliversfargreatersecurityaboutwhattheoperational
datagenuinelyreveal.
References
Alberto Abadie, Susan Athey, Guido W. Imbens, and Jeffrey M. Wooldridge. Sampling-based versus
design-baseduncertaintyinregressionanalysis. Econometrica,88(1):265–296,2020.
Alberto Abadie, Susan Athey, Guido W. Imbens, and Jeffrey M. Wooldridge. When should you adjust
standarderrorsforclustering? QuarterlyJournalofEconomics,138(1):1–35,2023.
PeterM.AronowandJoelA.Middleton. Aclassofunbiasedestimatorsoftheaveragetreatmenteffectin
randomizedexperiments. JournalofCausalInference,1(1):135–154,2013.
Peter M. Aronow and Cyrus Samii. Estimating average causal effects under general interference, with
applicationtoasocialnetworkexperiment. AnnalsofAppliedStatistics,11(4):1912–1947,2017.
PeterM.Aronow,DonaldP.Green,andDonaldK.K.Lee. Sharpboundsonthevarianceinrandomized
experiments. AnnalsofStatistics,42(3):850–871,2014.
Susan Athey and Guido W. Imbens. The econometrics of randomized experiments. In Abhijit V. Baner-
jee and Esther Duflo, editors, Handbook of Economic Field Experiments, volume 1, pages 73–140. North-
Holland,2017.
SusanAtheyandGuidoW.Imbens. Design-basedanalysisindifference-in-differencessettingswithstag-
geredadoption. JournalofEconometrics,226(1):62–79,2022.
Heather Battey and Charlotte Edgar. Treatment effect: a critique, 2026. URL https://arxiv.org/abs/
2601.15467.
Iavor Bojinov, David Simchi-Levi, and Jinglong Zhao. Design and analysis of switchback experiments.
ManagementScience,69(7):3759–3777,2023.
Francisco Cribari-Neto, Silvia L. P. Ferrari, and Gauss M. Cordeiro. Improved heteroskedasticity-
consistentcovariancematrixestimators. Biometrika,87(4):907–918,2000.
Alex Deng, Ulf Knoblich, and Jiannan Lu. Applying the delta method in metric analytics: A practical
guide with novel ideas. In Proceedings of the 24th ACM SIGKDD International Conference on Knowledge
Discovery&DataMining,pages233–242,2018.
PengDing. AFirstCourseinCausalInference. ChapmanandHall/CRC,BocaRaton,FL,2024.
PengDing,AviFeller,andLukeMiratrix. Decomposingtreatmenteffectvariation. JournaloftheAmerican
StatisticalAssociation,114(525):304–317,2019.
RonaldA.Fisher. TheDesignofExperiments. OliverandBoyd,Edinburgh,1935.
19

FromSamplingtoDesign Contreras,Marthe&Orellana-Montini
DavidA.Freedman. Onregressionadjustmentstoexperimentaldata. AdvancesinAppliedMathematics,40
(2):180–193,2008.
V. P. Godambe. An optimum property of regular maximum likelihood estimation. The Annals of Mathe-
maticalStatistics,31(4):1208–1211,1960.
V.P.GodambeandM.E.Thompson. Estimatingequationsinthepresenceofanuisanceparameter. The
AnnalsofStatistics,2(3):568–571,1974.
V.P.GodambeandM.E.Thompson. Parametersofsuperpopulationandsurveypopulation: Theirrela-
tionshipsandestimation. InternationalStatisticalReview,54(2):127–138,1986.
Kevin Guo and Guillaume Basse. The generalized Oaxaca-Blinder estimator. Journal of the American
StatisticalAssociation,118(541):524–536,2023.
Vitor Hadad, David A. Hirshberg, Ruohan Zhan, Stefan Wager, and Susan Athey. Confidence intervals
for policy evaluation in adaptive experiments. Proceedings of the National Academy of Sciences, 118(15):
e2014602118,2021.
Guido W. Imbens and Donald B. Rubin. Causal Inference for Statistics, Social, and Biomedical Sciences: An
Introduction. CambridgeUniversityPress,Cambridge,2015.
Ramesh Johari, Pete Koomen, Leonid Pekelis, and David Walsh. Always valid inference: Continuous
monitoringofA/Btests. OperationsResearch,70(3):1806–1821,2022.
PatrickKline. Oaxaca-blinderasareweightingestimator. AmericanEconomicReview: Papers&Proceedings,
101(3):532–537,2011.
XinranLiandPengDing. Generalformsoffinitepopulationcentrallimittheoremswithapplicationsto
causalinference. JournaloftheAmericanStatisticalAssociation,112(520):1759–1769,2017.
XinranLi,PengDing,andDonaldB.Rubin. Asymptotictheoryofrerandomizationintreatment-control
experiments. ProceedingsoftheNationalAcademyofSciences,115(37):9157–9162,2018.
WinstonLin. Agnosticnotesonregressionadjustmentstoexperimentaldata: ReexaminingFreedman’s
critique. AnnalsofAppliedStatistics,7(1):295–318,2013.
JamesG.MacKinnonandHalbertWhite.Someheteroskedasticity-consistentcovariancematrixestimators
withimprovedfinitesampleproperties. JournalofEconometrics,29(3):305–325,1985.
KariLockMorganandDonaldB.Rubin. Rerandomizationtoimprovecovariatebalanceinexperiments.
AnnalsofStatistics,40(2):1263–1282,2012.
JerzyNeyman. Ontheapplicationofprobabilitytheorytoagriculturalexperiments.Essayonprinciples.
Section 9. Statistical Science, 5(4):465–472, 1990. Translated and edited by D. M. Dabrowska and T. P.
Speed;originalworkpublished1923.
Donald B. Rubin. Estimating causal effects of treatments in randomized and nonrandomized studies.
JournalofEducationalPsychology,66(5):688–701,1974.
JohanUgander,BrianKarrer,LarsBackstrom,andJonKleinberg. Graphclusterrandomization: Network
exposure to multiple universes. In Proceedings of the 19th ACM SIGKDD International Conference on
KnowledgeDiscoveryandDataMining,pages329–337,2013.
JeffreyM.Wooldridge.Whatisastandarderror?(andhowshouldwecomputeit?).JournalofEconometrics,
237(2):105517,2023.
20

| FromSamplingtoDesign |     |             |     |     |                    |     |     |     |                | Contreras,Marthe&Orellana-Montini |     |     |     |     |
| -------------------- | --- | ----------- | --- | --- | ------------------ | --- | --- | --- | -------------- | --------------------------------- | --- | --- | --- | --- |
| A Proof              | of  | Proposition |     |     | 1 (Sampling–Design |     |     |     | Interpolation) |                                   |     |     |     |     |
WederivetheinterpolationformulafromAbadieetal.(2020)viaastraightforwardapplicationofthelaw
oftotalvariance.
Letthepopulationconsistof N fixedunits. Asampleofsizenisdrawnbysimplerandomsampling
withoutreplacement. Let R ∈ {0,1}indicatewhetherunitiissampled,with R = (R ,...,R ). Within
|     |     |     | i   |     |     |     |     |     |     |     |     | 1   | N   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
thesampledunits,n areassignedtotreatment(W =1)andn = n−n tocontrol(W =0)bycomplete
|     |     | 1   |     |     |     |     | i   |     | 0   | 1   |     | i   |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
randomization. LetW = (W ,...,W ) betheassignmentvectorfortheentirepopulation,withW = 0
|     |     |     | 1   |     | N   |     |     |     |     |     |     |     |     | i   |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
=0.
| automaticallyifR |     | i   |     |     |     |     |     |     |     |     |     |     |     |     |
| ---------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Theestimatoristhesampledifferenceinmeans:
|     |     |     |     |        | 1 ∑ N |     | 1   | ∑ N |         |     |     |     |     |     |
| --- | --- | --- | --- | ------ | ----- | --- | --- | --- | ------- | --- | --- | --- | --- | --- |
|     |     |     |     | τˆdm = |       | RWY | −   | R   | (1−W)Y. |     |     |     |     |     |
|     |     |     |     |        |       | i i | i   |     | i       | i i |     |     |     |     |
|     |     |     |     |        | n 1   |     | n   | 0   |         |     |     |     |     |     |
|     |     |     |     |        | i=1   |     |     | i=1 |         |     |     |     |     |     |
1 ∑N
We want its variance around the population average treatment effect τ = (Y(1)−Y(0)). By
|     |     |     |     |     |     |     |     |     |     | pop | N   | i=1 i | i   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ----- | --- | --- |
thelawoftotalvariance,conditioningonthesamplingvectorR:
|     |     |     |         |                | (cid:104) |              | (cid:1)(cid:105) |      | (cid:16) (cid:104) |     | (cid:105)(cid:17) |     |     |     |
| --- | --- | --- | ------- | -------------- | --------- | ------------ | ---------------- | ---- | ------------------ | --- | ----------------- | --- | --- | --- |
|     |     |     | (cid:0) | τˆdm(cid:1) =E |           | (cid:0) τˆdm | |                | +Var | E τˆdm             | |   |                   |     |     |     |
|     |     |     | Var     |                | Var       |              | R                |      |                    | R   | .                 |     |     | (7) |
Considerthefirstterm. Conditionalon R, thesampleisfixed, andtheonlysourceofrandomnessis
the assignment mechanism W among the n units. This is exactly Neyman’s finite-population setup for
Lets2, s2,ands2 bethesamplevariancesofY(1),Y(0),and = Y(1)−Y(0)within
| thesamplepool. |     |                                          |     |     |          |     |            |     | i    | i   | τ i | i   | i   |     |
| -------------- | --- | ---------------------------------------- | --- | --- | -------- | --- | ---------- | --- | ---- | --- | --- | --- | --- | --- |
|                |     |                                          | 1 0 | τ   |          |     |            |     |      |     |     |     |     |     |
| thesamplepool. |     | Neyman’sexactdesignvarianceformulagives: |     |     |          |     |            |     |      |     |     |     |     |     |
|                |     |                                          |     |     | (cid:0)  |     | (cid:1) s2 | s2  | s2   |     |     |     |     |     |
|                |     |                                          |     |     | Var τˆdm | | R | = 1        | + 0 | − τ. |     |     |     |     |     |
|                |     |                                          |     |     |          |     | n 1        | n 0 | n    |     |     |     |     |     |
Simple random samplingis unbiased for population moments. Taking the expectationover all possible
sample draws yields E[s2] = S2, E[s2] = S2, and E[s2] = S2, where S2, S2, and S2 are the population
|                         |     |     | 1   | 1   | 0                | 0   | τ                |       | τ   | 1   | 0   | τ   |     |     |
| ----------------------- | --- | --- | --- | --- | ---------------- | --- | ---------------- | ----- | --- | --- | --- | --- | --- | --- |
| variancesovertheNunits. |     |     | So: |     |                  |     |                  |       |     |     |     |     |     |     |
|                         |     |     |     |     | (cid:104)        |     | (cid:1)(cid:105) | S 2 S | 2 S | 2   |     |     |     |     |
|                         |     |     |     | E   | Var (cid:0) τˆdm | | R | =                | 1 +   | 0 − | τ . |     |     |     | (8) |
|                         |     |     |     |     |                  |     |                  | n n   | n   |     |     |     |     |     |
|                         |     |     |     |     |                  |     |                  | 1     | 0   |     |     |     |     |     |
Nowthesecondtermin(7). Theconditionalexpectationof τˆdm given R isthesampleaveragetreat-
menteffect(SATE):
|     |     |     | (cid:104) | (cid:105) | N   |             |     |         | N   |       |        |     |     |     |
| --- | --- | --- | --------- | --------- | --- | ----------- | --- | ------- | --- | ----- | ------ | --- | --- | --- |
|     |     | E   |           |           | 1 ∑ | (cid:0)     |     | (cid:1) | 1 ∑ |       |        |     |     |     |
|     |     |     | τˆdm |    | R =       |     | R Y(1)−Y(0) |     | =       |     | R τ = | τ¯     | .   |     |     |
|     |     |     |           |           | n   | i i         | i   |         | n   | i i   | sample |     |     |     |
|     |     |     |           |           | i=1 |             |     |         | i=1 |       |        |     |     |     |
Thevarianceofthistermacrossrandomsamplesofsizenfromafinitepopulationofsize N followsthe
standardformulaforsamplingwithoutreplacement:
|     |     |     |     | (cid:16) (cid:104) |     | (cid:105)(cid:17) |           |         | S 2 (cid:16) | n(cid:17) |     |     |     |     |
| --- | --- | --- | --- | ------------------ | --- | ----------------- | --------- | ------- | ------------ | --------- | --- | --- | --- | --- |
|     |     |     |     | E τˆdm             | |   | =Var              | (cid:0)   | (cid:1) | = τ          | 1−        |     |     |     |     |
|     |     |     | Var |                    | R   |                   | τ¯ sample |         |              |           | .   |     |     | (9) |
|     |     |     |     |                    |     |                   |           |         | n            | N         |     |     |     |     |
21

| FromSamplingtoDesign |     |     |     |     |     |     |     |     | Contreras,Marthe&Orellana-Montini |
| -------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --------------------------------- |
Substituting(8)and(9)into(7)yields:
|     |     |     |     |                     | (cid:32) |       | (cid:33) |              |           |
| --- | --- | --- | --- | ------------------- | -------- | ----- | -------- | ------------ | --------- |
|     |     |     |     | (cid:0) τˆdm(cid:1) | S        | 2 S 2 | S 2      | S 2 (cid:16) | n(cid:17) |
|     |     |     | Var | =                   |          | 1 + 0 | − τ      | + τ          | 1−        |
|     |     |     |     |                     | n        | n     | n        | n            | N         |
|     |     |     |     |                     |          | 1 0   |          |              |           |
|     |     |     |     |                     | S2       | S2    | S2       |              |           |
n τ.
|     |     |     |     | =   | 1 + | 0 − | ·   |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|     |     |     |     |     | n   | n   | N n |     |     |
|     |     |     |     |     | 1   | 0   |     |     |     |
Thiscompletestheproof,andmapsanyempiricalconfigurationontoasinglesamplingfractionscale.
| B Wider | Catalog |     | of Design-Based |     |     |     | Estimators |     |     |
| ------- | ------- | --- | --------------- | --- | --- | --- | ---------- | --- | --- |
ThissectiongeneralizesthebaselineresultsofSection2.5tobroaderrandomizationmechanisms,network
constraints,andplatformvariationsencounteredinindustrialoperations.
| B.1 Varyingassignmentprobabilities: |     |     |     |     |     | Horvitz–ThompsonandHájek |     |     |     |
| ----------------------------------- | --- | --- | --- | --- | --- | ------------------------ | --- | --- | --- |
When p = Pr(W = 1 | design) varies across units, unweighted differences are biased. The Horvitz–
| i   | i   |     |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Thompson(HT)estimatorinverselyweights:
|     |     |     |     |        |     | (cid:18) |        |     | (cid:19) |
| --- | --- | --- | --- | ------ | --- | -------- | ------ | --- | -------- |
|     |     |     |     |        | 1 n | W        | Y (1−W | )Y  |          |
|     |     |     |     | τˆHT = | ∑   | i        | i −    | i i |          |
.
|     |     |     |     |     | n   | p   | 1−p |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|     |     |     |     |     | i=1 |     | i   | i   |     |
Itisexactlydesign-unbiased,butoftenhigh-varianceduetoweightinstability. TheHájekratioestimator
dividesbytherealizedsumofweightswithineacharm,
|     |     |     |         | ∑   |            |     | ∑ (1−W)Y/(1−p |     | )   |
| --- | --- | --- | ------- | --- | ---------- | --- | ------------- | --- | --- |
|     |     |     |         |     | i WY/p i i | i   | i             | i i | i   |
|     |     |     | τˆHájek | =   |            | −   |               |     | ,   |
|     |     |     |         | ∑   | W/p        |     | ∑ (1−W)/(1−p  |     | )   |
|     |     |     |         |     | i i        | i   | i             | i   | i   |
andisasymptoticallydesign-unbiasedwithtypicallymuchlowervariance.
| B.2 Exactnonparametricp-values: |     |     |     |     | Fisherrandomizationtests |     |     |     |     |
| ------------------------------- | --- | --- | --- | --- | ------------------------ | --- | --- | --- | --- |
Whenoutcomesareheavilyskewedordiscrete(maintenancedelays, incidentcounts, tail-endfuelover-
burns),normalapproximationscollapse. UnderthesharpnullY(1) = Y(0) = Y foralli,thepotential-
|     |     |     |     |     |     |     |     | i   | i i |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
outcomevectorisfullyrevealed. ForanyteststatisticT(W,Y),theexact p-valueis
|     |     |     |     | 1 M | (cid:110)(cid:12) |     | (cid:12)       | (cid:12)          | (cid:12) (cid:111) |
| --- | --- | --- | --- | --- | ----------------- | --- | -------------- | ----------------- | ------------------ |
|     |     |     | =   | ∑   | I (cid:12)T(W     | (m) | ,Y) (cid:12) ≥ | (cid:12)T(Wobs,Y) | (cid:12)           |
|     |     |     | p   |     | (cid:12)          |     | (cid:12)       | (cid:12)          | (cid:12) ,         |
M
m=1
withW(m) drawnfromtheloggedassignmentmechanism. This p-valueisexactfortherealizedfleetat
sizen,independentoftailbehaviorormodelcorrectness.
B.3 Staggered-adoptiondifference-in-differences
With controlled adoption periods A ∈ {1,...,T}, the design-based framework of Athey and Imbens
i
(2022)treatsthedistributionof Aasthesolerandomobject. Theestimandisaweightedcombinationof
|     |     | =   | (A  | ≤ t)−Y | (A  | > t). |     |     |     |
| --- | --- | --- | --- | ------ | --- | ----- | --- | --- | --- |
unit-period contrasts τ it Y it i it i The design variance follows from the known per-
mutationdistributionof A,avoidingthenegative-weightingpathologiesofTWFEunderheterogeneous
effects.
22

FromSamplingtoDesign Contreras,Marthe&Orellana-Montini
B.4 Switchbackandinterference-awaredesigns
Inhigh-interferencesettings, temporalswitchbackdesignspartitionthehorizonintoblocks t = 1,...,T
(e.g.,alternatinghub-widetreatmentevery6hours),shiftingtheunitofrandomizationtotheblock.When
blocksaregroupedtoabsorbcarryovereffects,thecluster-NeymanframeworkofSection2.5applies,with
variancetakenacrosstemporalblocks.
B.5 Platform-specificadjustments
IndustrialplatformsroutinelydeployallocationwrappersthatmodifythecoreNeymanframework:
• Bernoulliassignment.Independentunitassignmentwithconstantpyieldsarandomn .Conditional-
1
on-n variancerecoverstheNeymanboundasymptotically,butexactinferencemustincorporatethe
1
variationinarmsizes.
• Rerandomization. Rejecting draws with large pre-treatment imbalance truncates the assignment
space. Thedesignvarianceisreducedbyapositivesemi-definitematrixproportionaltothebalance
criterion(MorganandRubin,2012;Lietal.,2018).
• Ratiometrics. For θ = ∑Y/∑X (fuelperblockhour,costperASM),thedesignvarianceisNey-
i i
manappliedtothelinearizedresidualsu =Y −θX (Dengetal.,2018).
i i i
23