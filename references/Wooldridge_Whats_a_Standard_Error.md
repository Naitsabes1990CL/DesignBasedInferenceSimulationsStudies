JournalofEconometrics237(2023)105517
ContentslistsavailableatScienceDirect
JournalofEconometrics
journalhomepage:www.elsevier.com/locate/jeconom
Whatisastandarderror?(Andhowshouldwecomputeit?)
JeffreyM.Wooldridge
DepartmentofEconomics,MichiganStateUniversity,UnitedStatesofAmerica
A R T I C L E I N F O A B S T R A C T
JELclassification: I review the definition of a standard error from a frequentist perspective, including both
C20 exact analysis and asymptotic analysis. Using the linear model for illustration, I discuss the
Keywords: model-based,design-based,andsampling-basedapproachestouncertaintyinobtainingstandard
Standarderror errors. The model-based approach is widely applicable and produces reasonable measures
Model-basedapproach of estimator precision in many settings. In some situations, particularly in the context of
Design-basedapproach clustering, the model-based approach can suffer from ambiguity, and can lead to standard
Sampling-basedapproach errors that are systematically biased. A combination of the design-based and sampling-based
Clustering
approaches requires the researcher to think about the variation in key explanatory variables
whencomputingstandarderrors,anditcanevenapplytocaseswheretheentirepopulationis
observed.
1. Introduction
For over a century, the notion of a standard error has played a fundamental role in frequentist statistics and econometrics.
Otherthanthepointestimateofaparameter–orsomeotherquantitywithameaningfulmagnitude,suchasanaveragetreatment
effect or an average partial effect – there is no number reported more frequently in empirical research than a standard error of
theestimate.Inregularsettings,standarderrorsareusedtoproduce𝑡statisticsthatcanbeusedtotesthypotheses.Perhapseven
moreimportantly,thestandarderroristhekeyingredientinproducingconfidenceintervalswithknowncoverageprobability(in
the frequentist sense). The importance of obtaining ‘‘suitable’’ standard errors is reflected by the ongoing research on computing
standarderrorsinsettingsoutsideofthesimpleparadigmofrandomsamplingfromapopulation.Justafewrecentexamplesinclude
HansenandLee(2019),Abadieetal.(2023)[AAIW(2023)],andMacKinnonetal.(2023).
Butwait.Isthe‘‘standarderror’’reallysimplyanumberreportedalongwithanestimateofapopulationparameter?Perhaps
surprisingly,thereisnowidespreadagreementontheproperdefinitionof‘‘standarderror’’–letalonehowastandarderrorshould
becomputedinaparticularsetting.
Formyowntastes,Ipreferdistinguishingbetweenthestandarddeviationofanestimatorandanestimate,orestimator,ofthat
standarddeviation.Inafrequentistsetting,thestandarddeviationofanestimatorisoftencalledthe‘‘samplingstandarddeviation’’
(whenitiswelldefined),anditisthemostcommonmeasureofspreadinthesamplingdistributionofanestimator.Anestimator
withafinitesecondmomenthasawell-definedstandarddeviation.Insomecases,wecanfindthatstandarddeviationasaclosed
form expression of population parameters and the sample size. However, in many cases, we can only use asymptotic analysis to
effectivelydefineanasymptoticstandarddeviationofasuitablycenteredandscaledestimator.
As an illustration, consider obtaining independent, identically distributed (IID) draws from a population with finite second
moment.Let𝑋 bearandomvariablerepresentingthepopulation,sothatE ( 𝑋2) <∞,𝜇≡E(𝑋),and𝜎2≡Var(𝑋).Thepopulation
SDis𝜎,thepositivesquarerootof𝜎2.Given𝑛IIDdraws { 𝑋 ∶𝑖=1,2,…,𝑛 } ,themostpopularestimatorof𝜇isthesampleaverage,
𝑖
E-mailaddress: wooldri1@msu.edu.
https://doi.org/10.1016/j.jeconom.2023.105517
Received23August2023;Receivedinrevisedform23August2023;Accepted23August2023
Availableonline28September2023
0304-4076/©2023ElsevierB.V.Allrightsreserved.

J.M.Wooldridge JournalofEconometrics237(2023)105517
Table1
Terminologyformeasuresofspread.
Notation Name
𝜎 populationstandarddeviation
𝑆,𝑠 samplestandarddeviation
𝜎∕ √ 𝑛 samplingstandarddeviationof𝑋̄
𝑆∕ √ 𝑛,𝑠∕ √ 𝑛 standarderrorof𝑋̄
𝑋̄ =𝑛−1∑𝑛 .Asiswellknown,𝑋̄ isunbiasedfor𝜇and
𝑖=1
SD
( 𝑋̄)
=𝜎∕
√
𝑛 (1.1)
Thequantityin(1.1)isthesamplingstandarddeviation,althoughmanyauthorsprefertheterm‘‘standarderror’’instead.
{
I have always viewed a standard error as an estimator of (1.1) – which, unlike (1.1), is not unique. Given 𝑋 ∶𝑖=1,2,
𝑖
…,𝑛},the‘‘samplevariance’’isusuallydefinedtobe
𝑛
𝑆2=(𝑛−1)−1 ∑( 𝑋 −𝑋̄)2, (1.2)
𝑖
𝑖=1
themostcommonlyusedestimatorof𝜎2 becauseitisunbiased(aswellasconsistentas𝑛→∞).Give𝑆2,thestandarderrorcan
bedefinedas
SE
( 𝑋̄)
=𝑆∕
√
𝑛, (1.3)
where 𝑆 is the positive square root of 𝑆2. From a frequentist perspective, where one studies the distributions of both 𝑋̄ and 𝑆2
acrossdifferentsamplesfromthepopulation,SE
( 𝑋̄)
isarandomvariable—anestimator.Because𝑆 isobtainedfromasample,
it makes sense to refer to it as the ‘‘sample standard deviation,’’ just as 𝑋̄ is the sample average. Of course, it is easy to confuse
this with (1.1), which is the ‘‘sampling’’ SD. Perhaps the possibility of confusion is one reason there is no generally agreed upon
terminology.
Asiswellknown,byJensen’sinequalitySE
( 𝑋̄)
isnotanunbiasedestimatorofSD
( 𝑋̄)
(ithasadownwardbias,andthereis
nounbiasedestimator).Nevertheless,(1.3)isaperfectlygoodestimatorof(1.1)inthatitcanbeusedininference—eitherexact
inferenceundernormalityorasymptoticinferenceifweareonlywillingtoassumeafinitesecondmomentinthepopulation.
Therandomvariablein(1.3)isappropriateforstudyingthestatisticalpropertiesofteststatisticsandconfidenceintervalsfrom
thefrequentistperspective.Nevertheless,foraparticulardataset,thestandarderrorisreportedasanumber.Let𝑥̄ =𝑛−1∑𝑛 𝑥
𝑖=1 𝑖
be the realized sample average and let 𝑠 be the number obtained by replacing the 𝑋 with 𝑥 in (1.2). The numbers 𝑥̄ and 𝑠 are
𝑖 𝑖
themostcommonlyreportedfromasampleofdatatomeasurelocationandspread,respectively.Whenthecontextisclear,𝑥̄ is
usuallyreferredtoasthesampleaverageand𝑠asthesampleSD,andthesecanbecomputedwithoutanyreferencetoanunderlying
populationorsamplingscheme.
Thereportedmeasureofprecisionof𝑋̄ acrossallpossiblerandomsamplesis
√
𝑠∕ 𝑛, (1.4)
and this would be the reported standard error along with 𝑥̄. My reading of textbooks and the literature suggests that often no
distinction is made between (1.3) and (1.4) – again, probably because empirical researchers become much more focused on the
realized number in their actual data. If we wanted to push it, we could come up with a notation for (1.4) to distinguish it from
(1.3),suchasse
( 𝑋̄)
,butthisdoesnotseemespeciallyhelpful.
In the classical context of IID draws from a population, 𝜇 is often called the ‘‘population mean’’; then 𝑋̄ and 𝑥̄ are called the
‘‘sampleaverage,’’withthecontextdeterminingwhetherwearereferringtoasinglenumbercomputedfromasampleorarandom
variable.InTable1,Ihavecollectedtogethermypreferredtermsformeasuresofspreadwhenestimatingthemeanandvariance
fromapopulation.
Asmentionedearlier,manyauthorsappeartowanttousesamplingstandarddeviationandstandarderrorinterchangeably,but
Ithinkthereisvalueinemphasizingthedifferencebetweenanunknownquantity(theformer)andsomethingthatcanbeestimated
fromdata(thelatter).
Inthecontextofmultipleregressionanalysis,Idiscussthedifferencebetweenthesamplingstandarddeviationandthestandard
errorofordinaryleastsquares(OLS)regressioncoefficients,𝛽̂,inWooldridge(2020,Section3.4).Intheglossaryaterms,Idefine
𝑗
thestandarderrorof𝛽̂ as‘‘anestimateofthestandarddeviationinthesamplingdistributionof𝛽̂ ’’[Wooldridge(2020,page809)].
𝑗 𝑗
I stand by this definition with the possible exception of using the term ‘‘estimate’’ rather than ‘‘estimator,’’ but the data analysis
communityseemslargelysilentonthisdistinctionwhenintroducingdefinitions.
Asiswellknown,giventhesampleaverageanditsstandarderror,wecanconstructteststatisticsandconfidenceintervalsthat
areexact(undernormality)orjustifiedas𝑛→∞foranydistributionwithfinitesecondmoment.Butthisisundertheparadigm
of IID draws from the population. This setting is fine when thinking about, say, repeatedly rolling a die. What happens in other
settings? Probably a more realistic sampling design for actual data analysis is random sampling from a finite population without
replacement. If the population size is 𝑚 and the sample size is 𝑛 ≤ 𝑚, Var ( 𝑋̄) = (1−𝑛∕𝑚) ( 𝜎2∕𝑛 ) , and (1−𝑛∕𝑚) is called the
2

| J.M.Wooldridge |     |     |     | JournalofEconometrics237(2023)105517 |     |
| -------------- | --- | --- | --- | ------------------------------------ | --- |
‘‘finitepopulationcorrection.’’Onewaytothinkaboutthesourceofthecorrectionisthatthedrawsarenolongeruncorrelated.
√
The correction factor (1−𝑛∕𝑚) applies to the usual standard error calculation (that assumes IID sampling). In the case 𝑛 = 𝑚,
𝑋̄
we observe the entire population, and then there is no sampling uncertainty in the sample average: = 𝑥̄ = 𝜇, and 𝑥̄ and 𝑠 are
merelydescriptivestatistics.Finitepopulationcorrectionsaretypicallynottaughtintraditionaleconometricscourses,norcovered
intextbooks.Clearlythecorrectionhaslittleeffectwhenthesamplesizeissmallrelativetothepopulationsize.Nevertheless,when
the units are aggregates (such ascounties,states,or countries)we often see the entire population. In Section 3, Idiscuss how to
extendtheusualsamplingframeworktoallowforuncertaintyevenwhentheentirepopulationissampled.
Even for estimating a population mean, other sampling schemes complicate the calculation of a standard error. For example,
sometimesclusteredsamplingschemesareused,whereclusters(suchaszipcodes)arefirstsampledrandomlyfromapopulation
ofalargenumberclusters,andthenunitsarerandomlysampledfromtheclusters(orallunitswithinaclusterarekept).Thisis
aclassiccasewherestandarderrorsneedtobe‘‘clustered’’inordertoprovide(approximately)validinference.Morecomplicated
schemesthatinvolvebothstratificationandclusteringariseinsurveysampling.Mypurposehereisnottogiveoverviewofhowto
computeastandarderrorforthesampleaverageforavarietyofsamplingschemes.Iprovideadiscussion,inanasymptoticsetting
andinthecontextofregression,inWooldridge(2010,Section20.4).Iwilldrawonsomeofthisdiscussion,suitablyupdated,in
thenextsection.Asinthissection,Itakeafrequentistperspective.
2. Themodel-basedapproachtouncertaintyinvarianceestimation
In this section I use the standard linear model, estimated by OLS, to illustrate the model-based (MB) approach to deciding
appropriatemethodsforestimatingsamplingvariances(ortheirasymptoticcounterparts),andusingthosetoobtainstandarderrors.
This is the typical textbook approach. I provide a condensed treatment here as a way of summarizing the different assumptions
imposedonthemodel(sometimeslooselyreferredtoasthe‘‘datageneratingmechanism’’).
Withasingleequationlinearmodel,theMBapproachstartswithsomethinglikethefollowing.For𝑛observations,
| 𝑦 =𝐱𝜷+𝑢,𝑡=1,…,𝑛, |     |     |     |     | (2.1) |
| ---------------- | --- | --- | --- | --- | ----- |
| 𝑡 𝑡              | 𝑡   |     |     |     |       |
where 𝑦 is the outcome variable, 𝐱 is a 1×𝑘 vector of explanatory variables (usually including unity), 𝜷 is the 𝑘×1 vector of
| 𝑡   |     | 𝑡   |     |     |     |
| --- | --- | --- | --- | --- | --- |
parameters,and𝑢 istheerrorforobservation𝑡.Here,𝑡candenoteacross-sectionalunitoratimeperiod.Thesenseinwhich(2.1)
𝑡
{( 𝐱,𝑢 ) ∶𝑡=1,…,𝑛 }
is the basis for a model-based approach is that we will put restrictions on the joint distribution of 𝑡 𝑡 . While
the restrictions might be motivated by a sampling scheme, in the end what matters is what we impose on the joint distribution.
Uncertaintyaboutestimatorsof𝜷 isdeterminedbyrestrictionsonthejointdistribution.
Stackingthe𝑛observationsgives
| 𝐘=𝐗𝜷+𝐔, |     |     |     |     | (2.2) |
| ------- | --- | --- | --- | --- | ----- |
where𝐘and𝐔are𝑛×1,𝐗is𝑛×𝑘,and𝜷 is𝑘×1.Assumethatrank(𝐗)=𝑘(withprobabilityone).TheOLSestimatorof𝜷 isthe
familiarformula:
| 𝜷̂ (  | )−1𝐗′𝐘 |     |     |     |       |
| ----- | ------ | --- | --- | --- | ----- |
| = 𝐗′𝐗 |        |     |     |     | (2.3) |
|       | {      | }   | {   | }   |       |
Ifweassumethat 𝐱 ∶𝑡=1,…,𝑛 isstrictlyexogenouswithrespectto 𝑢 ∶𝑡=1,…,𝑛 inthesensethat
|          | 𝑡   |     | 𝑡   |     |       |
| -------- | --- | --- | --- | --- | ----- |
| E(𝐔|𝐗)=𝟎 |     |     |     |     | (2.4) |
( )
| then𝜷̂ isunbiasedfor𝜷 | (conditionalon𝐗):E | 𝜷̂ |𝐗 =𝜷. |     |     |     |
| --------------------- | ------------------ | --------- | --- | --- | --- |
( )
Forinference,andforconstructingconfidenceintervals,weneedtoestimateVar 𝜷̂ |𝐗 .Startwiththecasewhereeffectivelyno
restrictionsareplacedonVar(𝐔|𝐗):
( 𝐔𝐔′ ) =Ω,
| Var(𝐔|𝐗)=E | |𝐗  |     |     |     | (2.5) |
| ---------- | --- | --- | --- | --- | ----- |
whereΩisan𝑛×𝑛positivedefinitematrixthatcanbeafunctionof𝐗.Theconditionalvariance–covariancematrixof𝜷̂
is
| (      | ) ( )−1( | )( )−1   |     |     |       |
| ------ | -------- | -------- | --- | --- | ----- |
| Var 𝜷̂ | |𝐗 = 𝐗′𝐗 | 𝐗′Ω𝐗 𝐗′𝐗 |     |     | (2.6) |
Generally,evenwhentheelementsdonotdependonthematrix𝐗,Ωcannotbeestimatedwellbecauseithas𝑛(𝑛+1)∕2unknown
elements(andwehave𝑛observations).WenowunderstandthatonenotneedestimateΩpreciselyinordertoconduct(asymptotic)
inferenceon𝜷.However,weneedsomerestrictionsonthejointdistributionof(𝐗,𝐔);asmentionedearlier,thisisthemodel-based
approach.TheMBapproachcanbetightlyparameterized.Forexample,undertheGauss–Markovassumptions,
| Var(𝐔|𝐗)=𝜎2𝐈 | ,   |     |     |     | (2.7) |
| ------------ | --- | --- | --- | --- | ----- |
𝑛
andsoΩdependsononlyoneunknownparameter.Ofcourse,wehaveanunbiasedestimatorof𝜎2,𝜎̂2=𝑆𝑆𝑅∕(𝑛−𝑘),where𝑆𝑆𝑅
( 𝜷̂ |𝐗 ) :𝜎̂2( 𝐗′𝐗 )
isthesumofsquaresoftheOLSresiduals.Thisgivesusa(conditionally)unbiasedestimatorofVar .Fromhere,the
usualOLSstandarderrorfor𝛽̂
𝑗 iseasytoobtain.
Ifweimposetheclassicallinearmodel(CLM)assumptions,
( )
| 𝐔|𝐗∼Normal | 𝟎,𝜎2𝐈 | ,   |     |     | (2.8) |
| ---------- | ----- | --- | --- | --- | ----- |
𝑛
3

| J.M.Wooldridge |     |     |     |     | JournalofEconometrics237(2023)105517 |     |
| -------------- | --- | --- | --- | --- | ------------------------------------ | --- |
𝑡
then the usual OLS standard errors lead to exact tests and exact confidence intervals. Bayesian approaches, which produce
‘‘credibleintervals’’ratherthanthefrequentistconfidenceintervals,arealsotightlyparameterized.Typically,theymaintainafull
distributionalassumption,asin(2.8),andthenimposepriordistributionsontheparameters.
TheCLMassumptionsareverystrong,andaprimaryfocusintheoreticalandappliedeconometricshasbeentoconductinference
using OLS in a variety of settings – cross-sectional data, time series data, panel data, and data with a spatial structure – while
imposing few assumptions. It is very difficult to get anywhere without relying on asymptotics. Therefore, we replace the CLM
assumptionsandrelyonapplicationofthelawoflargenumbersandcentrallimittheorem.Verygenerally,andwithoutconditioning
on𝐗,wecanshow
| √ ( 𝜷̂ | ) 𝑑           |     |     |     |     |       |
| ------ | ------------- | --- | --- | --- | --- | ----- |
| 𝑛 −𝜷   | → Normal(𝟎,𝐕) |     |     |     |     | (2.9) |
where
| 𝐕≡ lim | [ E ( 𝐗′𝐗∕𝑛 )]−1 E | ( 𝐗′𝐔𝐔′𝐗∕𝑛 )[ E | ( 𝐗′𝐗∕𝑛 )]≡ lim 𝐕 |     |     |     |
| ------ | ------------------ | --------------- | ----------------- | --- | --- | --- |
𝑛 (2.10)
| 𝑛→∞ |     |     | 𝑛→∞ |     |     |     |
| --- | --- | --- | --- | --- | --- | --- |
Thisisthecelebrated‘‘sandwich’’formulaofanasymptoticvariancethatarisesinessentiallyallbranchesofdataanalysis.
( )
Toestimatethematrixintheoutsideofthesandwich,E 𝐗′𝐗∕𝑛 ,weapplythelawoflargenumbersandremovetheexpectation.
( )
Theresultisthesampleaverage,𝐗′𝐗∕𝑛.Thechallengeisestimating𝐁 ≡E 𝐗′𝐔𝐔′𝐗∕𝑛 .Thetwodifficultiesarethepresenceof
𝑛
theexpectedvalueandalsotheunobservederrorvector,𝐔.Initially,itseemsthatwecanestimate𝐁 bydroppingtheexpectation
𝑛
andreplacingthe𝐔withthevectorofOLSresiduals,𝐔̂.ButtheOLSfirstorderconditionsimply𝐗′𝐔̂ =𝟎andso𝐗′𝐔̂𝐔̂′𝐗∕𝑛=𝟎.An
estimatorofthevariancethatisalwayszeroisclearlyuseless.
|     |     | ( 𝐗′𝐔𝐔′𝐗∕𝑛 | )   |     | { 𝐱′𝑢 | }   |
| --- | --- | ---------- | --- | --- | ----- | --- |
TheMBapproachputsrestrictionsonE sothatitisconsistentlyestimable.Ifweassumethevectors 𝑡 𝑡 ∶𝑡=1,2,…
areuncorrelatedacross𝑡,then
𝑛
| ∑      | ( )       |     |     |     |     |        |
| ------ | --------- | --- | --- | --- | --- | ------ |
| 𝐁 =𝑛−1 | E 𝑢2𝐱′𝐱 , |     |     |     |     | (2.11) |
| 𝑛      | 𝑡 𝑡 𝑡     |     |     |     |     |        |
𝑡=1
andWhite(1980)showedhowtoconsistentlyestimatethismatrixwithindependentobservationsacross𝑡.Inthiscase,droppingE(⋅)
andusingthesquaredOLSresiduals,𝑢̂2,inplaceof𝑢2,resultsintheconsistentestimatorproposedbyWhite(1980),𝑛−1∑𝑛 𝑢̂2𝐱′𝐱.
|     |     | 𝑡   | 𝑡   |     |     | 𝑡=1 𝑡 𝑡 𝑡 |
| --- | --- | --- | --- | --- | --- | --------- |
This estimator often goes by the shorthand ‘‘HC0,’’ with HC meaning ‘‘heteroskedasticity-consistent.’’ Several modifications have
ThecommonvariantHC1simplydividesby𝑛−𝑘ratherthan𝑛.Othervariants
beenproposedbyMacKinnonandWhite(1985).
replacetheOLSresidualswithalternativeresiduals.PopulareconometricspackagesreportHC0throughHC3,withthelatterbeing
relatedtojackknifeestimationandhavinggoodpropertieswhenusedforconfidenceinsmallsamplesizes.Withareasonablelarge
|     |     |     |     | {   | }   |     |
| --- | --- | --- | --- | --- | --- | --- |
samplesize,theestimatorswillbesimilar.Thus,themodel-basedassumptionthat 𝐱′𝑢 𝑡 ∶𝑡=1,2,… isanuncorrelatedsequence
𝑡
–whichcanapplytoavarietyofdatastructures–leadstowidelyusedheteroskedasticity-robustvariancematrixestimators.
| {   | }   |     |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- |
Allowing 𝐱′𝑢 ∶𝑡=1,2,… to be correlated across 𝑡 – with the leading case being applications to single-equation time series
| 𝑡   | 𝑡   |     |     | ( ) |     |     |
| --- | --- | --- | --- | --- | --- | --- |
models–isrefle c tedintheexpressionfor𝐁 ,whichnowincludestermsE 𝑢 𝑢𝐱′𝐱 for𝑠≠𝑡.SuchexpressionsappearinHansen
|     |     | 𝑛   |     | 𝑠 𝑡 𝑠 𝑡 { | }   |     |
| --- | --- | --- | --- | --------- | --- | --- |
(1982)andWhite(1984).Wecouldimpose restrictionsonthejointdistributi on o f 𝐱′𝑢 ∶𝑡=1,2,… thatsimplifytheexpression
𝑡 𝑡
for𝐁 –inthespiritofamodel-basedapproach.ButWhite(1984)showedthat𝐁 canbeconsistentlyestimatedifthetimeseries
| 𝑛   |     |     |     | 𝑛   |     |     |
| --- | --- | --- | --- | --- | --- | --- |
{ 𝐱′𝑢 ∶𝑡=1,2,… } is assumed to be ‘‘weakly dependent.’’ Practically, this means that correlations between elements in 𝐱′𝑢 and
| 𝑡 𝑡  |     |       |      |     |     | 𝑠 𝑠 |
| ---- | --- | ----- | ---- | --- | --- | --- |
| 𝐱 ′𝑢 |     | |𝑠−𝑡| | → ∞. |     |     |     |
𝑡 𝑡 head to zero sufficiently quickly as Newey and West (1987) proposed an estimator guaranteed to be positive
semi-definitethatisalsoconsistentundergeneralassumptions.ImplementingtheNewey–Westestimatorof𝐁 𝑛 requireschoosinga
|     |     |     |     |     | { 𝐱′𝑢̂ | }   |
| --- | --- | --- | --- | --- | ------ | --- |
truncationlag(anexampleofa‘‘tuning’’parameter);thislaggovernsthenumberofautocovariancesin 𝑡 ∶𝑡=1,…,𝑛 allowed
𝑡
to benonzero.One can thinkof choosing the lagas part ofthe model-based decisionin estimating the asymptoticvariance.The
verypopularNewey–Westestimatorheraldedmanymore‘‘heteroskedasticityandautocorrelationconsistent(orrobust)’’(HACor
HAR)estimatorsoftheasymptoticvariance.Therenowaremanychoicesandmanyrules-of-thumbforchoosingtruncationlags.
Therearealsonumerousautomatedmethods.Eveninreasonablylargetimeseriessamples,thechoiceofthelaglengthcanmake
adifference—unlikewithvariationsofheteroskedasticity-consistentstandarderrors.
Much progress also has been made in obtaining valid standard errors in spatial contexts, where the key condition imposed
is that there is an ordering of the observations (usually on a two-by-two grid) are weakly dependent as the distance between
| coordinatesincreases.Conley(1999)showedhowtheHACideacanbeextendedtospatialsettings,againbylimitingandweighting |     |     | ( ) |     |     |     |
| -------------------------------------------------------------------------------------------------------------- | --- | --- | --- | --- | --- | --- |
𝐗′𝐔∕ √
thecovariancetermsappearingintheestimatorofVar 𝑛 .DriscollandKraay(1998),inapaneldatasetting,showedhow
to apply the Newey–West estimator in a setting where the cross sectional and time series dimensions grow, allowing for weak
dependenceinbothdimensions.
Allofthepreviousvariancematrixestimators,andassociatedstandarderrors,areusedregularlyinempiricalwork,andthere
isongoingresearchtorefineestimators,especiallywhenobservationsarecorrelatedacrosstime.AsIhavebrieflyreviewed,each
asymptoticvarianceestimatorcanbederivedusingamodel-basedapproach.
2.1. Themodel-basedapproachandclustering
The case of clustering standard errors deserves special attention because the decision about whether to cluster, and at what
level, can change standard errors in notable ways. Many empirical researchers have discovered that a finding that is statistically
significantwhenusingtheEHWstandarderrorcanbecomeinsignificantwhenaclusteredstandarderrorisused.
4

J.M.Wooldridge JournalofEconometrics237(2023)105517
Themodel-basedapproachtoclusteringbeginsbypostulatingthatthepopulationnaturalpartitionsintoclusterswhere,withina
cluster,theunitsaresupposedtosharesimilarunobservedcharacteristics,orareaffectedbythesameaggregateshocks.Historically,
within-clustercorrelationwascapturedbyassumingablockdiagonalstructureforΩ=Var(𝐔|𝐗),withΩtypicallyassumednotto
dependon𝐗.Withaslightchangeinnotation,let𝑁 denotethetotalsamplesizeand𝐺thenumberofclustersorgroups.Oncethe
clustershavebeenchosen,Ω isthe𝑁 ×𝑁 variance–covariancematrixforcluster𝑔,with𝑁=𝑁 +𝑁 +⋯+𝑁 .Especiallyinthe
𝑔 𝑔 𝑔 1 2 𝐺
hierarchical(ormixed)modelsliterature,includingwheneachclusterconsistsoftimeperiodsforthepaneldata,morestructureis
imposedontheΩ ,withanexchangeable(or‘‘randomeffects’’)structurebeingthemostcommon.Typically,though,suchstructures
𝑔
areimposedwhenoneislookingbeyondOLSestimationandintendstoimplyageneralizedleastsquaresestimator.Currently,itis
morecommontoestimatetheparameters𝜷usingaleastsquaresmethod,suchasstandardOLSorincludinggroup-specificdummy
variables(or‘‘fixedeffects’’).Insuchsettings,oneisnotsointerestedinimposingstructureonΩ .Rather,oncetheclustershave
𝑔
beenchosen,thegoalistoobtaininferencethatisvalidwithoutimposingadditionalstructure.
Withalargenumberofclustersandrelativelysmallclustersizes,thefocusison
𝐁 ≡E ( 𝐗′𝐔𝐔′𝐗∕𝐺 ) =𝐺−1 ∑ 𝐺 E ( 𝐗′𝐔 𝐔′𝐗 ) (2.12)
𝐺 𝑔 𝑔 𝑔 𝑔
𝑔=1
( )
where 𝐗 ,𝐔 ,isthe𝑔thblockin(𝐗,𝐔).DatingbacktoWhite(1984)andLiangandZeger(1986)(LZ),whenthe𝑁 aretreated
𝑔 𝑔 𝑔
asfixedand𝐺→∞,weknowhowtoconsistentlyestimate𝐁 (inthesensethat𝐁̂ −𝐁 → 𝑝 𝟎).Agenerallyconsistentestimatoris
𝐺 𝐺 𝐺
obtainedbydroppingtheexpectationandreplacingtheerrorswiththeresiduals,𝐔̂ :
𝑔
𝐺
𝐁̂ =𝐺−1 ∑ 𝐗′𝐔̂ 𝐔̂′𝐗 (2.13)
𝐺 𝑔 𝑔 𝑔 𝑔
𝑔=1
Sometimes‘‘smallcluster’’adjustmentsaremade(asintheHCliterature),buttheconsistencyoftheestimatordoesnotdependon
them. An attractive feature of 𝐁̂ and its offshoots is that it allows any kind of heteroskedasticity and within-cluster correlation.
𝐺
Theclusterscanbedifferentsizes(providedtheyarerelativelysmall).When𝐺is‘‘large’’andthe𝑁 arenot,theonlymodel-based
𝑔
decision is in initially choosing the clusters. Versions of cluster-robust standard errors based on (2.13) are routinely reported in
applied work. Liang and Zeger’s focus was on the panel data case, in which case 𝑁 is the number of time periods for unit 𝑔,
𝑔
and the cluster-robust variance matrix estimator allows for any kind of serial correlation and unconditional, static, or dynamic
forms of heteroskedasticity. Because OLS estimators are consistent very generally, the availability of robust standard errors has
beeninvaluable.
Work by Hansen (2007) for the panel data case has shown that standard CRV estimators also have good properties when the
number of time periods is also large, provided the time series correlation is not ‘‘too strong.’’ In effect, the same kind of weak
dependencerequirementsusedforHACestimatorsarerequiredinthepaneldatacase,withonepracticallyimportantdifference:
one can cluster without having to choose a truncation parameter. More recently, Hansen and Lee (2019) and AAIW (2023) have
showntheCRVestimatorshavegoodasymptoticpropertieswhentheclustersizescanbelargerelativetothenumberofclusters.
Sowhatisthedrawbackwiththemodel-basedapproachtoclustering?Itallhingesonthechoiceofhowtodefinetheclusters
which, in many applications, is not clear. Consider, for example, estimating a standard earnings equation at the individual level,
possiblytodeterminetheeffectsof,say,anationaljobtrainingprogramintheUnitedStates.Eachindividuallivesinanidentifiable
county(3142),whichisinastate(50),whichisinacensusdivision(9).Given,say,alargesampleofindividualsfromthecensus,
onewouldobserveindividualsinthesamecounty,whichmeansindividualswithinthesamestate.Oneresearchermightpostulate
that individuals living in the same county have correlated unobservables, but the correlation is nonexistent outside the county.
Anothermightpointtoobservabledifferencesinpopulationsatthestatelevel,andsuggestthatoneshoulddefinethestateasthe
cluster unit. The problem is, the level at which one clusters in such a setting can make a very big difference in standard errors.
This is not like choosing a truncation lag in a HAC estimator, where the differences will disappear as the sample size grows. In
theclusteringcase,differenceswilltypicallypersist.Acommonprescriptionseemstobetokeepclusteringaslongasitmakesa
difference,oruntilonerunsoutofclusters.Inthejobtrainingexample,onemightinitiallynotcluster,thenclusteratthecounty
level,and–ifthatmakesadifference–clusteratthestatelevel.Onemighthesitatetoclusterwithonlyninecensusdivisions,but
thatispurelybasedonstatisticalpropertiesofthecluster-robustvariancematrixestimator.Generally,howwouldoneknowwhere
tostop,orwhethertoclusteratall?Thedecisionnottocluster,toclusteratthecountylevel,ortoclusteratthestatelevelcan
producevastlydifferentstandarderrors,leadingtonarrowerorwiderconfidenceintervals.
2.2. Limitationsofthemodel-basedapproach
An attractive feature of the MB approach to clustering is that it is fairly straightforward to implement once the clusters have
been defined. Justifying the clustered standard errors in difference scenarios – as captured by different ways of working through
theasymptotics–ismoredifficult.Butmuchprogressasbeenmade.See,forexample,HansenandLee(2019).
TheMBapproachwouldbemoreattractiveifitwerepossibletodetermine,fromthedata,theappropriatelevelofclustering.
Recently,MacKinnonetal.(2023)[MNW(2023)]haveproposedmakingthedecisiononclustering,andwhatlevel,usingaformal
testcomparingtwocluster-robustvariancematrixestimators—onebasedona‘‘fine’’clustering(whichcouldbenoclusteringat
all)andtheotherona‘‘coarse’’clustering.Continuingwiththeexampleabove,thefineclusteringmightbeatthecountyleveland
thecoarseclusteringatthestatelevel.
5

J.M.Wooldridge JournalofEconometrics237(2023)105517
Table2
Standarderrorsimulations.
Design1 Design2 Design3
TreatmentEffect Constant Constant Heterogeneous
Distributionof𝑋 Homogeneous Heterogeneous Homogeneous
OLS FE OLS FE OLS FE
SamplingSD .0792 .0746 .0912 .0835 .0460 .0246
EHWSE .0854 .0806 .0952 .0880 .0498 .0248
ClusteredSE(𝑔) .0839 .0793 .3010 .0875 .2110 .2101
ClusteredSE(ℎ) .0815 .0785 .6580 .0852 .4782 .4851
ClusterCorr(𝑔) .1169 .0128 .7572
TheMNW(2023)approachisconsistentwiththemodel-basedapproachtocomputingvarianceestimators.Ifthetwocluster-
robustvariancematricesaredeemedstatisticallydifferentfromeachother,theconclusionisoneshouldclusteratthecoarserlevel.
While this could be the correct outcome, from a non-MB approach perspective this can result in standard errors that are much
too conservative. This is a conclusion from AAIW (2023) – who take a design-based approach. Table II in AAIW (2023) includes
simulationfindingswhensamplingfromalargepopulation(orobservingtheentirepopulation)whereclusteringleadstostandard
errors that are, on average, more than 20 times the actual sampling standard deviation. It is also true that not clustering, and
usingEHW,oftensystematicallyunderestimatestheuncertaintyofthesingleregressioncoefficient.Theseconclusionsholdwhether
oneappliesOLSorincludesclusterfixedeffects,althoughdifferencesinthedesignscanmakeclusteringmoreorlessconservative
dependingontheestimator.
Table2reportsthefindingsfromsimulationssmallerinscope,buttheymakeasimilarpoint.Thepopulationconsistsof100,000
unitsandtheunitsaredrawnasa10%randomsamplewithoutreplacement.Inthinkingofthecasewithstatesandcensusregions,
twosetsofclusteraredefined:𝐺=50clusterscomprisethe‘‘fine’’clustersand𝐻=10clustersconstitutethe‘‘coarse’’clusters.Two
estimatorsareincluded.Thefirstistheslopeonthebinarytreatmentvariable,𝑋,fromtheregressionof𝑌 onaninterceptand𝑋.
𝑖 𝑖 𝑖
Thesecondestimatorincludesfixedeffectsattheclusterlevel.Theassignments,𝑋,areindependentacross𝑖.Thesimulationsuse
𝑖
1000drawsfromthefixedpopulation.
InDesigns1and2,thepopulationtreatmenteffectsareconstantacrossallunits.Whenthetreatmentassignmentishomogeneous
across clusters – that is, each unit has the same probability of being treated across all clusters – all standard errors, for OLS and
FE,performreasonablywell,onaverage.ThisisDesign1.TheEHWstandarderrorisactuallyabitmoreconservativethaneither
clusteredstandarderror,likelybecausea10%randomsampleistakenwithoutreplacement.Interestingly,clusteringatthehigher
levelwith𝐻=10clustersworkswelleventhoughtheclustersizesare,onaverage,1000.Theestimatedwithin-clustercorrelation
atthe𝑔levelisabout0.117,fairlymodest.
IntheseconddesigninTable2,theassignmentprobabilityvariesacrosscluster.NowtheOLSclusteredstandarderrorsarevery
conservative.Evenwhen𝐺=50,theclusteredstandarderrorismorethanthreetimestoolarge.Thiseventhoughthewithin-cluster
correlationisestimatedtobeveryclosetozero:about0.013onaverage.Atestbasedonthewithin-clustercorrelationwould,in
thissimplesetting,leadtothecorrectdecisionnottocluster.AllofthestandarderrorsfortheFEestimatorbehavewell.Viathe
Frisch-Waugh-Lovellpartiallingout,includingthefixedeffectsremovestheheterogeneitycausingtheclusteredstandarderrorsto
bemuchtooconservative.
The third design in Table 2 has heterogeneous treatment effects across the 50 original clusters; the assignment probability is
constant. Now the OLS standard error clustered at the 𝑔 level is more than four times too large. The corresponding FE clustered
standarderroris8.5timestoolarge.Clusteringatthehigherlevelisevenworse.Notethattheestimatewithin-clustercorrelation
atthe𝑔 levelisnowestimatedtobeveryhigh,about0.76.Ifwetesttheresidualsforclustercorrelationwewillalmostcertainly
findit;ifthatisthebasisforclustering,wewillalmostcertainlyclusteratthelevel𝑔andmaybeevenatthelevelℎ.
Inascenariolikethatinthesimulations,onewouldlikelynotclusterforDesign1.InDesign2,onewouldnotclusterforOLS
based on within-cluster correlation but almost certainly would using the MacKinnon et al. (2023) test — and it would result in
veryconservative inference.In Design3,onewould clusteratleast thelevel𝑔 usingany currentlyavailablediagnostic, resultin
severelyconservativeinferenceforOLSandFE.Insummary,heterogeneityinthetreatmenteffect–moregenerally,inregression
coefficients–orheterogeneityinthedistributionof𝑋,caneasilytrickoneintoclusteringunnecessarily.Theinevitableconclusion
𝑖
oftheMBapproachistokeepclusteringaslongasit‘‘matters’’oruntilonerunsoutofclusters.
Themodel-basedapproachalsohasbeenusedtojustifyclusteringinpaneldatasettings–forexample,Arellano(1987)–where
eachunitisobservedovermultipletimeperiods.Iftheunits𝑖aresampledindependentlyfromapopulation–meaningtheoutcomes
onallvariablesareindependentacross𝑖–andtherearenottoomanytimeperiods,thenclusteringattheunitlevelisthecorrect
approach to computing standard errors. But we do not need the MB approach to justify clustering at the unit level. Instead, it is
easily justified by sampling considerations: the 𝑇 time periods for each unit constitute a cluster, and so the resulting data set is
obtainedfromclustersamplingwheretheobservedandunobservedvariablesarecorrelatedwithincluster–thatis,acrosstime–
butnotacrosscluster.Iwillhavemoretosayonclustersamplinginthenextsection.
6

J.M.Wooldridge JournalofEconometrics237(2023)105517
3. Adesign-basedandsampling-basedapproach
Asdiscussedintheprevioussection,theMBapproachtoclustering,whilepossiblyleadingtothecorrectinference,caneasilylead
tounnecessarilyclustering,orclusteringatacoarserlevelthannecessary.Thatconclusionrestsonassumingaparticularsampling
schemefromapopulationalongwithanassignmentscheme.Specifyinganassignmentschemewhenthesampleisthepopulation
is the approach taken in the ‘‘design-based’’ inference literature, which dates back to Neyman (1923/1990). Neyman postulates
a potential outcomes framework where only one of two outcomes is observed base on assignment to treatment and control, and
alluncertaintyisduetotheassignment.Ofcourse,thereisalsoalargeliteratureondifferentwaystosamplefromapopulation,
includingclustersampling.AtextbooktreatmentisThompson(2012).Inordertocoverthecasewherearelativelysmallsampleis
obtainedfromapopulationwiththecasewheretheentirepopulationisobserved,itisusefultohaveaframeworkthatcombines
design-baseduncertaintywithsamplinguncertainty.
Abadieetal.(2020)[AAIW2020]haverecentlyproposedaframework,inthecontextoflinearregression,thatincorporatesboth
designandsamplinguncertainty.Randomnessisinducedbyassigningavector𝐗 tounit𝑖,anextensionofNeyman’sframework.
|     |     |     |     |     |     | 𝑖   | ( ) |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
Interestisinthepotentialoutcomesmapping,𝑦 (𝐱),acrosspotentialassignments𝐱.Theobservedoutcome,𝑌 =𝑦 𝐗 ,isrealized
|     |     |     | 𝑖   |     |     |     | 𝑖 𝑖 𝑖 |     |
| --- | --- | --- | --- | --- | --- | --- | ----- | --- |
aftertheassignmenthasbeenmade.𝑌 israndombecauseoftherandomnessin𝐗 (whichcouldbebinaryassignmenttotreatment
|     |     | 𝑖   |     |     |     | 𝑖   |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
and control, but can also be more general). Along with the potential outcomes mapping, unit 𝑖 has attributes 𝐳, which are not
𝑖
random. These effectively serve as control variables; unlike 𝐗, the 𝐳 are not manipulated in the thought experiment. When the
|     |     |     |     | 𝑖   | 𝑖   |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
asymptoticanalysisisdonewithagrowingpopulationsize𝑛,allvariablesareindexedbythepopulationsize:𝐗 ,𝑦 (𝐱),𝑌 ,and
|     |     |     |     |     |     |     | 𝑖𝑛 𝑖𝑛 | 𝑖𝑛  |
| --- | --- | --- | --- | --- | --- | --- | ----- | --- |
𝐳 𝑖𝑛 .
AAIW(2020)allowsamplingfromthepopulation,with𝑅 𝑖𝑛 beingaretentionindicatorequaltooneifunit𝑖issampledfrom
( )
the population and zero otherwise. A form of random sampling is that the 𝑅 𝑖𝑛 are IID draws from the Bernoulli 𝜌 𝑛 distribution
with0<𝜌 ≤1,where𝜌 =1meanstheentirepopulationisobserved.Thecase𝜌 →0mimicsthesettingwithIIDdrawsfroman
|     | 𝑛   | 𝑛   |     |     |     | 𝑛   |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
infinitepopulation.
∑𝑛
Usingalinearregressionframework,theOLSestimatorsforasampleofsize𝑁= 𝑅 (arandomvariable)solves
𝑖=1 𝑖𝑛
|     | ( )      | 𝑛                 |          |     |     |     |     |       |
| --- | -------- | ----------------- | -------- | --- | --- | --- | --- | ----- |
|     | 𝜃,̂𝛾̂    | ∑ (               | )2,      |     |     |     |     |       |
|     | = argmin | 𝑅 𝑖𝑛 ⋅ 𝑌 𝑖𝑛 −𝐗 𝑖𝑛 | 𝜽−𝐳 𝑖𝑛 𝜸 |     |     |     |     | (3.1) |
𝜽,𝜸
𝑖=1
|        |     |     |     |     |     | ( )   |     |     |
| ------ | --- | --- | --- | --- | --- | ----- | --- | --- |
| with𝜽̂ |     |     |     |     |     | 𝜃,̂𝛾̂ |     |     |
beingofprimaryinterest.Thisproblemmakesitclearthatuncertaintyin comesfromtwosources:thesequenceof
|              | {   | }                                   |     | {   |          | }   |     |     |
| ------------ | --- | ----------------------------------- | --- | --- | -------- | --- | --- | --- |
| assignments, | 𝐗   | ∶𝑖=1,…,𝑛 ,andthesamplingindicators, |     | 𝑅   | ∶𝑖=1,…,𝑛 | .   |     |     |
|              | 𝑖𝑛  |                                     |     | 𝑖𝑛  |          |     |     |     |
Theparametersofinterestaredefinedtobethesolutiontoapopulationoptimizationproblem:
|     |              | 𝑛 [(         |          | ]   |     |     |     |       |
| --- | ------------ | ------------ | -------- | --- | --- | --- | --- | ----- |
|     | ( 𝜽∗,𝜸∗)     | ∑            | )2       |     |     |     |     |       |
|     | 𝑛 𝑛 = argmin | E 𝑌 𝑖𝑛 −𝐗 𝑖𝑛 | 𝜽−𝐳 𝑖𝑛 𝜸 | ,   |     |     |     | (3.2) |
𝜽,𝜸
𝑖=1
|     |     |     | {   | }   |     |     |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
wheretheexpectationisoverthedistributionof 𝐗 ∶𝑖=1,…,𝑛 .Thisallowsformisspecificationofthelinearmodelinthesense
𝑖𝑛
thatnosubstantive restrictionsareimposedonthepotentialoutcomefunction. Giventhisdefinitionofthe parameters,theerror
terms(populationresiduals)arenaturallydefinedas𝑈 =𝑌 −𝐗 𝜽∗−𝐳 𝜸∗,𝑖=1,…,𝑛.
|     |     |     |     | 𝑖 𝑛 𝑖𝑛 𝑖𝑛 | 𝑛√ 𝑖𝑛 𝑛 |     |     |     |
| --- | --- | --- | --- | --------- | ------- | --- | --- | --- |
( 𝜷̂ −𝜷∗) ,orjustthesubvectorcorrespondingto𝜽̂.When
| Inthissetupitmakessensetostudytheasymptotic |     |     |     | d istrib ution | of 𝑁 |        |       |     |
| ------------------------------------------- | --- | --- | --- | -------------- | ---- | ------ | ----- | --- |
|                                             |     |     |     |                |      | 𝑛 [√ ( | −𝜷∗)] |     |
𝜌 =1,alluncertaintycomesfromtheassignments𝐗 ,whichmeanstheasympto ticvarianceAvar 𝑁 𝜷̂ dependsonhow
| 𝑛   |     |     |     | 𝑖𝑛  |     |     | 𝑛   |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
theassignmentwasdone.Iftheassignmentsareindependentacross𝑖,asassumedinAAIW(2020),thenusinganykindofcluster-
[√ −𝜷∗)]
( 𝜷̂
robust variance estimator for Avar 𝑁 𝑛 is inappropriate. If the assignments are correlated within cluster – as allowed
in AAIW (2023) in a simple treatment effects setting – then ignoring the clustered assignment generally leads to an inconsistent
estimatoroftheasymptoticvariance.
|     |     |     |     |     | {   | }   |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
When we have a sample from the population, the nature of 𝑅 ∶𝑖=1,…,𝑛 comes into play. AAIW (2020) assume IID
𝑖𝑛
sampling, as above. AAIW (2023) allow for cluster sampling (with both random sampling and observing the entire population
|     |     |     |     |     | [√  | −𝜷∗)] |     |     |
| --- | --- | --- | --- | --- | --- | ----- | --- | --- |
asspecialcases).Naturally,thenatureofthesamplingschemeaffectsAvar 𝑁 ( 𝜷̂ .Whensamplingisindependentacross𝑖
𝑛
andtheassignments𝐗 𝑖𝑛 areindependent(notnecessarilyidenticallydistributed),AAIW(2020)showthattheusualEHWestimator
(thatis,itsprobabilitylimit)isgenerallyconservative.Theamountbywhichitisconservativedependsonhowlargethesamesize
|     |     |     |     |     |     | ( ) |     |     |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
is relative to the population and, roughly, the amount of heterogeneity in E 𝐗′ 𝑈 across 𝑖. When it is conservative, it may be
|     |     |     |     |     |     | 𝑖𝑛 𝑖𝑛 |     |     |
| --- | --- | --- | --- | --- | --- | ----- | --- | --- |
possible to compute a variance estimator that is less conservative. In special cases, the EHW estimator is appropriate; see AAIW
(2020).
Inthetreatmenteffectscase,whenclusteringisallowedintheassignmentandsampling,AAIW(2023)showthattheLiangand
Zeger(1986)estimatorisalwaysatleastaslargeasthecorrectasymptoticvariance(again,inthelimit).Ifthereisnoheterogeneity
intheaveragetreatmenteffectsacrossclusterthentheLZestimatoriscorrectinthelimit.Withheterogeneity,theLZestimatorneed
notbeveryconservativeifonlyasmallfractionofclustersissampledfromalargepopulationofclusters.Butwhenoneobserves
allclusters,aswithrandomsampling,ortheentirepopulation,theLZestimatorcanbeveryconservativewithheterogeneityinthe
treatmenteffects.ThecaseofrandomsamplingisillustratedinDesign3inTable2.
Theupshotofthediscussioninthissectionisthattherearecertainscenarioswhereadesign-based/sampling-basedframework
canleadtomoresatisfyingprescriptionsforclustering–ornot–thanthemodel-basedapproach.Weshouldknow,forexample,if
weobserveallunitsinapopulation.Iftheunitis,say,acountyintheUnitedStates,thenifweobservedataonallcountiesthen
7

J.M.Wooldridge JournalofEconometrics237(2023)105517
we have the entire population. When we do not observe the entire population, we hopefully know the sampling scheme used to
obtainthedata.Isitrandomsampling?Withrandomsamplingandalargeenoughsamplesize,wewillseeunitsfromallclusters.If
trueclustersamplingisusedthenwewillnotseeallclusters.Forexample,wemayhavestudent-leveldatabutonlysampleasmall
numberofschoolsfromthepopulationofallschoolsinastate.Ifweseeallschoolsinthedata,thenthedatawerenotobtained
viaclustersampling.
Typically,amoredifficultissueisdeterminingthenatureoftheassignmentvariables.Inanexperiment,onewouldknowwhether
the assignment was done independently across units. Or, maybe the assignment is purely at the cluster level. For example, all
restaurants in a county are subjected to the same minimum wage; all students in a school district are affected by a millage vote
to increase spending. AAIW (2023) allow for intermediate cases, where there is correlation in the assignment within cluster but
itisnotperfect.Forexample,somevillagesareassignedtoreceivefreefertilizersubsidies,butfarmerswithinthevillagemayor
maynotparticipateintheprogram.Nonexperimentalcasesaremoredifficultbecausetheassignmentmechanismisunknown.For
example,withincounties,states,orprovinces,thereisvariationinthenumberofadultswithacollegeeducation—butreceiving
acollegeeducationisnotassignedviaanexperiment.
With variation in assignment within cluster, estimation strategies such as fixed effects are available. The proper asymptotic
variancesforusualOLSorfixedeffectsarecomplicatedinsuchcases;AAIW(2023)derivetheformulaswithabinarytreatmentwhen
theassignmentmechanismallows‘‘partial’’clusteredassignment.AAIW(2023)alsoshowhowtoadjusttheusualLZestimatortobe
lessconservative—providedtheclustersizesaresufficientlylargeandtheclustershaveasufficientnumberofcontrolandtreated
units.Inlargesamples,the‘‘causalclustervariance’’(CCV)estimatorproposedbyAAIW(2023)liesinbetweentheconservative
LZvarianceandthecorrectvariance.ItprovidesalegitimatewaytoshrinktheusualLZstandarderror.
The point of this section is that there are settings where the design-based/sampling-based approach can provide insights that
lead to more reliable calculation of standard errors compared with the model-based approach. By focusing on the nature of the
assignmentandsampling,wecaneasilydeterminecaseswhereclusteringisinappropriate—orwhereclusteringatacoarserlevel
cannotbejustified.Thiswillnotalwaysbethecase.Forexample,withclusteredassignment,orwithpartialclusteredassignment
andsmallclustersizes,sometimestheLZestimatoristhebestonecando—evenifitmightbeconservative.Wewouldgettothe
sameplaceusetheMBapproachprovidedtheclustersarethesameintheDB/SBandMBapproaches.
4. Concludingremarks
Itseemslikelythatquantifyinguncertaintyinpointestimates–whetheronetakesamodel-based,design-based,sampling-based,
orevenBayesianapproach–willremainimportantinthefutureofdataanalysis.Becauseofthesimplicityinusingstandarderrors
toobtainconfidenceintervals,thedemandforbetterwaystocomputestandarderrorswillbehighamongempiricalresearchers.In
theeconometricscommunity,thegoalshouldbetocometocloseragreementonproperwaystocomputestandarderrors—even
thoughdifferentapproachescanleadtodifferentstandarderrors.
The model-based approach has been used successfully to obtain valid standard errors in a variety of settings. In addition to
independent sampling contexts and pure time series contexts, the MB approach has led to advances with large-𝑇 panel data [for
example, Driscoll and Kraay, 1998] and spatial correlation [for example, Conley, 1999]. The design-based and sampling-based
approachescanalsobeappliedbroadly.Xu(2021)extendsAAIW(2020)tothegeneralM-estimationcase,whichcoversnonlinear
models.Recently,XuandWooldridge(2022)showhowtheissueofspatialcorrelationcanbestudiedusingadesign-basedapproach,
whereassignmentsmaybespatiallycorrelated.
References
Abadie,A.,Athey,S.,Imbens,G.W.,Wooldridge,J.M.,2020.Sampling-basedvs.design-baseduncertaintyinregressionanalysis.Econometrica88,265–296.
Abadie,A.,Athey,S.,Imbens,G.W.,Wooldridge,J.M.,2023.Whenshouldyouadjuststandarderrorsforclustering?Q.J.Econ.138,1–35.
Arellano,M.,1987.Practitionerscorner:Computingrobuststandarderrorsforwithin-groupsestimators.Oxf.Bull.Econ.Stat.49,431–434.
Conley,T.G.,1999.GMMestimationwithcrosssectionaldependence.J.Econometrics92,1–45.
Driscoll,J.C.,Kraay,A.C.,1998.Consistentcovariancematrixestimationwithspatiallydependentpaneldata.Rev.Econ.Stat.80,549–560.
Hansen,L.P.,1982.Largesamplepropertiesofgeneralizedmethodofmomentsestimators.Econometrica50,1029–1054.
Hansen,C.B.,2007.AsymptoticpropertiesofarobustvariancematrixestimatorforpaneldatawhenTislarge.J.Econometrics141,597–620.
Hansen,B.E.,Lee,S.,2019.Asymptotictheoryforclusteredsamples.J.Econometrics210,268–290.
Liang,K.-Y.,Zeger,S.L.,1986.Longitudinaldataanalysisusinggeneralizedlinearmodels.Biometrika73,13–22.
MacKinnon,J.G.,Nielsen,M.Ø.,Webb,M.D.,2023.Cluster-robustinference:Aguidetoempiricalpractice.J.Econometrics232,272–299.
MacKinnon,J.G.,White,H.,1985.Someheteroskedasticity-consistentcovariancematrixestimatorswithimprovedfinitesampleproperties.J.Econometrics29,
305–325.
Newey,W.K.,West,K.D.,1987.Asimple,positivesemi-definite,heteroskedasticityandautocorrelationconsistentcovariancematrix.Econometrica55,703–708.
Neyman,J.,1923/1990.Ontheapplicationofprobabilitytheorytoagriculturalexperiments.Essayonprinciples.Section9.Statist.Sci.5,465–472.
Thompson,S.K.,2012.Sampling.JohnWiley&Sons,Hoboken,NJ.
White,H.,1980.Aheteroskedasticity-consistentcovariancematrixestimatorandadirecttestforheteroskedasticity.Econometrica48,817–838.
White,H.,1984.AsymptoticTheoryforEconometricians.AcademicPress,SanDiego,CA.
Wooldridge,J.W.,2010.EconometricAnalysisofCrossSectionandPanelData,seconded.MITPress,Cambridge,MA.
Wooldridge,J.W.,2020.IntroductoryEconometrics:AModernApproach,seventhed.Cengage,Boston,MA.
Xu,R.,2021.Potentialoutcomesandfinite-populationinferenceforM-estimators.Econom.J.24,162–176.
Xu,R.,Wooldridge,J.M.,2022.ADesign-BasedApproachToSpatialCorrelation.workingpaper,https://arxiv.org/abs/2211.14354.
8
