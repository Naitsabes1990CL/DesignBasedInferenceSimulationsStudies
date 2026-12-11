Econometrica,Vol.88,No.1(January,2020),265–296
SAMPLING-BASEDVERSUSDESIGN-BASEDUNCERTAINTY
INREGRESSIONANALYSIS
ALBERTOABADIE
MassachusettsInstituteofTechnologyandNBER
SUSANATHEY
GraduateSchoolofBusiness,StanfordUniversityandNBER
GUIDOW.IMBENS
GraduateSchoolofBusinessandDepartmentofEconomics,StanfordUniversityandNBER
JEFFREYM.WOOLDRIDGE
DepartmentofEconomics,MichiganStateUniversity
Consideraresearcherestimatingtheparametersofaregressionfunctionbasedon
dataforall50statesintheUnitedStatesorondataforallvisitstoawebsite.Whatis
theinterpretationoftheestimatedparametersandthestandarderrors?Inpractice,re-
searcherstypicallyassumethatthesampleisrandomlydrawnfromalargepopulation
ofinterestandreportstandarderrorsthataredesignedtocapturesamplingvariation.
Thisiscommoneveninapplicationswhereitisdifficulttoarticulatewhatthatpop-
ulation of interest is, and how it differs from the sample. In this article, we explore
analternativeapproachtoinference,whichispartlydesign-based.Inadesign-based
setting,thevaluesofsomeoftheregressorscanbemanipulated,perhapsthrougha
policyintervention.Design-baseduncertaintyemanatesfromlackofknowledgeabout
thevaluesthattheregressionoutcomewouldhavetakenunderalternativeinterven-
tions.Wederivestandarderrorsthataccountfordesign-baseduncertaintyinsteadof,
orinadditionto,sampling-baseduncertainty.Weshowthatourstandarderrorsingen-
eralaresmallerthantheusualinfinite-populationsampling-basedstandarderrorsand
provideconditionsunderwhichtheycoincide.
KEYWORDS: Finite population, potential outcomes, descriptive and causal esti-
mands.
1. INTRODUCTION
INTHEDOMINANTAPPROACHtoinferenceinthesocialsciences,uncertaintyaboutpop-
ulation parameters is induced by random sampling from the population. Moreover, it is
typically assumed that the sample comprises only a small fraction of the population of
interest. This perspective is a natural and attractive one in many instances. For exam-
ple, if one analyzes individual-level data from the U.S. Current Population Survey, the
AlbertoAbadie:abadie@mit.edu
SusanAthey:athey@stanford.edu
GuidoW.Imbens:imbens@stanford.edu
JeffreyM.Wooldridge:wooldri1@msu.edu
Wearegratefulfor commentsbyDaronAcemoglu,JoshuaAngrist,MatiasCattaneo, AlexLenk,Jonas
Metzger,EvanMunro,MichaelPollmann,JimPoterba,KarthikRajkumar,TymonSłoczyn´ski,BasWerker,
andseminarparticipantsatMicrosoftResearch,Michigan,BrownUniversity,MIT,Stanford,Princeton,NYU,
Columbia,TilburgUniversity,theTinbergenInstitute,AmericanUniversity,Montreal,MichiganState,Mary-
land,PompeuFabra,CarlosIII,andUniversityCollegeLondon,threereferees,andespeciallyfordiscussions
withGaryChamberlain.Anearlierversionofthispapercirculatedunderthetitle“FinitePopulationCausal
StandardErrors”(Abadie,Athey,Imbens,andWooldridge(2014)).
©2020TheEconometricSociety https://doi.org/10.3982/ECTA12675

 14680262, 2020, 1, Downloaded from https://onlinelibrary.wiley.com/doi/10.3982/ECTA12675 by Vrije Universiteit Amsterdam Library, Wiley Online Library on [04/04/2024]. See the Terms and Conditions (https://onlinelibrary.wiley.com/terms-and-conditions) on Wiley Online Library for rules of use; OA articles are governed by the applicable Creative Commons License
| 266 | ABADIE,ATHEY,IMBENS,ANDWOOLDRIDGE |     |     |     |     |     |     |     |
| --- | --------------------------------- | --- | --- | --- | --- | --- | --- | --- |
Panel Study of Income Dynamics, or the one percent public-use sample from the U.S.
Census, it is natural to regard the sample as a small random subset of the population of
interest. In many other settings, however, this sampling perspective is less appropriate.
For example, Manski and Pepper (2018) wrote, “Random sampling assumptions, how-
ever,arenotnaturalwhenconsideringstatesorcountiesasunitsofobservation.”Inthis
article, we provide an alternative framework for the interpretation of uncertainty in re-
gression analysis regardless of whether a substantial fraction of the population or even
the entire population is included in the sample. While our framework accommodates
sampling-based uncertainty, it also takes into account design-based uncertainty, which
ariseswhentheparameterofinterestisdefinedintermsoftheunobservedoutcomesthat
some units would attain under a certain intervention. Design-based uncertainty is often
explicitlyaccountedforintheanalysisofrandomizedexperimentswhereitisthebasisof
randomizationinference(Neyman,(1923/1990),Rosenbaum,(2002),ImbensandRubin
(2015)),butitisrarelyexplicitlyacknowledgedinregressionanalysesor,moregenerally,
inobservationalstudies(exceptionsincludeSamiiandAronow(2012),Freedman(2008),
Lu(2016),Lin(2013)).
Toillustratethedifferencesbetweensampling-basedinferenceanddesign-basedinfer-
ence,considertwosimpleexamples.IntheexampleofTableI,thereisafinitepopulation
consisting of n units with each unit characterized by a pair of variables, Y and Z. Con-
|     |     |     |     |     |     |     |     | i i |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
sideranestimandthatisafunctionofthefullsetofpairs{(Y(cid:2)Z)}n .Uncertaintyabout
|     |     |     |     |     |     | i i | i=1 |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
suchanestimandariseswhenweobservethevalues(Y(cid:2)Z)onlyforasample,thatis,for
i i
asubsetofthepopulation.InTableI,inclusionofunitiinasampleiscodedbythebinary
∈{0(cid:2)1}.Anestimatorisafunctionoftheobserveddata,{(R(cid:2)RY(cid:2)RZ)}n
| variableR i |     |     |     |     |     |     | i   | i i i i i=1 . |
| ----------- | --- | --- | --- | --- | --- | --- | --- | ------------- |
Sampling-based inference uses information about the process that determines the sam-
plingindicatorsR (cid:2)(cid:3)(cid:3)(cid:3)(cid:2)R toassessthevariabilityofestimatorsacrossdifferentsamples.
1 n
ThesecondandthirdsetsofcolumnsinTableIdepictsuchalternativesamples.TableII
depictsadifferentscenarioinwhichweobserve,foreachunitinthepopulation,thevalue
ofoneoftwopotentialoutcomevariables,eitherY∗(1)orY∗(0),butnotboth.Thebinary
| ∈{0(cid:2)1}indicateswhichpotentialoutcomeweobserve.Consideranestimand |     |     |     |     | i   | i   |     |     |
| ---------------------------------------------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- |
variableX
i
thatisafunctionofthefullsetoftriples{(Y∗(1)(cid:2)Y∗(0)(cid:2)X)}n .Asbefore,anestimator
|     |     |     |     | i   | i   | i i=1 |     |     |
| --- | --- | --- | --- | --- | --- | ----- | --- | --- |
isafunctionoftheobserveddata,thepairs(X(cid:2)Y),fori=1(cid:2)(cid:3)(cid:3)(cid:3)(cid:2)n,whereY =Y∗(X)is
|     |     |     |     | i   | i   |     |     | i i |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
i
therealizedvalue.Design-basedinferenceusesinformationabouttheprocessthatdeter-
mines the assignments X (cid:2)(cid:3)(cid:3)(cid:3)(cid:2)X to assess the variability of estimators across different
|     |     | 1   | n   |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
samples.ThesecondandthirdsetsofcolumnsinTableIIdepictsuchalternativesamples.
Moregenerally,wecanhavemissingdataprocessesthatcombinefeaturesofthesetwo
examples,withsomeunitsnotincludedinthesampleatall,andwithsomeofthevariables
TABLEI
SAMPLING-BASEDUNCERTAINTY((cid:2)ISOBSERVED,?ISMISSING)
ActualSample AlternativeSampleI AlternativeSampleII (cid:3)(cid:3)(cid:3)
| Unit Yi   | Zi      | Ri  | Yi  | Zi  | Ri  | Yi  | Zi  | Ri (cid:3)(cid:3)(cid:3) |
| --------- | ------- | --- | --- | --- | --- | --- | --- | ------------------------ |
| 1 (cid:2) | (cid:2) | 1   | ?   | ?   | 0   | ?   | ?   | 0 (cid:3)(cid:3)(cid:3)  |
| 2 ?       | ?       | 0   | ?   | ?   | 0   | ?   | ?   | 0 (cid:3)(cid:3)(cid:3)  |
3 ? ? 0 (cid:2) (cid:2) 1 (cid:2) (cid:2) 1 (cid:3)(cid:3)(cid:3)
| 4 ? | ?   | 0   | (cid:2) | (cid:2) | 1   | ?   | ?   | 0 (cid:3)(cid:3)(cid:3) |
| --- | --- | --- | ------- | ------- | --- | --- | --- | ----------------------- |
(cid:3) (cid:3) (cid:3) (cid:3) (cid:3) (cid:3) (cid:3) (cid:3) (cid:3) (cid:3)
(cid:3) (cid:3) (cid:3) (cid:3) (cid:3) (cid:3) (cid:3) (cid:3) (cid:3) (cid:3)
(cid:3) (cid:3) (cid:3) (cid:3) (cid:3) (cid:3) (cid:3) (cid:3) (cid:3) (cid:3) (cid:3)(cid:3)(cid:3)
(cid:2) (cid:2)
| n   |     | 1   | ?   | ?   | 0   | ?   | ?   | 0 (cid:3)(cid:3)(cid:3) |
| --- | --- | --- | --- | --- | --- | --- | --- | ----------------------- |

 14680262, 2020, 1, Downloaded from https://onlinelibrary.wiley.com/doi/10.3982/ECTA12675 by Vrije Universiteit Amsterdam Library, Wiley Online Library on [04/04/2024]. See the Terms and Conditions (https://onlinelibrary.wiley.com/terms-and-conditions) on Wiley Online Library for rules of use; OA articles are governed by the applicable Creative Commons License
|     |     | SAMPLING-BASEDVERSUSDESIGN-BASEDUNCERTAINTY |     |     |     |     | 267 |
| --- | --- | ------------------------------------------- | --- | --- | --- | --- | --- |
TABLEII
DESIGN-BASEDUNCERTAINTY((cid:2)ISOBSERVED,?ISMISSING)
ActualSample AlternativeSampleI AlternativeSampleII (cid:3)(cid:3)(cid:3)
Unit Y ∗ (1) Y ∗ (0) Xi Y ∗ (1) Y ∗ (0) Xi Y ∗ (1) Y ∗ (0) Xi (cid:3)(cid:3)(cid:3)
|     | i       | i       | i       | i       | i       | i       |                       |
| --- | ------- | ------- | ------- | ------- | ------- | ------- | --------------------- |
|     | (cid:2) |         | (cid:2) |         |         | (cid:2) |                       |
| 1   |         | ? 1     |         | ? 1     | ?       | 0       | (cid:3)(cid:3)(cid:3) |
|     |         | (cid:2) |         | (cid:2) |         | (cid:2) |                       |
| 2   | ?       | 0       | ?       | 0       | ?       | 0       | (cid:3)(cid:3)(cid:3) |
|     |         | (cid:2) | (cid:2) |         | (cid:2) |         |                       |
| 3   | ?       | 0       |         | ? 1     |         | ? 1     | (cid:3)(cid:3)(cid:3) |
|     |         | (cid:2) |         | (cid:2) | (cid:2) |         |                       |
| 4   | ?       | 0       | ?       | 0       |         | ? 1     | (cid:3)(cid:3)(cid:3) |
(cid:3) (cid:3) (cid:3) (cid:3) (cid:3) (cid:3) (cid:3) (cid:3) (cid:3) (cid:3) (cid:3) (cid:3) (cid:3) (cid:3) (cid:3) (cid:3) (cid:3) (cid:3) (cid:3) (cid:3)
(cid:3) (cid:3) (cid:3) (cid:3) (cid:3) (cid:3) (cid:3) (cid:3) (cid:3) (cid:3) (cid:3)(cid:3)(cid:3)
| n   | (cid:2) | ? 1 | ?   | (cid:2) 0 | ?   | (cid:2) 0 | (cid:3)(cid:3)(cid:3) |
| --- | ------- | --- | --- | --------- | --- | --------- | --------------------- |
notobservedforthesampledunits.Articulatingboththeexactnatureoftheestimandof
interestandthesourceofuncertaintythatmakesanestimatorstochasticisacrucialfirst
steptovalidinference.Forthispurpose,itwillbeusefultodistinguishbetweendescriptive
estimands,whereuncertainty stemssolelyfromnotobservingallunitsinthe population
of interest, and causal estimands, where the uncertainty stems, at least partially, from
unobservabilityofsomeofthepotentialoutcomes.
Themainformalcontributionofthisarticleistogeneralizetheresultsfortheapproxi-
matevarianceformultiplelinearregressionestimatorsassociatedwiththeworkbyEicker
(1967),Huber(1967),andWhite (1980a,1980b,1982),EHWfromhereon,intwoways.
First, our framework allows for sampling from a finite population, whereas the EHW
resultsassumerandomsamplingfromaninfinitepopulation.Second,ourframeworkex-
plicitly takes into account design-based uncertainty. Incorporating these generalizations
requiresdevelopinganewframeworkforregressionanalysis,nestingasspecialcasesthe
Neyman(1923/1990)analysisofrandomizedexperimentswithbinarytreatments,aswell
asthegeneralizationstorandomizedexperimentswithadditionalregressorsinSamiiand
Aronow (2012), Freedman (2008), and Lin (2013). We show that in large samples, the
widely used EHW robust standard errors are conservative, and only correct in special
cases. Moreover, we show that the presence of attributes—that is, characteristics of the
units fixed in our repeated sampling thought experiments—can be exploited to improve
ontheEHWvarianceestimator,andweproposevarianceestimatorsthatdoso.Another
advantage of the formal separation into sampling-based and design-based uncertainty is
thatitallowsustoclarifythedistinctionbetweentheassumptionsneededforinternaland
externalvalidity(Shadish,Cook,andCampbell(2002),Manski(2013),Deaton(2010))in
termsofthesetwosourcesofuncertainty.
Our results are relevant in empirical settings where researchers have a random sam-
ple from a finite population and the ratio of the sample size to the population size is
sufficiently large so that the proposed finite-population correction matters. Examples of
such settings include large-scale experiments (see Muralidharan and Niehaus (2017)),
settings where the cost of data acquisition motivates the use of random samples (see,
e.g., Keels, Duncan, DeLuca, Mendenhall, and Rosenbaum (2005)), as well as analyses
based on public-use census samples, like the 2010 Integrated Public Use Microdata Se-
ries(IPUMS)data(whichisa10percentsampleoftheU.S.Census).Moreimportantly
inourview,ourresultsarerelevantinempiricalsettingswhereitisnotnaturaltothinkof
thedataasarandomsamplefromawell-definedpopulation.Instead,theresearchermay
have the entire population, for example, states or counties as in the Manski and Pepper
(2018)quote,orthesetofallvisitstoawebsite,ortheresearchermayhaveaconvenience

268 ABADIE,ATHEY,IMBENS,ANDWOOLDRIDGE
sample.Inthatcase,ourdesign-basedapproachtouncertaintyprovidesacoherentinter-
pretation for sampling-based standard errors. It also provides methods that exploit the
presenceofattributestocalculateimproved(i.e.,lessconservative)standarderrors.
2. ASIMPLEEXAMPLE
Inthissection,wesetthestagefortheproblemsdiscussedinthecurrentarticlebydis-
cussing least squares estimation in a simple example with a single binary regressor. We
make four points. First, we show how design-based uncertainty affects the variance of
regression estimators. Second, we show that the standard Eicker–Huber–White (EHW)
varianceestimator remainsconservative when wetake into account design-baseduncer-
tainty. Third, we show that there is a simple finite-population correction to the EHW
varianceestimatorfordescriptiveestimandsbutnotforcausalestimands.Fourth,wedis-
cusstherelationbetweenthetwosourcesofuncertainty andthenotions ofinternaland
external validity. Proofs of the results in this section are in the Supplemental Material
(Abadie,Athey,Imbens,andWooldridge(2020)).
We focus on a setting with a finite population of size n. We sample N units from
this population, with(cid:2)R
i
∈{0(cid:2)1} indicating whether a unit was sampled (R
i
=1) or not
(R =0),sothatN = n R.Thereisasinglebinaryregressor,X ∈{0(cid:2)1},andn (resp.
i i=1 i i x
N )isthenumberofunitsinthepopulation(resp.thesample)with X =x.Unitscould
x i
beU.S.statesandthebinaryregressorX couldbeanindicatorforastateregulation,say i
thestatehavingaright-to-carrylaw(RTC),asinManskiandPepper(2018)andDonohue,
Aneja,andWeber(2019).WeviewtheregressorX notasafixedattributeorcharacter-
i
isticofeachunit,butasacauseorpolicyvariablewhosevaluecouldhavebeendifferent
fromtheobservedvalue.ThisgeneratesmissingdataofthetypeshowninTableII,where
only some of the states of the world are observed, implying that there is design-based
uncertainty. Formally, using the Rubin causal model or potential outcome framework
(Neyman(1923/1990),Rubin(1974),Holland(1986),ImbensandRubin(2015)),wepos-
tulatetheexistenceoftwopotentialoutcomesforeachunit,denotedbyY∗(1)andY∗(0).
i i
FortheRTCexample,Y∗(1)andY∗(0)couldbestate-levelcrimerateswithandwithout
i i
RTC.Therealizedoutcomeis
(cid:3)
Y∗(1) ifX =1(cid:2)
Y =Y∗(X)= i i
i i i Y∗(0) ifX =0(cid:2)
i i
whichistheobservedstate-levelcrimerateintheRTCexample.
In our setting, potential outcomes are viewed as non-stochastic attributes for unit i,
irrespectiveoftherealizedvalueof X.They remainfixedinrepeatedsamplingthought
i
experiments, whereas R and X are stochastic and, as a result, so are the realized out-
i i
comes in the sample, Y. In the current section, we abstract from the presence of fixed
i
observedattributes,whichwillplayanimportantroleinSection3.LetY,Y∗(1),Y∗(0),R,
andXbethepopulationn-vectorswithithelementequaltoY,Y∗(1),Y∗(0),R,andX,
i i i i i respectively.Forsampledunits(unitswithR =1)weobserveX andY.Forallunitswe
i i i
observeR.
i
In general, estimands are functions of the full set of values (Y∗(1)(cid:2)Y∗(0)(cid:2)X(cid:2)R) for
all units in the population, both those in the sample and those not in the sample. We
considertwotypesofestimands,descriptiveandcausal.Ifanestimandcanbewrittenas
afunctionof(Y(cid:2)X),freeofdependenceonRandonthepotentialoutcomesbeyondthe
realizedoutcome,welabelitadescriptiveestimand.Intuitively,adescriptiveestimandis
anestimandwhosevaluewouldbeknownwithcertaintyifweobservedtherealizedvalues
14680262,
2020,
1,
Downloaded
from
https://onlinelibrary.wiley.com/doi/10.3982/ECTA12675
by
Vrije
Universiteit
Amsterdam
Library,
Wiley
Online
Library
on
[04/04/2024].
See
the
Terms
and
Conditions
(https://onlinelibrary.wiley.com/terms-and-conditions)
on
Wiley
Online
Library
for
rules
of use;
OA
articles
are
governed
by
the
applicable
Creative
Commons
License

 14680262, 2020, 1, Downloaded from https://onlinelibrary.wiley.com/doi/10.3982/ECTA12675 by Vrije Universiteit Amsterdam Library, Wiley Online Library on [04/04/2024]. See the Terms and Conditions (https://onlinelibrary.wiley.com/terms-and-conditions) on Wiley Online Library for rules of use; OA articles are governed by the applicable Creative Commons License
| SAMPLING-BASEDVERSUSDESIGN-BASEDUNCERTAINTY |     |     |     |     |     | 269 |
| ------------------------------------------- | --- | --- | --- | --- | --- | --- |
ofY i andX i forallunitsinthepopulation.Ifanestimandcannotbewrittenasafunction
of(Y(cid:2)X(cid:2)R)becauseitdependsonthepotentialoutcomesY∗(1)andY∗(0),thenwelabel
itacausalestimand.1
Wenowconsiderinourbinaryregressorexamplethreecloselyrelatedestimands,one
descriptiveandtwocausal:
|                           | (cid:4)n |     | (cid:4)n |               |     |     |
| ------------------------- | -------- | --- | -------- | ------------- | --- | --- |
|                           | 1        |     | 1        |               |     |     |
| θdescr=θdescr(Y(cid:2)X)= |          |     | −        | (1−X)Y(cid:2) |     |     |
XY
|     | n       | i   | i n              | i       | i   |         |
| --- | ------- | --- | ---------------- | ------- | --- | ------- |
|     | 1       |     | 0                |         |     |         |
|     |         | i=1 | i=1              |         |     |         |
|     | (cid:5) |     | (cid:6) (cid:4)n | (cid:5) |     | (cid:6) |
1
θcausal(cid:2)sample=θcausal(cid:2)sample Y∗(1)(cid:2)Y∗(0)(cid:2)R = R Y∗(1)−Y∗(0) (cid:2)
i
|     |     |     | N   | i   |     | i   |
| --- | --- | --- | --- | --- | --- | --- |
i=1
and
|     | (cid:5) | (cid:6) | (cid:4)n (cid:5) |     | (cid:6) |     |
| --- | ------- | ------- | ---------------- | --- | ------- | --- |
1
| θcausal=θcausal | Y∗(1)(cid:2)Y∗(0) | =   | Y∗(1)−Y∗(0) |     |     |     |
| --------------- | ----------------- | --- | ----------- | --- | --- | --- |
(cid:3)
|     |     |     | n i |     | i   |     |
| --- | --- | --- | --- | --- | --- | --- |
i=1
Inthissection,wefocusonthepropertiesofthedifference-in-sample-meansestimator:
|         | (cid:4)n |     | (cid:4)n       |     |     |     |
| ------- | -------- | --- | -------------- | --- | --- | --- |
| (cid:7) | 1        | 1   |                |     |     |     |
| θ=      | RXY      | −   | R(1−X)Y(cid:3) |     |     |     |
|         | i i      | i   | i              | i i |     |     |
|         | N        | N   |                |     |     |     |
|         | 1 i=1    | 0   | i=1            |     |     |     |
This is also the least squares estimator of the coefficient on X for the regression in the
i
sampleofY onX andaconstant.Therearetwosourcesofrandomnessinthisestimator:
i i
asamplingcomponentarisingfromtherandomnessofRandadesigncomponentarising
from the randomness of X. We refer to the uncertainty generated by the randomness in
thesamplingcomponentassampling-baseduncertainty,andtheuncertaintygeneratedby
thedesigncomponentasdesign-baseduncertainty.
(cid:7)
Next,weconsiderthefirsttwomomentsofθunderthefollowingtwoassumptions:
ASSUMPTION1—RandomSampling/ExternalValidity:
(cid:8) (cid:9) (cid:10)
n
|     | Pr(R=r)=1 |     | (cid:2) |     |     |     |
| --- | --------- | --- | ------- | --- | --- | --- |
N
(cid:2)
| n   | =N. |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- |
foralln-vectorsrwith r
| i=1 | i   |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- |
ASSUMPTION2—RandomAssignment/InternalValidity:
|     |     |     | (cid:9) (cid:10) |     |     |     |
| --- | --- | --- | ---------------- | --- | --- | --- |
(cid:8)
|     | Pr(X=x|R)=1 |     | n   |     |     |     |
| --- | ----------- | --- | --- | --- | --- | --- |
(cid:2)
n
1
(cid:2)
| foralln-vectorsxwith n | X =n . |     |     |     |     |     |
| ---------------------- | ------ | --- | --- | --- | --- | --- |
| i=1                    | i 1    |     |     |     |     |     |
We start by studying the first moment of the estimator, conditional on (N (cid:2)N ), and
|     |     |     |     |     |     | 1 0 |
| --- | --- | --- | --- | --- | --- | --- |
only for the cases where N ≥1 and N ≥1.We leavethis latter conditioning implicit in
1 0
the notation throughout this section. We also condition implicitly on the fixed potential
1Thisdoesnotdefineanexhaustivepartitionthesetofallpossibleestimands.Forexample,therecouldbe
estimandsthatarefunctionsof(Y(cid:2)X(cid:2)R),butnotof(Y(cid:2)X),althoughitisdifficulttothinkofinterestingones
thatare.

270 ABADIE,ATHEY,IMBENS,ANDWOOLDRIDGE
outcomes Y∗(1) and Y∗(0). Taking the expectation only over the random sampling, or
takingtheexpectationonlyovertherandomassignment,oroverboth,wefind
E[(cid:7) θ|X(cid:2)N (cid:2)N ]=θdescr(cid:2) (2.1)
1 0
E[(cid:7) θ|R(cid:2)N (cid:2)N ]=θcausal(cid:2)sample(cid:2) (2.2)
1 0 (cid:11) (cid:12) (cid:11) (cid:12)
E[(cid:7) θ|N (cid:2)N ]=E θdescr|N (cid:2)N =E θcausal(cid:2)sample|N (cid:2)N =θcausal(cid:3)
1 0 1 0 1 0
Next,welookatthevarianceoftheestimator,maintainingboththerandomassignment
andrandomsamplingassumption.Definethepopulationvariances
(cid:13) (cid:14)
1
(cid:4)n
1
(cid:4)n 2
S2= Y∗(x)− Y∗(x) (cid:2) forx=0(cid:2)1(cid:2)
x n−1 i n j
i=1 j=1
and
(cid:13) (cid:14)
1
(cid:4)n
1
(cid:4)n (cid:5) (cid:6) 2
S2= Y∗(1)−Y∗(0)− Y∗(1)−Y∗(0) (cid:3)
θ n−1 i i n j j
i=1 j=1
(cid:7)
We consider the variance of θ, as well as two conditional versions of this variance. We
define the “sampling variance” conditional on X, so that only the sampling uncertainty
istakenintoaccount.Analogously,wedefinethe“designvariance”conditionalon R,so
that only the design uncertainty is taken into account. To make the different variances
interpretable,welookattheexpectedvalueofthevariances,takingtheexpectationover
boththeassignmentandthesampling:
Vtotal(N (cid:2)N (cid:2)n (cid:2)n )=var( (cid:7) θ|N (cid:2)N )= S 1 2 + S 0 2 − S θ 2 (cid:2) (2.3)
1 0 1 0 1 0 N N n +n
(cid:11) 1(cid:15) 0 (cid:12) 0 1
Vsampling(N (cid:2)N (cid:2)n (cid:2)n )=E var( (cid:7) θ|X(cid:2)N (cid:2)N ) (cid:15) N (cid:2)N
1 0 1 0 1 0 1 0
(cid:9) (cid:10) (cid:9) (cid:10)
S2 N S2 N
= 1 1− 1 + 0 1− 0 (cid:2)
N n N n
1 1 0 0
Vdesign(N (cid:2)N (cid:2)n (cid:2)n )=E (cid:11) var( (cid:7) θ|R(cid:2)N (cid:2)N ) (cid:15) (cid:15) N (cid:2)N (cid:12) = S 1 2 + S 0 2 − S θ 2 (cid:3)
1 0 1 0 1 0 1 0 N N N +N
1 0 0 1
COMMENT1—NeymanVariance: ThevarianceVtotal(N (cid:2)N (cid:2)n (cid:2)n )istheonederived
1 0 1 0
byNeyman(1923/1990)forrandomizedexperiments.
COMMENT 2—Causal versus Descriptive Estimands: In general, the variances
Vsampling(N (cid:2)N (cid:2)n (cid:2)n ) and Vdesign(N (cid:2)N (cid:2)n (cid:2)n ) cannot be ranked: the sampling vari-
1 0 1 0 1 0 1 0
ancecanbeveryclosetozeroifthesamplingrates N0 and N1 arecloseto1,butitcanalso
n0 n1
belargerthanthedesignvarianceifthesamplingratesaresmallandthevarianceofthe
treatmenteffectissubstantial.
COMMENT3—InfinitePopulationCase: Forfixed N and N ,if n (cid:2)n →∞,the total
0 1 0 1
varianceandthesamplingvarianceareequal:
S2 S2
lim Vtotal(N (cid:2)N (cid:2)n (cid:2)n )= lim Vsampling(N (cid:2)N (cid:2)n (cid:2)n )= 1 + 0 (cid:3)
n0(cid:2)n1(cid:2)→∞ 1 0 1 0 n0(cid:2)n1(cid:2)→∞ 1 0 1 0 N
1
N
0
ThisresultwillbeseentocarryovertomoregeneralcasesinSection3.
14680262,
2020,
1,
Downloaded
from
https://onlinelibrary.wiley.com/doi/10.3982/ECTA12675
by
Vrije
Universiteit
Amsterdam
Library,
Wiley
Online
Library
on
[04/04/2024].
See
the
Terms
and
Conditions
(https://onlinelibrary.wiley.com/terms-and-conditions)
on
Wiley
Online
Library
for
rules
of
use;
OA
articles
are
governed
by
the
applicable
Creative
Commons
License

SAMPLING-BASEDVERSUSDESIGN-BASEDUNCERTAINTY 271
COMMENT 4—Finite Population Correction: Whether the estimand is θcausal or θdescr,
ignoring the fact that the population is finite generally leads to an overstatement of the
varianceonaveragebecauseitignoresthefactthatweobserveanon-negligibleshareof
thepopulation:
S2
Vtotal(N (cid:2)N (cid:2)∞(cid:2)∞)−Vtotal(N (cid:2)N (cid:2)n (cid:2)n )= θ ≥0(cid:2)
1 0 1 0 1 0 n +n
0 1
S2 S2
Vsampling(N (cid:2)N (cid:2)∞(cid:2)∞)−Vsampling(N (cid:2)N (cid:2)n (cid:2)n )= 1 + 0 ≥0(cid:3)
1 0 1 0 1 0 n n
1 0
If the estimand is θcausal(cid:2)sample, however, the population size is irrelevant because units
in the population but not in the sample do not contribute to the estimand of interest.
Then,
Vdesign(N (cid:2)N (cid:2)∞(cid:2)∞)=Vdesign(N (cid:2)N (cid:2)n (cid:2)n )(cid:3)
1 0 1 0 1 0
COMMENT 5—Internal versus External Validity: Often, researchers are concerned
aboutboththeinternalandexternalvalidityofestimandsandestimators(Shadish,Cook,
andCampbell(2002),Manski(2013),Deaton(2010)).Thedistinctionbetweensampling-
and design-based uncertainty allows us to clarify these concerns. Internal validity bears
on the question of whether E[(cid:7) θ|R(cid:2)N (cid:2)N ] is equal to θcausal(cid:2)sample. This relies on random
1 0
assignmentofthetreatment.Whetherornotthesamplingisrandomisirrelevantforthis
question because θcausal(cid:2)sample conditions on which units were sampled. External validity
bears on the question of whether E[θcausal(cid:2)sample|N (cid:2)N ] is equal to θcausal. This relies on
1 0
the random sampling assumption and does not require that the assignment is random.
(cid:7)
However, for θ to be a good estimator of θcausal, which is often the most interesting esti-
mand,weneedbothinternalandexternalvalidity,andthusbothrandomassignmentand
randomsampling.
Inthissinglebinaryregressorexample,theEHWvarianceestimatorcanbewrittenas
(cid:13) (cid:14)
V (cid:7) ehw= N 1 −1(cid:7) S2+ N 0 −1(cid:7) S2(cid:2) where (cid:7) S2= 1 (cid:4)n RX Y − 1 (cid:4)n RXY 2 (cid:2)
N2 1 N2 0 1 N −1 i i i N i i i
1 0 1 i=1 1 i=1
(cid:7)
and S2 is defined analogously. Adjusting the degrees of freedom, using the modification
0
proposed in MacKinnon and White (1985) specialized to this binary regressor example,
we obtain V
(cid:16)
ehw
=(cid:7)
S2/N
+(cid:7)
S2/N , which is identical to the variance estimator proposed
1 1 0 0 (cid:16)
byNeyman(1923/1990).TheexpectationofthismodifiedEHWvarianceestimatorVehw
(conditional on N and N ) is equal to the sampling variance in the infinite population
0 1 case,Vsampling(N (cid:2)N (cid:2)∞(cid:2)∞).
1 0
We could also estimate the variance using resampling methods, which would give us
(cid:7)
variance estimates close to Vehw. To be precise, suppose we use the bootstrap where we
draw N bootstrap observations from the N treated units and N bootstrap units from
1 1 0
the N control units. In that case, the bootstrap variance would in expectation (over the
0
(cid:7)
bootstrapreplications)beequaltoVehw.
COMMENT6—CanWeImproveontheEHWVarianceEstimator?: Thedifferencebe-
tween E[V (cid:16) ehw|N (cid:2)N ] (or the Neyman variance) and the total variance is equal to S2/n.
1 0 θ
14680262,
2020,
1,
Downloaded
from
https://onlinelibrary.wiley.com/doi/10.3982/ECTA12675
by
Vrije
Universiteit
Amsterdam
Library,
Wiley
Online
Library
on
[04/04/2024].
See
the
Terms
and
Conditions
(https://onlinelibrary.wiley.com/terms-and-conditions)
on
Wiley
Online
Library
for
rules
of
use;
OA
articles
are
governed
by
the
applicable
Creative
Commons
License

272 ABADIE,ATHEY,IMBENS,ANDWOOLDRIDGE
The term S2 is difficult to estimate because it depends on the unobserved differences
θ
Y∗(1)−Y∗(0). As a result, S2/n is typically ignored in analyses of randomized exper-
i i θ
iments (see Imbens and Rubin (2015)). In particular, the EHW variance estimator im-
plicitly sets the estimator of S2 to be equal to zero, resulting in conservative inference.
θ
For the case of a randomized experiment with a binary treatment, Aronow, Green, and
Lee(2014)providedalowerboundforS2 basedontheFréchet–Hoeffdinginequality.In
θ
Section3,weproposeanimprovedvarianceestimatorthatexploitsthepresenceoffixed
attributes.
TheAppendixcontainsaBayesianversionoftheanalysisoftheexamplefromthissec-
tion. Similarly to the results in this section, we show that, when the estimand of interest
isdefinedforafinitepopulation,theposteriorvariancedependsnotonlyonthesample
sizes for treated and non-treated, but also on the respective population sizes. Also sim-
ilarly to the analysis of this section, the posterior variance formula depends on whether
theestimandisdescriptiveorcausal.
3. THEGENERALCASE
This section contains the main formal results in the article. We focus on a regression
settingwhereweestimatealinearregressionfunctionforascalaroutcomeandanumber
ofregressors.Thesettingweconsiderhereallowsforthepresenceoftwotypesofregres-
sors:first,regressorsthatarecausal,inthesensethattheygeneratepotentialoutcomes;
and second, regressors that are attributes, in the sense that they are kept fixed for each
unit in the thought experiment that provides the basis for inference. Which regressors
are viewed as causal and which are viewed as attributes depends on the interpretation
we wish to give to the regression estimates. If we wish to give a coefficient a causal in-
terpretation, the corresponding regressor must be a cause. If a regressor is an attribute,
the corresponding coefficient is simply estimating a population difference between sub-
populations of units. For example, if we regress earnings on years of education, years of
education may be the causal variable of interest. On the other hand, if we regress earn-
ingsonanindicatorforparticipationinajobsearchprogram,age,andyearsofeducation,
thenthe indicatorforthe programparticipationmaybeviewedasthecausalvariableof
interestandageandyearsofeducationmaybeviewedasattributes.Becausetherepeated
samplingthoughtexperimenttreatscausesdifferentlyfromattributes,thevarianceofthe
regressionestimatorwilldependonthisdesignation.
3.1. Setup
Considerasequenceoffinitepopulationsindexedbypopulationsize,n.Unitiinpop-
ulation n is characterized by a set of fixed attributes Z (including an intercept) and by
n(cid:2)i
a potential outcome function, Y∗ (·), which maps causes, U , into outcomes, with the
n(cid:2)i n(cid:2)i
realized outcome denoted by Y =Y∗ (U ). Z and U are real-valued column vec-
n(cid:2)i n(cid:2)i n(cid:2)i n(cid:2)i n(cid:2)i
tors,andY isscalar.Wedonotplacerestrictionsonthetypesofthevariables:theycan
n(cid:2)i
be continuous, discrete, or mixed. Probabilities and expectations will be understood to
be conditional on attributes and potential outcome functions, which remain fixed in our
repeatedsamplingthoughtexperiments.Therealizedoutcomesinthesamplevaryfrom
sample to sample because the units in the sample and the values of the causal variables
change.
Thereisasequenceofsamplesassociatedwiththesequenceofpopulations.Wewilluse
R =1toindicatethatuniti ofpopulationnissampled,andR =0toindicatethatit
n(cid:2)i n(cid:2)i
14680262,
2020,
1,
Downloaded
from
https://onlinelibrary.wiley.com/doi/10.3982/ECTA12675
by
Vrije
Universiteit
Amsterdam
Library,
Wiley
Online
Library
on
[04/04/2024].
See
the
Terms
and
Conditions
(https://onlinelibrary.wiley.com/terms-and-conditions)
on
Wiley
Online
Library
for
rules
of use;
OA
articles
are
governed
by
the
applicable
Creative
Commons
License

 14680262, 2020, 1, Downloaded from https://onlinelibrary.wiley.com/doi/10.3982/ECTA12675 by Vrije Universiteit Amsterdam Library, Wiley Online Library on [04/04/2024]. See the Terms and Conditions (https://onlinelibrary.wiley.com/terms-and-conditions) on Wiley Online Library for rules of use; OA articles are governed by the applicable Creative Commons License
| SAMPLING-BASEDVERSUSDESIGN-BASEDUNCERTAINTY |     |     |     |     |     | 273 |
| ------------------------------------------- | --- | --- | --- | --- | --- | --- |
isnotsampled.Foreachunitinsamplen,weobservethetriple,(Y n(cid:2)i (cid:2)U n(cid:2)i (cid:2)Z n(cid:2)i ).Relative
to Section 2, we now allow for more complicated assignment mechanisms. In particular,
werelaxtheassumptionthatthecauseshaveidenticaldistributions.
ASSUMPTION3—AssignmentMechanism: TheassignmentsU (cid:2)(cid:3)(cid:3)(cid:3)(cid:2)U arejointlyin-
|     |     |     |     | n(cid:2)1 | n(cid:2)n |     |
| --- | --- | --- | --- | --------- | --------- | --- |
dependent, and independent of R (cid:2)(cid:3)(cid:3)(cid:3)(cid:2)R , but not (necessarily) identically distributed
n(cid:2)1 n(cid:2)n
(i.n.i.d.).
We assume independence of the treatment assignments. This is somewhat in contrast
to the example in Section 2, where we fixed the marginal distribution of the regressor,
allowing us to obtain exact finite sample results. We do not need this here because we
arefocusedonasymptoticresults.Wecanallowforsomedependenceintheassignment
mechanism, for example, clustering of the type analyzed in Abadie, Athey, Imbens, and
Wooldridge(2017).
For what follows, it is convenient to work with a transformation X (cid:2)(cid:3)(cid:3)(cid:3)(cid:2)X of
|     |     |     |     |     | n(cid:2)1 | n(cid:2)n |
| --- | --- | --- | --- | --- | --------- | --------- |
U (cid:2)(cid:3)(cid:3)(cid:3)(cid:2)U thatremovesthecorrelationwiththeattributes.T(cid:2)hiscanbeaccomplished
n(cid:2)1 n(cid:2)n
|     |     |     |     | n   | Z(cid:7) |     |
| --- | --- | --- | --- | --- | -------- | --- |
in the following way. We assume that the population matrix Z is full-rank.
|     |     |     |     | i=1 | n(cid:2)i n(cid:2)i |     |
| --- | --- | --- | --- | --- | ------------------- | --- |
Then,define
|     |     | (cid:13) |     | (cid:14)(cid:13) | (cid:14) |     |
| --- | --- | -------- | --- | ---------------- | -------- | --- |
−1
|     |     | (cid:4)n |     | (cid:4)n |     |     |
| --- | --- | -------- | --- | -------- | --- | --- |
X =U −Λ Z (cid:2) whereΛ = E[U ]Z(cid:7) Z Z(cid:7) (cid:3) (3.1)
n(cid:2)i n(cid:2)i n n(cid:2)i n n(cid:2)i n(cid:2)i n(cid:2)i n(cid:2)i
|     |     | i=1 |     | i=1 |     |     |
| --- | --- | --- | --- | --- | --- | --- |
Later, we formally make an assumption that will guarantee that this transformation is
well-defined forlarge n. It is important to notice that, because Λ Z is deterministic in
n n(cid:2)i
oursettingandU (cid:2)(cid:3)(cid:3)(cid:3)(cid:2)U arei.n.i.d.,thevariablesX (cid:2)(cid:3)(cid:3)(cid:3)(cid:2)X arei.n.i.d.,too.
| n(cid:2)1 n(cid:2)n       | ,andY∗(·)bematricesthatcollectoutcomes,causes, |     | n(cid:2)1 | n(cid:2)n |     |     |
| ------------------------- | ---------------------------------------------- | --- | --------- | --------- | --- | --- |
| Forpopulationn,letY ,X ,Z | ,R                                             |     |           |           |     |     |
| n n n                     | n                                              | n   |           |           |     |     |
attributes,samplingindicators,andpotentialoutcomefunctions.Weanalyzetheproper-
(cid:7)
tiesoftheestimatorθ obtainedbyminimizingleastsquareerrorsinthesample:
n
|         |     | (cid:4)n (cid:5) |     | (cid:6) |     |     |
| ------- | --- | ---------------- | --- | ------- | --- | --- |
| (cid:7) |     |                  |     | 2       |     |     |
( θ (cid:2)(cid:7)γ )=argmin R Y −X(cid:7) θ−Z(cid:7) γ (cid:3) (3.2)
| n n |     | n(cid:2)i n(cid:2)i | n(cid:2)i | n(cid:2)i |     |     |
| --- | --- | ------------------- | --------- | --------- | --- | --- |
(θ(cid:2)γ) i=1
|     |     |     | =Y  | −X(cid:7) | −Z(cid:7) |     |
| --- | --- | --- | --- | --------- | --------- | --- |
Thepropertiesofthepopulationregressionresiduals,e θ γ ,depend
|     |     |     | n(cid:2)i | n(cid:2)i n(cid:2)i | n   | n(cid:2)i n |
| --- | --- | --- | --------- | ------------------- | --- | ----------- |
ontheexactnatureoftheestimands,(θ (cid:2)γ ).Inwhatfollows,wewillconsideralternative
n n
targetparameters, which in turn will imply different properties for e . Notice also that,
n(cid:2)i
althoughthetransformationin(3.1)istypicallyunfeasible(becausethevaluesofE[U ]
n(cid:2)i
may not be known), (cid:7) θ is not affected by the transformation in the sense that the least
n
(cid:16) (cid:16)γ
squaresestimators( θ (cid:2) ),definedas
n n
|                               |     | (cid:4)n (cid:5)    |                      | (cid:6)   |     |     |
| ----------------------------- | --- | ------------------- | -------------------- | --------- | --- | --- |
| (cid:16)                      |     |                     |                      | 2         |     |     |
| ( θ (cid:2)(cid:16)γ )=argmin |     | R Y                 | −U(cid:7) θ−Z(cid:7) | γ (cid:2) |     |     |
| n n                           |     | n(cid:2)i n(cid:2)i | n(cid:2)i            | n(cid:2)i |     |     |
(θ(cid:2)γ) i=1
(cid:7) =(cid:16)
satisfy θ θ (although, in general, (cid:7)γ (cid:8)=(cid:16)γ ). As a result, we can analyze the proper-
| (cid:7)n n |     | n n |     |     |     |     |
| ---------- | --- | --- | --- | --- | --- | --- |
ties of θ , focusing on the properties of the regression on X (cid:2)(cid:3)(cid:3)(cid:3)(cid:2)X instead of on
| n   |     |     |     | n(cid:2)1 | n(cid:2)n |     |
| --- | --- | --- | --- | --------- | --------- | --- |
U (cid:2)(cid:3)(cid:3)(cid:3)(cid:2)U .
n(cid:2)1 n(cid:2)n
Weassumerandomsampling,withsomeconditionsonthesamplingratetoensurethat
thesamplesizeincreaseswiththepopulationsize.

274 ABADIE,ATHEY,IMBENS,ANDWOOLDRIDGE
ASSUMPTION 4—Random Sampling: (i) There is a sequence of sampling probabilities,
ρ ,suchthat
n
Pr(R
n
=r)=ρ (cid:2)
n
n i=1 ri(1−ρ
n
)n− (cid:2) n i=1 ri(cid:2)
foralln-vectorsrwithithelementr ∈{0(cid:2)1}.(ii)Thesequenceofsamplingrates,ρ ,satisfies
i n
nρ →∞andρ →ρ∈[0(cid:2)1].
n n
ThefirstpartofAssumption4(ii)guaranteesthatasthepopulationsizeincreases,the
(expected) sample size also increases. The second part of Assumption 4(ii) allows for
the possibility that, as n increases, the sample size becomes a negligible fraction of the
populationsizesothattheEHWresults,correspondingtoρ=0,areincludedasaspecial
caseofourresults.
Thenextassumptionisaregularityconditionboundingmoments.
ASSUMPTION5—Moments: Thereexistssomeδ>0suchthatthesequences
1
(cid:4)n (cid:11) (cid:12)
1
(cid:4)n (cid:11) (cid:12)
1
(cid:4)n
E |Y |4+δ (cid:2) E (cid:9)X (cid:9)4+δ (cid:2) (cid:9)Z (cid:9)4+δ
n n(cid:2)i n n(cid:2)i n n(cid:2)i
i=1 i=1 i=1
areuniformlybounded.
Let
⎛ ⎞⎛ ⎞ ⎡⎛ ⎞⎛ ⎞⎤
(cid:7) (cid:7)
W = 1 (cid:4)n ⎝ X Y n(cid:2)i ⎠⎝ X Y n(cid:2)i ⎠ (cid:2) Ω = 1 (cid:4)n E ⎣⎝ X Y n(cid:2)i ⎠⎝ X Y n(cid:2)i ⎠⎦ (cid:3)
n n n(cid:2)i n(cid:2)i n n n(cid:2)i n(cid:2)i
i=1 Z n(cid:2)i Z n(cid:2)i i=1 Z n(cid:2)i Z n(cid:2)i
So Ω =E[W ],wherethe expectationistakenoverthedistribution of X .Wealsocon-
n n n
sidersamplecounterpartsofW andΩ :
n n
⎛ ⎞⎛ ⎞ ⎡⎛ ⎞⎛ ⎞⎤
(cid:7) (cid:7)
W (cid:16) = 1
(cid:4)N
R ⎝ X
Y
n(cid:2)i ⎠⎝ X
Y
n(cid:2)i ⎠ (cid:2) Ω (cid:16) = 1
(cid:4)n
R E ⎣⎝ X
Y
n(cid:2)i ⎠⎝ X
Y
n(cid:2)i ⎠⎦ (cid:2)
n N n(cid:2)i n(cid:2)i n(cid:2)i n N n(cid:2)i n(cid:2)i n(cid:2)i
i=1 Z n(cid:2)i Z n(cid:2)i i=1 Z n(cid:2)i Z n(cid:2)i
whereΩ (cid:16) =E[W (cid:16)|R ].Wewillusesuperscriptstoindicatesubmatrices.Forexample,
n n n
⎛ ⎞
WYY WYX WYZ
W
=⎝
W
n
XY W
n
XX W
n
XZ
⎠
(cid:2)
n n n n
WZY WZX WZZ
n n n
(cid:16) (cid:16)
with analogous partitions for Ω , W , and Ω . Notice that the transformation in (3.1)
n n n
impliesthatΩXZ andΩZX arematriceswithallzeroentries.
n n (cid:16) (cid:16)
Wefirstobtainconvergenceresultsforthesampleobjects,W andΩ .
n n
LEMMA1: SupposeAssumptions3–5hold.Then,W (cid:16)
n
−Ω
n
→p 0,Ω (cid:16)
n
−Ω
n
→p 0,andW (cid:16)
n
−
W
→p
0.
n
SeetheAppendixforproofs.
Thenextassumptionimposes(deterministic)convergenceoftheexpectedvalueofthe
secondmomentsinthepopulation.
14680262,
2020,
1,
Downloaded
from
https://onlinelibrary.wiley.com/doi/10.3982/ECTA12675
by
Vrije
Universiteit
Amsterdam
Library,
Wiley
Online
Library
on
[04/04/2024].
See the
Terms
and
Conditions
(https://onlinelibrary.wiley.com/terms-and-conditions)
on
Wiley
Online
Library
for
rules
of
use;
OA
articles
are
governed
by
the
applicable
Creative
Commons
License

 14680262, 2020, 1, Downloaded from https://onlinelibrary.wiley.com/doi/10.3982/ECTA12675 by Vrije Universiteit Amsterdam Library, Wiley Online Library on [04/04/2024]. See the Terms and Conditions (https://onlinelibrary.wiley.com/terms-and-conditions) on Wiley Online Library for rules of use; OA articles are governed by the applicable Creative Commons License
|     | SAMPLING-BASEDVERSUSDESIGN-BASEDUNCERTAINTY |     |     |     |     |     |     |     |     | 275 |
| --- | ------------------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
→Ω,whichisfullrank.
| ASSUMPTION6—ConvergenceofMoments: |     |     |     |     |     | Ω n |     |     |     |     |
| --------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
3.2. DescriptiveandCausalEstimands
We now define the descriptive and causal estimands that generalize θdescr, θcausal(cid:2)sample,
| andθcausal | fromSection2toaregressioncontext. |     |     |     |     |     |     |     |     |     |
| ---------- | --------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
DEFINITION1—CausalandDescriptiveEstimands: Foragivenpopulationn,withpo-
tentialoutcomefunctionsY∗(·),causesX ,attributesZ ,andsamplingindicatorsR :
|     |                                         |     |     |     | n   |                   | n                                |     |     | n   |
| --- | --------------------------------------- | --- | --- | --- | --- | ----------------- | -------------------------------- | --- | --- | --- |
|     | Estimandsarefunctionalsof(Y∗(·)(cid:2)X |     | n   |     |     |                   |                                  |     |     |     |
| (i) |                                         |     |     |     |     | (cid:2)Z (cid:2)R | ),permutation-invariantintherows |     |     |     |
|     |                                         |     |     |     | n   | n n               | n                                |     |     |     |
ofthearguments.
DescriptiveestimandsareestimandsthatcanbewrittenintermsofY ,X ,andZ
| (ii) |     |     |     |     |     |     |     |     | n   | n n , |
| ---- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ----- |
,andfreeofdependenceonY∗(·)beyonddependenceonY
| freeofdependenceonR |     |     |     |     |     |     |     |     |     | .   |
| ------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|                     |     |     | n   |     |     |     | n   |     |     | n   |
(iii) CausalestimandsareestimandsthatcannotbewrittenintermsofY ,X ,Z ,and
|     |     |     |     |     |     |     |     |     | n   | n n |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Y∗(·)
R , because they depend on the potential outcome functions beyond the realized
| n          |     |     |     |     |     |     |     | n   |     |     |
| ---------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| outcomes,Y | .   |     |     |     |     |     |     |     |     |     |
n
Causal estimands depend on the values of potential outcomes beyond the values that
canbeinferredfromtherealizedoutcomes.Givenasample,theonlyreasonwemaynot
beabletoinfertheexactvalueofadescriptiveestimandisthatwedonotseealltheunits
inthepopulation.Incontrast,evenifweobserveallunitsinapopulation,weareunable
toinferthevalueofacausalestimandbecauseitsvaluedependsonpotentialoutcomes.
We define three estimands of interest, which, under the conditions above, exist with
probabilityapproaching1:
|     |     |     | (cid:9) | (cid:10) | (cid:9) |     | (cid:10) | (cid:9) (cid:10) |     |     |
| --- | --- | --- | ------- | -------- | ------- | --- | -------- | ---------------- | --- | --- |
−1
|     |     |     | θdescr |     | WXX | WXZ |     | WXY       |     |       |
| --- | --- | --- | ------ | --- | --- | --- | --- | --------- | --- | ----- |
|     |     |     |        | n   | = n | n   |     | n (cid:2) |     | (3.3) |
|     |     |     |        |     | WZX | WZZ |     | WZY       |     |       |
γdescr
|     |     |         |                      | n        | n            | n            |                   | n            |     |       |
| --- | --- | ------- | -------------------- | -------- | ------------ | ------------ | ----------------- | ------------ | --- | ----- |
|     |     | (cid:9) |                      | (cid:10) | (cid:13)     |              | (cid:14) (cid:13) | (cid:14)     |     |       |
|     |     |         |                      |          | (cid:16)     | (cid:16)     | −1                | (cid:16)     |     |       |
|     |     |         | θcausal(cid:2)sample |          | ΩXX          | ΩXZ          |                   | ΩXY          |     |       |
|     |     |         | n                    |          | = n          | n            |                   | n            |     |       |
|     |     |         |                      |          |              |              |                   | (cid:2)      |     | (3.4) |
|     |     |         | γcausal(cid:2)sample |          | ΩZX (cid:16) | ΩZZ (cid:16) |                   | ΩZY (cid:16) |     |       |
n
|     |     |     |     |     | n   | n   |     | n   |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
and
|     |     |     | (cid:9) | (cid:10) | (cid:9) |     | (cid:10) (cid:9) | (cid:10)  |     |       |
| --- | --- | --- | ------- | -------- | ------- | --- | ---------------- | --------- | --- | ----- |
|     |     |     | θcausal |          | ΩXX     | ΩXZ | −1 ΩXY           |           |     |       |
|     |     |     | n       | =        | n       | n   |                  | n (cid:3) |     | (3.5) |
|     |     |     | γcausal |          | ΩZX     | ΩZZ |                  | ΩZY       |     |       |
|     |     |     | n       |          | n       | n   |                  | n         |     |       |
Alternatively,theestimandsin(3.3)to(3.5)canbedefinedasthecoefficientsthatcorre-
|     |     |     |     |     |     |     |     | =Y  | −X(cid:7) | −Z(cid:7) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --------- | --------- |
spondtotheorthogonalityconditionsintermsoftheresidualse θ γ ,
|     |     |     |     |     |     |     |     | n(cid:2)i | n(cid:2)i n(cid:2)i | n n(cid:2)i n |
| --- | --- | --- | --- | --- | --- | --- | --- | --------- | ------------------- | ------------- |
(cid:9) (cid:10) (cid:25)(cid:9) (cid:10) (cid:26) (cid:25)(cid:9) (cid:10) (cid:26)
| (cid:4)n |     |     | (cid:4)n |     |     |     |     | (cid:4)n |     |     |
| -------- | --- | --- | -------- | --- | --- | --- | --- | -------- | --- | --- |
| 1        | X   |     | 1        |     | X   |     |     | 1        | X   |     |
n(cid:2)i e =0(cid:2) R E n(cid:2)i e =0(cid:2) E n(cid:2)i e =0(cid:2)
|     | Z n(cid:2)i |     |     | n(cid:2)i | Z         | n(cid:2)i |     |     | Z         | n(cid:2)i |
| --- | ----------- | --- | --- | --------- | --------- | --------- | --- | --- | --------- | --------- |
| n   | n(cid:2)i   |     | n   |           | n(cid:2)i |           |     | n   | n(cid:2)i |           |
| i=1 |             |     |     | i=1       |           |           |     | i=1 |           |           |
for the descriptive, causal-sample, and causal estimands, respectively. We will study the
(cid:7)
| propertiesoftheleastsquaresestimator,θ |     |     |     |     | ,definedby |     |     |     |     |     |
| -------------------------------------- | --- | --- | --- | --- | ---------- | --- | --- | --- | --- | --- |
n
|     |     |     |     | (cid:13) |     | (cid:14) | (cid:13) | (cid:14) |     |     |
| --- | --- | --- | --- | -------- | --- | -------- | -------- | -------- | --- | --- |
(cid:9) (cid:10)
|     |     |     | (cid:7)  |     | (cid:16) (cid:16) |     | −1 (cid:16) |           |     |     |
| --- | --- | --- | -------- | --- | ----------------- | --- | ----------- | --------- | --- | --- |
|     |     |     | θ        |     | W XX W            | XZ  | W           | XY        |     |     |
|     |     |     | n        | =   | n                 | n   |             | n (cid:2) |     |     |
|     |     |     | (cid:7)γ |     | (cid:16) (cid:16) |     | (cid:16)    |           |     |     |
|     |     |     |          |     | W ZX W            | ZZ  | W           | ZY        |     |     |
|     |     |     | n        |     | n                 | n   |             | n         |     |     |
asanestimatoroftheparametersdefinedinequations(3.3)to(3.5).

 14680262, 2020, 1, Downloaded from https://onlinelibrary.wiley.com/doi/10.3982/ECTA12675 by Vrije Universiteit Amsterdam Library, Wiley Online Library on [04/04/2024]. See the Terms and Conditions (https://onlinelibrary.wiley.com/terms-and-conditions) on Wiley Online Library for rules of use; OA articles are governed by the applicable Creative Commons License
| 276 | ABADIE,ATHEY,IMBENS,ANDWOOLDRIDGE |     |     |
| --- | --------------------------------- | --- | --- |
Noticethatθcausal(cid:2)sample andθcausal arecausalestimands,whileθdescr
isnot.However,the
|     | n   | n   | n   |
| --- | --- | --- | --- |
factthatanestimandiscausalaccordingtoourdefinitiondoesnotimplyithasaninter-
pretation as an average causal effect. In Section 3.3, we present conditions under which
theregressionestimanddoeshavesuchaninterpretation.
|     | 3.3. | CausalInterpretationsoftheEstimands |     |
| --- | ---- | ----------------------------------- | --- |
By construction, the descriptive estimand can be interpreted as the set of coefficients
of a population best linear predictor (least squares) (e.g., Goldberger (1991)). A more
challengingquestionconcernstheinterpretationofthetwocausalestimands,andinpar-
ticular, their relation to the potential outcome functions. In this section, we investigate
thisquestion.
Thenextassumptionisageneralizationofrandomassignmentandallowsforaformof
| dependenceoftheassignmentU |     | n(cid:2)i ontheattributesZ | n(cid:2)i . |
| -------------------------- | --- | -------------------------- | ----------- |
ASSUMPTION7—ExpectedAssignment: (i)Thereexistsasequenceoffunctionsh such
n
that
E[U ]=h
(Z )(cid:2)
|     |     | n(cid:2)i n | n(cid:2)i |
| --- | --- | ----------- | --------- |
and(ii)thereexistsasequenceofmatricesB suchthat,forallz,
n
|     |     | h (z)=B z(cid:2) |     |
| --- | --- | ---------------- | --- |
|     |     | n n              |     |
forallnlargeenough.
Assumption7looksverydifferentfromconventionalexogeneityorunconfoundedness
conditions,wheretheresidualsareassumedtobe(mean-)independentoftheregressors,
andsoitmeritssomediscussion.First,notethatifthetreatmentU israndomlyassigned,
n(cid:2)i
E[U ]isconstantandAssumptions7(i)and(ii)areautomaticallysatisfiedaslongasZ
n(cid:2)i n(cid:2)i
includesanintercept.
Formally, Assumption 7 relaxes the completely randomized assignment setting by al-
lowing the distribution of U to depend on the attributes. However, this dependence is
n(cid:2)i
restrictedinthatthemeanofU islinearinZ .Forexample,Assumption7holdsauto-
|     |     | n(cid:2)i n(cid:2)i |     |
| --- | --- | ------------------- | --- |
maticallywhen U (cid:2)(cid:3)(cid:3)(cid:3)(cid:2)U areidenticallydistributedand Z containsasaturatedset
|     | n(cid:2)1 | n(cid:2)n | n(cid:2)i |
| --- | --------- | --------- | --------- |
ofindicatorsforallpossiblevaluesoftheattributes.
E[U ]
In the special case where the treatment is binary and is the propensity score
n(cid:2)i
(Rosenbaum and Rubin (1983)), the assumption amounts to combination of an uncon-
foundednessassumptionthatthetreatmentassignmentdoesnotdependonthepotential
outcomesandalinearmodelforthepropensityscore.
Laterinthissection,wewillshowthatunderasetofconditionsthatincludesAssump-
tion7,thetwoestimandsθcausal andθcausal(cid:2)sample canbeinterpretedasweightedaveragesof
n
unit-levelcausaleffects.Theconnectionbetweenlinearityinthepropensityscore,repre-
sentedinouranalysisbyE[U ]=B Z ,andtheinterpretationofpopulationregression
n(cid:2)i n n(cid:2)i
coefficientsasweightedaveragesofheterogeneouscausaleffectshasbeenpreviouslyno-
ticed in related contexts (see Angrist (1998), Angrist and Pischke(2008), Aronow and
Samii(2016),Słoczyn´ski(2018)).
| ASSUMPTION8—LinearityofPotentialOutcomes: |     |                     | Forallu, |
| ----------------------------------------- | --- | ------------------- | -------- |
|                                           |     | Y∗ (u)=u(cid:7)θ +ξ |          |
(cid:2) (3.6)
|             |                    | n(cid:2)i n(cid:2)i | n(cid:2)i |
| ----------- | ------------------ | ------------------- | --------- |
| whereθ andξ | arenon-stochastic. |                     |           |
| n(cid:2)i   | n(cid:2)i          |                     |           |

SAMPLING-BASEDVERSUSDESIGN-BASEDUNCERTAINTY 277
Inthisformulation,anydependenceofthepotentialoutcomes Y∗ (u) onobservedor
n(cid:2)i
unobservedattributesissubsumedbyθ andξ ,whicharenon-stochastic.Eachelement
n(cid:2)i n(cid:2)i
ofthevectorθ representsthecausaleffectofincreasingthecorrespondingvalueofU
n(cid:2)i n(cid:2)i
byoneunit.
ThelinearityinAssumption8isastrongrestrictioninmanysettings.However,insome
leadingcases—inparticular,whenthecausalvariableisbinaryor,moregenerally,when
the causalvariable takes on only a finite number of values—one can ensure that this as-
sumption holds by including in U indicator variables representing each but one of the
n(cid:2)i
possiblevaluesofthecause.WithAssumption8,weareabletoprovideamoretranspar-
entinterpretationoftheregressionestimator.
THEOREM1: SupposeAssumptions3–8hold.Then,forallnlargeenough,
(cid:13) (cid:14)
(cid:4)n (cid:11) (cid:12) −1(cid:4)n (cid:11) (cid:12)
θcausal= E WXX E WXX θ (cid:2)
n n(cid:2)i n(cid:2)i n(cid:2)i
i=1 i=1
and,withprobabilityapproaching1,
(cid:13) (cid:14)
(cid:4)n (cid:11) (cid:12) −1(cid:4)n (cid:11) (cid:12)
θcausal(cid:2)sample= R E WXX R E WXX θ (cid:2)
n n(cid:2)i n(cid:2)i n(cid:2)i n(cid:2)i n(cid:2)i
i=1 i=1
whereWXX =X X(cid:7) .
n(cid:2)i n(cid:2)i n(cid:2)i
THEOREM 2: Suppose that Assumptions 3–7 hold. Moreover, assume that X
n(cid:2)1
(cid:2)(cid:3)(cid:3)(cid:3)(cid:2)X
n(cid:2)n
are continuous random variables with convex and compact supports, and that the potential
outcomefunctions,Y∗ (·),arecontinuouslydifferentiable.Then,thereexistrandomvariables
n(cid:2)i
v (cid:2)(cid:3)(cid:3)(cid:3)(cid:2)v suchthat,fornsufficientlylarge,
n(cid:2)1 n(cid:2)n
(cid:13) (cid:14)
(cid:4)n (cid:11) (cid:12) −1(cid:4)n (cid:11) (cid:12)
θcausal= E WXX E WXXϕ (cid:2)
n n(cid:2)i n(cid:2)i n(cid:2)i
i=1 i=1
and,withprobabilityapproaching1,
(cid:13) (cid:14)
(cid:4)n (cid:11) (cid:12) −1(cid:4)n (cid:11) (cid:12)
θcausal(cid:2)sample= R E WXX R E WXXϕ (cid:2)
n n(cid:2)i n(cid:2)i n(cid:2)i n(cid:2)i n(cid:2)i
i=1 i=1
whereϕ isthederivativeofY∗ (·)evaluatedatv .
n(cid:2)i n(cid:2)i n(cid:2)i
COMMENT 7: Here, we provide a simple example that shows how the result in Theo-
rems1and2maynotholdintheabsenceofAssumption7.Considerthepopulationwith
threeunitsdescribedinTableIII.Forsimplicity,wedropthesubscriptn.Noticethatwe
could add replicates of these observations to make the example hold for any population
size.Inthisexample,E[U]=3bZ2−2bisanonlinearfunctionofZ.Noticethat
i i i
(cid:4)3 (cid:4)3
E[U]/3= E[U]Z/3=0(cid:2)
i i i
i=1 i=1
14680262,
2020,
1,
Downloaded
from
https://onlinelibrary.wiley.com/doi/10.3982/ECTA12675
by
Vrije
Universiteit
Amsterdam
Library,
Wiley
Online
Library
on
[04/04/2024].
See
the
Terms
and
Conditions
(https://onlinelibrary.wiley.com/terms-and-conditions)
on
Wiley
Online
Library
for
rules
of
use;
OA
articles
are
governed
by
the
applicable
Creative
Commons
License

 14680262, 2020, 1, Downloaded from https://onlinelibrary.wiley.com/doi/10.3982/ECTA12675 by Vrije Universiteit Amsterdam Library, Wiley Online Library on [04/04/2024]. See the Terms and Conditions (https://onlinelibrary.wiley.com/terms-and-conditions) on Wiley Online Library for rules of use; OA articles are governed by the applicable Creative Commons License
278 ABADIE,ATHEY,IMBENS,ANDWOOLDRIDGE
TABLEIII
ANARTIFICIALEXAMPLE
∗
|     | Unit | Y (u) | Zi  | E[Ui | ] var(Ui) |     |     |
| --- | ---- | ----- | --- | ---- | --------- | --- | --- |
i
|     | 1   | a   | −1  |       | b 1 |     |     |
| --- | --- | --- | --- | ----- | --- | --- | --- |
|     | 2   | 0   |     | 0 −2b | 1   |     |     |
|     | 3   | 2a  |     | 1     | b 1 |     |     |
so that X =U. Therefore, E[X2]=E [U2]. Also, because potential outcomes do not
i i
| dependonX,itfollowsthatE[XY]=E[X]Y∗(1)=E[U]Y∗(1).Asaresult, |          | i   | i        |     |     |     |     |
| ----------------------------------------------------------- | -------- | --- | -------- | --- | --- | --- | --- |
| i                                                           |          | i i |          | i i | i i |     |     |
|                                                             | (cid:13) |     | (cid:14) |     |     |     |     |
−1(cid:4)3
|     |     | (cid:4)3 (cid:11) | (cid:12) |     |     |     |     |
| --- | --- | ----------------- | -------- | --- | --- | --- | --- |
ab
| θcausal= |     | E X2 |     | E[X]Y∗(1)= |     | (cid:2) |     |
| -------- | --- | ---- | --- | ---------- | --- | ------- | --- |
i
|     |     | i   |     |     | i 2b2+1 |     |     |
| --- | --- | --- | --- | --- | ------- | --- | --- |
|     |     | i=1 |     | i=1 |         |     |     |
(cid:8)=0.
which is different from zero as long as ab In this example, all the potential out-
comefunctionsY∗(·)areflatasafunctionofx,soallunit-levelcausaleffectsofthetype
i
Y∗(u)−Y∗(u(cid:7)) are zero, and yet the causal least squares estimand can be positive or
i i
negativedependingonthevaluesofaandb.
3.4. TheAsymptoticDistributionoftheLeastSquaresEstimator
In this section, we present the main result of the article, describing the properties of
the least squares estimator viewed as an estimator of the causal estimands and, sepa-
rately, viewed as an estimator of the descriptive estimand. In contrast to Section 2, we
do not have exact results, relying instead on asymptotic results based on sequences of
populations.
First, we define the population residuals, denoted by ε , relative to the population
n(cid:2)i
causalestimands,
|     |     | =Y                  | −X(cid:7) | θcausal−Z(cid:7) |                |     |       |
| --- | --- | ------------------- | --------- | ---------------- | -------------- | --- | ----- |
|     | ε   |                     |           |                  | γcausal(cid:3) |     | (3.7) |
|     |     | n(cid:2)i n(cid:2)i | n(cid:2)i | n                | n(cid:2)i n    |     |       |
COMMENT8: Thedefinitionoftheresiduals,ε (cid:2)(cid:3)(cid:3)(cid:3)(cid:2)ε ,mirrorsthatinconventional
|     |     |     |     | n(cid:2)1 | n(cid:2)n |     |     |
| --- | --- | --- | --- | --------- | --------- | --- | --- |
regressionanalysis,buttheirpropertiesareconceptuallydifferent.Forinstance,theresid-
ualsneednotbestochastic.Iftheyarestochastic,theyaresobecauseoftheirdependence
onX .
n
COMMENT 9: We define the residuals here with respect to the population causal pa-
θcausal γcausal.
rameters and Because we focus here on asymptotic results, the difference
n n
betweenthecausalanddescriptiveparametersvanishes,andsodefiningtheresidualsin
termsofthedescriptiveparameterswouldleadtothesameresults.
UndertheassumptionthattheX arejointlyindependent(butnotnecessarilyidenti-
n(cid:2)i
cally distributed), the n products X ε are also jointly independent but not identically
n(cid:2)i n(cid:2)i
distributed. Most importantly, in general the expectations E[X ε ] may vary across
n(cid:2)i n(cid:2)i
i, and need not all be zero. However, as shown in Section 3.2, the averages of these
expectations over the entire population are guaranteed to be zero by the definition of
(θcausal(cid:2)γcausal).Definethelimitsofthepopulationvariance,
n n
(cid:4)n
1
|     |     | (cid:13)cond= lim |     | var(X | ε )(cid:2) |     |     |
| --- | --- | ----------------- | --- | ----- | ---------- | --- | --- |
n(cid:2)i n(cid:2)i
n→∞n
i=1

SAMPLING-BASEDVERSUSDESIGN-BASEDUNCERTAINTY 279
andtheexpectedouterproduct
1 (cid:4)n (cid:11) (cid:12)
(cid:13)ehw= lim E ε2 X X(cid:7) (cid:3)
n→∞n n(cid:2)i n(cid:2)i n(cid:2)i
i=1
The difference between (cid:13)ehw and (cid:13)cond is the limit of the average outer product of the
means,
1
(cid:4)n
(cid:13)μ=(cid:13)ehw−(cid:13)cond= lim E[X ε ]E[X ε ](cid:7)(cid:2)
n→∞n n(cid:2)i n(cid:2)i n(cid:2)i n(cid:2)i
i=1
whichispositivesemidefinite.Weassumeexistenceoftheselimits.
ASSUMPTION9—ExistenceofLimits: (cid:13)cond and(cid:13)ehw existandarepositivedefinite.
THEOREM3: SupposeAssumptions3–9hold,andlet(cid:14)=ΩXX =lim
n→∞
ΩX
n
X.Then,
(i)
√ (cid:5) (cid:6) (cid:5) (cid:5) (cid:6) (cid:6)
N (cid:7) θ −θcausal −→d N 0(cid:2)(cid:14)−1 ρ(cid:13)cond+(1−ρ)(cid:13)ehw (cid:14)−1 (cid:2)
n n
(ii)
√ (cid:5) (cid:6) (cid:5) (cid:6)
N (cid:7) θ −θcausal(cid:2)sample −→d N 0(cid:2)(cid:14)−1(cid:13)cond(cid:14)−1 (cid:2)
n n
(iii)
√ (cid:5) (cid:6) (cid:5) (cid:6)
N (cid:7) θ −θdescr −→d N 0(cid:2)(1−ρ)(cid:14)−1(cid:13)ehw(cid:14)−1 (cid:3)
n n
COMMENT10: Forboththepopulationcausalandthedescriptiveestimand,theasymp-
toticvarianceinthecasewithρ=0reducestothestandardEHWvariance,(cid:14)−1(cid:13)ehw(cid:14)−1.
If the sample size is non-negligible as a fraction of the population size, ρ>0, the dif-
ference between the EHW variance and the finite population causal variance is positive
semidefiniteandequaltoρ(cid:14)−1((cid:13)ehw−(cid:13)cond)(cid:14)−1.
COMMENT 11—The Case With ρ=0: The standard setting where we have a random
sample from a large population is covered by the result in Theorem 3, part (i) or part
(iii)with ρ=0.Forexample,whenweanalyzedatafromtheCPSorPSID,thisseemsa
reasonableperspective.EvenifthesamplingfromtheU.S.populationisnotcompletely
random,itisapproximatelyso,andthesampleiscertainlysmallrelativetothepopulation.
Inthatcase,wedonotneedtoworryaboutwhetherweareinterestedinacausalestimand
becausethestandardmethodsarevalid.
COMMENT12—TheCaseWithρ=1: Thecasewhereweobserveallunitsinthepop-
ulation of interest, covered by the result in Theorem 3, part (i) with ρ=1, or part (ii),
is also common. For example, we may have all the states in the United States, or all the
countries in the world, or all the individuals in the population of interest. In that case,
taking account of the causal nature of the estimand is important, because a descriptive
perspective would suggest the standard errors should be zero. This covers the case dis-
cussedinManskiandPepper(2018).
14680262,
2020,
1,
Downloaded
from
https://onlinelibrary.wiley.com/doi/10.3982/ECTA12675
by
Vrije
Universiteit
Amsterdam
Library,
Wiley
Online
Library
on
[04/04/2024].
See
the
Terms
and Conditions
(https://onlinelibrary.wiley.com/terms-and-conditions)
on Wiley
Online
Library
for
rules
of
use;
OA
articles
are
governed
by
the
applicable
Creative
Commons
License

280 ABADIE,ATHEY,IMBENS,ANDWOOLDRIDGE
COMMENT 13—A Convenience Sample: The setting where we have a convenience
sample,wheretherelationshipbetweenthesampleandthepopulationismurky,ismore
complicated. For example, we may have all internet searches during a particular day, or
allshoppingtripstoasinglesupermarketforagivenweek.Thisis,inourview,animpor-
tantandcommonsetting.Insuchsettings,researchersoftenanalyzethedata,andreport
standard errors based on the sampling perspective, as if the sample is a random sample
from a large population. Typically, they do so implicitly, by simply using standard meth-
odswithoutexplicitlydescribingasamplingprocess.Itseemsastretchtoviewthesample
of shopping trips to a particular supermarket on a particular day as a random sample
fromthepopulationofinterest.Atbest,itisasystematicsamplefromthepopulationof
interest, for example, all individuals going to that particular supermarket, rather than a
random sample from the population of individuals. However, there is no way to quan-
tifytheuncertaintyarisingfromthatsamplingschemewithoutdatafromotherperiodsor
othersupermarkets.Inthatcase,werecommendtoanalyzetheuncertaintyrelativetothe
causalsampleestimand,andtobeclearaboutwhatthatestimandisinordertoprovidea
conceptuallyprecisemeasureofuncertainty.
COMMENT14—TheCaseWithρ∈(0(cid:2)1): Whilethereareclearlymanycasesinprac-
tice where we do observe the entire population of interest, there are also settings where
the following three things hold, at least approximately: (a) the population of interest is
finite,(b)thesampleisarandomsamplefromthispopulation,and(c)theratioofsam-
ple size to population size ρ is known and large enough for this to matter. For example,
MuralidharanandNiehaus(2017)discussedanumberofrandomizedexperimentsinde-
velopment economics where the study sample wasdrawnrandomly fromthe population
ofinterest.Keelsetal.(2005)discussedusinga50%randomsampleinamobilitystudy,
rather than the full population, for cost or computational reasons. The Integrated Pub-
lic Use MicrodataSeries (IPUMS) data include arandom sample of 10%of the census.
Some other recent papers include DellaVigna, Lindner, Reizer, and Schmieder (2017),
whosesampleconsistsofa50%defactorandomsampleofHungariancitizensolderthan
14 and younger than 75 in 2002, Einav, Finkelstein, and Schrimpf (2015), who used a
20% random sample of Medicare Part D beneficiaries from 2007 to 2009, Hanna, Mul-
lainathan,andSchwartzstein(2014),whorandomlyselected117(fromthesetofrespon-
dents) to participate in an experimental trial, and Farber (2015), who used a random
subsample of 2/15 of the drivers in his data set. Another interesting case, with a more
complexsample,isMunnell,Tootell,Browne,andMcEneaney(1996),whousedthepop-
ulation of mortgage applications in the city of Boston in 1990 for Black and Hispanic
applicants (1200 obs) and a random sample of applications by White applicants (3300
obs)forthesamecityandyear.
COMMENT15: Presentingageneralvarianceformulathatincludesρ=0andρ=1as
special cases is helpful because it explicitly connects the two leading perspectives to un-
certainty,sampling-basedanddesign-based.Itshowsthatthereisnoconceptualconflict
between our proposed causal perspective and the standard sampling-based perspective
on uncertainty, that our perspective merely adds a second source of uncertainty. It also
shows that this perspective is particularly relevant when the researcher has observations
on the entire population, a case that previously had not been satisfactorily addressed in
theliterature.
14680262,
2020,
1,
Downloaded
from
https://onlinelibrary.wiley.com/doi/10.3982/ECTA12675
by
Vrije
Universiteit
Amsterdam
Library,
Wiley
Online
Library
on
[04/04/2024].
See
the
Terms
and
Conditions
(https://onlinelibrary.wiley.com/terms-and-conditions)
on
Wiley
Online
Library
for
rules
of use;
OA
articles
are
governed
by
the
applicable
Creative
Commons
License

 14680262, 2020, 1, Downloaded from https://onlinelibrary.wiley.com/doi/10.3982/ECTA12675 by Vrije Universiteit Amsterdam Library, Wiley Online Library on [04/04/2024]. See the Terms and Conditions (https://onlinelibrary.wiley.com/terms-and-conditions) on Wiley Online Library for rules of use; OA articles are governed by the applicable Creative Commons License
SAMPLING-BASEDVERSUSDESIGN-BASEDUNCERTAINTY 281
3.5. TheVarianceUnderCorrectSpecification
Consideraconstanttreatmenteffectassumption,whichisrequiredforacorrectspeci-
ficationofalinearregressionfunctionasafunctionthatdescribespotentialoutcomes.
ASSUMPTION10—ConstantTreatmentEffects:
|     | Y∗  | (u)=u(cid:7)θ +ξ |     |     |     |
| --- | --- | ---------------- | --- | --- | --- |
(cid:2)
|     |     | n(cid:2)i n | n(cid:2)i |     |     |
| --- | --- | ----------- | --------- | --- | --- |
whereθ andξ arenon-stochastic.
n n(cid:2)i
ThisstrengthensAssumption8byrequiringthattheθ donotvarybyi.
n(cid:2)i
UnderAssumption10,Theorem1impliesthatθcausal=θ
n (althoughitneednotbethe
casethatθdescr=θ n
).Then,for
n
|     | (cid:13) | (cid:14)            |           |           |     |
| --- | -------- | ------------------- | --------- | --------- | --- |
|     | (cid:4)n | −1(cid:4)n          |           |           |     |
|     | =        | Z(cid:7)            |           |           |     |
|     | λ        | Z                   | Z ξ       | (cid:2)   |     |
|     | n        | n(cid:2)i n(cid:2)i | n(cid:2)i | n(cid:2)i |     |
|     | i=1      | i=1                 |           |           |     |
weobtainthatequation(3.7)holdsforγcausal=Λ(cid:7)θ +λ =ξ −Z(cid:7)
|     |     |     |     | andε      | λ .Inthis             |
| --- | --- | --- | --- | --------- | --------------------- |
|     |     | n n | n n | n(cid:2)i | n(cid:2)i n(cid:2)i n |
case,theresiduals,ε ,arenon-stochastic.Asaresult,E[X ε ]=E[X ]ε =0,which
| n(cid:2)i |     |     |     | n(cid:2)i n(cid:2)i | n(cid:2)i n(cid:2)i |
| --------- | --- | --- | --- | ------------------- | ------------------- |
implies(cid:13)μ=(cid:13)ehw−(cid:13)cond=0.Thisleadstothefollowingresult.
THEOREM4: SupposethatAssumptions3–10hold.Then,
|     | √ (cid:5)            | (cid:6) (cid:5)                               |     | (cid:6) |     |
| --- | -------------------- | --------------------------------------------- | --- | ------- | --- |
|     | N (cid:7) θ −θcausal | −→d N 0(cid:2)(cid:14)−1(cid:13)ehw(cid:14)−1 |     | (cid:2) |     |
n
n
irrespectiveofthevalueofρ.
Notice that the result of the theorem applies also with θcausal(cid:2)sample replacing θcausal be-
n n
causethetwoparametervectorsareidentical(withprobabilityapproaching1)underAs-
sumption10.
(cid:7)
COMMENT 16: The key insight in this theorem is that the asymptotic variance of θ
n
does not depend on the ratio of the sample to the population size when the regression
function is correctly specified. Therefore, it follows that the usual EHW variance matrix
(cid:7)
is correct for θ n under these assumptions. For the special case with X n(cid:2)i binary and no
attributesbeyondtheintercept,thisresultcanbeinferreddirectlyfromNeyman’sresults
forrandomizedexperiments(Neyman(1923/1990)).Inthatcase,theresultofTheorem4
|     |     |     |     | Y∗ (1)−Y∗ | (0)=θ |
| --- | --- | --- | --- | --------- | ----- |
follows from the restriction of constant treatment effects, , which
|     |     |     |     | n(cid:2)i | n(cid:2)i n |
| --- | --- | --- | --- | --------- | ----------- |
is extended to the more general case of non-binary regressors in Assumption 10. The
asymptoticvarianceof(cid:7)γ
n ,theleastsquaresestimatorofthecoefficientsontheattributes,
stilldependsontheratioofsampletopopulationsize,anditcanbeshownthatthecon-
ventionalrobustEHWestimatorcontinuestooverestimatethevarianceof(cid:7)γ .Formore
n
details,seetheearlierversionofthispaper(Abadieetal.(2014)).
|     | 4. ESTIMATINGTHEVARIANCE |     |     |     |     |
| --- | ------------------------ | --- | --- | --- | --- |
We now turn to the problem of estimating the variance for the descriptive and
= (cid:14)−1(ρ(cid:13)cond +
causal estimands. In what follows, we will use the shorthands Vcausal

282 ABADIE,ATHEY,IMBENS,ANDWOOLDRIDGE
(1 − ρ)(cid:13)ehw)(cid:14)−1, Vcausal(cid:2)sample = (cid:14)−1(cid:13)cond(cid:14)−1, Vdescr = (1 − ρ)(cid:14)−1(cid:13)ehw(cid:14)−1, and Vehw =
(cid:14)−1(cid:13)ehw(cid:14)−1.Therearefourcomponentstotheasymptoticvariances,ρ,(cid:14),(cid:13)ehw,and(cid:13)cond.
The first three are straightforward to estimate. ρ can be estimated as (cid:7)ρ =N/n, as long
n
asthepopulationsizeisknown.Toestimate(cid:14),firstestimateΛ as
n
(cid:13) (cid:14)(cid:13) (cid:14)
(cid:4)n (cid:4)n −1
Λ (cid:7) = R U Z(cid:7) R Z Z(cid:7) (cid:3)
n n(cid:2)i n(cid:2)i n(cid:2)i n(cid:2)i n(cid:2)i n(cid:2)i
i=1 i=1
Thenonecanestimate(cid:14)astheaverageofthematrixofouterproductsoverthesample:
(cid:7) (cid:14) = 1
(cid:4)n
R (U −Λ (cid:7) Z )(U −Λ (cid:7) Z )(cid:7)(cid:3)
n N n(cid:2)i n(cid:2)i n n(cid:2)i n(cid:2)i n n(cid:2)i
i=1
Itisalsostraightforwardtoestimate(cid:13)ehw.First,weestimatetheresidualsfortheunitsin
thesample,(cid:7)ε =Y −(U −Λ (cid:7) Z )(cid:7)(cid:7) θ −Z(cid:7) (cid:7)γ ,andthenweestimate(cid:13)ehw as
n(cid:2)i n(cid:2)i n(cid:2)i n n(cid:2)i n n(cid:2)i n
(cid:7) (cid:13)ehw= 1
(cid:4)n
R (U −Λ (cid:7) Z )(cid:7)ε2 (U −Λ (cid:7) Z )(cid:7)(cid:3)
n N n(cid:2)i n(cid:2)i n n(cid:2)i n(cid:2)i n(cid:2)i n n(cid:2)i
i=1
TheEHWlargesamplevariance,Vehw,isthenestimatedas
V (cid:7) ehw=(cid:7) (cid:14)−1 (cid:7) (cid:13)ehw (cid:7) (cid:14)−1(cid:3)
n n n n
LEMMA2: SupposeAssumptions3–7and9holdwithδ=4.Then,
V (cid:7) ehw−→p Vehw(cid:3)
n
LetV (cid:7) descr=(1−(cid:7)ρ )V (cid:7) ehw.TheresultofLemma2immediatelyimpliesV (cid:7) descr→p Vdescr.
n n n n
ItismorechallengingtoestimateVcausal andVcausal(cid:2)sample becausetheyinvolve(cid:13)cond.Es-
timating(cid:13)cond iscomplicatedbecauseofthesamereasonthatcomplicatestheestimation
ofthevarianceoftheaveragetreatmenteffectestimatorinSection2.Inthatcase,there
are three terms in the expression for the variance in equation (2.3). The first two are
straightforwardtoestimate,butthethirdone,S2/n,cannotbeestimatedconsistentlybe-
θ
cause we do not observeboth potential outcomes forthe same units. Often, researchers
usetheconservativeestimatorbasedonignoringS2/n.Ifweproceedinthesamefashion
θ (cid:7) fortheregressioncontextofSection3,weobtaintheconservativeestimator Vehw,based
onignoring(cid:13)μ.Weshow,however,thatinthepresenceofattributes,wecanimprovethe
varianceestimator.WebuildonAbadieandImbens(2008),Abadie,Imbens,andZheng
(2014),andFogarty(2016)who,incontextsdifferentthantheonestudiedinthisarticle,
have used the explanatory power of attributes to improve variance estimators. Abadie
andImbens(2008)andAbadie,Imbens,andZheng(2014)didsousingnearest-neighbor
techniques. Here, we follow Fogarty (2016) and apply linear regression techniques. The
proposedestimatorreplacestheexpectationsE[X ε ],whichcannotbeconsistentlyes-
n(cid:2)i n(cid:2)i
timated,withpredictorsfromalinearleastsquaresprojectionofestimatesofX ε on
n(cid:2)i n(cid:2)i theattributes,Z .LetX (cid:7) =U −Λ (cid:7) Z ,and
n(cid:2)i n(cid:2)i n(cid:2)i n n(cid:2)i
(cid:13) (cid:14)(cid:13) (cid:14)
G (cid:7) = 1
(cid:4)n
R X (cid:7) (cid:7)ε Z(cid:7) 1
(cid:4)n
R Z Z(cid:7)
−1
(cid:3)
n N n(cid:2)i n(cid:2)i n(cid:2)i n(cid:2)i N n(cid:2)i n(cid:2)i n(cid:2)i
i=1 i=1
14680262,
2020,
1,
Downloaded
from
https://onlinelibrary.wiley.com/doi/10.3982/ECTA12675
by Vrije
Universiteit
Amsterdam
Library,
Wiley
Online
Library
on
[04/04/2024].
See
the
Terms
and Conditions
(https://onlinelibrary.wiley.com/terms-and-conditions)
on
Wiley
Online
Library
for
rules
of
use;
OA
articles
are
governed
by
the applicable
Creative
Commons
License

SAMPLING-BASEDVERSUSDESIGN-BASEDUNCERTAINTY 283
The matrix G (cid:7) contains the coefficients of a least squares regression of X (cid:7) (cid:7)ε on Z .
n n(cid:2)i n(cid:2)i n(cid:2)i
(cid:7)
ThenextassumptionensuresconvergenceofG .
n
ASSUMPTION11:
1
(cid:4)n
E[X ε ]Z(cid:7)
n n(cid:2)i n(cid:2)i n(cid:2)i
i=1
hasalimit.
Considernowthefollowingestimator:
(cid:7) (cid:13)Z= 1
(cid:4)n
R (X (cid:7) (cid:7)ε −G (cid:7) Z )(X (cid:7) (cid:7)ε −G (cid:7) Z )(cid:7)(cid:2)
n N n(cid:2)i n(cid:2)i n(cid:2)i n n(cid:2)i n(cid:2)i n(cid:2)i n n(cid:2)i
i=1
which uses G (cid:7) Z in lieu of a consistent estimator of E[X ε ]. Notice that we do not
n n(cid:2)i n(cid:2)i n(cid:2)i
assume that E[X ε ] is linear in Z . However, we will show that, as long as the at-
n(cid:2)i n(cid:2)i n(cid:2)i
tributes can linearly explain some of the variance in X (cid:7) (cid:7)ε , the estimator (cid:7) (cid:13)Z is smaller
(cid:7) n(cid:2)i n(cid:2)i n
(inamatrixsense)than(cid:13)ehw.Theseresultsareprovidedinthefollowinglemma.
n
LEMMA 3: Suppose Assumptions 3–7, 9, and 11 hold with δ=4. Then, 0≤(cid:7) (cid:13)Z ≤(cid:7) (cid:13)ehw,
n n
and (cid:7) (cid:13)Z →p (cid:13)Z, where (cid:13)cond ≤(cid:13)Z ≤(cid:13)ehw (all inequalities are to be understood in a matrix
n
sense).
Estimators of Vcausal(cid:2)sample and Vcausal follow immediately from Lemma 3 by replacing
(cid:7)
(cid:13)cond with the estimate (cid:13)Z in the asymptotic variance formulas of Theorem 3, leading
to V (cid:7) causal(cid:2)sample =(cid:7) (cid:14)−1 (cid:7) (cid:13)Z (cid:7) (cid:14)−1 n for the estimation of Vcausal(cid:2)sample and V (cid:7) causal =(cid:7)ρ V (cid:7) causal(cid:2)sample+
(1− n (cid:7)ρ )V (cid:7) ehw for t n he e n sti n mation of Vcausal. These estimators are no n t larger n (a n nd typically
n n (cid:7)
smaller)thanVehw andtheyremainconservativeinlargesamples.
n
COMMENT 17: A special case of the adjusted variance arises when Z
n(cid:2)i
is a set of ex-
haustiveandmutuallyexclusivedummyvariables,orifwereducetheinformationinZ
n(cid:2)i
tosuchindicators.Then,theresidualsfromregressingX (cid:7) (cid:7)ε onZ aresimplystratum-
n(cid:2)i n(cid:2)i n(cid:2)i
specific demeaned versions of X (cid:7) (cid:7)ε , and a conservative estimator of (cid:13)cond can be ob-
n(cid:2)i n(cid:2)i
tainedusingthevarianceformulasinWooldridge(2001)forstandardstratifiedsamples.
5. SIMULATIONS
In this section, weuseasimpledata-generatingprocessaswellassimulations toillus-
tratethedifferencebetweentheconventionalEHWvarianceestimatorandthevariance
estimatorsproposedinthisarticle.Wefocusonthecaseofasinglecausalvariable,X .
n(cid:2)i
Inadditiontothecausalvariable,thesimulationsemployanoutcomevariable, Y ,and
n(cid:2)i
avectorofattributes,Z ,whichconsistsofaconstantequalto1andkvaluesdrawnin-
n(cid:2)i
dependentlyfromthestandardnormaldistribution.Thepotentialoutcomefunctionhas
theforminequation(3.6).Populationvaluesofθ aregeneratedasindependentdraws
n(cid:2)i
fromanormaldistributionwithmeanZ(cid:7) ψ,whereψ=(0(cid:2)ψ (cid:2)(cid:3)(cid:3)(cid:3)(cid:2)ψ )(cid:7) isak+1vector,
n(cid:2)i 1 k
and variance σ2. Population values of ξ and U are generated as independent draws
θ n(cid:2)i n(cid:2)i
14680262,
2020,
1,
Downloaded
from
https://onlinelibrary.wiley.com/doi/10.3982/ECTA12675
by
Vrije
Universiteit
Amsterdam
Library,
Wiley
Online
Library
on
[04/04/2024].
See
the
Terms
and
Conditions
(https://onlinelibrary.wiley.com/terms-and-conditions)
on
Wiley
Online
Library
for
rules
of
use;
OA
articles
are
governed
by
the
applicable
Creative
Commons
License

 14680262, 2020, 1, Downloaded from https://onlinelibrary.wiley.com/doi/10.3982/ECTA12675 by Vrije Universiteit Amsterdam Library, Wiley Online Library on [04/04/2024]. See the Terms and Conditions (https://onlinelibrary.wiley.com/terms-and-conditions) on Wiley Online Library for rules of use; OA articles are governed by the applicable Creative Commons License
| 284 |     |     | ABADIE,ATHEY,IMBENS,ANDWOOLDRIDGE |     |     |     |     |     |     |     |
| --- | --- | --- | --------------------------------- | --- | --- | --- | --- | --- | --- | --- |
from a normal distribution with mean 0 and variance 1. Because in this data-generating
processE[U ]=0,itfollowsthatΛ isarow-vectorofzerosandX =U .Weusethis
|     | n(cid:2)i |     |     | n   |     |     |     | n(cid:2)i | n(cid:2)i |     |
| --- | --------- | --- | --- | --- | --- | --- | --- | --------- | --------- | --- |
data-generatingprocessto produceapopulationofsize n.For this data-generatingpro-
cess,itcanbeshownthat(cid:14)=1,(cid:13)ehw=1+3(ψ(cid:7)ψ+σ2)and(cid:13)cond=1+2(ψ(cid:7)ψ+σ2),and
|     |     |     |     |     |     | θ   |     |     |     | θ   |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
(cid:13)Z=1+2ψ(cid:7)ψ+3σ2 withprobability1.Ineachsimulationrepetition,wesampleunitsat
θ
randomwithprobabilityρfromthepopulation.Asaresult,thesamplesizeN israndom
(cid:7)
with E[N]=nρ. For each sample, we estimate θ by least squares (as in equation (3.2))
n
andanumberofvarianceestimators.
In Table IV, we report the results of the simulations. We consider seven designs. The
firstcolumnreportsthebasicdesign,withρ=0(cid:3)01andn=100(cid:2)000,sotheaveragesam-
k=1,and
ple size is 1000.In this design, there is one stochastic regressor,so the distri-
bution of the treatment effect, θ , is given by parameter values ψ=(0(cid:2)2)(cid:7) and σ2=1.
|     |     |     |     | n(cid:2)i |     |     |     |     |     | θ   |
| --- | --- | --- | --- | --------- | --- | --- | --- | --- | --- | --- |
Theremainingdesignsinthesecondtoseventhcolumnsarevariationsofthebasicdesign
inthefirstcolumn.Intheseconddesign,weincreasethedimensionalityof Z usedfor
n(cid:2)i
estimation from two to ten. Still, in this design ψ has all entries equal to zero except for
=2,soonlythefirststochasticregressormattersforthedistributionofθ
| ψ   |     |     |     |     |     |     |     |     | .Inthenext |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | ---------- | --- |
| 1   |     |     |     |     |     |     |     |     | n(cid:2)i  |     |
design,wechangethepopulationsizeto10,000,sothattheaveragesamplesizeis100.In
the fourth design, we change the population size to 1000 and the sampling rate, ρ, to 1.
Inthefifthdesign,weimposeψ(cid:7)ψ=0,whichmakesthetreatmenteffectunrelatedtothe
=0,
regressors, Z . In the sixth design, we set σ2 which removes the stochastic part of
|     |     | n(cid:2)i |     |     |     | θ   |     |     |     |     |
| --- | --- | --------- | --- | --- | --- | --- | --- | --- | --- | --- |
thetreatmenteffect.Inthelastdesign,ψ(cid:7)ψ=0andσ2=0,sothetreatmenteffectiscon-
θ
stant.ThefirstpanelofTableIVprovidestheparametersofeachofthesevensimulation
designs.
(cid:7)
The second panel of Table IV reports the standard deviations of ( θ − θdescr),
n
| (cid:7) | −θcausal(cid:2)sample), |     | (cid:7) | −θcausal) |     |     |     |     |     | n   |
| ------- | ----------------------- | --- | ------- | --------- | --- | --- | --- | --- | --- | --- |
( θ and ( θ across simulation iterations. The remain ing pa nels
| n   | n   |     | n   | n   |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
report feasible standard errors based on the estimators of Section 4 as well as bootstrap
standard errors, along with coverage rates of the corresponding 95 percent confidence
intervals. We employ 50,000 iterations for the simulations and 1000 bootstrap samples.
Thecoverageratesineachofthepanelsofthetablearebasedonaddingandsubtracting
1.96timesthestandarderrorswhoseaverageappearsinthefirstrowofthatpanel.
ρ=0(cid:3)01
For the basic design in the first column of Table IV, is very small, and EHW
and bootstrap standard errors provide accurate estimates of the standard deviations of
| (cid:7) |     | (cid:7) |     |     |     |     |     | (cid:7) |     |     |
| ------- | --- | ------- | --- | --- | --- | --- | --- | ------- | --- | --- |
( θ −θdescr)and( θ −θcausal).However,thestandarddeviationof( θ −θcausal(cid:2)sample)issub-
| n   |                   | n   |            |                      |     |                          |     | n   |              |     |
| --- | ----------------- | --- | ---------- | -------------------- | --- | ------------------------ | --- | --- | ------------ | --- |
|     | n                 |     | n          | (cid:7) −θdescr)and( |     | (cid:7) −θcausal),andthe |     | n   |              |     |
| sta | ntial lysmallerth |     | ant hatof( | θ                    |     | θ                        |     | EHW | andbootstrap |     |
|     |                   |     |            | n                    | n   | n n                      |     |     |              |     |
varianceestimatorsareveryconservativeforthesampleaveragecausaleffect,θcausal(cid:2)sample.
|     |     |     |     | (cid:7) |     |     |     |     |     | n   |
| --- | --- | --- | --- | ------- | --- | --- | --- | --- | --- | --- |
The variance estimator based on Vcausal(cid:2)sample is substantially smaller, and still has more
n
than correct coverage for θcausal(cid:2)sample. Increasing the number of regressors in the second
design leaves the result virtually unaffected. The same patterns of results appear in the
third column, albeit with less precise variance estimators due to much smaller sample
sizes.Inthefourthdesign,ρ=1and,aspredictedbytheresultsinSection4,EHWstan-
(cid:7) −θdescr).Thesameistrueforboot-
| darderrorsgreatlyoverestimatethevariabilityof( |     |     |     |     |     | θ   |     |     |     |     |
| ---------------------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|                                                |     |     |     |     |     | n n |     |     |     |     |
strapstandarderrors.Inthefifthdesign,wegobacktothesmallsamplingrate,ρ=0(cid:3)01
and this time ψ(cid:7)ψ=0, so regressors do not explain variation in treatment effects, and
(cid:13)Z=(cid:13)ehw.AssuggestedbytheresultsinSections3and4,allvarianceestimatorsproduce
similarresultsinthisdesign.Inthesixthdesign,whereregressorsexplainallthevariation
intreatmenteffects,(cid:13)Z=(cid:13)condandstandarderrorsbasedonV (cid:7) (cid:7)
|     |     |     |     |     |         |     | causal(cid:2)sampleandV |         | causalclosely |     |
| --- | --- | --- | --- | --- | ------- | --- | ----------------------- | ------- | ------------- | --- |
|     |     |     |     |     | (cid:7) |     | n                       | (cid:7) | n             |     |
approximate the standard deviations of ( θ −θcausal(cid:2)sample) and ( θ −θcausal), r espectively.
|     |     |     |     |     | n   | n   |     | n n |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
Inthefinaldesignwithaconstanttreatmenteffect,allthevariancesaresimilar.

 14680262, 2020, 1, Downloaded from https://onlinelibrary.wiley.com/doi/10.3982/ECTA12675 by Vrije Universiteit Amsterdam Library, Wiley Online Library on [04/04/2024]. See the Terms and Conditions (https://onlinelibrary.wiley.com/terms-and-conditions) on Wiley Online Library for rules of use; OA articles are governed by the applicable Creative Commons License
SAMPLING-BASEDVERSUSDESIGN-BASEDUNCERTAINTY 285
TABLEIV
SIMULATIONRESULTSWITHCOVERAGEFORNOMINAL95%CONFIDENCEINTERVALS
E[N]=ρn
|     | 1000 1000 | 100 1000 | 1000 1000 | 1000 |
| --- | --------- | -------- | --------- | ---- |
| ρ   | 0.01 0.01 | 0.01 1   | 0.01 0.01 | 0.01 |
| k   | 1 10      | 1 1      | 1 1       | 1    |
ψ(cid:7)ψ
|     | 4 4 | 4 4 | 0 4 | 0   |
| --- | --- | --- | --- | --- |
σ2
|     | 1 1 | 1 1 | 1 0 | 0   |
| --- | --- | --- | --- | --- |
θ
(cid:7)
| sd( θ −θdescr) | 0.125 0.126 | 0.399 0.000 | 0.063 0.113 | 0.031 |
| -------------- | ----------- | ----------- | ----------- | ----- |
(cid:7) n n
sd θ −θcausal(cid:2)sample) 0.105 0.104 0.331 0.100 0.055 0.095 0.032
(cid:7) n n
| sd θ −θcausal) | 0.125 0.126 | 0.400 0.100 | 0.063 0.114 | 0.032 |
| -------------- | ----------- | ----------- | ----------- | ----- |
n n
(cid:7)
| Average(Vehw/N)1/2 | 0.125 0.124 | 0.370 0.121 | 0.063 0.113 | 0.032 |
| ------------------ | ----------- | ----------- | ----------- | ----- |
n
| Coverageθdescr | 0.949 0.947 | 0.923 1.000 | 0.948 0.947 | 0.950 |
| -------------- | ----------- | ----------- | ----------- | ----- |
n
Coverageθcausal(cid:2)sample 0.980 0.981 0.969 0.982 0.974 0.981 0.950
n
| Coverageθcausal | 0.948 0.947 | 0.922 0.982 | 0.947 0.947 | 0.950 |
| --------------- | ----------- | ----------- | ----------- | ----- |
n
(cid:7)
Average(Vboot/N)1/2 0.126 0.127 0.426 0.122 0.064 0.115 0.032
n
| Coverageθdescr | 0.950 0.950 | 0.955 1.000 | 0.950 0.949 | 0.953 |
| -------------- | ----------- | ----------- | ----------- | ----- |
n
Coverageθcausal(cid:2)sample 0.981 0.982 0.986 0.982 0.975 0.981 0.951
n
| Coverageθcausal | 0.950 0.949 | 0.955 0.982 | 0.949 0.949 | 0.951 |
| --------------- | ----------- | ----------- | ----------- | ----- |
n
(cid:7)
Average(Vdesc/N)1/2 0.124 0.124 0.368 0.000 0.063 0.113 0.031
n
| Coverageθdescr | 0.948 0.946 | 0.921 1.000 | 0.947 0.946 | 0.949 |
| -------------- | ----------- | ----------- | ----------- | ----- |
n
Coverageθcausal(cid:2)sample 0.980 0.980 0.968 0.000 0.973 0.981 0.948
n
| Coverageθcausal | 0.947 0.946 | 0.921 0.000 | 0.946 0.946 | 0.948 |
| --------------- | ----------- | ----------- | ----------- | ----- |
n
(cid:7)causal(cid:2)sample/N)1/2
| Average(V | 0.108 0.107 | 0.317 0.104 | 0.063 0.094 | 0.032 |
| --------- | ----------- | ----------- | ----------- | ----- |
n
| Coverageθdescr | 0.908 0.905 | 0.872 1.000 | 0.948 0.894 | 0.950 |
| -------------- | ----------- | ----------- | ----------- | ----- |
n
Coverageθcausal(cid:2)sample 0.956 0.957 0.937 0.957 0.974 0.948 0.949
n
| Coverageθcausal | 0.907 0.904 | 0.870 0.957 | 0.947 0.892 | 0.949 |
| --------------- | ----------- | ----------- | ----------- | ----- |
n
(cid:7)
Average(Vcausal/N)1/2 0.125 0.124 0.369 0.104 0.063 0.113 0.032
n
| Coverageθdescr | 0.949 0.947 | 0.922 1.000 | 0.948 0.947 | 0.950 |
| -------------- | ----------- | ----------- | ----------- | ----- |
n
Coverageθcausal(cid:2)sample 0.980 0.981 0.969 0.957 0.974 0.981 0.950
n
| Coverageθcausal | 0.948 0.947 | 0.922 0.957 | 0.947 0.946 | 0.950 |
| --------------- | ----------- | ----------- | ----------- | ----- |
n
|     | 6. CONCLUSION |     |     |     |
| --- | ------------- | --- | --- | --- |
Inthisarticle,westudytheinterpretationofstandarderrorsinregressionanalysiswhen
theassumptionthatthesampleisdrawnrandomlyfromamuchlargerpopulationofinter-
estisnotappropriate.Webaseourresultsonapotentialoutcomeframework,wherethe
estimandsofinterestmaybedescriptiveorcausal,andweprovideacoherentinterpreta-
tion for standard errors that allows for uncertainty coming from both random sampling
and from conditional random assignment. The standard errors estimators proposed in
thisarticlemaybedifferentfromtheconventionalones,andtheymayvarydependingon
(i)thespecificnatureoftheestimandofinterest(i.e.,descriptiveorcausal),(ii)thefrac-
tionofthepopulationrepresentedinthesample,and(iii)theextenttowhichmeasured
attributesexplainvariationintreatmenteffects.
In the current article, we focus exclusively on linear regression models. The concerns
weraiseinthisarticleariseinmanyothersettingsandforotherkindsofhypotheses,and
theimplicationswouldneedtobeworkedoutforthosesettings.Thus,weseethisarticle
asafirststepinabroaderresearchprogram.

286 ABADIE,ATHEY,IMBENS,ANDWOOLDRIDGE
APPENDIX
A.1. ABayesianApproach
Given that we are advocating for a different conceptual approach to modeling infer-
ence,itisusefultolookattheproblemfrommorethanoneperspective.Inthissection,
weconsideraBayesianperspectiveandre-analyzetheexamplefromSection 2.Viewing
theproblemfromaBayesianperspectivereinforcesthepointthatformallymodelingthe
populationandthesamplingprocessleadstotheconclusionthatinferenceisdifferentfor
descriptiveandcausalquestions.Notethatinthisdiscussion,thenotationwillnecessarily
be slightly different from the rest of the article; notation and assumptions introduced in
thissubsectionapplyonlywithinthissubsection.
DefineY∗(1),Y∗(0)tobethenvectorswithtypicalelementsY∗(1)andY∗(0),respec-
n n i i tively.WeviewthenvectorsY∗(1),Y∗(0),R ,andX asrandomvariables,someobserved
n n n n
andsomeunobserved.Weassumetherowsofthen×4matrix[Y∗(1)(cid:2)Y∗(0)(cid:2)R (cid:2)X ]are
n n n n
exchangeable.Then,byappealingtoDeFinetti’stheorem,wemodelthis,withnoessential
lossofgenerality(forlargen)astheproductofnindependentandidenticallydistributed
randomquadruples(Y∗(1)(cid:2)Y∗(0)(cid:2)R(cid:2)X)givensomeunknownparameterβ:
i i i i
(cid:5) (cid:6) (cid:27)n (cid:5) (cid:6)
f Y∗(1)(cid:2)Y∗(0)(cid:2)R (cid:2)X = f Y∗(1)(cid:2)Y∗(0)(cid:2)R(cid:2)X|β (cid:3) n n n n i i i i
i=1
Inference then proceeds by specifying a prior distribution for β, say p(β). To make this
specific, consider the following model. Let X and R have Binomial distributions with
i i
parametersqandρ,
(cid:5) (cid:6) (cid:5) (cid:6)
Pr X =1|Y∗(1)(cid:2)Y∗(0)(cid:2)R =q(cid:2) Pr R =1|Y∗(1)(cid:2)Y∗(0) =ρ(cid:3) i i i i i i i
Thepairs(Y∗(1)(cid:2)Y∗(0))areassumedtobejointlynormallydistributed:
i i
(cid:9) (cid:10)(cid:15) (cid:9)(cid:9) (cid:10) (cid:9) (cid:10)(cid:10)
Y∗(1) (cid:15) μ σ2 κσ σ
i (cid:15)μ (cid:2)μ (cid:2)σ2(cid:2)σ2(cid:2)κ∼N 1 (cid:2) 1 1 0 (cid:2)
Y∗(0) 1 0 1 0 μ κσ σ σ2
i 0 1 0 0
sothatthefullparametervectorisβ=(q(cid:2)ρ(cid:2)μ (cid:2)μ (cid:2)σ2(cid:2)σ2(cid:2)κ).
1 0 1 0
We change the observational scheme slightly from Section 2 to allow for the analytic
derivation of posterior distributions. We assume that for all units in the population we
observethepair(R(cid:2)X),andforunitswithR =1weobservetheoutcomeY =Y∗(X).
DefineY (cid:16) =RY,so i for i allunitsinthepopula i tionweobservethetriple(R(cid:2)X i (cid:2)Y (cid:16)i ).L i et
i (cid:16) i i ¯ i i i R ,X ,andY bethenvectorsofthesevariables.Y denotestheaverageofY inthesub-
po n pul n ationwi n thR =1andX =1,andY ¯ denotest 1 heaverageofY inthesub i population
i i 0 i
withR =1andX =0.
i i
Thedescriptiveestimandis
1
(cid:4)n
1
(cid:4)n
θdescr= XY − (1−X)Y(cid:3)
n n i i n i i
1 i=1 0 i=1
Thecausalestimandis
1
(cid:4)n (cid:5) (cid:6)
θcausal= Y∗(1)−Y∗(0) (cid:3)
n n i i
i=1
14680262,
2020,
1,
Downloaded
from
https://onlinelibrary.wiley.com/doi/10.3982/ECTA12675
by
Vrije
Universiteit
Amsterdam
Library,
Wiley
Online
Library
on
[04/04/2024].
See
the
Terms
and Conditions
(https://onlinelibrary.wiley.com/terms-and-conditions)
on Wiley
Online
Library
for
rules
of
use;
OA
articles
are
governed
by
the
applicable
Creative
Commons
License

SAMPLING-BASEDVERSUSDESIGN-BASEDUNCERTAINTY 287
It is interesting to compare these estimands to an additional estimand, the super-
populationaveragetreatmenteffect,
θcausal=μ −μ (cid:3)
1 0
Ingeneral,thesethreeestimandsaredistinct,withtheirownposteriordistributions,but
insomecases,notablywhennislarge,thethreeposteriordistributionsaresimilar.
Itisinstructivetoconsideraverysimplecasewhereanalyticsolutionsfortheposterior
distributionforθdescr,θcausal,andθcausal areavailable.Supposeσ2,σ2,κ,andqareknown,
n n 1 0
so that the only unknown parameters are the two means μ and μ . Finally, let us use
1 0
independent,diffuse(improper),priordistributionsforμ andμ .
1 0 (cid:16)
Then,astandardresultisthattheposteriordistributionfor(μ (cid:2)μ )given(R (cid:2)X (cid:2)Y )
1 0 n n n
is
(cid:9) (cid:10) (cid:9)(cid:9) (cid:10) (cid:9) (cid:10)(cid:10)
¯
μ μ 1 |R n (cid:2)X n (cid:2) (cid:16) Y n ∼N Y Y ¯ 1 (cid:2) σ 1 2/ 0 N 1 σ2/ 0 N (cid:2)
0 0 0 0
where N is the number of units with R =1 and X =1, and N is the number of units
1 i i 0
withR =1andX =0.Thisdirectlyleadstotheposteriordistributionforθcausal:
i i
(cid:9) (cid:10)
θcausal|R (cid:2)X (cid:2) (cid:16) Y ∼N Y ¯ −Y ¯ (cid:2) σ 1 2 + σ 0 2 (cid:3)
n n n 1 0 N N
1 0
Alongercalculationleadstotheposteriordistributionforthedescriptiveestimand:
(cid:9) (cid:9) (cid:10) (cid:9) (cid:10)(cid:10)
θdescr|R (cid:2)X (cid:2) (cid:16) Y ∼N Y ¯ −Y ¯ (cid:2) σ 1 2 1− N 1 + σ 0 2 1− N 0 (cid:3)
n n n n 1 0 N n N n
1 1 0 0
The implied posterior interval for θdescr is very similar to the corresponding confidence
interval based on the normal appro n ximation to the sampling distribution for Y ¯ −Y ¯ .
1 0
If n and n are large, this posterior distribution is close to the posterior distribution
1 0
of the causal estimand. If, on the other hand, N =n and N =n , then the posterior
distributionofthedescriptiveestimandbecomesd 1 egen 1 eratean 0 dcen 0 teredatY ¯ −Y ¯ .
1 0
Asomewhatlongercalculationforθcausal leadsto
n
(cid:9)
(cid:5) (cid:6) (cid:5) (cid:6)
θcausal|R (cid:2)X (cid:2) (cid:16) Y ∼N Y ¯ −Y ¯ (cid:2) N 0σ2 1−κ2 + N 1σ2 1−κ2
n n n n 1 0 n2 1 n2 0
n−N n−N n−N
+ σ2+ σ2−2 κσ σ
n2 1 n2 0 n2 1 0
(cid:9) (cid:9) (cid:10) (cid:10) (cid:9) (cid:9) (cid:10) (cid:10) (cid:10)
σ2 σ N 2 σ2 σ N 2
+ 1 1− 1−κ 0 1 + 0 1− 1−κ 1 0 (cid:3)
N σ n N σ n 1 1 0 0
Consider the special case of constant treatment effects, where Y(1)−Y(0)=μ −μ . i i 1 0
Then,κ=1,andσ =σ ,andtheposteriordistributionofθcausal isthesameastheposte-
1 0 n
rior distribution of θcausal. The posterior distributions coincide for θcausal and θcausal in the
n
limitasngoestoinfinity,regardlessofthevaluesofκ,σ ,andσ .
1 0
Tosummarize,ifthepopulationislarge,relativetothesample,theposteriordistribu-
tionsofθdescr,θcausal,andθcausal agree.However,ifthepopulationissmall,thethreeposte-
n n
riordistributionsdiffer,andtheresearcherneedstobepreciseindefiningtheestimand.
14680262,
2020,
1,
Downloaded
from
https://onlinelibrary.wiley.com/doi/10.3982/ECTA12675
by
Vrije
Universiteit
Amsterdam
Library,
Wiley
Online
Library
on
[04/04/2024].
See
the
Terms
and
Conditions
(https://onlinelibrary.wiley.com/terms-and-conditions)
on
Wiley
Online
Library
for
rules
of use;
OA
articles
are
governed
by
the
applicable
Creative
Commons
License

 14680262, 2020, 1, Downloaded from https://onlinelibrary.wiley.com/doi/10.3982/ECTA12675 by Vrije Universiteit Amsterdam Library, Wiley Online Library on [04/04/2024]. See the Terms and Conditions (https://onlinelibrary.wiley.com/terms-and-conditions) on Wiley Online Library for rules of use; OA articles are governed by the applicable Creative Commons License
| 288 |     | ABADIE,ATHEY,IMBENS,ANDWOOLDRIDGE |     |     |     |     |     |     |     |     |
| --- | --- | --------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- |
Insuchcases,simplyusingtheposteriorofthesuper-populationestimandθcausal=μ −μ
|     |     |     |     |     |     |     |     |     |     | 1 0 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
maynotbeappropriate,becausetheposteriorinferencesforθcausal willdifferfromthose
ofθcausal orθdescr.
| n   | n   |     |     |     |     |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
A.2. Proofs
| PROOFOFLEMMA1: |     |     | SeeSupplementalMaterial. |     |     |     |     |     | Q.E.D. |     |
| -------------- | --- | --- | ------------------------ | --- | --- | --- | --- | --- | ------ | --- |
(cid:2)
PROOFOFTHEOREM1: Fornlargeenough, n Z Z (cid:7) isfullrankandΛ exists,so
|     |     |     |     |     |     | i=1 | n(cid:2)i n (cid:2)i |     | n   |     |
| --- | --- | --- | --- | --- | --- | --- | -------------------- | --- | --- | --- |
=0.Thisimplies
ΩZX
n
|                            |     |          |     | (cid:13) | (cid:14)            |            |                     |                   |     |     |
| -------------------------- | --- | -------- | --- | -------- | ------------------- | ---------- | ------------------- | ----------------- | --- | --- |
|                            |     |          |     | (cid:4)n |                     | −1(cid:4)n |                     |                   |     |     |
|                            |     |          |     |          | (cid:11) (cid:12)   |            |                     |                   |     |     |
|                            |     | θcausal= |     |          | X(cid:7)            |            | E[X                 | ](cid:3)          |     |     |
|                            |     |          |     | E        | X                   |            | Y                   |                   |     |     |
|                            |     |          | n   |          | n(cid:2)i n(cid:2)i |            | n(cid:2)i n(cid:2)i |                   |     |     |
|                            |     |          |     | i=1      |                     | i=1        |                     |                   |     |     |
|                            |     |          |     | =B       | ,whichimpliesE[X    |            | ]=0,Ω               | (cid:16) XZ=0,and |     |     |
| Moreover,fornlargeenough,Λ |     |          |     | n        | n                   |            | n(cid:2)i           |                   |     |     |
n
|     |     |     | (cid:13) |     |     | (cid:14) |     |     |     |     |
| --- | --- | --- | -------- | --- | --- | -------- | --- | --- | --- | --- |
−1(cid:4)n
|     |                       |     |     | (cid:4)n  | (cid:11)     | (cid:12) |           |                     |     |     |
| --- | --------------------- | --- | --- | --------- | ------------ | -------- | --------- | ------------------- | --- | --- |
|     | θcausal(cid:2)sample= |     |     | R         | E X X(cid:7) |          | R E[X     | Y ]                 |     |     |
|     |                       |     |     | n(cid:2)i | n(cid:2)i    |          | n(cid:2)i | n(cid:2)i n(cid:2)i |     |     |
|     | n                     |     |     |           | n(cid:2)i    |          |           |                     |     |     |
|     |                       |     |     | i=1       |              |          | i=1       |                     |     |     |
withprobabilityapproaching1.Now,
|     |     |     |     |     | (cid:11) (cid:12) |     |     |     |     |     |
| --- | --- | --- | --- | --- | ----------------- | --- | --- | --- | --- | --- |
U(cid:7)
|     |     |     | E[X Y     | ]=E       | X                   | θ +E[X    | ]ξ                  |     |     |     |
| --- | --- | --- | --------- | --------- | ------------------- | --------- | ------------------- | --- | --- | --- |
|     |     |     | n(cid:2)i | n(cid:2)i | n(cid:2)i n(cid:2)i | n(cid:2)i | n(cid:2)i n(cid:2)i |     |     |     |
|     |     |     |           |           | (cid:11)            | (cid:12)  |                     |     |     |     |
X(cid:7)
|                    |     |     |     | =E  | X                   | θ         |     |     |        |     |
| ------------------ | --- | --- | --- | --- | ------------------- | --------- | --- | --- | ------ | --- |
|                    |     |     |     |     | n(cid:2)i n(cid:2)i | n(cid:2)i |     |     |        |     |
| impliestheresults. |     |     |     |     |                     |           |     |     | Q.E.D. |     |
|                    |     |     |     | ∇Y∗ |                     |           | Y∗  |     |        |     |
PROOFOFTHEOREM2: Let () be the gradient of (). By the mean value the-
|     |     |     |     | n(cid:2)i |     |     | n(cid:2)i |     |     |     |
| --- | --- | --- | --- | --------- | --- | --- | --------- | --- | --- | --- |
orem, there exist sets T ⊆ [0(cid:2)1] such that for any t ∈ T , we have Y∗ (U ) =
|      |            |     | n(cid:2)i |     |         |        | n(cid:2)i n(cid:2)i |       | n(cid:2)i | n(cid:2)i |
| ---- | ---------- | --- | --------- | --- | ------- | ------ | ------------------- | ----- | --------- | --------- |
| Y∗   | + X(cid:7) | ∇Y∗ |           | +   |         |        | = ∇Y∗               |       |           | =         |
| (B Z | )          |     | (B Z      | t   | X ). We | define | ϕ                   | (v ), | where     | v         |
n(cid:2)i n n(cid:2)i n(cid:2)i n(cid:2)i n n(cid:2)i n(cid:2)i n(cid:2)i n(cid:2)i n(cid:2)i n(cid:2)i n(cid:2)i
B Z +t ¯ X andt ¯ =supT .Now,E[X Y ]=E[X ]Y∗ (B Z )+E[X(cid:7) ϕ ]=
n n(cid:2)i n(cid:2)i n(cid:2)i n(cid:2)i n(cid:2)i n(cid:2)i n(cid:2)i n(cid:2)i n(cid:2)i n n(cid:2)i n(cid:2)i n(cid:2)i
| E[X(cid:7) | ].TherestoftheproofisasinTheorem1. |     |     |     |     |     |     |     |        |     |
| ---------- | ---------------------------------- | --- | --- | --- | --- | --- | --- | --- | ------ | --- |
| ϕ          |                                    |     |     |     |     |     |     |     | Q.E.D. |     |
n(cid:2)i n(cid:2)i
Thefollowinglemmawillbeusefulforestablishingasymptoticnormality.
|           |      |           |                                           |     |     |     |     |           | =E[V ].Sup- |     |
| --------- | ---- | --------- | ----------------------------------------- | --- | --- | --- | --- | --------- | ----------- | --- |
| LEMMAA.1: | LetV |           | bearow-wiseindependenttriangulararrayandμ |     |     |     |     |           |             |     |
|           |      | n(cid:2)i |                                           |     |     |     |     | n(cid:2)i | n(cid:2)i   |     |
posethatR (cid:2)(cid:3)(cid:3)(cid:3)(cid:2)R areindependentofV (cid:2)(cid:3)(cid:3)(cid:3)(cid:2)V andthatAssumption4holds.More-
|     | n(cid:2)1 | n(cid:2)n |     |     | n(cid:2)1 | n(cid:2)n |     |     |     |     |
| --- | --------- | --------- | --- | --- | --------- | --------- | --- | --- | --- | --- |
over,assumethat
(cid:4)n
|     |     |     |     | 1   | (cid:11) | (cid:12) |     |     |     |     |
| --- | --- | --- | --- | --- | -------- | -------- | --- | --- | --- | --- |
|V |2+δ
E
|     |     |     |     | n   | n(cid:2)i |     |     |     |     |     |
| --- | --- | --- | --- | --- | --------- | --- | --- | --- | --- | --- |
i=1
isboundedforsomeδ>0,
(cid:4)n
|     |     |     |     |     | μ   | = 0(cid:2) |     |     |     | (A.1) |
| --- | --- | --- | --- | --- | --- | ---------- | --- | --- | --- | ----- |
n(cid:2)i
i=1
(cid:4)n
1
|     |     |     |     |     | var(V )→σ2(cid:2) |     |     |     |     |     |
| --- | --- | --- | --- | --- | ----------------- | --- | --- | --- | --- | --- |
n(cid:2)i
n
i=1

 14680262, 2020, 1, Downloaded from https://onlinelibrary.wiley.com/doi/10.3982/ECTA12675 by Vrije Universiteit Amsterdam Library, Wiley Online Library on [04/04/2024]. See the Terms and Conditions (https://onlinelibrary.wiley.com/terms-and-conditions) on Wiley Online Library for rules of use; OA articles are governed by the applicable Creative Commons License
SAMPLING-BASEDVERSUSDESIGN-BASEDUNCERTAINTY 289
and
(cid:4)n
1
|     |     | μ2 →κ2(cid:2) |     |     |
| --- | --- | ------------- | --- | --- |
n n(cid:2)i
i=1
whereσ2+(1−ρ)κ2>0.Then
| (cid:4)n |     | (cid:5) |     | (cid:6) |
| -------- | --- | ------- | --- | ------- |
1
| √   | R V | −→d N 0(cid:2)σ2+(1−ρ)κ2 |     | (cid:2) |
| --- | --- | ------------------------ | --- | ------- |
n(cid:2)i n(cid:2)i
N
i=1
(cid:2)
whereN = n R .
i=1 n(cid:2)i
PROOF: Noticethat
|     |     | (cid:25) (cid:26) |     |     |
| --- | --- | ----------------- | --- | --- |
N
|     | E   | =1  |     |     |
| --- | --- | --- | --- | --- |
nρ
n
and
|     | (cid:9) (cid:10) |         |             |     |
| --- | ---------------- | ------- | ----------- | --- |
|     | N                | nρ (1−ρ | )           |     |
|     |                  | = n     | n →0(cid:3) |     |
var
|     | nρ  | (nρ )2 |     |     |
| --- | --- | ------ | --- | --- |
|     | n   | n      |     |     |
Nowthecontinuousmappingtheoremimplies
(cid:9) (cid:10)
nρ 1/2
|     |     | n −→p |     |     |
| --- | --- | ----- | --- | --- |
1(cid:3)
N
Asaresult,itisenoughtoprove
| (cid:4)n |     | (cid:5) |     | (cid:6) |
| -------- | --- | ------- | --- | ------- |
1 R
| √   | √n(cid:2)i  | →N 0(cid:2)σ2+(1−ρ)κ2 |     |         |
| --- | ----------- | --------------------- | --- | ------- |
|     | V           |                       |     | (cid:3) |
| n   | ρ n(cid:2)i |                       |     |         |
| i=1 | n           |                       |     |         |
Let
(cid:4)n
|     | 1 (cid:5) |           |             | (cid:6) |
| --- | --------- | --------- | ----------- | ------- |
| s2= |           | )+(1−ρ    |             |         |
|     | var(V     |           | )μ2         | (cid:3) |
| n   | n         | n(cid:2)i | n n(cid:2)i |         |
i=1
Considernlargeenoughsos2>0.Noticethat,fori=1(cid:2)(cid:3)(cid:3)(cid:3)(cid:2)n,
n
|     | (cid:25)    |                        | (cid:26)  |     |
| --- | ----------- | ---------------------- | --------- | --- |
|     | R           | V −ρ μ                 |           |     |
|     | E n(cid:2)i | n(cid:2)√i n n(cid:2)i | =0(cid:2) |     |
s nρ
|     |     | n n |     |     |
| --- | --- | --- | --- | --- |
and
(cid:11) (cid:12)
| −ρ                  | )=ρ         | V2                  | −ρ2μ2       |             |
| ------------------- | ----------- | ------------------- | ----------- | ----------- |
| var(R V             | μ           | E                   |             |             |
| n(cid:2)i n(cid:2)i | n n(cid:2)i | n (cid:5) n(cid:2)i | n n(cid:2)i | (cid:6)     |
|                     |             | =ρ                  | )+(1−ρ      | )μ2         |
|                     |             | var(V               |             | (cid:3)     |
|                     |             | n                   | n(cid:2)i   | n n(cid:2)i |
Therefore,
|          | (cid:9) |                            | (cid:10)  |     |
| -------- | ------- | -------------------------- | --------- | --- |
| (cid:4)n |         | −ρ                         |           |     |
|          | R       | n(cid:2)i V n(cid:2)√i n μ | n(cid:2)i |     |
|          | var     |                            | =1(cid:3) |     |
|          |         | s n nρ n                   |           |     |
i=1

290 ABADIE,ATHEY,IMBENS,ANDWOOLDRIDGE
Usingρ ≤ρ1/(2+δ),|μ |2+δ≤E[|V |2+δ],andMinkowski’sinequality,weobtain
n n n(cid:2)i n(cid:2)i
(cid:25)(cid:15) (cid:15) (cid:26)
(cid:4)n E (cid:15) (cid:15) (cid:15) R n(cid:2)i V s n(cid:2)√i − nρ ρ n μ n(cid:2)i (cid:15) (cid:15) (cid:15) 2+δ ≤ s2+δ(nρ 1 )1+δ/2 (cid:4)n (cid:5) ρ n 2+ 1 δ (cid:5) E (cid:11) |V n(cid:2)i |2+δ (cid:12)(cid:6) 2+ 1 δ +ρ n |μ n(cid:2)i | (cid:6) 2+δ
i=1 n n n n i=1
22+δρ (cid:4)n (cid:11) (cid:12)
≤ n E |V |2+δ
s2+δ(nρ )1+δ/2 n(cid:2)i
n n i=1
(cid:13) (cid:14)
22+δ 1 (cid:4)n (cid:11) (cid:12)
= E |V |2+δ →0(cid:3)
s2+δ(nρ )δ/2 n n(cid:2)i
n n i=1
ApplyingLiapunov’stheorem(see,e.g.,Davidson(1994)),weobtain
(cid:4)n R V −ρ μ
n(cid:2)i n(cid:2)√i n n(cid:2)i −→d N(0(cid:2)1)(cid:3)
s nρ
i=1 n n
Now,theresultofthelemmafollowsfromequation(A.1)andfrom
(cid:28)
s / σ2+(1−ρ)κ2→1(cid:3) Q.E.D.
n
LEMMA A.2: Suppose Assumptions 3–9 hold, and let (cid:13)μ = (cid:13)ehw − (cid:13)cond, (cid:16)ε
n(cid:2)i
=
Y −X(cid:7) θcausal(cid:2)sample−X(cid:7) γcausal(cid:2)sample,andν =Y −X(cid:7) θdescr−X(cid:7) γdescr.Then, n(cid:2)i n(cid:2)i n n(cid:2)i n n(cid:2)i n(cid:2)i n(cid:2)i n n(cid:2)i n
(i)
1 (cid:4)n (cid:5) (cid:6)
√ R X ε −→d N 0(cid:2)(cid:13)cond+(1−ρ)(cid:13)μ (cid:2)
n(cid:2)i n(cid:2)i n(cid:2)i
N
i=1
(ii)
1
(cid:4)n (cid:5) (cid:6)
√ R X (cid:16)ε −→d N 0(cid:2)(cid:13)cond (cid:2)
n(cid:2)i n(cid:2)i n(cid:2)i
N
i=1
(iii)
1
(cid:4)n (cid:5) (cid:6)
√ R X ν −→d N 0(cid:2)(1−ρ)(cid:13)ehw (cid:3)
n(cid:2)i n(cid:2)i n(cid:2)i
N
i=1
PROOF: Toprove(i),considerV
n(cid:2)i
=a(cid:7)X
n(cid:2)i
ε
n(cid:2)i
fora∈Rk.Wewillverifytheconditions
ofLemmaA.1.Noticethat
1 (cid:4)n E (cid:11) |V |2+δ (cid:12) ≤ (cid:9)a(cid:9)2+δ (cid:4)n E (cid:11) (cid:9)X (cid:9)2+δ (cid:5) |Y |+(cid:9)X (cid:9)(cid:9)θ (cid:9)+(cid:9)Z (cid:9)(cid:9)γ (cid:9) (cid:6) 2+δ (cid:12) (cid:3)
n n(cid:2)i n n(cid:2)i n(cid:2)i n(cid:2)i n n(cid:2)i n
i=1 i=1
By Minkowski’s inequality and Assumption 5, the right-hand side of the last equation is
bounded.Inaddition,
(cid:4)n (cid:4)n
μ =a(cid:7) E[X ε ]=0(cid:3)
n(cid:2)i n(cid:2)i n(cid:2)i
i=1 i=1
14680262,
2020,
1,
Downloaded
from
https://onlinelibrary.wiley.com/doi/10.3982/ECTA12675
by
Vrije
Universiteit
Amsterdam
Library,
Wiley
Online
Library
on
[04/04/2024].
See
the
Terms
and
Conditions
(https://onlinelibrary.wiley.com/terms-and-conditions)
on
Wiley
Online
Library
for
rules
of use; OA
articles
are
governed
by
the
applicable
Creative
Commons
License

SAMPLING-BASEDVERSUSDESIGN-BASEDUNCERTAINTY 291
Leta(cid:8)=0.Then,
(cid:13) (cid:14)
1
(cid:4)n
1
(cid:4)n
var(V )=a(cid:7) var(X ε ) a→a(cid:7)(cid:13)conda>0(cid:2)
n n(cid:2)i n n(cid:2)i n(cid:2)i
i=1 i=1
(cid:13) (cid:14)
1
(cid:4)n
1
(cid:4)n (cid:11) (cid:12)
μ2 =a(cid:7) E[X ε ]E ε X(cid:7) a→a(cid:7)(cid:13)μa(cid:3)
n n(cid:2)i n n(cid:2)i n(cid:2)i n(cid:2)i n(cid:2)i
i=1 i=1
Thisimplies
(cid:13) (cid:14)
1
(cid:4)n (cid:5) (cid:5) (cid:6) (cid:6)
a(cid:7) √ R X ε →d N 0(cid:2)a(cid:7) (cid:13)cond+(1−ρ)(cid:13)μ a (cid:3) n(cid:2)i n(cid:2)i n(cid:2)i
N
i=1
UsingtheCramer–Wolddevice,thisimplies
1
(cid:4)n (cid:5) (cid:6)
√ R X ε →d N 0(cid:2)(cid:13)cond+(1−ρ)(cid:13)μ (cid:3)
n(cid:2)i n(cid:2)i n(cid:2)i
N
i=1
Theproofsof(ii)and(iii)aresimilar. Q.E.D.
PROOFOFTHEOREM3: Toprove(i),noticethat
(cid:9) (cid:10)
(cid:4)n X X(cid:7) X Z(cid:7) R n(cid:2)i n(cid:2)i n(cid:2)i n(cid:2)i
n(cid:2)i Z X(cid:7) Z Z(cid:7) i=1 n(cid:2)i n(cid:2)i n(cid:2)i n(cid:2)i
isinvertiblewithprobabilityapproaching1.Then,
(cid:13) (cid:14)
(cid:9) (cid:7) θ (cid:10) (cid:4)n (cid:9) X X(cid:7) X Z(cid:7) (cid:10) −1(cid:4)n (cid:9) X Y (cid:10)
n = R n(cid:2)i n(cid:2)i n(cid:2)i n(cid:2)i R n(cid:2)i n(cid:2)i
(cid:7)γ n(cid:2)i Z X(cid:7) Z Z(cid:7) n(cid:2)i Z Y
n i=1 n(cid:2)i n(cid:2)i n(cid:2)i n(cid:2)i i=1 n(cid:2)i n(cid:2)i
(cid:13) (cid:14)
(cid:9)
θcausal
(cid:10) (cid:4)n (cid:9)
X X(cid:7) X Z(cid:7)
(cid:10) −1(cid:4)n (cid:9)
X ε
(cid:10)
= n + R n(cid:2)i n(cid:2)i n(cid:2)i n(cid:2)i R n(cid:2)i n(cid:2)i (cid:3)
γcausal n(cid:2)i Z X(cid:7) Z Z(cid:7) n(cid:2)i Z ε
n i=1 n(cid:2)i n(cid:2)i n(cid:2)i n(cid:2)i i=1 n(cid:2)i n(cid:2)i
Therefore,
(cid:13) (cid:14)
√ (cid:9) (cid:7) θ −θcausal (cid:10) 1 (cid:4)n (cid:9) X X(cid:7) X Z(cid:7) (cid:10) −1 1 (cid:4)n (cid:9) X ε (cid:10)
N n n = R n(cid:2)i n(cid:2)i n(cid:2)i n(cid:2)i √ R n(cid:2)i n(cid:2)i
(cid:7)γ n −γ n causal N i=1 n(cid:2)i Z n(cid:2)i X n (cid:7) (cid:2)i Z n(cid:2)i Z n (cid:7) (cid:2)i N i=1 n(cid:2)i Z n(cid:2)i ε n(cid:2)i
(cid:9) (cid:10) (cid:9) (cid:10) ΩXX ΩXZ −1 1 (cid:4)n X ε
= n n √ R n(cid:2)i n(cid:2)i +r (cid:2)
ΩZ n X ΩZ n Z N i=1 n(cid:2)i Z n(cid:2)i ε n(cid:2)i n
where
⎡ ⎤ (cid:13) (cid:14)
r =⎣ W
(cid:16)
n XX W
(cid:16)
n XZ
−1
−
(cid:9)
ΩX n X ΩX n Z
(cid:10) −1
⎦√ 1
(cid:4)n
R
(cid:9)
X n(cid:2)i ε n(cid:2)i
(cid:10)
(cid:3)
n W (cid:16) n ZX W (cid:16) n ZZ ΩZ n X ΩZ n Z N i=1 n(cid:2)i Z n(cid:2)i ε n(cid:2)i
14680262,
2020,
1,
Downloaded
from
https://onlinelibrary.wiley.com/doi/10.3982/ECTA12675
by
Vrije
Universiteit
Amsterdam
Library,
Wiley
Online
Library
on
[04/04/2024].
See
the Terms
and Conditions
(https://onlinelibrary.wiley.com/terms-and-conditions)
on
Wiley
Online
Library
for rules
of use;
OA
articles
are
governed
by
the
applicable
Creative
Commons
License

292 ABADIE,ATHEY,IMBENS,ANDWOOLDRIDGE
√ (cid:2)
Because(i)ΩXZ =0,(ii)thefirsttermofr iso (1),and(iii)(1/ N) n R X ε is
n n p i=1 n(cid:2)i n(cid:2)i n(cid:2)i
O (1)(undertheconditionsstatedabove),itfollowsthat
p
√
N
(cid:5)
(cid:7) θ −θcausal
(cid:6)
=
(cid:5)
ΩXX
(cid:6)
−1√ 1
(cid:4)n
R X ε +o (1)
n n n n(cid:2)i n(cid:2)i n(cid:2)i p
N
i=1
ifwecanshow
√ (cid:4)n
(1/ N) R Z ε =O (1)(cid:3)
n(cid:2)i n(cid:2)i n(cid:2)i p
i=1
Wecanwritethisstandardizedsumas
(cid:29) (cid:30)
(cid:4)n √
(nρ /N)1/2 n−1/2 (R / ρ )Z ε (cid:3)
n n(cid:2)i n n(cid:2)i n(cid:2)i
i=1
AsshowninLemmaA.1,(nρ
/N)1/2→p
1.Therefore,itsufficestoshow
n
(cid:4)n √
n−1/2 (R / ρ )Z ε =O (1)(cid:3)
n(cid:2)i n n(cid:2)i n(cid:2)i p
i=1
ThisexpressionhaszeromeanbecauseR isindependentofε and
n(cid:2)i n(cid:2)i
(cid:4)n
Z E(ε )=0(cid:3)
n(cid:2)i n(cid:2)i
i=1
Wecanstudyeachelementofthevectorseparately.ByChebyshev’sinequality,itsuffices
toshowthatthevariancesarebounded.Considerthejthelement.Then,byindependence
acrossi,
(cid:29) (cid:30)
(cid:4)n √ (cid:4)n (cid:11) √ (cid:12)
var n−1/2 (R / ρ )Z ε =n−1 var (R / ρ )Z ε
n(cid:2)i n n(cid:2)i(cid:2)j n(cid:2)i n(cid:2)i n n(cid:2)i(cid:2)j n(cid:2)i
i=1 i=1
(cid:4)n (cid:31)(cid:11) √ (cid:12)
≤n−1 E (R / ρ )Z ε 2
n(cid:2)i n n(cid:2)i(cid:2)j n(cid:2)i
i=1
(cid:4)n (cid:5) (cid:6)
=n−1 Z2 E ε2 (cid:2)
n(cid:2)i(cid:2)j n(cid:2)i(cid:2)j
i=1
where the last equality holds because E[R ]=ρ and Z is non-random. Both Z2
n(cid:2)i n n(cid:2)i(cid:2)j n(cid:2)i(cid:2)j
andE[ε2 ]areboundedbyAssumption5,andsothiscompletestheproof.Theproofsof
n(cid:2)i
(ii)and(iii)areanalogous. Q.E.D.
PROOFOFTHEOREM4: TheresultfollowsdirectlyfromE[X n(cid:2)i ε n(cid:2)i ]=0. Q.E.D.
14680262,
2020,
1,
Downloaded
from
https://onlinelibrary.wiley.com/doi/10.3982/ECTA12675
by
Vrije
Universiteit
Amsterdam
Library,
Wiley
Online
Library
on [04/04/2024].
See
the
Terms
and
Conditions
(https://onlinelibrary.wiley.com/terms-and-conditions)
on
Wiley
Online
Library
for rules
of
use;
OA
articles
are
governed
by
the
applicable
Creative
Commons
License

 14680262, 2020, 1, Downloaded from https://onlinelibrary.wiley.com/doi/10.3982/ECTA12675 by Vrije Universiteit Amsterdam Library, Wiley Online Library on [04/04/2024]. See the Terms and Conditions (https://onlinelibrary.wiley.com/terms-and-conditions) on Wiley Online Library for rules of use; OA articles are governed by the applicable Creative Commons License
|     | SAMPLING-BASEDVERSUSDESIGN-BASEDUNCERTAINTY |     |     |     |     |     |     |     |     | 293 |
| --- | ------------------------------------------- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
PROOFOFLEMMA2: First, notice that (with probability approaching 1) Λ n exists and
| itisequaltoB | .Thisimplies |     |     |     |     |     |     |     |     |     |
| ------------ | ------------ | --- | --- | --- | --- | --- | --- | --- | --- | --- |
n
|     |            | (cid:13) |          |                     | (cid:14)(cid:13) |          |                     | (cid:14)  |     |     |
| --- | ---------- | -------- | -------- | ------------------- | ---------------- | -------- | ------------------- | --------- | --- | --- |
|     |            |          | (cid:4)n |                     |                  | (cid:4)n |                     | −1        |     |     |
|     |            | 1        |          |                     |                  | 1        |                     |           |     |     |
|     | (cid:7) −Λ | =        |          |                     | Z(cid:7)         |          |                     | Z(cid:7)  |     |     |
|     | Λ          |          |          | R X                 |                  |          | R Z                 | (cid:2)   |     |     |
|     | n          | n N      |          | n(cid:2)i n(cid:2)i | n(cid:2)i        | N        | n(cid:2)i n(cid:2)i | n(cid:2)i |     |     |
|     |            |          | i=1      |                     |                  | i=1      |                     |           |     |     |
whichconvergestozeroinprobabilitybyLemma1andAssumption6.Directcalculations
yield
(cid:7) −W (cid:16) =(Λ (cid:7) −Λ (cid:16) (cid:7) −Λ )(cid:7)−W (cid:16) (cid:7) −Λ )(cid:7)−(Λ (cid:7) −Λ (cid:16) XZ→p
| (cid:14) | XX  | )W ZZ(Λ |     |         | XZ(Λ |     |     |     | )W  | 0(cid:3) |
| -------- | --- | ------- | --- | ------- | ---- | --- | --- | --- | --- | -------- |
| n        | n n | n n     | n   | n       | n    | n   | n   | n   | n n |          |
|          |     |         |     | (cid:7) | →p   |     |     |     |     |          |
Now,Lemma1andAssumption6imply (cid:14) (cid:14),where(cid:14)isfullrank.Theorem3directly
n
| (cid:7) −θcausal→p | 0.(cid:7)γ | −γcausal→p |     |                        |          |     |          |     |     |     |
| ------------------ | ---------- | ---------- | --- | ---------------------- | -------- | --- | -------- | --- | --- | --- |
| implies θ          |            |            |     | 0followsfromLemma1.Let |          |     |          |     |     |     |
| n                  | n          | n          | n   |                        |          |     |          |     |     |     |
|                    |            | (cid:4)n   |     |                        |          |     | (cid:4)n |     |     |     |
|                    | ˘ 1        |            |     |                        | (cid:16) |     | 1        |     |     |     |
(cid:13) ehw= R X (cid:7)ε2 X(cid:7) (cid:2) (cid:13)ehw= R X ε2 X(cid:7) (cid:2)
n n(cid:2)i n(cid:2)i n(cid:2)i n(cid:2)i n n(cid:2)i n(cid:2)i n(cid:2)i n(cid:2)i
|     | N   |     |     |     |     | N   |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|     |     | i=1 |     |     |     |     | i=1 |     |     |     |
and
|     |     |     |     | (cid:4)n | (cid:11) |     | (cid:12) |     |     |     |
| --- | --- | --- | --- | -------- | -------- | --- | -------- | --- | --- | --- |
1
|     |     |     | (cid:13)ehw= |     | E X | ε2 X(cid:7) | (cid:3) |     |     |     |
| --- | --- | --- | ------------ | --- | --- | ----------- | ------- | --- | --- | --- |
n(cid:2)i
|     |     |     | n   | n   |     | n(cid:2)i | n(cid:2)i |     |     |     |
| --- | --- | --- | --- | --- | --- | --------- | --------- | --- | --- | --- |
i=1
|     |     |     |     |     |     |     |     | =(Y | :X(cid:7) | :Z(cid:7) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --------- | --------- |
Let α be a multi-index of dimension equal to the length of T ). In
|     |     |     |     |     |     |     | n(cid:2)i | n(cid:2)i | n(cid:2)i | n(cid:2)i |
| --- | --- | --- | --- | --- | --- | --- | --------- | --------- | --------- | --------- |
addition,let
|     |     |          |     | (cid:4)n  |     | (cid:4)n |                     |     |     |     |
| --- | --- | -------- | --- | --------- | --- | -------- | ------------------- | --- | --- | --- |
|     |     | (cid:16) | 1   | (cid:16)  | 1   |          |                     |     |     |     |
|     |     | T α=     |     | T α       | =   | R        | Tα (cid:2)          |     |     |     |
|     |     | n        |     | n(cid:2)i |     |          | n(cid:2)i n(cid:2)i |     |     |     |
|     |     |          | N   |           | N   |          |                     |     |     |     |
|     |     |          |     | i=1       |     | i=1      |                     |     |     |     |
and
|     |     |     |     |     | (cid:4)n (cid:11) | (cid:12) |     |     |     |     |
| --- | --- | --- | --- | --- | ----------------- | -------- | --- | --- | --- | --- |
1
|     |     |     | Ψα= |     | E   | Wα (cid:3) |     |     |     |     |
| --- | --- | --- | --- | --- | --- | ---------- | --- | --- | --- | --- |
|     |     |     |     | n n |     | n(cid:2)i  |     |     |     |     |
i=1
UsingthesameargumentasintheproofofLemma1andgiventhatAssumption5holds
| δ=4, |     | (cid:16) | −Ψα | →p  | |α|≤4. |     |     |     |     | (cid:16) − |
| ---- | --- | -------- | --- | --- | ------ | --- | --- | --- | --- | ---------- |
with it follows that T α 0 for This result directly implies (cid:13)ehw
|     |     | n   | n   |     |     |     |         |          |     | n         |
| --- | --- | --- | --- | --- | --- | --- | ------- | -------- | --- | --------- |
| →p  |     |     |     |     |     |     | (cid:7) | (cid:7)γ |     | (cid:7) − |
(cid:13)ehw 0. By the same argument plus convergence of θ and , it follows that (cid:13)ehw
| n   |     |     |     |     |     |     | n   | n   |     | n   |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
˘ ehw→p ˘ ehw−(cid:16) (cid:13)ehw→p (cid:7) (cid:13)ehw−(cid:13)ehw=( (cid:7) (cid:13)ehw−(cid:13) ˘ ehw)+
| (cid:13) 0and(cid:13)         |                                                               | 0.Now,theresultfollowsfrom |     |     |     |                                    |     |     |     |        |
| ----------------------------- | ------------------------------------------------------------- | -------------------------- | --- | --- | --- | ---------------------------------- | --- | --- | --- | ------ |
| n                             | n                                                             | n                          |     |     |     |                                    | n   |     | n   | n      |
| ˘ ehw−(cid:16) (cid:13)ehw)+( | (cid:16) (cid:13)ehw−(cid:13)ehw)+((cid:13)ehw−(cid:13)ehw)→p |                            |     |     |     |                                    |     |     |     |        |
| ((cid:13)                     |                                                               |                            |     |     |     | 0,wherethelastdifferencegoestozero |     |     |     |        |
| n n                           | n                                                             | n                          | n   |     |     |                                    |     |     |     |        |
| byAssumption9.                |                                                               |                            |     |     |     |                                    |     |     |     | Q.E.D. |
| PROOFOFLEMMA3:                |                                                               | Noticethat                 |     |     |     |                                    |     |     |     |        |
(cid:4)n
1
|     | (cid:7) (cid:13)Z=(cid:7) (cid:13)ehw−(cid:7) |                     |       | (cid:7) (cid:13)proj= |     |     | (cid:7)     | Z(cid:7) (cid:7)(cid:7)(cid:2) |     |     |
| --- | --------------------------------------------- | ------------------- | ----- | --------------------- | --- | --- | ----------- | ------------------------------ | --- | --- |
|     |                                               | (cid:13)proj(cid:2) | where |                       |     |     | R G Z       | G                              |     |     |
|     | n                                             | n n                 |       |                       | n   | N   | n(cid:2)i n | n(cid:2)i n(cid:2)i            | n   |     |
i=1
| (cid:7)         |                           | (cid:7) |                 |     |     |     |     |     |     |     |
| --------------- | ------------------------- | ------- | --------------- | --- | --- | --- | --- | --- | --- | --- |
| sothat(cid:13)Z | isnolargerthan(cid:13)ehw |         | inamatrixsense. |     |     |     |     |     |     |     |
| n               |                           | n       |                 |     |     |     |     |     |     |     |

294 ABADIE,ATHEY,IMBENS,ANDWOOLDRIDGE
Let
(cid:13) (cid:14)(cid:13) (cid:14)
1
(cid:4)n
1
(cid:4)n −1
G = E[X ε ]Z(cid:7) Z Z(cid:7)
n n n(cid:2)i n(cid:2)i n(cid:2)i n n(cid:2)i n(cid:2)i
i=1 i=1
(cid:7)
be the expected value of G . Under the assumptions of Lemma 2 and using the same
n
argumentasintheproofofthatlemma,weobtainG (cid:7) −G →p 0.Therefore, (cid:7) (cid:13)proj−(cid:13)proj→p
n n n n
0,where
1
(cid:4)n
(cid:13)proj= G Z Z(cid:7) G(cid:7)(cid:3)
n n n n(cid:2)i n(cid:2)i n
i=1
Moreover, (cid:7) (cid:13)Z−(cid:13)Z→p 0,where(cid:13)Z=(cid:13)ehw−(cid:13)proj and
n n n n n
1
(cid:4)n (cid:11) (cid:12)
(cid:13)ehw= E X ε2 X(cid:7) (cid:3)
n n n(cid:2)i n(cid:2)i n(cid:2)i
i=1
Let
1
(cid:4)n (cid:11) (cid:12)
(cid:13)μ= E[X ε ]E ε X(cid:7) (cid:3)
n n n(cid:2)i n(cid:2)i n(cid:2)i n(cid:2)i
i=1
Noticethat
1 (cid:4)n (cid:11) (cid:12)
(cid:13)μ−(cid:13)proj= E[X ε ]E ε X(cid:7)
n n n n(cid:2)i n(cid:2)i n(cid:2)i n(cid:2)i
i=1
(cid:13) (cid:14)(cid:13) (cid:14) (cid:13) (cid:14)
1
(cid:4)n
1
(cid:4)n −1
1
(cid:4)n (cid:11) (cid:12)
− E[X ε ]Z(cid:7) Z Z(cid:7) Z E ε X(cid:7) (cid:3)
n n(cid:2)i n(cid:2)i n(cid:2)i n n(cid:2)i n(cid:2)i n n(cid:2)i n(cid:2)i n(cid:2)i
i=1 i=1 i=1
√ √
LetA andD bethematriceswithithrowsequaltoE[ε X(cid:7) ]/ nandZ(cid:7) / n,respec-
n n n(cid:2)i n(cid:2)i n(cid:2)i
tively.LetI betheidentitymatrixofsizen.Then,
n
(cid:5) (cid:5) (cid:6) (cid:6)
(cid:13)μ−(cid:13)proj=A (cid:7) I −D D(cid:7)D −1 D(cid:7) A (cid:2)
n n n n n n n n n
whichispositivesemidefinite.Because(cid:13)cond=(cid:13)ehw−(cid:13)μ,weobtain
n n n
(cid:13)cond≤(cid:13)Z≤(cid:13)ehw(cid:2)
n n n
where the inequalities are to be understood in a matrix sense. Now, it follows from As-
sumption11thatG and,therefore,(cid:13)proj and(cid:13)Z havelimits.Then,
n n n
(cid:13)cond≤(cid:13)Z≤(cid:13)ehw(cid:2)
where(cid:13)cond,(cid:13)Z,and(cid:13)ehw arethelimitsof(cid:13)cond,(cid:13)Z,and(cid:13)ehw,respectively. Q.E.D.
n n n
REFERENCES
ABADIE,A.,S.ATHEY,G.W.IMBENS,ANDJ.M.WOOLDRIDGE(2014):“FinitePopulationCausalStandard
Errors,”TechnicalReport,NationalBureauofEconomicResearch.[265,281]
14680262,
2020,
1,
Downloaded
from
https://onlinelibrary.wiley.com/doi/10.3982/ECTA12675
by
Vrije
Universiteit
Amsterdam
Library,
Wiley
Online
Library
on
[04/04/2024].
See
the
Terms
and
Conditions
(https://onlinelibrary.wiley.com/terms-and-conditions)
on
Wiley
Online
Library
for
rules
of
use;
OA
articles
are
governed
by
the
applicable
Creative
Commons
License

SAMPLING-BASEDVERSUSDESIGN-BASEDUNCERTAINTY 295
(2017): “When Should You Adjust Standard Errors for Clustering?” Technical Report, National
BureauofEconomicResearch.[273]
(2020):“Supplementto‘Sampling-BasedversusDesign-BasedUncertaintyinRegressionAnalysis’,”
EconometricaSupplementalMaterial,88,https://doi.org/10.3982/ECTA12675.[268]
ABADIE, A., AND G. W. IMBENS (2008): “Estimation of the Conditional Variance in Paired Experiments,”
Annalesd’EconomieetdeStatistique,91/92,175–187.[282]
ABADIE,A.,G.W.IMBENS,ANDF.ZHENG(2014):“InferenceforMisspecifiedModelsWithFixedRegressors,”
JournaloftheAmericanStatisticalAssociation,109(508),1601–1614.[282]
ANGRIST,J.,ANDS.PISCHKE(2008):MostlyHarmlessEconometrics:AnEmpiricists’Companion.Princeton,
NJ:PrincetonUniversityPress.[276]
ANGRIST,J.D.(1998):“EstimatingtheLaborMarketImpactofVoluntaryMilitaryServiceUsingSocialSe-
curityDataonMilitaryApplicants,”Econometrica,66(2),249–288.[276]
ARONOW,P.M.,D.P.GREEN,ANDD.K.LEE(2014):“SharpBoundsontheVarianceinRandomizedExperi-
ments,”TheAnnalsofStatistics,42(3),850–871.[272]
ARONOW, P. M., AND C. SAMII (2016): “Does Regression Produce Representative Estimates of Causal Ef-
fects?”AmericanJournalofPoliticalScience,60(1),250–267.[276]
DAVIDSON,J.(1994):StochasticLimitTheory:AnIntroductionforEconometricians.AdvancedTextsinEcono-
metrics.Oxford:OxfordUniversityPress.[290]
DEATON,A.(2010):“Instruments,Randomization,andLearningAboutDevelopment,”JournalofEconomic
Literature,48(2),424–455.[267,271]
DELLAVIGNA,S.,A.LINDNER,B.REIZER,ANDJ.F.SCHMIEDER(2017):“Reference-DependentJobSearch:
EvidenceFromHungary,”TheQuarterlyJournalofEconomics,132(4),1969–2018.[280]
DONOHUE,J.J.,A.ANEJA,ANDK.WEBER(2019):“Right-to-CarryLawsandViolentCrime:AComprehen-
siveAssessmentUsingPanelDataandaState-LevelSyntheticControlsAnalysis,”JournalofEmpiricalLegal
Studies,16(2),198–247.[268]
EICKER,F.(1967):“LimitTheoremsforRegressionsWithUnequalandDependentErrors,”inProceedingsof
theFifthBerkeleySymposiumonMathematicalStatisticsandProbability,Vol.1.Berkeley,CA:Universityof
CaliforniaPress,59–82.[267]
EINAV,L.,A.FINKELSTEIN,ANDP.SCHRIMPF(2015):“TheResponseofDrugExpendituretoNonlinearCon-
tractDesign:EvidenceFromMedicarePartD,”TheQuarterlyJournalofEconomics,130(2),841–899.[280]
FARBER,H.S.(2015):“WhyYouCan’tFindaTaxiintheRainandOtherLaborSupplyLessonsFromCab
Drivers,”TheQuarterlyJournalofEconomics,130(4),1975–2026.[280]
FOGARTY,C.B.(2016):“RegressionAssistedInferencefortheAverageTreatmentEffectinPairedExperi-
ments,”Preprint.AvailableatarXiv:1612.05179.[282]
FREEDMAN,D.(2008):“OnRegressionAdjustmenstoExperimentalData,”AdvancesinAppliedMathematics,
40(2),180–193.[266,267]
GOLDBERGER,A.S.(1991):ACourseinEconometrics.Cambridge,MA:HarvardUniversityPress.[276]
HANNA,R.,S.MULLAINATHAN,ANDJ.SCHWARTZSTEIN(2014):“LearningThroughNoticing:Theoryand
EvidenceFromaFieldExperiment,”TheQuarterlyJournalofEconomics,129(3),1311–1353.[280]
HOLLAND,P.W.(1986):“StatisticsandCausalInference,”JournaloftheAmericanStatisticalAssociation,81
(396),945–960.[268]
HUBER,P.J.(1967):“TheBehaviorofMaximumLikelihoodEstimatesUnderNonstandardConditions,”in
ProceedingsoftheFifthBerkeleySymposiumonMathematicalStatisticsandProbability,Vol.1.Berkeley,CA:
UniversityofCaliforniaPress,221–233.[267]
IMBENS,G.W.,ANDD.B.RUBIN(2015):CausalInferenceinStatistics,Social,andBiomedicalSciences.Cam-
bridge:CambridgeUniversityPress.[266,268,272]
KEELS,M.,G.J.DUNCAN,S.DELUCA,R.MENDENHALL,ANDJ.ROSENBAUM(2005):“FifteenYearsLater:
CanResidentialMobilityProgramsProvideaLong-TermEscapeFromNeighborhoodSegregation,Crime,
andPoverty,”Demography,42(1),51–73.[267,280]
LIN,W.(2013):“AgnosticNotesonRegressionAdjustmentsforExperimentalData:ReexaminingFreedman’s
Critique,”TheAnnalsofAppliedStatistics,7(1),295–318.[266,267]
LU,J.(2016):“OnRandomization-BasedandRegression-BasedInferencesfor2KFactorialDesigns,”Statistics
&ProbabilityLetters,112,72–78.[266]
MACKINNON,J.G.,ANDH.WHITE(1985):“SomeHeteroskedasticity-ConsistentCovarianceMatrixEstima-
torsWithImprovedFiniteSampleProperties,”JournalofEconometrics,29(3),305–325.[271]
MANSKI,C.F.(2013):PublicPolicyinanUncertainWorld:AnalysisandDecisions.Cambridge,MA:Harvard
UniversityPress.[267,271]
MANSKI,C.F.,ANDJ.V.PEPPER(2018):“HowDoRight-to-CarryLawsAffectCrimeRates?CopingWith
AmbiguityUsingBounded-VariationAssumptions,”ReviewofEconomicsandStatistics,100(2),232–244.
[266-268,279]
14680262,
2020,
1,
Downloaded
from
https://onlinelibrary.wiley.com/doi/10.3982/ECTA12675
by
Vrije
Universiteit
Amsterdam
Library,
Wiley
Online
Library
on
[04/04/2024].
See
the
Terms
and
Conditions
(https://onlinelibrary.wiley.com/terms-and-conditions)
on
Wiley
Online
Library
for
rules
of
use;
OA
articles
are
governed
by
the
applicable
Creative
Commons
License

296 ABADIE,ATHEY,IMBENS,ANDWOOLDRIDGE
MUNNELL,A.H.,G.M.TOOTELL,L.E.BROWNE,ANDJ.MCENEANEY(1996):“MortgageLendinginBoston:
InterpretingHMDAData,”TheAmericanEconomicReview,86(1),25–53.[280]
MURALIDHARAN,K.,ANDP.NIEHAUS(2017):“ExperimentationatScale,”JournalofEconomicPerspectives,
31(4),103–124.[267,280]
NEYMAN,J.(1923/1990):“OntheApplicationofProbabilityTheorytoAgriculturalExperiments.Essayon
Principles.Section9,”StatisticalScience,5(4),465–472.[266-268,270,271,281]
ROSENBAUM,P.R.(2002):ObservationalStudies.Berlin:Springer.[266]
ROSENBAUM,P.R.,ANDD.B.RUBIN(1983):“TheCentralRoleofthePropensityScoreinObservational
StudiesforCausalEffects,”Biometrika,70(1),41–55.[276]
RUBIN,D.B.(1974):“EstimatingCausalEffectsofTreatmentsinRandomizedandNonrandomizedStudies,”
JournalofEducationalPsychology,66(5),688–701.[268]
SAMII, C., AND P. M. ARONOW (2012): “On Equivalencies Between Design-Based and Regression-Based
Variance Estimators for Randomized Experiments,” Statistics & Probability Letters, 82 (2), 365–370. [266,
267]
SHADISH,W.R.,T.D.COOK,ANDD.T.CAMPBELL(2002):ExperimentalandQuasi-ExperimentalDesignsfor
GeneralizedCausalInference.Boston,MA:Houghton,MifflinandCompany.[267,271]
SŁOCZYN´SKI,T.(2018):“AGeneralWeightedAverageRepresentationoftheOrdinaryandTwo-StageLeast
SquaresEstimands,”IZADiscussionPaper11866.[276]
WHITE,H.(1980a):“AHeteroskedasticity-ConsistentCovarianceMatrixEstimatorandaDirectTestforHet-
eroskedasticity,”Econometrica,48(1),817–838.[267]
(1980b):“UsingLeastSquarestoApproximateUnknownRegressionFunctions,”InternationalEco-
nomicReview,21(1),149–170.[267]
(1982):“MaximumLikelihoodEstimationofMisspecifiedModels,”Econometrica,50(1),1–25.[267]
WOOLDRIDGE,J.M.(2001):“AsymptoticPropertiesofWeightedM-EstimatorsforStandardStratifiedSam-
ples,”EconometricTheory,17(2),451–470.[283]
Co-editorUlrichK.Müllerhandledthismanuscript.
Manuscriptreceived22July,2014;finalversionaccepted21June,2019;availableonline31July,2019.
14680262,
2020,
1,
Downloaded
from
https://onlinelibrary.wiley.com/doi/10.3982/ECTA12675
by
Vrije
Universiteit
Amsterdam
Library,
Wiley
Online
Library
on
[04/04/2024].
See
the
Terms
and
Conditions
(https://onlinelibrary.wiley.com/terms-and-conditions)
on
Wiley
Online
Library
for
rules
of
use;
OA
articles
are
governed
by
the
applicable
Creative
Commons
License
