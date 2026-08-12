<!-- image -->

Contents lists available at ScienceDirect

## European Economic Review

journal homepage: www.elsevier.com/locate/eer

## How natural disasters spread conflict ◁

<!-- image -->

Ashani Amarasinghe a,b , Paul A. Raschky c,b , Yves Zenou c, ω , Junjie Zhou d

- a School of Economics, University of Sydney, Australia

- b SoDa Laboratories, Monash University, Australia

- c Department of Economics, Monash University, Australia

- d School of Economics and Management, Tsinghua University, China

## A R T I C L E I N F O

[Dataset link: Uppsala Conflict Data Program's G eoreferenced Event Dataset (Original data)](https://www.dropbox.com/scl/fo/memn355758tszphz3j5jm/AKU5ynIEjSgGFNy5IAFf-Q4?rlkey=uilgo814fzwb1u8vyrbyqxmdz&dl=0)

JEL classification:

D74

D85

O55

Keywords:

Natural disasters

Conflict

Africa

Spillovers

Networks

## 1. Introduction

Climate change ranks among humanity's most pressing threats, not least because mounting evidence links it to rising violence and conflict (Hsiang et al., 2013; Burke et al., 2015; Mach et al., 2019). Africa sits at the centre of this risk: its food-producing ecosystems, coastlines, and fast-growing urban settlements are highly exposed to warming-driven stresses, while governance and fiscal buffers remain limited (Trisos et al., 2022). These climatic pressures intersect with a distinctive conflict landscape. In 2014, more than half of the world's documented violent events took place on the continent, even though it is home to only 16 percent of the global population (Cilliers, 2015). Conflicts in Africa often ignite as localised skirmishes and then cascade across districts and national borders. 1

◁ This paper was previously circulated under the title ''Conflicts in Networks''. We thank Robert Sauer, three anonymous referees, Eik Swee as well as conference and seminar participants at the Australasian Development Economics Workshop, Australian Conference of Economists, Deakin University and Monash University for their helpful comments. We also thank Shaun Astbury for excellent research assistance. Ashani Amarasinghe gratefully acknowledges support of the Australian Government through its Research Training Program Scholarship. Paul Raschky gratefully acknowledges financial support from the Australian Research Council (ARC Discovery Grant DP150100061). Yves Zenou gratefully acknowledges financial support from the Australian Research Council (ARC Discovery Grant DP200102547). Junjie Zhou gratefully acknowledges financial support from the Natural Science Foundation of China (NSFC Grant numbers 72450001, 72521003, and 72342032). This research was supported in part by the Monash eResearch Centre and eSolutions-Research Support Services through the use of the Monash Campus HPC Cluster.

ω Corresponding author.

E-mail addresses: ashani.amarasinghe@sydney.edu.au (A. Amarasinghe), paul.raschky@monash.edu (P.A. Raschky), yves.zenou@monash.edu (Y. Zenou), zhoujunjie@sem.tsinghua.edu.cn (J. Zhou).

## [https://doi.org/10.1016/j.euroecorev.2025.105194](https://doi.org/10.1016/j.euroecorev.2025.105194)

Received 10 October 2024; Received in revised form 29 October 2025; Accepted 31 October 2025

0014-2921/© 2025 The Authors. Published by Elsevier B.V. This is an open access article under the CC BY license 66     4 (6.   2002   24  /.       )

## A B S T R A C T

This paper studies how natural disasters spread conflicts within a network. We first construct a new panel data set that combines geo-referenced information about conflict events and natural disasters, for 5,944 districts in 53 African countries, over the period 1989-2020. Considering natural disasters as exogenous shocks that affect the combatants' activity in a locality, we find that natural disasters decrease conflict incidence in the affected locality, increase conflict incidence in neighbouring localities, and lead to an overall net increase in conflict incidence. The spatial dispersion of conflict varies by the level of local rent-seeking opportunities and the level of international, post-disaster aid. We then provide a simple theoretical framework that may explain this conflict dispersion pattern. Findings provide important implications for implementing local and aggregate level conflict mitigation policies.

<!-- image -->

<!-- image -->

A large empirical literature in economics has focused on droughts, emphasising their effects on agricultural incomes, food insecurity, and the opportunity costs of mobilisation (e.g. Miguel et al., 2004; Harari and La Ferrara, 2018; McGuirk and Nunn, 2025). However, recent assessments underscore that droughts are neither the only nor necessarily the most acute natural disasters facing African societies (GCA 2022). While droughts have affected more people in Africa overall in the longer term, during the last decade (2010-2020) more people across Africa have been impacted by floods alone compared to droughts (Lumbroso, 2020). Droughts largely affect North and Southern Africa. In contrast, floods and storms affect almost all regions of the continent, and increasingly strike areas that are both more densely populated and exhibit higher levels of economic activity. 2 The frequency and severity of these types of natural hazards are projected to rise in Africa under most warming scenarios (World Meteorological Organization, 2024).

Sudden-onset disasters -such as floods, storms, and earthquakes -differ fundamentally from slow-onset disasters like droughts in their nature, immediacy, and spatial footprint of destruction. While slow-onset disasters primarily affect agricultural output by gradually reducing crop yields and depleting water resources over extended periods, sudden-onset disasters typically devastate physical infrastructure, housing, and other durable assets within hours or days. These distinct destructive mechanisms are crucial because they shape both the immediate human and economic toll of disasters and the subsequent responses of affected populations. For instance, Deryugina et al. (2018) show that Hurricane Katrina -a sudden-onset disaster -triggered widespread displacement, sharp but temporary income losses, and large-scale geographic reshuffling of human capital, with recovery facilitated by substantial external aid. In contrast, Hornbeck (2012) finds that slow-onset disasters, such as the Dust Bowl, induced persistent economic decline through gradual environmental degradation, with adaptation occurring via long-term out-migration and land abandonment rather than recovery.

These contrasting dynamics have direct implications for the spatial distribution of conflict. Sudden-onset disasters can produce short-term destruction of contested resources, hinder the maneuverability of conflict actors, and promote conflict diffusion. Droughts, by contrast, may locally lower the opportunity cost of participating in violence, but their slower progression and wider spatial reach imply more diffuse and potentially delayed effects on conflict. Understanding these distinctions is central to explaining why different disaster types generate distinct spatial conflict dynamics -a key focus of this study -and, in turn, to informing the design of effective policy responses.

This paper provides a theoretical and empirical analysis of how such disasters reshape the geography of conflict in Africa. We analyse how a negative, exogenous shock to one district alters violence locally and how that effect spills over to neighbouring districts through the network that links combatants.

To examine both the direct and the spillover effects of natural disasters on conflict, we assemble a district-year panel that covers 5944 African ADM2 units (second-level administrative areas) from 1989 to 2020. The data set links geo-referenced conflict events-our outcome variable-to geo-referenced natural disasters-our treatment variable. 3 Next, we construct an altitude-adjusted inverse-geodesic distance matrix to measure connectivity between districts. Merging this spatial network with the panel allows us to trace how a disaster in one location alters conflict risk in neighbouring areas. Our identification rests on the quasi-random timing and location of disasters, which we treat as exogenous shocks to the local probability of conflict.

Our results reveal that the spatial dynamics of disaster-induced conflict differ markedly by disaster type. We find that suddenonset disasters, such as floods and storms, decrease conflict incidence within the directly affected district but generate systematic and positive spillovers to geographically connected areas. In contrast, droughts increase the likelihood of conflict within the affected district and produce additional, persistent spillovers into neighbouring regions.

The second part of the paper investigates the mechanisms underlying these spatial patterns. We construct district-level proxies for rent-seeking potential-economic activity measured by night-time lights, agro-climatic suitability for high-value crops, and the value of mineral deposits. Following Nunn and Qian (2014), we also track international emergency aid from the Office of Foreign Disaster Assistance (OFDA), which can ease liquidity and logistical constraints for both rebel groups and government forces. After a disaster, violence is particularly likely to spill over into neighbouring districts characterised by greater economic development, higher crop suitability, and the presence of mineral resources, consistent with combatants reallocating efforts towards still-lucrative targets. In contrast, large inflows of emergency aid dampen the outward diffusion of conflict but increase the likelihood that fighting persists within the disaster-affected area. Taken together, these results suggest that, relative to droughts, distinct mechanisms drive the spatial conflict dynamics following sudden-onset disasters, underscoring the need for more nuanced policy responses.

To explain these findings, we build a simple model in which several players contest rents in a set of interconnected ''battles.'' 4 Each player chooses how much effort to devote to each battle, and success probabilities follow the standard Tullock contest success function (CSF): greater effort raises the chance of winning and thus securing the prise. Because the general model yields nonlinear best-response functions, we study two tractable network structures, a star and a line, to derive clear comparative-statics results.

1 One example is the Boko Haram insurgency in Nigeria, which began as small skirmishes with security forces in 2009-mainly in Bauchi, Borno, Yobe, and Kano states (Thurston, 2018). By 2014 the insurgency had intensified and spread to Cameroon, Chad, Mali, and Niger (Dowd, 2015). A second example is the Lord's Resistance Army, which started in 1987 in northern Uganda and later spilled into Sudan, the Central African Republic, and the Democratic Republic of Congo, where it remains active.

2 Based on the disaster data used in this study (Section 2.2), 174 subnational areas were hit by major droughts compared to 1079 subnational areas who were affected by any other natural disaster type over the period 1989-2020. In addition, non-drought disasters also impact areas with more economic activity, as proxied by nighttime light (NTL) intensity. The average NTL intensity in flood affected areas is 3.23 compared to 0.11 in drought affect areas.

3 We rely on EM-DAT, which records a natural disaster when at least one of the following criteria is met: (i) ten or more deaths, (ii) one hundred or more people affected, (iii) a state of emergency, or (iv) a call for international assistance.

4 For surveys of network economics, see Jackson (2008) and Jackson et al. (2017).

The empirical data are available only at the district level, so we aggregate individual efforts accordingly: each district corresponds to one battle and its combatants. A negative shock to one district lowers battle intensity there but raises it in path-connected districts; the magnitude depends on the battle's position in the network and on combatant strength. The logic is intuitive: the central agent (the one engaged in two battles) reallocates effort across contests to maximise total pay-off, and the remaining agents respond optimally. This mechanism explains how a local shock propagates through the network. The same pattern emerges in the line network: a shock to the left-hand district affects the battle in the right-hand district, even though the two districts are not directly connected.

Using geo-referenced data on conflict and natural disasters at the district level helps identify patterns, but it also limits our ability to uncover the deeper mechanisms that motivate armed actors. Both the outcome and treatment variables are imperfect proxies that combine several distinct processes. As a result, we confront the same questions that challenge much of the literature. Natural disasters can raise armed groups' costs of manoeuvring-or even render an area inoperable-while simultaneously lowering the expected returns from controlling local resources. They may increase grievances or reduce opportunity costs for civilians, thereby encouraging recruitment into belligerent factions (Collier and Hoeffler, 2004). Disasters can also weaken state capacity to maintain order (Fearon and Laitin, 2003). In addition, refugees who flee to neighbouring districts may become more susceptible to recruitment by armed groups, creating another channel for conflict spillovers (Humphreys and Weinstein, 2008). It is therefore likely that the mechanisms behind our findings represent an intertwined mix of these explanations (Cederman and Vogt, 2017).

As stated above, our model only offers one possible mechanism; other forces are likely at work. 5 Because the data are aggregated at the district level, our empirical analysis remains agnostic about the micro-level channels that link natural disasters to conflict. Even so, the findings have clear policy relevance: local shocks propagate to neighbouring districts and can raise overall levels of violence, as illustrated by Boko Haram in Nigeria and the Lord's Resistance Army in Uganda.

Understanding the dynamics of conflict diffusion after natural disasters is particularly important for policymakers. To curb escalation, governments and international organisations often deploy troops to contain an initial outbreak, thereby raising the costs or lowering the benefits of fighting in the affected locality. Yet once these forces clear an area, violence frequently re-emerges elsewhere. Such interventions can therefore spread conflict to previously untouched districts and draw in new actors. Post-disaster aid presents a similar trade-off: while it dampens outward diffusion, it also increases the likelihood that hostilities persist within the stricken district. A more systematic understanding of these spatial interactions can help decision-makers design more effective strategies for managing localised violence in Africa.

Our study contributes to several strands of the literature. First, we draw attention to conflict displacement, an aspect that has received relatively little coverage in the economics of conflict. Most existing work focuses on the causes and diffusion of violence (e.g., Buhaug and Gleditsch, 2008; Rigterink, 2010; Novta, 2016; Ray and Esteban, 2017).

A large body of research employs national data within the grievance -opportunity-cost framework of Collier and Hoeffler (2004), which predicts a negative relationship between income shocks and the likelihood of battle (Miguel et al., 2004; Chassang and Miquel, 2009; Blattman and Miguel, 2010; Besley and Persson, 2011; Ciccone, 2011; Couttenier and Soubeyran, 2014). Some country-level studies extend the analysis to spillovers. Bosker and de Ree (2014) show that cross-border conflict diffusion helps explain clusters of violence, while Yesilyurt and Elhorst (2017) find that one country's military spending affects that of its spatial neighbours.

Much of this work takes the economic model of crime as a reference point (Corchón, 2007); accordingly, the crime literature has long recognised the importance of displacement (Freeman, 1999; Chalfin and McCrary, 2017). Our paper brings this insight explicitly into the study of armed conflict.

Our paper builds on a recent generation of studies that emphasise the localised nature of conflict. This literature combines theory and evidence to show how positive (e.g., Dube and Vargas, 2013; Berman and Couttenier, 2015; Fjelde, 2015; Berman et al., 2017; McGuirk and Burke, 2020) and negative (e.g., Hodler and Raschky, 2014b; Harari and La Ferrara, 2018; Berman et al., 2021; Cervellati and E. Esposito, 2022) economic shocks affect the incidence of violence. Although these papers focus on local effects, most also test whether shocks spill over into neighbouring areas.

Our study is closest to this latter strand. Harari and La Ferrara (2018) show that adverse weather during the growing season raises conflict, primarily through the opportunity-cost channel. Berman et al. (2017) exploit exogenous changes in world mineral prices and find that positive shocks to local mining wealth heighten conflict both locally and in adjacent districts. McGuirk and Burke (2020) examine global food-price spikes and document that, in food-producing areas, higher prices reduce ''factor conflict'' over land but increase ''output conflict'' over surplus; the authors argue that rising prices raise producers' opportunity cost of soldiering while eroding consumers' real wages. Cervellati and E. Esposito (2022) link malaria outbreaks to surges in civil violence.

We extend this literature by analysing natural disasters as negative shocks that reshape conflict dynamics across Africa. To our knowledge, this is the first study to estimate both the local and the spillover effects of disaster-induced shocks on armed conflict across the continent.

Second, a growing theoretical and empirical literature examines conflict through the lens of networks (Dell, 2015; König et al., 2017; Brangewitz et al., 2019; Eubank, 2019; Mueller and D. Rohner, 2022). We contribute to this body of work, and to the broader theoretical literature on conflict (for a survey, see Kovenock and Roberson, 2012), by incorporating network theory more explicitly (Goyal and Vigier, 2014; Jackson and Nei, 2015; Franke and Öztük, 2015; Hiller, 2017; König et al., 2017; Kovenock and Roberson, 2018; Bocher et al., 2020; Mueller and D. Rohner, 2022; Xu et al., 2022).

Our model departs from earlier studies in two ways. First, agents participate in multiple battles rather than a single contest. Second, we focus on how a negative shock in one location propagates through the conflict network. Although we present

5 For instance, a negative shock can prompt population movements. A natural disaster may generate a wave of refugees whose arrival heightens frictions and escalates violence in adjacent areas.

## A. Amarasinghe et al.

comparative-statics results for two specific network topologies, the underlying spillover mechanism should extend to more general structures.

Moreover, from an empirical perspective, we complement this literature by showing that exogenous events which decrease the likelihood of a conflict locally can increase the probability of a conflict in neighbouring localities connected via a spatial network. We thereby complement the existing work on conflict spillovers that exclusively focuses on spillover effects of factors that increase the likelihood of a conflict locally.

Third, we add to the predominantly empirical literature on natural disasters and conflict. Existing work measures the economic consequences of disasters at both the micro (Mottalebab et al., 2015) and macro levels (Deryugina and Hsiang, 2014; Hsiang et al., 2017; Hsiang and Jina, 2014). Other studies examine how climate shocks affect violence (Miguel et al., 2004; Hsiang et al., 2013; Hodler and Raschky, 2014b; Couttenier and Soubeyran, 2014; Mach et al., 2019). Most of this research focuses on temperature or precipitation shocks and relies on aggregated data-annual or growing-season observations at the country level. We advance the literature by introducing a geo-referenced, district-level data set that covers all types of natural disasters, allowing a more granular analysis of the mechanisms linking disasters to conflict.

The remainder of the paper is organised as follows. Section 2 describes the data and provides descriptive statistics. Sections Section 3 presents the baseline empirical framework, while Section 4 discusses diagnostics and robustness checks. We examine potential mechanisms in Section 5. Finally, Section 6 concludes. We provide additional descriptions of the data, robustness checks, and the theoretical model in the Online Appendix.

## 2. Data

We work at the second administrative level (ADM2, hereafter ''districts'') and assemble a panel of 5,944 districts from fifty-three African countries for 1989-2020. 6 The unit of observation is the district-year .

## 2.1. Conflict data

We obtain conflict events from the Uppsala Conflict Data Program's Georeferenced Event Dataset (GED; Croicu and Sundberg, 2017). UCDP defines an armed conflict as ''a contested incompatibility concerning government and/or territory in which the use of armed force between the military forces of two parties -of which at least one is the government of a state -results in at least twenty-five battle-related deaths in a calendar year.'' GED reports each violent event's date, actors, coordinates, and fatalities.

Using the reported latitude and longitude, we assign every event to an ADM2 district in ArcMap 10.5 and aggregate events to the district-year level. Our main indicator, conflict , equals one if at least one fatal event occurs in district 𝜔 during year 𝜀 and zero otherwise. On the basis of the actors involved, we also create binary indicators for the three subtypes of violence: ''state-based,'' ''non-state,'' and ''one-sided.'' Panel (a) of Figure A.2 in the online appendix maps the spatial distribution of events.

UCDP records only events that (i) belong to a dyad responsible for at least twenty-five battle deaths in a given year and (ii) themselves cause at least one fatality. Initial skirmishes or very low-intensity clashes, precisely those that have not yet spilled over, are therefore excluded. As a result, some conflicts enter the database only after they have escalated beyond the purely local stage; our baseline estimates thus pertain to conflicts that have already passed an initial escalation threshold and may understate true diffusion.

To check the sensitivity of our findings, we replicate the analysis with the Armed Conflict Location and Event Data (ACLED) set, which records non-fatal incidents, demonstrations, and lower-threshold violence. Although ACLED captures a broader spectrum of political disorder, its event-coding rules are less tightly aligned with our theoretical framework, which assumes clearly defined conflict parties that decide whether to engage in a given location. 7

## 2.2. Natural disasters

Our key treatment variable is the occurrence of a natural disaster, which we use as an exogenous negative shock to a district. Natural disasters differ from the economic shocks commonly examined in the conflict literature in several ways that shape both local and spillover effects. First, they are typically rapid-onset events that destroy built and transport infrastructure, depress agricultural production, and undermine household welfare far more abruptly than price fluctuations or cyclical slowdowns. Floods, earthquakes, and storms generate immediate physical damage, displace residents and combatants, and can redirect violence into neighbouring districts. By contrast, commodity-price shocks unfold more gradually and mainly alter economic incentives without comparable physical displacement.

Second, disasters can amplify pre-existing vulnerabilities related to resource scarcity and weak governance. Slow-onset droughts, for example, reduce agricultural output over time and can spark protracted resource conflicts as communities compete for dwindling supplies. Unlike trade disruptions or financial crises, such climate-related shocks simultaneously intensify grievances and lower

6 ADM2 boundaries are unavailable for Egypt and Libya, where only ADM1 units exist. The average district in our sample covers 39 km 2 and has a population of about 45,000.

7 See (Keck, 2012; Raleigh et al., 2023) for detailed comparisons of UCDP and ACLED. Keck reports that up to 29 percent of ACLED events may be incorrectly geolocated for certain African conflicts.

the opportunity cost of mobilisation, especially in agriculture-dependent regions. These characteristics -exogenous, localised, and destructive of both assets and livelihoods -distinguish natural disasters from the shocks most often studied in the existing literature.

We obtain disaster data from the Emergency Events Database (EM-DAT; Guha-Sapir et al., 2016), which records more than 22,000 mass disasters worldwide since 1900. An event enters EM-DAT when at least one of the following criteria is met: (i) ten or more deaths, (ii) one hundred or more people affected, (iii) a state of emergency declared, or (iv) a call for international assistance. For each disaster, the database reports location, type, date, deaths, people affected, estimated damage, and whether post-event aid from the Office of U.S. Foreign Disaster Assistance was received.

EM-DAT lists 4525 disasters in Africa for 1989-2020, of which 2229 are natural and the remainder technological (man-made). We retain only natural events, omitting biological disasters (epidemics and insect infestations) and keeping those classified as geophysical (e.g., earthquakes, volcanic activity), meteorological (e.g., extreme temperatures, storms), hydrological (e.g., floods, landslides), or climatological (e.g., wildfires). This yields 1534 natural disasters, none of which are ''extraterrestrial'' events, which EM-DAT also codes but did not record for Africa during our period. After filtering for events with valid subnational coordinates, our final data set contains 1326 district-level disasters. Table A.1 summarises the distribution by disaster type; floods are by far the most common.

The key challenge when conducting a district-level analysis using EM-DAT data is the unstructured nature of the subnational location information. 8 We overcome this challenge by manually geocoding each of these 1326 natural disasters. Natural disasters where the exact individual village or subnational district was identified were precisely geocoded, while those recorded as having occurred in larger geographic units were assigned to all districts within that geographic unit. For each geocoded natural disaster, we allocate a precision score, which assigns a value of 4 for precision at the district level (i.e., the highest level of precision), a value of 3 for precision at the provincial level, 2 at the state level, and 1 at the country level (the lowest level of precision). We restrict our analysis to natural disasters geocoded with a precision score of 3 or 4, which accounts for over 96% of the total number of the geocoded natural disaster locations. Panel (b) in Figure A.2 displays the distribution of natural disasters in Africa.

Our preferred indicator for natural disasters is a binary variable that assumes a value of 1 if a natural disaster occurred in district 𝜔 in a time period, and zero otherwise. We also generate two indicators on natural disaster subcategories, which we use in our robustness checks. First, following Gassebner et al. (2010) and Puzzello and Raschky (2014), we classify disasters that either ( 𝜔 ) kill at least 1000 people, or ( 𝜔𝜔 ) affect at least 100,000 people in total, or ( 𝜔𝜔𝜔 ) cause damages of at least one billion (real) dollars as large natural disasters, and all other disasters as small natural disasters. Next, following Skidmore and Toya (2002), we generate indicators of climatic and geologic disasters. 9

For the purpose of the baseline estimates in our study, we exclude droughts from the set of natural disasters for the followings reasons. First, the spatial extent of the drought-affected area is often not clearly defined, making it difficult to precisely assign the treatment. Second, droughts are slow onset disasters and their effects last over prolonged time periods, transcending the fine temporal resolution of our data. Third, droughts are potentially endogenous in the context of this analysis as the probability of occurrence can, partially, be the result of a conflict itself. Nevertheless, in a robustness check we present estimates including droughts; our results remain qualitatively and quantitatively similar.

The choice of the spatial unit of analysis, i.e. districts at the second subnational level, is determined by the available location information of natural disaster events in the raw data. As displayed in Figure A.1, the EM-DAT data set only contains location names of subnational units rather than precise coordinates of the affected areas. As such, we do not have the information to conduct a spatial join based on precise longitude/latitude coordinates which, together with geocoded data on conflict events, would enable us to conduct the study at a more granular grid cell level. Nevertheless, in Table B.10 we present two sets of tests that check the sensitivity of our results when accounting for differences in size of the geographic unit.

## 2.3. Other covariates

We draw on three additional data sets to investigate the mechanisms through which natural disasters influence conflict incidence.

Night-time lights. To proxy economic activity, we use satellite-based night-time luminosity . This measure tracks output at both national (Henderson and A. Storeygard, 2012) and subnational levels (Hodler and Raschky, 2014). We rely on the harmonised series of Li et al. (2020), which combines the original DMSP imagery (1992-2012) with VIIRS data (2013-2020) to create a consistent record for 1992-2020. After matching the raster to our district polygons, we compute annual average luminosity for each district; analyses using this variable therefore cover 1992-2020. We also construct time-invariant indicators based on the initial (1992) luminosity distribution. NoLight equals one for districts that recorded zero luminosity in 1992. Among the remainder, LowLight and HighLight flag districts below and above the median initial value, respectively.

Agricultural suitability. Districts are classified by agricultural potential using raster data from the Global Land Cover Characteristics Database, version 2.0. 10 For each district we calculate the share of land deemed agriculturally suitable. NoAgri identifies districts with no suitable land, while LowAgri and HighAgri separate the remainder at the median suitability share.

8 See Figure A.1 for a sample data extract.

9 Geologic disasters include volcanic eruptions, natural explosions, avalanches, landslides, and earthquakes. Climatic disasters include floods, cyclones, hurricanes, ice storms, snowstorms, tornadoes, typhoons, and storms.

[10 https://lta.cr.usgs.gov/glcc/globdoc2\_0](https://lta.cr.usgs.gov/glcc/globdoc2_0)

## A. Amarasinghe et al.

Mining wealth. Data on extractive activity come from the SNL Mining &amp; Metals database, which reports the coordinates and mineral composition of projects active during our study period. Following Amarasinghe et al. (2024), we compute district-level mining wealth as the average value of all recorded minerals, weighted by contemporaneous world prices. NoMine marks districts without any project; the median splits the remainder into LowMine and HighMine .

## 2.4. Connectivity

Following Amarasinghe et al. (2024), we build a spatial weighting matrix that captures geographic connectivity. We first identify the centroid of each district and compute the great-circle (geodesic) distance, 𝜗𝜔𝜛 , 𝜚𝜛 , between the centroids of districts 𝜔 and 𝜚 in country 𝜛 . We then incorporate terrain roughness using the altitude-variation index of Acemoglu et al. (2015), 𝜍𝜔𝜛 , 𝜚𝜛 , which measures changes in elevation along the straight line that connects the two centroids, based on GTOPO30 data. The resulting altitude-adjusted inverse distance is

<!-- formula-not-decoded -->

This metric assigns higher weights to pairs of districts that are both close together and separated by relatively flat terrain. Conversely, districts divided by mountainous topography or located farther apart receive lower weights. 11

For the baseline analysis, we truncate the matrix at a radius of 500 km: district 𝜔 is connected to district 𝜚 only if the centroid of 𝜚 lies within 500 km of 𝜔 's centroid. With this cut-off, only two districts -large ADM1 units in Libya and Mauritius, for which ADM2 boundaries are unavailable -have no neighbours. The average district has 518 neighbours, and the maximum is 1478 for three small districts in Algeria. Sensitivity checks using alternative cut-offs yield similar results (Table B.12), confirming that 500 km is a practical upper bound for capturing meaningful spillovers.

We also construct alternative connectivity matrices based on contiguity, major road networks, and shared pre-colonial ethnic homelands. Appendix Table B.13 reports spillover estimates derived from these networks.

Table A.2 provides descriptive statistics of our key variables. Approximately 4% of the district-year observations in the sample experience a conflict over the sample period, while 6% experience a natural disaster. About 45% of the district-year observations report their neighbouring districts as having experienced a natural disaster.

## 3. Empirical framework

We now present the empirical framework. Our goal is to estimate a model that captures (i) the direct effect of a natural disaster on conflict in district 𝜔 and (ii) the spillover effect of a disaster in neighbouring district 𝜚 on conflict in district 𝜔 . We assume that disasters in both locations are exogenous and that the dependent variable, 𝛻𝜕ℵℶℷ𝜔𝜛𝜀 , exhibits spatial autocorrelation. Accordingly, we employ a Spatial Durbin Model (SDM), which includes spatial lags of both the dependent variable and the explanatory variables:

<!-- formula-not-decoded -->

The variable ⊳⊲0𝜔 , 𝜀 is a binary indicator taking a value of 1 if a natural disaster occurred in district 𝜔 in year 𝜀 . As such, the coefficients ℸ 0 and ℸ 1 capture the direct effect of a natural disaster on battle probability in years 𝜀 and 𝜀 ε 1 , respectively. The variable 2⊳⊲0𝜔 , 𝜀 captures the 567𝜀𝜔7ℷ 56𝜔ℷℷ𝜕8𝜍9 effect of a natural disaster that occurred in a neighbouring district on battle probability in district 𝜔 . We have:

<!-- formula-not-decoded -->

<!-- formula-not-decoded -->

where the ''neighbourhood'' between districts is defined by the connectivity matrix 𝝎 = ( ,𝜔𝜚 ) , with ,𝜔𝜚 ϑ [0 , 1] when a link exists between districts 𝜔 and 𝜚 and ,𝜔𝜚 = 0 otherwise. As noted above, 𝝎 measures geographic connectivity via the altitude-adjusted inverse geodesic distance. The variable 2⊳⊲0𝜔 , 𝜀 is the binary spatial lag of the disaster indicator; it equals one if at least one neighbouring district experiences a disaster in year 𝜀 and zero otherwise. 12 The coefficients 1 0 and 1 1 therefore capture the spillover effects of a disaster in a neighbouring district in years 𝜀 and 𝜀 ε 1 , respectively. 13

11 As explained in Section 3, our results do not change if we use a connectivity matrix that just relies on simple geodesic distance.

12 𝝎 is row-normalised, so { 𝜚 ,𝜔𝜚 = 1 for every 𝜔 . 13 The altitude adjustment 𝜍 𝜔𝜛 , 𝜚𝜛 could be mechanically correlated with the probability of a disaster. This does not threaten identification because our spatialexposure variable 2⊳⊲0𝜔𝜛𝜀 is a binary indicator that equals one whenever any disaster strikes a district connected to ii within the 500-km band. Since 𝜍 𝜔𝜛 , 𝜚𝜛 &gt; 0 for all pairs, the adjustment never determines whether a link is counted (only its weight) so the magnitude of 𝜍 𝜔𝜛 , 𝜚𝜛 cannot influence the switch from 0 to 1. Re-estimating the baseline using a matrix based solely on geodesic distance (i.e., setting 𝜍 𝜔𝜛 , 𝜚𝜛 = 0 ) yields coefficients that are virtually identical to Table 1, column (3)).

Table 1 Direct and spillover effects of natural disasters on conflict.

|                               | (1) 𝛻𝜕ℵℶℷ𝜔𝜛𝜀 𝜔 , 𝜀           | (2) 𝛻𝜕ℵℶℷ𝜔𝜛𝜀 𝜔 , 𝜀           | (3) 𝛻𝜕ℵℶℷ𝜔𝜛𝜀 𝜔 , 𝜀                   | (4) 𝛻𝜕ℵℶℷ𝜔𝜛𝜀 𝜔 , 𝜀                |
|-------------------------------|------------------------------|------------------------------|--------------------------------------|-----------------------------------|
|                               | Disasters excluding droughts | Disasters excluding droughts | Disasters excluding droughts         | Droughts                          |
| ⊳⊲0 𝜔 , 𝜀                     | ε 0.0026 {0.0021} (0.0035)   | ε 0.0028 {0.0030} (0.0035)   | ε 0.0027 {0.0030} (0.0035)           | 0.0049 {0.0075} (0.0094)          |
| ⊳⊲0 𝜔 , 𝜀 ε 1                 | ε 0.0053** {0.0021} (0.0030) | ε 0.0056** {0.0028} (0.0030) | ε 0.0056** {0.0028} (0.0030)         | 0.0227** {0.0102} (0.0126)        |
| 2⊳⊲0 𝜔 , 𝜀                    |                              | 0.0055* {0.0033} (0.0035)    | 0.0057* {0.0033} (0.0035)            | 0.0116* {0.0070} (0.0093)         |
| 2⊳⊲0 𝜔 , 𝜀 ε 1                |                              | 0.0104*** {0.0033}           | 0.0105*** {0.0033}                   | 0.0234*** {0.0081}                |
| 2𝛻𝜕ℵℶℷ𝜔𝜛𝜀 𝜔 , 𝜀               |                              | (0.0037)                     | (0.0037) 0.0049** {0.0022}           | (0.0112) 0.0024 {0.0031} (0.0035) |
| 2𝛻𝜕ℵℶℷ𝜔𝜛𝜀 𝜔 , 𝜀 ε 1           |                              |                              | (0.0025) 0.0080*** {0.0023} (0.0025) | 0.0045 {0.0031} (0.0034) 107,325  |
| Observations Distance Cut-off | 184,264 NA                   | 184,264 500 km               | 184,264 500 km                       | 500 km                            |
| District FE                   | YES                          | YES                          | YES                                  | YES                               |
| Country ϖ Year FE             |                              |                              |                                      |                                   |
|                               | YES                          | YES                          | YES                                  | YES                               |

```yaml
# pdf-reading table artifact
table_index: 1
page: 7
cleaned_md: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_001.cleaned.md
csv: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_001.csv
tex: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_001.tex
agent_json: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_001.agent.json
crop: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_001.crop.png
verification_flags: []
```


𝛻𝜕ℵℶℷ𝜔𝜛𝜀 and ⊳⊲0 are binary variables indicating the presence ( = 1) or absence ( = 0) of a battle resulting in at least one death, and natural disaster event, respectively, in the given district in the given time period. 2⊳⊲0 ( 2𝛻𝜕ℵℶℷ𝜔𝜛𝜀 ) is a binary variable indicating the presence ( = 1) or absence ( = 0) of a natural disaster event (battle), in any one of the district's neighbours, within the given time period. Neighbourhood is based on the altitude-adjusted inverse distance matrix, truncated at 500 km. present Conley (1999) clustered standard errors, accounting for spatial correlation up to 500 km and temporal correlation up to 1 period, while () present country ϖ year clustered standard errors. ***p &lt; 0.01, **p &lt; 0.05, *p &lt; 0.1.

The spatial lag of the dependent variable, 2𝛻𝜕ℵℶℷ𝜔𝜛𝜀𝜔 , 𝜀 , absorbs autocorrelation in local violence. District fixed effects, 𝛚𝛆 𝜔 , control for time-invariant unobservables, whereas country-year fixed effects, 𝛚𝛆 𝜛𝜀 , net out time-varying national shocks. Because the residual &lt;𝜔 , 𝜀 is likely both spatially and temporally correlated, we report Conley (1999) standard errors that allow correlation within 500 km and across one period. 14 Eq. (1) is estimated by ordinary least squares with the fixed effects described above.

A causal interpretation of the parameters ℸ and 1 requires that natural disasters-both in district 𝜔 and in its neighbours-are asgood-as random conditional on the fixed effects. Disasters arise from exogenous geographic, climatic, and geological forces that are either time-invariant (e.g., topography, elevation) or time-varying (e.g., precipitation, wind speed, plate tectonics). Time-invariant confounders are captured by district effects, while country-year dummies absorb broader climatic patterns such as El Niño and La Niña. Note that these two sets of fixed effects not only capture confounding factors related to ⊳⊲0 but also 2⊳⊲0 . Section 4 further presents robustness checks, including tests for pre-trends and anticipation effects, that support these assumptions.

Table 1 reports the baseline estimates of both the direct and the spillover effects of natural disasters on conflict incidence. Column (1) presents the direct effect: a disaster lowers the probability of violence in the affected district, but the reduction materialises with a one-year lag. 15

Columns (2) and (3) incorporate spillovers, defining neighbourhoods with the altitude-adjusted inverse-distance matrix truncated at 500 km. Column (2) adds disasters in neighbouring districts but omits the neighbours' own conflicts. Our preferred specification, Column (3), includes both variables, isolating the portion of conflict diffusion attributable solely to exogenous disaster shocks. In both specifications a disaster in a neighbouring district in year 𝜀 ε 1 significantly increases the likelihood of conflict in district 𝜔 . 16 The estimates yield two key insights. First, while a disaster suppresses violence where it strikes, it simultaneously pushes conflict into neighbouring districts. Second, the magnitudes are economically meaningful: according to Column (3), a disaster lowers the probability of conflict in the struck district by roughly 0.5 percentage points but raises it in neighbouring districts by about 0.5 percentage points contemporaneously and 1 percentage point the following year. 17

14 Estimation is conducted in Stata 18 with the reg2hdfespatial command.

15 Appendix A.3 explores the monthly dynamics of this effect with an alternative set of fixed effects.

16 The definition of neighbouring districts in our main specification is agnostic of national borders. In Table B.14 in the appendix we present results where we explicitly account for national borders when defining neighbours. We split the baseline spillover treatment variable, 2⊳⊲0 , into disasters occurring in districts occurring in the same country in a different country from district 𝜔 (within the 500 km cut-off). The results show that the cross-border spillover effects are more pronounced that the within-country spillover effects. The direct, decreasing effect of disasters seems to be driven by state and onesided conflict events, while the spillover effects, both within and outside the country, are more pronounced for non-state conflict events.

Table 2

Direct, indirect, and total Effects.

|                | 𝛻𝜕ℵℶℷ𝜔𝜛𝜀 𝜔 , 𝜀   | 𝛻𝜕ℵℶℷ𝜔𝜛𝜀 𝜔 , 𝜀   | 𝛻𝜕ℵℶℷ𝜔𝜛𝜀 𝜔 , 𝜀   | 𝛻𝜕ℵℶℷ𝜔𝜛𝜀 𝜔 , 𝜀   | 𝛻𝜕ℵℶℷ𝜔𝜛𝜀 𝜔 , 𝜀   | 𝛻𝜕ℵℶℷ𝜔𝜛𝜀 𝜔 , 𝜀   | 𝛻𝜕ℵℶℷ𝜔𝜛𝜀 𝜔 , 𝜀   |
|----------------|------------------|------------------|------------------|------------------|------------------|------------------|------------------|
|                | Direct           | Direct           | Indirect         | Indirect         | Total            | Total            | Total            |
|                | Coeff.           | SE               | Coeff.           | SE               | Coeff.           |                  | SE               |
| ⊳⊲0 𝜔 , 𝜀      | ε 0.0026         | (0.0022)         |                  |                  |                  |                  |                  |
| ⊳⊲0 𝜔 , 𝜀 ε 1  | ε 0.0058***      | (0.0022)         |                  |                  |                  |                  |                  |
| 2⊳⊲0 𝜔 , 𝜀     |                  |                  | 0.0899**         | (0.0400)         |                  | 0.0943**         | (0.0417)         |
| 2⊳⊲0 𝜔 , 𝜀 ε 1 |                  |                  | 0.1788***        |                  | (0.0494)         | 0.1877***        | (0.0508)         |

```yaml
# pdf-reading table artifact
table_index: 2
page: 8
cleaned_md: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_002.cleaned.md
csv: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_002.csv
tex: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_002.tex
agent_json: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_002.agent.json
crop: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_002.crop.png
verification_flags: []
```


Decomposition of he spatial effect into direct, indirect and total effects. Number of Obs. 184,264. 𝛻𝜕ℵℶℷ𝜔𝜛𝜀𝜔 , 𝜀 is a binary variable indicating the presence ( = 1) or absence ( = 0) of a battle resulting in at least one death in district 𝜔 in year ℏ . ⊳⊲0𝜔 , 𝜀 and ⊳⊲0𝜔 , 𝜀 ε 1 are binary variables indicating the presence ( = 1) or absence ( = 0) of a natural disaster event in district 𝜔 in years ℏ and 𝜀 ε 1 , respectively. 2⊳⊲0𝜔 , 𝜀 is a binary variable indicating the presence ( = 1) or absence ( = 0) of a natural disaster event, in any one of district 𝜔 's neighbours in year ℏ . Neighbourhood is based on the altitude-adjusted inverse geodesic distance network. Disasters exclude droughts. The direct, indirect and total effects were calculated using the post-estimation command impact after the command spxtregress in Stata 19. ***p &lt; 0.01, **p &lt; 0.05, *p &lt; 0.1.

In Column (4), we use droughts as the treatment. 18 Unlike the direct effects of rapid-onset disasters (such as floods, storms, or earthquakes), which are generally negative within the affected district, the estimates for droughts indicate a positive and statistically significant direct effect on conflict incidence in the subsequent year. Specifically, experiencing a drought in year 𝜀 ε 1 increases the probability of conflict in the affected district by approximately 2.3 percentage points in year 𝜀 . Moreover, the spatial spillover effects are substantial: droughts in neighbouring districts increase conflict incidence both contemporaneously and with a lag. The magnitude of these spillover effects exceeds that of non-drought disasters, suggesting that droughts exert a more persistent and spatially diffuse influence on violence.

These contrasting spatial patterns are consistent with our theoretical argument regarding the underlying mechanisms. Suddenonset disasters such as floods tend to destroy contestable assets-crops, infrastructure, or strategic locations-thereby reducing the immediate incentives for armed groups to engage in conflict within the affected district. The decline in local conflict following such events, combined with increased violence in neighbouring areas, supports a displacement mechanism driven by resource loss. In contrast, droughts operate primarily through the opportunity cost channel. As shown by Harari and La Ferrara (2018), drought-induced agricultural shocks lower rural incomes and, consequently, the opportunity cost of participating in armed violence. This effect emerges with a temporal lag and extends beyond the affected area, consistent with local recruitment dynamics and the mobility of vulnerable populations. The persistence and spatial reach of the drought-conflict relationship highlight the importance of distinguishing among shock types when designing policy responses to disaster-induced conflict risks.

LeSage and Pace (2009) demonstrate that the point estimates from a spatial regression cannot, by themselves, quantify spillover effects. 19 Following LeSage and Pace (2009) and Debarsy et al. (2012), we compute the partial-derivative (marginal-effects) decomposition shown in Table 2. The results reveal a clear pattern: disasters reduce conflict in the district they strike (the direct effect) but increase conflict in connected districts (the indirect effect). These forces do not offset each other. Instead, the positive spillovers outweigh the local reduction, so the total effect of a disaster on the conflict network is positive. In other words, while violence abates where the disaster occurs, it spreads to neighbouring districts in sufficient measure to raise the overall incidence of conflict.

## 4. Diagnostic tests, alternative spatial econometric models, and robustness checks

## 4.1. Diagnostic tests

A central concern in difference-in-differences designs is the possibility of negative weights . 20 A TWFE coefficient is a weighted average of groupand period-specific average treatment effects (ATEs); if some weights are negative, the estimated coefficient can be negative even when all underlying ATEs are positive, and vice versa.

Most recent methodological work addresses this problem in staggered-adoption settings, in which units adopt the treatment once and remain treated (Borusyak et al., 2024; Callaway and Sant'Anna, 2021; Goodman-Bacon, 2021). Our context differs: treatment

17 A notable feature is that the direct negative effect becomes significant only after one year. One plausible explanation is conflict persistence: combatants rarely cease hostilities the very moment a disaster occurs. Consistent with this interpretation, the heterogeneity analysis in Table B.6 shows that earthquakes generate an immediate and much larger drop in conflict probability than other hazards, suggesting that their destructive impact incapacitates armed groups more quickly. We also examine this effect further in Section A.3, exploiting the fine temporal granularity of the natural disaster data.

18 We retain the same control group as in Columns (1)-(3) for cleaner interpretation of the estimates. Essentially, the comparison is between units that experienced a drought (treated units) and units that never experienced any other natural disaster (control units). We present estimates for other disaster types in Table B.6.

19 In our setting, a disaster in district 𝜔 has a direct effect on conflict within 𝜔 and an indirect effect on every other district through the connectivity network. The magnitude of those effects varies with a district's location, its links via geography and major roads, and the parameters ℸ , 1 , and 3 .

20 See Baker et al. (2021) for a comprehensive discussion.

-the occurrence of a natural disaster -lasts for only one period, and districts may be treated repeatedly. To our knowledge, no existing estimator directly tackles negative weights in such a repeated-treatment framework.

We follow De Chaisemartin and D'Haultfoeuille (2020) and compute the weights attached to each treatment. Figure A.3 plots their distribution for both direct and spillover treatments. All direct-treatment weights are positive (panel A), and only a negligible share of spillover weights is negative (panel B), suggesting that bias from negative weights is unlikely to be a major concern. In addition, in Table B.1 we implement the estimator proposed by De Chaisemartin and D'Haultfoeuille (2024). 21 Overall, the pattern in our baseline estimates is replicated using this method too, i.e. we observe a negative direct effect and a positive spillover effect of natural disasters on conflict. This pattern holds when considering the contemporaneous and lagged periods separately as well as when considering the average effect for both periods. In terms of magnitude, the baseline estimates are slightly more conservative, on average, than the coefficients reported in Table B.1.

In Figure A.4 we conduct an event-study analysis traces the direct and spillover effects of a disaster from three years before to three years after the event. Panel A shows that the local negative effect becomes significant one year after the disaster, while panel B documents positive spillovers that persist for up to three years. Crucially, neither panel exhibits pre-trends, lending support to the parallel-trends assumption. 22

In Tables A.3 and A.4 we examine the cross-sectional correlations for direct and spillover disaster occurrence indicators (i.e. ⊳⊲0 and 2⊳⊲0 ), and a set of time-invariant district-level geographic, climatic, and socio-economic control variables, disaggregated by disaster type. While some district-specific characteristics can predict the occurrence of natural disasters, a large part of the variation gets absorbed by the comprehensive set of fixed effects we include in all our estimates.

Finally, in Table A.5 we examine serial and spatial correlation in disasters. Neither own-district (column 1) nor neighbouringdistrict (column 2) disasters are serially correlated, although a modest contemporaneous spatial correlation emerges (column 3)-expected when a single event spans more than one district. Our main specification absorbs this by including both ⊳⊲0 and 2⊳⊲0 .

## 4.2. Alternative spatial econometric models

Our preference for the SDM relies on specific assumptions about the data-generating process. Because the true process is unknown, we gauge the sensitivity of our findings to alternative spatial specifications. A natural starting point is the general nesting spatial (GNS) model with common factors, described by Elhorst (2022, p. 264) as ''the most general spatial econometric model currently available.'' The GNS not only includes spatial lags of the key variables but also captures dynamics through the temporal lag of the dependent variable, 𝛻𝜕ℵℶℷ𝜔𝜛𝜀𝜔 , 𝜀 ε 1 . 23 This can also capture conflict persistence: violence in previous years may influence current violence. Adding this lag to Eq. (1) therefore produces a restricted form of the GNS. Column (1) of Table B.2 shows that the results remain largely unchanged. That said, introducing 𝛻𝜕ℵℶℷ𝜔𝜛𝜀𝜔 , 𝜀 ε 1 in a fixed-effects setting risks ''Nickell bias,'' and the GNS is often over-parameterised, which can inflate standard errors (Elhorst, 2014).

A simpler alternative is the spatial lag of X (SLX) model, which omits spatial autocorrelation in the dependent variable. Recent studies have used SLX specifications to analyse conflict spillovers from weather shocks (Eberle et al., 2020; McGuirk and Nunn, 2021), food-price shocks (McGuirk and Burke, 2020), and soil productivity (Berman et al., 2021). We estimate an SLX variant by dropping the spatial lag of the dependent variable from Eq. (1); results appear in column (2) of Table B.2. However, the SLX assumption of zero spatial dependence in conflict is difficult to defend here; if violated, the model suffers omitted-variable bias. For that reason, we retain the SDM -augmented with a range of robustness checks -as our preferred specification.

The spatial-econometric literature offers several estimators that address the endogeneity of the spatial lag in SDM settings, including maximum likelihood (Ord, 1975), quasi-maximum likelihood (Lee, 2004), instrumental variables (Anselin, 1988), GMM (Kelejian and Prucha, 1998, 1999, 2010; Kapoor and Kelejian, 2007), and Bayesian MCMC (LeSage, 1997). Yu et al. (2008) and Lee and Yu (2010b) propose bias-corrected estimators for dynamic spatial panels with two-way fixed effects. None of these methods, however, is currently implemented for binary outcomes with spatial weights. We therefore estimate a linear probability model with district and year fixed effects and report robustness checks that exclude the potentially endogenous spatial and temporal lags.

## 4.3. Robustness checks

In this section we present additional robustness checks. We first reconsider the definition of a disaster. The baseline excludes droughts for two reasons: droughts are spatially diffused, making precise localisation difficult, and they unfold over multiple years, complicating attribution to a single period. Table B.3 re-estimates the model with droughts included. The spillover effect becomes even larger and appears contemporaneously, while the sign of the direct effect remains unchanged.

21 Note that the corresponding Stata command didmultiplegtdyn does not allow for the simultaneous estimation of both direct and spillover effects. As a result, we estimate the direct and spillover effects as separate regressions.

22 Because pre-tests may have low power, we follow Roth (2022) to compute the smallest linear trend that would be detected with 90 per cent power. With eleven pre-periods, the critical slope is 0.00021; using a more conservative specification, it is 0.00043. Both thresholds are small enough to rule out economically meaningful pre-trends.

23 A full GNS would also contain spatially autocorrelated errors (Elhorst, 2022).

## A. Amarasinghe et al.

EM-DAT reporting improved markedly after 2000, raising the possibility of measurement error in the early years. Restricting the sample to 2000-2020 (Table B.4) leaves the spillover estimates intact. The direct effect stays negative but is estimated less precisely, consistent with the loss of observations.

Table B.5 investigates whether the conflict effects vary by disaster category. In each column we keep the same control group as in the baseline and redefine the treated group according to the relevant disaster type. Columns (1) and (2) split events into large and small disasters. 24 Although the direct coefficients are negative for both size classes, neither is statistically significant. Interestingly, the immediate positive spillover stems from small disasters, whereas the lagged positive spillover is driven by large disasters. Next, we contrast climatic with geologic events. 25 Both the negative direct effect and the positive spillovers are concentrated in the climatic category. Table B.6 drills down to individual hazards and shows that floods generate the strongest pattern. 26

Most disaster types reduce conflict where they strike and raise it in connected districts; droughts are the exception, increasing conflict risk in both the affected and neighbouring areas. This finding mirrors Harari and La Ferrara (2018), who document higher violence following droughts during the growing season. Table B.7 corroborates this result with the Standardised PrecipitationEvapotranspiration Index (SPEI). Column (1) reproduces the familiar positive direct effect of drought on conflict. When spatial spillovers are included (column (2)), the spillover term remains positive and significant, whereas the direct coefficient becomes imprecise. The difference likely reflects Harari and La Ferrara's practice of interacting SPEI with the local growing season, making their measure more tightly linked to agricultural stress.

Taken together, the evidence suggests a useful distinction. Disasters that are more likely to destroy physical -and especially public -infrastructure (e.g., floods, earthquakes, landslides) tend to lower conflict in the struck district but diffuse violence outward. By contrast, disasters that primarily harm agricultural output or human health (e.g., droughts) tend to raise conflict both locally and in adjacent districts.

We next consider alternative definitions of the outcome variable. UCDP classifies violence into three actor-based categoriesstate-based, non-state, and one-sided conflict. Table B.8 estimates the disaster effects for each category separately and shows that the baseline pattern is driven primarily by state-based and non-state battles.

To test the robustness of our findings, we replicate the analysis with the Armed Conflict Location &amp; Event Data set (ACLED). Because ACLED begins only in 1997, the number of observed disasters -and thus treatment events -falls sharply. Column (1) of Table B.9 reports estimates using an ACLED-based outcome that equals one if at least one violent event of any ACLED type occurs in a district-year. Column (2) re-estimates our preferred UCDP specification on the shorter 1997-2020 sample. Column (3) pools UCDP and ACLED events: the dependent variable equals one if either source records a violent event in the district-year. Across all three panels, the spatial spillover effects mirror the baseline. For the estimates using ACLED data, we even find spillover effects occurring in the concurrent year (columns (1) and (3). In contrast, we do not observe systematic, direct effects of disasters on ACLED events. While the sign is again negative, the size of the coefficient estimates is smaller compared to UDCP events and the estimates are not statistically significant. The large reduction in the number of observations is one reason; another is that the disaster-driven dispersion mechanism may apply more strongly to UCDP-type conflicts, which involve clearly defined actors, theatres, and fatality thresholds.

ADM2 districts across Africa vary in size and several recent studies of subnational conflict in Africa use grid cells rather than ADM2 units as the unit of analysis (Berman et al., 2017; Harari and La Ferrara, 2018). Grid cells offer advantages-uniform size and stable boundaries-but they require precise geolocation for every variable so that events can be assigned to the correct cell. While exact coordinates are available for our outcome variable (conflict), they are often missing for natural disasters. 27 EM-DAT records disaster locations by the names of subnational units (villages, districts, provinces). Converting those names to grid cells introduces measurement error, which can attenuate coefficients. 28

In Table B.10 we present the results of two sets of tests to check the sensitivity of our results when accounting for differences in size of the geographic unit. First, we replicate our analysis on a sub-sample of districts with an area of 55 km 2 and below. 29 The results in columns (1) and (2) show that the pattern of the main results are robust. Second, we accessed an alternative georeferenced dataset on flood disasters from the Dartmouth Flood Observatory (DFO, Brakenridge, 2025). We combine the geographic centres of flood events from that dataset with grid cell polygons and re-estimate our main specification (columns (3) and (4)) Again we find a negative direct effect of floods on conflict, although it is not precisely estimated, and positive and statistically significant, conflict spillovers to neighbouring regions. 30

24 Following Gassebner et al. (2010) and Puzzello and Raschky (2014), we classify an event as large if it (i) causes at least 1000 deaths, (ii) affects at least 100,000 people, or (iii) inflicts damages of at least one billion real U.S. dollars; all other events are deemed small.

25 Geologic disasters include volcanic eruptions, natural explosions, avalanches, landslides, and earthquakes; climatic disasters comprise floods, cyclones, hurricanes, ice storms, snowstorms, tornadoes, typhoons, and storms (Skidmore and Toya, 2002).

26 Floods account for roughly 67 per cent of the disasters in our sample; see Table A.1 for details.

27 Harari and La Ferrara (2018), for example, rely on the geo-referenced SPEI index to measure drought.

28 Figure A.1 in the appendix illustrates this problem.

29 This size cut-off is similar to the size of the PRIO grid cells (at the equator) that are commonly used and excludes very large districts.

30 DFO's flood data does not offer any advantage over our manually-coded EM-DAT data. Its' point data mark only arbitrary geographic centres of a flood event, not the flood's footprint. Overlaying them on grids implies that only single cell will be treated and wrongly assigning neighbouring, affected cells to the control group. The accompanying rectangular ''affected-area'' polygons are,to a large extent, not remote-sensing outputs but are based on media reports listing towns/provinces. More concerningly, some of these event polygons are unrealistically large, spanning over entire (or even multiple) countries.

Although our main focus is conflict incidence, we also follow common practice in the literature (Harari and La Ferrara, 2018) by examining battle onset and termination. Table B.11 defines two binary indicators-one for the first year of a battle in a cell (onset) and one for the last year (termination). We find no evidence that natural disasters significantly affect either onset or termination.

We test the sensitivity of our results to different distance cut-offs and connectivity networks. Table B.12 varies the radius that defines the geographic network, while Table B.13 replaces the inverse-distance matrix with alternative links-contiguity (col. 1), shared pre-colonial ethnicity (col. 2), and primary/secondary roads (col. 3). 31 The direct, negative effect of a disaster is statistically significant in every specification. Contiguity and ethnic links show no significant diffusion of post-disaster conflict, whereas roads yield positive spillovers consistent with the baseline. 32 The insignificant findings for contiguity and ethnic homelands is not surprising. EM-DAT events usually strike clusters of adjacent districts, so a contiguity or ethnic-homeland matrix seldom isolates a neighbour that is exposed to a disaster while the focal district is not. Because there are so few of districts that are connected but not untreated themselves, the precision of the estimated 1 is rather low. In Table B.14, we explore connectivity within and outside countries.

Our final robustness exercise asks whether the conflict spillovers are driven by economic spillovers induced by disasters. Because official, district-level GDP data are unavailable, we proxy economic activity with night-time lights, following Henderson and A. Storeygard (2012) and Hodler and Raschky (2014). We use the harmonised DMSP-VIIRS series of Li et al. (2020), aggregated to districts for 1992-2020. In column (1) of Table B.15, we replace conflict with annual district-level night-time luminosity, &gt;𝜔⋆≨𝜀𝜔 , 𝜀 , as the dependent variable in Eq. (1) and find no statistically significant effect of disasters on neighbouring districts' economic activity. Column (2) keeps 𝛻𝜕ℵℶℷ𝜔𝜛𝜀𝜔 , 𝜀 as the outcome but adds night-time lights for both districts 𝜔 and 𝜚 as controls; the disaster coefficients are virtually unchanged, indicating that the conflict spillovers we document are not mediated by economic spillovers.

## 5. Mechanisms of disaster-driven conflict diffusion

The relationship between natural disasters and spatial conflict dynamics is complex, driven by several overlapping mechanisms. The literature points to a variety of channels through which disasters may influence violence, including economic shocks, population displacement, and temporary losses of state capacity. Yet the aggregate nature of our data -and the absence of finer-grained information -limits our ability to test these channels directly. Any formal interpretation of the results must therefore remain cautious.

To maintain analytical tractability, we develop a theoretical framework that casts combatants as the central decision-makers. By narrowing the focus to this group, we can examine a single, tractable channel through which natural disasters redistribute conflict across space. Although the model is deliberately stylised, it offers a coherent first pass at how disasters may alter combatants' strategic behaviour-dampening violence where the shock occurs while pushing it into neighbouring districts.

In the model (Section C in the Online Appendix), several players compete in separate battles for contestable rents. These battles are linked by a network, and each player chooses how much effort to devote to each engagement. Victory follows a standard Tullock contest success function: greater effort raises the probability of winning. Because the best-response functions are nonlinear, we analyse a simple star network with two battles and three players, one of whom participates in both contests. A negative shock in one district lowers effort there but raises it in the connected district; the magnitude of each response depends on network position and player strength. The central player, who fights in both battles, reallocates effort across contests to maximise total pay-off, and the two peripheral players adjust optimally to this shift.

Following a negative shock in a locality, the resulting decrease in the benefits -and increase in the costs -of fighting produces heterogeneous effects across both time and space. In the short run, a disaster reduces contestable rents and raises the costs of manoeuvring and of accessing financial or military resources, temporarily incapacitating rebels. This cost increase is likely to outweigh any residual benefits, generating the negative direct effect we observe in the struck district. Over a longer horizon, however, rebels expand their strategic calculus, shifting violence to well-connected neighbouring districts with higher prospective rents, where the expected pay-off exceeds that in the disaster-hit area.

Post-disaster emergency aid introduces a countervailing force. Relief programmes ease resource shortages and inject new, potentially lootable assets. By restoring local stakes and lowering operational costs, aid enables combatants to continue fighting in the affected district and reduces their incentive to relocate violence.

This section investigates the mechanisms behind these patterns. First, we examine how post-disaster conflict dispersion varies with local resource endowments, using geo-referenced measures of economic activity and natural-resource wealth. Second, we analyse how international emergency aid shapes the spatial diffusion of conflict after a disaster.

## 5.1. Conflict spillovers based on district-specific characteristics

We now investigate how the spatial dispersion of conflict in the aftermath of disasters varies by the expected returns from fighting in a particular locality. As described in Section 2.3, each district is classified, on the basis of pre-disaster averages, into no , low , or high categories for (i) night-time luminosity, (ii) agricultural suitability, and (iii) mining activity. We treat these time-invariant features as proxies for the local ''prise'' that combatants might seize once a neighbouring shock occurs.

31 Road data (2016) come from OpenStreetMap; pre-colonial ethnic homelands from Murdock (1959).

32 Unfortunately, the lack of time-varying road data prevents a deeper exploration.

To capture this, we define an interaction term 2⊳⊲0𝜔 , 𝜀 ϖ 𝛓𝛝 , where 𝛓𝛝 is a vector of time-invariant characteristic of district 𝜔 , where district 𝜔 is the recipient of conflict spillovers following the natural disaster shock experienced by its neighbour, district 𝜚 . This interaction term would assume a value of 1 if { . 𝜚 =1 ,𝜔𝜚 ⊳⊲0𝜚𝜀 &gt; 0 and 𝐴𝜔 = 1. It would assume a value of 0 if { . 𝜚 =1 ,𝜔𝜚 ⊳⊲0𝜚𝜀 = 0 or 𝐴𝜔 = 0 or both.

We combine these interaction terms within the following specification, to explore the mechanisms underlying the spatial spillovers of conflict.

<!-- formula-not-decoded -->

All variables remain the same as per Equation (1), with the only difference being the addition of the interaction terms, as discussed above. Consistent with baseline estimates, the ''neighbourhood'' is defined in terms of the inverse geographic distance. The error term 4 𝜔 , 𝜀 is assumed to be spatially and temporally correlated and as such we present Conley (1999) clustered standard errors accounting for spatial correlation up to 500 km and temporal correlation up to 1 period.

In Fig. 1, panels (a)-(c) illustrate disaster-induced conflict diffusion through night-time lights, agricultural activity, and mining activity, respectively. Dark-blue estimates capture the direct effect of a disaster in district 𝜔 ( ⊳⊲0 ), conditional on district characteristics 𝛓 𝜔 ; light-blue estimates show the spillover effect of disasters in neighbouring districts ( 2⊳⊲0 ) conditional on the same characteristics.

Panel (a) shows that disasters reduce violent conflict mainly in districts with low yet positive nighttime-light intensity areas with some economic activity but neither the poorest regions nor urban hubs. The corresponding conflict spillovers likewise concentrates in low-light districts. This near-mirror pattern implies that combatants disengage from moderately lucrative districts and relocate to neighbouring districts offering similar rent-seeking opportunities. Spillover estimates are positive but insignificant in high-light districts, perhaps because such areas enjoy stronger government protection and are less attractive to small rebel units.

These results are in line with the propositions in our theoretical framework in Section C. In our star-network set-up a disaster lowers the local prise; the central player therefore reallocates effort away from battle towards the adjacent battle, and peripheral opponents respond in kind, generating a mirror-image increase in neighbouring districts (Proposition 2). Urban or more developed districts face stronger state capacity, which raises contest costs and dampens both the direct and the displaced fighting, whereas zero-light districts offer little rent to compete for, leaving both coefficients close to zero.

Panel (b) reveals a similar pattern for agricultural suitability: disasters suppress fighting in districts with moderate or high suitability and, after a brief lag, displace violence into neighbouring districts with comparable suitability. This echoes the comparative-statics result that higher (post-shock) relative prizes in connected nodes draw in relocated effort when the original battlefield becomes less profitable.

Panel (c) reports analogous results for mining activity. While the direct effect of disaster decreasing violence in mining districts is less pronounced, we again find that disaster lead to increases in fighting activity in neighbouring districts with some or even high mining activity. For mining districts the direct negative effect is muted, indicating that combatants are reluctant to leave areas with extractive rents even after a shock. In cases where displacement occurs, however, conflicts preferentially jump into other mining districts, where similar rents can still be appropriated, in line with the model's prediction that effort is re-directed towards the next-best battle with comparable prize value.

Taken together, the three mechanisms support the idea that disaster-related conflict dispersion is driven, at least in part, by the presence of lootable resources and rent-seeking opportunities in a locality. By damaging physical and natural assets, disasters lower the payoff to fighting in the affected locality, prompting combatants to shift operations to adjacent districts that offer comparable prizes.

## 5.2. The role of foreign aid

The EM-DAT disaster database records whether an event received assistance from the Office of U.S. Foreign Disaster Assistance (OFDA). To examine whether the receipt of foreign assistance affects the dynamics of conflict spillovers, we convert this information into a binary aid indicator and re-estimate the model to test for heterogeneity. In doing so, we use an econometric specification similar to that of Eq. (2). The distinction, however, is that within these estimates 𝛓𝛝 is replaced by a binary indicator on whether, following the natural disaster, the neighbouring district received OFDA or not.

Fig. 2 shows that the allocation of international emergency aid leads to reversal of the baseline conflict dispersion pattern. 33 In the baseline, a disaster lowers conflict in the struck district; with OFDA aid, conflict in that district rises significantly. Conversely, disasters without aid raise violence in neighbouring districts, whereas disasters followed by aid reduce it.

In the star-network contest of Section C an exogenous shock affects conflict through two channels: it destroys pre-existing rents in the epicentre but may simultaneously attract new, aid-related resources. Our comparative statics (Proposition 3) show that if the post-shock net prize in a district rises relative to surrounding districts, equilibrium effort is re-directed into the affected district, reducing the incentive to fight next door.

33 Corresponding estimates, in tabular form, are in Table B.17.

<!-- image -->

(c)

Heterogeneity by

level of

mining wealth

Fig. 1. Heterogeneous effects of conflict diffusion

Note: Dots show the estimated coefficients on ⊳⊲0𝜔 , 𝜀 ϖ 𝛓𝛝 (in dark blue) and 2⊳⊲0𝜔 , 𝜀 ϖ 𝛓𝛝 (in light blue) using Eq. (2). 𝛓𝛝 and 𝛓𝛁 are time-invariant binary indicators for nighttime light, mining wealth and agricultural suitability in district 𝜔 . The ''no-activity'' category is the reference group. See Section 2.3 for variable definitions. Estimates correspond to Columns (2), (4) and (6) of Table B.16. Neighbourhood is defined based on the altitude-adjusted inverse geodesic distance matrix truncated at 500 km. Standard errors are based on Conley (1999) clustering, with 500 km spatial and one-period temporal correlation.

Fig. 2. Effects by OFDA receipt status

<!-- image -->

Notes: ⊳⊲0 is a binary variable indicating the presence ( = 1) or absence ( = 0) of a natural disaster event, in the given district in the given time period. 2⊳⊲0 is a binary variable indicating the presence ( = 1) or absence ( = 0) of a natural disaster event, in any one of the district's neighbours. Disasters exclude droughts. 𝐷𝜔𝜗 is a binary indicator that identifies whether or not the natural disaster, whether in district 𝜔 or in the neighbouring districts, received foreign aid from the OFDA. Dots show the estimated coefficients while horizontal lines show the 90% confidence intervals based on Conley (1999) clustered standard errors, accounting for spatial correlation up to 500 km and temporal correlation up to 1 period. Neighbourhood is defined as per the altitude-adjusted inverse geodesic distance matrix truncated at 500 km. Estimates include district and country ϖ year fixed effects.

Emergency assistance therefore flips the spatial gradiant of prizes created by the disaster, transforming the outward displacement of violence into an inward pull. The empirical coefficients in Fig. 2 map onto this prediction: aid restores (and even augments) the contestable surplus in the treated district, so combatants concentrate their effort there and abandon neighbouring battlefields.

Our findings reinforce the core mechanism of the model. Armed actors strategically reallocate effort towards the district with the highest relative post-shock prize and caution that well-intended relief can inadvertently stoke violence exactly where it is delivered. These results echo Nunn and Qian's (2014) conclusion that foreign aid can fuel violence by raising the returns to fighting or by supplying rebels with resources. Aid appears to concentrate armed activity in the recipient district, leaving less incentive or capacity for rebels to expand into surrounding areas, which helps explain the decline in neighbouring conflict when assistance is present.

## 6. Conclusion

This paper shows that natural disasters reshape the spatial patterns of violent conflict in Africa. Using a district-year panel for 5,944 ADM2 units across fifty-three countries from 1989 to 2020, we find that a disaster lowers the probability of conflict in the stricken district but raises it in neighbouring districts that are connected through a geographic network. On net, disaster shocks increase the spatial system's overall likelihood of violence. Importantly, we show -both empirically and theoretically -that the spatial dynamics of conflict differ markedly between sudden-onset disasters and slow-onset disasters such as droughts. Their effects vary in nature, timing, and spatial extent, implying that each type of disaster warrants distinct analysis and tailored policy responses.

We highlight the roles of local resource wealth and international emergency aid in shaping the spatial dispersion of post-disaster conflict. First, conflict spillovers following disasters are larger when neighbouring districts exhibit higher agricultural potential, greater mining wealth, or higher levels of economic development. This pattern is consistent with the notion that combatants reallocate their efforts towards areas offering more lootable resources and rent-seeking opportunities.

Second, emergency aid reverses the baseline pattern. When a disaster triggers assistance from the Office of U.S. Foreign Disaster Assistance, conflict increases in the disaster struck district but declines in neighbouring districts. Aid raises local stakes by injecting new, lootable resources and reduces the incentive to expand operations outward. This finding echoes Nunn and Qian's (2014) evidence that food aid can concentrate rather than diffuse violence.

A simple network model rationalises these results. Players allocate effort across multiple contests linked by a network. A negative shock reduces the prize in one district; the central combatant shifts effort to other contests, peripheral actors respond, and conflict migrates along the network.

This novel perspective on how conflict spreads after a disaster also provides some insights for policy-makers and international organisations. Because disasters displace rather than eliminate violence, security and peace-keeping forces should be positioned not only in high-risk districts but also in adjacent, economically attractive areas where conflict is likely to resurface. Emergency relief must be paired with transparent distribution, local monitoring, and, where feasible, cash-for-work schemes that limit the stock of lootable goods. Without such safeguards, aid can intensify fighting at the epicentre. Disaster-response protocols should incorporate network maps of district connectivity (roads, trade flows, ethnic links) to forecast where violence is most likely to spread and to allocate resources accordingly.

Taken together, our findings suggest that disaster management and conflict mitigation cannot be designed in isolation. Relief that stabilises one district may inadvertently ignite violence next door unless policymakers account for the underlying network of contests that links localities across space.

## Appendix A. Supplementary data

Supplementary material related to this article can be found online at https://doi.org/10.1016/j.euroecorev.2025.105194.

## Data availability

Data will be made available on request

[Uppsala Conflict Data Program's Georeferenced Event Dataset (Original data) (dropbox)](https://www.dropbox.com/scl/fo/memn355758tszphz3j5jm/AKU5ynIEjSgGFNy5IAFf-Q4?rlkey=uilgo814fzwb1u8vyrbyqxmdz&dl=0)

## References

[Acemoglu, D., Garcia-Gimeno, C., Robinson, J.A., 2015. State capacity and economic development: A network approach. Am. Econ. Rev. 105 (8), 2364-2409.](http://refhub.elsevier.com/S0014-2921(25)00244-2/sb1)

[Amarasinghe, A., Hodler, R., Raschky, P.A., Zenou, Y., 2024. Key players in economic development. J. Econ. Behav. Organ. 223, 40-56.](http://refhub.elsevier.com/S0014-2921(25)00244-2/sb2)

[Anselin, L., 1988. Spatial Econometrics: Methods and Models. Kluwer, Dordrecht.](http://refhub.elsevier.com/S0014-2921(25)00244-2/sb3)

[Baker, A.C., Larcker, D.F., Wang, C. CY, 2021. How much should we trust staggered difference-in-differences estimates? J. Financ. Econ. 144 (2), 370-395.](http://refhub.elsevier.com/S0014-2921(25)00244-2/sb4)

[Berman, N., Couttenier, M., 2015. External shocks, internal shots: The geography of civil conflicts. Rev. Econ. Stat. 97 (4), 758-776.](http://refhub.elsevier.com/S0014-2921(25)00244-2/sb5)

[Berman, N., Couttenier, M., Rohner, D., Thoenig, M., 2017. This mine is mine! how minerals fuel conflicts in africa. Am. Econ. Rev. 107 (6), 1564-1610.](http://refhub.elsevier.com/S0014-2921(25)00244-2/sb6)

[Berman,](http://refhub.elsevier.com/S0014-2921(25)00244-2/sb7)

[N.,](http://refhub.elsevier.com/S0014-2921(25)00244-2/sb7)

[Couttenier,](http://refhub.elsevier.com/S0014-2921(25)00244-2/sb7)

[M.,](http://refhub.elsevier.com/S0014-2921(25)00244-2/sb7)

[Soubeyran,](http://refhub.elsevier.com/S0014-2921(25)00244-2/sb7)

[R.,](http://refhub.elsevier.com/S0014-2921(25)00244-2/sb7)

[2021.](http://refhub.elsevier.com/S0014-2921(25)00244-2/sb7)

[Fertile ground](http://refhub.elsevier.com/S0014-2921(25)00244-2/sb7)

[for conflict.](http://refhub.elsevier.com/S0014-2921(25)00244-2/sb7)

[J.](http://refhub.elsevier.com/S0014-2921(25)00244-2/sb7)

[Eur.](http://refhub.elsevier.com/S0014-2921(25)00244-2/sb7)

[Econ.](http://refhub.elsevier.com/S0014-2921(25)00244-2/sb7)

[Assoc.](http://refhub.elsevier.com/S0014-2921(25)00244-2/sb7)

[Besley, T.J., Persson, T., 2011. The logic of political violence. Q. J. Econ. 126 (3), 1411-1446.](http://refhub.elsevier.com/S0014-2921(25)00244-2/sb8)

[Blattman, C., Miguel, E., 2010. Civil war. J. Econ. Lit. 48 (1), 3-57.](http://refhub.elsevier.com/S0014-2921(25)00244-2/sb9)

[Bocher, O., Faure, M., Long, Y., Zenou, Y., 2020. Perceived competition in networks. CEPR Discussion Paper. 15582.](http://refhub.elsevier.com/S0014-2921(25)00244-2/sb10)

[Borusyak, K., Jaravel, X., Spiess, J., 2024. Revisiting event study designs: Robust and efficient estimation. Rev. Econ. Stud. 91 (6), 3253-3285.](http://refhub.elsevier.com/S0014-2921(25)00244-2/sb11)

[Bosker, M., de Ree, J., 2014. Ethnicity and the spread of civil war. J. Dev. Econ. 108 (206).](http://refhub.elsevier.com/S0014-2921(25)00244-2/sb12)

[19](http://refhub.elsevier.com/S0014-2921(25)00244-2/sb7)

[(1),](http://refhub.elsevier.com/S0014-2921(25)00244-2/sb7)

[82-127.](http://refhub.elsevier.com/S0014-2921(25)00244-2/sb7)

Brakenridge, G R, 2025. Global Active Archive of Large Flood Events. DFO -Flood Observatory. University of Colorado, USA, http://floodobservatory.colorado. edu/Archives/. (Accessed 2025). Brangewitz, S., Djawadi, B.M., Endres, A., Hoyer, B., 2019. Network formation and disruption -an experiment. Are efficient networks too complex? J. Econ. Behav. Organ. 157, 708-734. Buhaug, H., Gleditsch, K., 2008. Contagion or confusion? Why conflicts cluster in space. Int. Stud. Q. 52 (2), 215-233. Burke, M., Hsiang, S.M., Miguel, E., 2015. Climate and conflict. Annu. Rev. Econ. 7, 577-617. Callaway, B., Sant'Anna, P., 2021. Difference-in-differences with multiple time periods. J. Econometrics 225 (2), 200-230. Cederman, L-E., Vogt, M., 2017. Dynamics and logics of civil war. J. Confl. Resolut. 61 (9), 1992-2016. Cervellati, M., E. Esposito, U., 2022. Epidemic shocks and civil violence: Evidence from malaria outbreaks in africa. Sunde Rev. Econ. Stat. 104 (4), 780-796. Chalfin, A.J., McCrary, 2017. Criminal deterrence: A review of the literature. J. Econ. Lit. 55 (1), 5-48. Chassang, S., Miquel, G. Padrói, 2009. Economic shocks and civil war. Q. J. Political Sci. 4 (3), 211-228. Ciccone, A., 2011. Economic shocks and civil conflict: A comment. Am. Econ. J.: Appl. Econ. 3 (4), 215-227. Cilliers, J., 2015. Future (im)perfect? Mapping conflict, violence and extremism in africa. ISS paper. 287. Collier, P., Hoeffler, A., 2004. Greed and grievance in civil war. In: Oxford Economic Papers. vol. 56, pp. 563-595. Conley, T.G., 1999. GMM estimation with cross sectional dependence. J. Econometrics 92 (1), 1-45. Corchón, L.C., 2007. The theory of contests: A survey. Rev. Econ. Des. 11, 69-100. Couttenier, M., Soubeyran, R., 2014. Drought and civil war in sub-saharan africa. Econ. J. 124 (575), 201-244. Croicu, M., Sundberg, R., 2017. UCDP GED codebook version 17.1. In: Department of Peace and Battle Research. Uppsala University.. De Chaisemartin, C., D'Haultfoeuille, X., 2020. Two-way fixed effects estimators with heterogeneous treatment effects. Am. Econ. Rev. 110, 2964-2996. De Chaisemartin, C., D'Haultfoeuille, X., 2024. Difference-in-differences estimators of intertemporal treatment effects. Rev. Econ. Stat. 1-45. Debarsy, N., Ertur, C., LeSage, J., 2012. Interpreting dynamic space-time panel data models. Stat. Methodol. 9, 158-171. Dell, M., 2015. Trafficking networks and the mexican drug war. Am. Econ. Rev. 105 (6), 1738-1779. Deryugina, T., Hsiang, S.M., 2014. Does the environment still matter? Daily temperature and income in the United States. NBER Working Paper 20750. Deryugina, T., Kawano, L., Levitt, Steven, 2018. The economic impact of hurricane katrina on its victims: Evidence from individual tax returns. Am. Econ. J.: Appl. Econ. 10, 202-233. Dowd, C., 2015. Grievances, governance and islamist violence in sub-saharan africa. J. Mod. Afr. Stud. 53 (4), 505-531. Dube, O., Vargas, J.F., 2013. Commodity price shocks and civil conflict: Evidence from Colombia. Rev. Econ. Stud. 80 (4), 1384-1421. Eberle, U., Rohner, D., Thoening, M., 2020. Heat and hate, climate security and farmer-herder conflicts in africa. ESOC Working Paper 22. Elhorst, J.P., 2014. Spatial Econometrics: From Cross-Sectional Data To Spatial Panels. Springer, Heidelberg. Elhorst, J.P., 2022. The dynamic general nesting spatial econometric model for spatial panels with common factors: Further raising the bar. Rev. Reg. Res. 42, 249-267. Eubank, N., 2019. Social networks and the political salience of ethnicity. Q. J. Political Sci. 14 (1), 1-39. Fearon, J., Laitin, D., 2003. Ethnicity, insurgency, and civil war. Am. Political Sci. Rev. 97 (1), 75-90. Fjelde, H., 2015. Farming or fighting? Agricultural price shocks and civil war in africa. World Dev. 67, 525-534. Franke, J., Öztük, T., 2015. Conflict networks. J. Public Econ. 126, 104-113. Freeman, R.B., 1999. The economics of crime. In: Ashenfelter, O., Card, D. (Eds.), In: Handbook of Labor Economics, vol. 3, Elsevier Science, Amsterdam, pp. 3529-3571. Gassebner, M., Keck, A., Teh, R., 2010. Shaken, not stirred: The impact of disasters on international trade. Rev. Int. Econ. 18 (2), 351-368. Goodman-Bacon, A., 2021. Difference-in-differences with variation in treatment timing. J. Econometrics 225 (2), 254-277. Goyal, S., Vigier, A., 2014. Attack, defence and contagion in networks. Rev. Econ. Stud. 81 (3), 1518-1542. Guha-Sapir, D., Below, R., Hoyois, P., 2016. EM-DAT: The CRED/OFDA International Disaster Database. Université Catholique de Louvain, Brussels, Belgium. Harari, M., La Ferrara, E., 2018. Conflict, climate and cells: A disaggregated analysis. Rev. Econ. Stat. 100 (4), 594-608. Henderson, V.J., A. Storeygard, D.N., 2012. Measuring economic growth from outer space. Weil Am. Econ. Rev. 102, 994-1028. Hiller, T., 2017. Friends and enemies: A model of signed network formation. Theor. Econ. 12, 1057-1087. Hodler, R., Raschky, P.A., 2014. Regional favoritism. Q. J. Econ. 129, 995-1033. Hodler, R., Raschky, P.A., 2014b. Economic shocks and civil conflict at the regional level. Econ. Lett. 124, 530-533. Hornbeck, R., 2012. The enduring impact of the American dust bowl: shortand long-run adjustments to environmental catastrophe. Am. Econ. Rev. 102, 1477-1507. Hsiang, S., Burke, M., Miguel, E., 2013. Quantifying the influence of climate change on human conflict. Science 341 (6151), 1212-1226. Hsiang, S., Jina, A., 2014. The causal effect of environmental catastrophe on long-run economic growth: Evidence from 6 700cyclones. NBER Working Paper 20352. Hsiang, S., Kopp, A., Jina, J., Rising, M., Delgado, S., Mohan, D.J., Rasmussen, R., Muir-Wood, P., Wilson, M., Oppenheimer, K., Larsen, T., Houser, R., 2017. Estimating economic damage from climate change in the United States. Science 356 (6345), 1362-1369. Humphreys, M., Weinstein, J., 2008. Who fights? The determinants of participation in civil war. Am. J. Political Sci. 52, 436-455. Jackson, M.O., 2008. Social and Economic Networks. Princeton University Press., Princeton. Jackson, M.O., Nei, S., 2015. Networks of military alliances. Wars, Int. Trade, Proc. Natl. Acad. Sci. the USA 112 (50), 15277-15284. Jackson, M.O., Rogers, B.W., Zenou, Y., 2017. The economic consequences of social network structure. J. Econ. Lit. 55 (1), 49-95. Kapoor, M., Kelejian, H.H., 2007. Panel data models with spatially correlated error components. J. Econometrics 140 (1), 97-130. Keck, K., 2012. In data we trust? A comparison of UCDP GED and ACLED conflict events datasets. Coop. Confl. 47 (1), 124-141. Kelejian, H.H., Prucha, I.R., 1998. A generalized spatial two-stage least squares procedure for estimating a spatial autoregressive model with autoregressive disturbances. J. Real Estate Financ. Econ. 17 (1), 99-121. Kelejian, H.H., Prucha, I.R., 1999. A generalized moments estimator for the autoregressive parameter in a spatial model. Internat. Econom. Rev. 40 (2), 509-533. Kelejian, H.H., Prucha, I.R., 2010. Specification and estimation of spatial autoregressive models with autoregressive and heteroskedastic disturbances. J. Econometrics 157 (1), 53-67. König, M.D., Rohner, D., Zilibotti, F., 2017. Networks in conflict: theory and evidence from the great war of africa. Econometrica 85, 1093-1132. Kovenock, D., Roberson, B., 2012. Conflicts with multiple battlefields. In: Oxford HandBook of the Economics of Peace and Conflict. Oxford University Press, Oxford. Kovenock, D., Roberson, B., 2018. The optimal defense of networks of targets. Econ. Inq. 56, 2195-2211. Lee, L., 2004. Asymptotic distributions of quasi-maximum likelihood estimators for spatial autoregressive models. Econometrica 72 (6), 1899-1925. Lee, L., Yu, J., 2010b. A spatial dynamic panel data model with both time and individual fixed effects. Econometric Theory 26 (2), 564-597. LeSage, J., 1997. Regression analysis of spatial data. J. Reg. Anal. Policy 27, 83-94. LeSage, J., Pace, R.K., 2009. Introduction To Spatial Econometrics. Chapman and Hall, New York. Li, X., Zhou, Y., Zhao, M., Zhao, X., 2020. A harmonized global nighttime light dataset 1992-2018. Sci. Data 7 (168).

[Lumbroso, D., 2020. Flood risk management in africa. J. Flood Risk Manag. 13 (3).](http://refhub.elsevier.com/S0014-2921(25)00244-2/sb75)

[Mach, K.J., Kraan, W.N., Adger, H., Buhaug, M., Burke, J.D., Fearon, C.B., Field, C.S., Hendrix, J.-F., Maystadt, J., O'Loughlin, P., Roessler, J., Scheffran, K.A., Schultz, C.M., von Uexkull, N., 2019. Climate as a risk factor for armed conflict. Nature 571, 193-197.](http://refhub.elsevier.com/S0014-2921(25)00244-2/sb76)

[McGuirk, E., Burke, M., 2020. The economic origins of conflict in africa. J. Political Econ. 128 (10), 3940-3997.](http://refhub.elsevier.com/S0014-2921(25)00244-2/sb77)

[McGuirk, E., Nunn, N., 2025. Transhumant pastoralism, climate change, and conflict in africa. Rev. Econ. Stud. 92 (1), 404-441.](http://refhub.elsevier.com/S0014-2921(25)00244-2/sb78)

[Miguel, E., Satyanath, S., Sergenti, E., 2004. Economic shocks and civil conflict: An instrumental variables approach. J. Political Econ. 112 (4), 725-753.](http://refhub.elsevier.com/S0014-2921(25)00244-2/sb79)

Mottalebab, K.A., Mohanty, S., Mishra, A.K., 2015. Intra-household resource allocation under negative income shock: A natural experiment. World Dev. 66, 557-571.

[Mueller, H., D. Rohner, .D., 2022. Ethnic violence across space. Econ. J. 132 (642), 709-740.](http://refhub.elsevier.com/S0014-2921(25)00244-2/sb81)

[Murdock, G.P., 1959. Africa: Its Peoples and their Culture History. McGraw-Hill Book Company, New York.](http://refhub.elsevier.com/S0014-2921(25)00244-2/sb82)

[Novta, N., 2016. Ethnic diversity and the spread of civil war. J. Eur. Econ. Assoc. 14 (5), 1074-1100.](http://refhub.elsevier.com/S0014-2921(25)00244-2/sb83)

[Nunn, N., Qian, N., 2014. US food aid and civil conflict. Am. Econ. Rev. 104, 1630-1666.](http://refhub.elsevier.com/S0014-2921(25)00244-2/sb84)

[Ord, K., 1975. Estimation methods for models of spatial interaction. J. Amer. Statist. Assoc. 70 (349), 120-126.](http://refhub.elsevier.com/S0014-2921(25)00244-2/sb85)

[Puzzello, L., Raschky, P.A., 2014. Global supply chains and natural disasters: Implications for international trade. In: Ferrarini, B., Hummels, D. (Eds.), Asia and Global Production Networks: Implications for Trade. Edward Elgar Publishing, Incomes and Economic Vulnerability, Cheltenham, pp. 112-147.](http://refhub.elsevier.com/S0014-2921(25)00244-2/sb86)

Raleigh, C., Kishi, R., Linke, A., 2023. Political instability patterns are obscured by conflict dataset scope conditions. Sources, Coding Choices, Humanit. Soc. Sci. Commun. 10 (74).

[Ray, D., Esteban, J., 2017. Conflict and development. Annu. Rev. Econ. 9, 263-293.](http://refhub.elsevier.com/S0014-2921(25)00244-2/sb88)

[Rigterink, A.S., 2010. Natural resources and civil conflict: An overview of controversies, consensus, and channels. Econ. Peace Secur. J. 5 (2), 17-22.](http://refhub.elsevier.com/S0014-2921(25)00244-2/sb89)

[Roth, J., 2022. Pretest with caution: Event-study estimates after testing for parallel trends. Am. Econ. Rev.: Insights 4 (3), 305-322.](http://refhub.elsevier.com/S0014-2921(25)00244-2/sb90)

[Skidmore, M., Toya, H., 2002. Do natural disasters promote long-run growth? Econ. Inq. 40, 664-687.](http://refhub.elsevier.com/S0014-2921(25)00244-2/sb91)

[Thurston, A., 2018. Boko Haram: The History of an African Jihadist Movement. Princeton University Press, Princeton.](http://refhub.elsevier.com/S0014-2921(25)00244-2/sb92)

[Trisos,](http://refhub.elsevier.com/S0014-2921(25)00244-2/sb93)

[C.H., Adelekan, E., Totin, A., Ayanlade, J., Efitre, A., Gemeda, K., Kalaba, C., Lennard, C., Masao, Y., Mgaya, G., Ngaruiya, N.P., Simpson, I.O., Zakieldeen, S., 2022. Africa. Climate Change 2022: Impacts, Adaptation and Vulnerability. Contribution of Working Group II To the Sixth Assessment Report of the Intergovernmental Panel on Climate Change. Cambridge University Press, Cambridge, UK and New York, NY, USA, pp. 1285-1455,](http://refhub.elsevier.com/S0014-2921(25)00244-2/sb93)

[World Meteorological Organization, 2024. State of the Climate in Africa. vol. 2023, Princeton United Nations, NY.](http://refhub.elsevier.com/S0014-2921(25)00244-2/sb94)

[Xu, J., Zenou, Y., Zhou, J., 2022. Equilibrium characterization and shock propagation in conflict networks. J. Econom. Theory 206, 105571.](http://refhub.elsevier.com/S0014-2921(25)00244-2/sb95)

[Yesilyurt,](http://refhub.elsevier.com/S0014-2921(25)00244-2/sb96)

[M.E.,](http://refhub.elsevier.com/S0014-2921(25)00244-2/sb96)

[Elhorst,](http://refhub.elsevier.com/S0014-2921(25)00244-2/sb96)

[J.P.,](http://refhub.elsevier.com/S0014-2921(25)00244-2/sb96)

[2017.](http://refhub.elsevier.com/S0014-2921(25)00244-2/sb96)

[Impacts of](http://refhub.elsevier.com/S0014-2921(25)00244-2/sb96)

[neighboring countries](http://refhub.elsevier.com/S0014-2921(25)00244-2/sb96)

[on military](http://refhub.elsevier.com/S0014-2921(25)00244-2/sb96)

[expenditures:](http://refhub.elsevier.com/S0014-2921(25)00244-2/sb96)

[A](http://refhub.elsevier.com/S0014-2921(25)00244-2/sb96)

[dynamic spatial](http://refhub.elsevier.com/S0014-2921(25)00244-2/sb96)

[panel approach.](http://refhub.elsevier.com/S0014-2921(25)00244-2/sb96)

[J.](http://refhub.elsevier.com/S0014-2921(25)00244-2/sb96)

[Peace](http://refhub.elsevier.com/S0014-2921(25)00244-2/sb96)

[Res.](http://refhub.elsevier.com/S0014-2921(25)00244-2/sb96)

[54](http://refhub.elsevier.com/S0014-2921(25)00244-2/sb96)

[(6),](http://refhub.elsevier.com/S0014-2921(25)00244-2/sb96)

[777-790.](http://refhub.elsevier.com/S0014-2921(25)00244-2/sb96)

Yu, J., de Jong, R., Lee, L.F., 2008. Quasi-maximum likelihood estimators for spatial dynamic panel data with fixed effects when both n and t are large. J. Econometrics 146 (1), 118-134.

## (Not-for-Publication) Online Appendix How Natural Disasters Spread Conflict

By Ashani Amarasinghe 1 , Paul A. Raschky 2 , Yves Zenou 3 and Junjie Zhou 4

## A Additional Data Description

## A.1 Figures

Figure A.1: EM-DAT data extract

<!-- image -->

Source: EM-DAT

1 School of Economics, University of Sydney and SoDa Laboratories, Monash University. Email: ashani.amarasinghe@sydney.edu.au.

2 Department of Economics and SoDa Laboratories, Monash University. Email: paul.raschky@monash.edu.

3 Department of Economics, Monash University. Email: yves.zenou@monash.edu.

4 School of Economics and Management, Tsinghua University. Email: zhoujunjie@sem.tsinghua.edu.cn.

Figure A.2: Spatial distribution of conflicts and natural disasters in Africa

<!-- image -->

Notes: Panel (a) shows the point locations of battle events in Africa, as per the UCDP data set. Panel (b) shows the district level dispersion of natural disasters in Africa, as per the EM-DAT data set. Darker colors indicate districts more prone to natural disasters over the sample period.

Figure A.3: Diagnostic tests - Weights attached to each treatment as per De Chaisemartin and D'Haultfœuille (2020)

<!-- image -->

Panel B: Treatment NDIS it (based on inverse geographic distance)

Note : Figure shows the distribution of the weights attached to each ATE used in this study. This procedure was conducted using Stata's twowayfeweights estimator developed in line with De Chaisemartin and D'Haultfœuille (2020).

Figure A.4: Temporal dynamics

<!-- image -->

Panel B: Independent Variable NDIS it (based on inverse geographic distance)

Note : Figure shows the direct and spillover e ↵ ect of natural disasters in district i on conflict, for the 3 years before and after the natural disaster. The unit of observation is a district-year. Vertical lines depict the 95% level confidence intervals, based on Conley (1999) clustered standard errors, accounting for spatial correlation up to 500km and temporal correlation up to 3 periods.

## A.2 Tables

Table A.1: Disasters by type

| Disaster Type   |   Frequency |
|-----------------|-------------|
| Flood           |         886 |
| Drought         |         174 |
| Storm           |         141 |
| Landslide       |          52 |
| Earthquake      |          27 |
| Wildfire        |          25 |
| Extreme Temp    |          13 |
| V olcano        |           5 |
| Wave/Surge      |           3 |
| Total           |       1,326 |

```yaml
# pdf-reading table artifact
table_index: 3
page: 21
cleaned_md: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_003.cleaned.md
csv: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_003.csv
tex: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_003.tex
agent_json: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_003.agent.json
crop: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_003.crop.png
verification_flags: []
```


Table A.2: Descriptive statistics for key variables

|                      |   Observations |   Mean |   Std. Dev. |   Min. |   Max. |
|----------------------|----------------|--------|-------------|--------|--------|
| Conflict             |        190,208 | 0.0367 |      0.1880 |      0 |      1 |
| DIS                  |        190,208 | 0.0580 |      0.2337 |      0 |      1 |
| Conflict if DIS > 0  |         11,025 | 0.0309 |      0.1731 |      0 |      1 |
| Conflict if DIS =0   |        179,183 | 0.0370 |      0.1888 |      0 |      1 |
| Spillover e ↵ ects   |                |        |             |        |        |
| NDIS                 |        190,208 | 0.4526 |      0.4978 |      0 |      1 |
| Conflict if NDIS > 0 |         86,094 | 0.0376 |      0.1902 |      0 |      1 |
| Conflict if NDIS =0  |        104,114 | 0.0359 |      0.1861 |      0 |      1 |

```yaml
# pdf-reading table artifact
table_index: 4
page: 21
cleaned_md: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_004.cleaned.md
csv: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_004.csv
tex: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_004.tex
agent_json: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_004.agent.json
crop: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_004.crop.png
verification_flags: []
```


Conflict and DIS are binary variables indicating the presence (=1) or absence (=0) of a battle resulting in at least one death, and a natural disaster event, respectively, in district i in in the given time unit. NDIS is a binary variable indicating the presence (=1) or absence (=0) of a natural disaster event, in at least one of the neighbouring districts, where neighbourhood is defined as per the altitude-adjusted inverse geodesic network.

Table A.3: Correlation between natural disaster indicators and district level characteristics - Direct e ↵ ect)

|                     | (1) Dis             | (2) LargeDis       | (3) SmallDis       | (4) ClimDis        | (5) GeoDis          | (6) Flood          | (7) Storm         | (8) Quake          | (9) Slide        | (10) Wildfire               | (11) Drought       |
|---------------------|---------------------|--------------------|--------------------|--------------------|---------------------|--------------------|-------------------|--------------------|------------------|-----------------------------|--------------------|
| Area                | -0.0000 (0.0000)    | -0.0000 (0.0000)   | -0.0000 (0.0000)   | -0.0000 (0.0000)   | -0.0000 (0.0000)    | -0.0000 (0.0000)   | -0.0000 (0.0000)  | -0.0000 (0.0000)   | -0.0000 (0.0000) | -0.0000 (0.0000)            | 0.0000 (0.0000)    |
| PopDensity          | 0.0000** (0.0000)   | 0.0000*** (0.0000) | 0.0000 (0.0000)    | 0.0000** (0.0000)  | -0.0000 (0.0000)    | 0.0000** (0.0000)  | -0.0000 (0.0000)  | 0.0000 (0.0000)    | -0.0000 (0.0000) | -0.0000 (0.0000)            | -0.0000** (0.0000) |
| Temperature         | 0.0578*** (0.0104)  | 0.0442*** (0.0123) | 0.0419*** (0.0100) | 0.0581*** (0.0104) | 0.0016 (0.0013)     | 0.0594*** (0.0102) | -0.0144 (0.0102)  | 0.0006 (0.0010)    | 0.0013 (0.0011)  | -0.0112 (0.0084)            | 0.0123 (0.0115)    |
| Precipitation       | 0.0016 (0.0010)     | 0.0014 (0.0010)    | 0.0007 (0.0009)    | 0.0015 (0.0010)    | 0.0003** (0.0001)   | 0.0013 (0.0010)    | 0.0011* (0.0006)  | 0.0002* (0.0001)   | 0.0001* (0.0001) | 0.0007 (0.0005)             | 0.0001 (0.0008)    |
| Elevation           | 0.0003*** (0.0001)  | 0.0002*** (0.0001) | 0.0003*** (0.0001) | 0.0003*** (0.0001) | 0.0001** (0.0000)   | 0.0003*** (0.0001) | -0.0000 (0.0000)  | 0.0000* (0.0000)   | 0.0000* (0.0000) | 0.0000 (0.0000)             | 0.0002*** (0.0001) |
| Ruggedness          | -0.0003 (0.0005)    | -0.0006 (0.0007)   | 0.0004 (0.0005)    | -0.0003 (0.0005)   | -0.0000 (0.0001)    | -0.0004 (0.0006)   | 0.0002 (0.0002)   | 0.0000 (0.0001)    | -0.0000 (0.0000) | 0.0004 (0.0003)             | 0.0004 (0.0004)    |
| NTL                 | 0.0024 (0.0020)     | 0.0023 (0.0021)    | 0.0038* (0.0020)   | 0.0024 (0.0020)    | 0.0001 (0.0004)     | 0.0029 (0.0019)    | 0.0017 (0.0022)   | -0.0000 (0.0003)   | 0.0002 (0.0002)  | 0.0027 (0.0023)             | -0.0007 (0.0021)   |
| MineCount           | 0.0164 (0.0215)     | 0.0274 (0.0255)    | 0.0274** (0.0133)  | 0.0159 (0.0212)    | 0.0078* (0.0043)    | 0.0158 (0.0210)    | 0.0978** (0.0407) | 0.0065** (0.0029)  | 0.0016 (0.0039)  | 0.0621*** (0.0137) -0.0586* | 0.0304 (0.0266)    |
| CroplandShare       | 0.1683* (0.0872)    | 0.1357 (0.1076)    | 0.1608** (0.0775)  | 0.1600* (0.0903)   | 0.0154 (0.0167)     | 0.1777* (0.0904)   | -0.0306 (0.0653)  | 0.0150 (0.0159)    | 0.0004 (0.0086)  | (0.0301)                    | -0.0485 (0.1201)   |
| PrimaryRoadKM       | 0.0010*** (0.0003)  | 0.0010** (0.0004)  | 0.0002 (0.0004)    | 0.0010*** (0.0003) | 0.0001** (0.0001)   | 0.0010*** (0.0003) | 0.0004 (0.0003)   | 0.0000 (0.0001)    | 0.0001 (0.0001)  | 0.0004** (0.0002)           | 0.0003 (0.0006)    |
| SecondaryRoadKM     | 0.0006*** (0.0001)  | 0.0007*** (0.0001) | 0.0008*** (0.0001) | 0.0006*** (0.0001) | -0.0001*** (0.0000) | 0.0006*** (0.0001) | 0.0006** (0.0003) | -0.0001** (0.0000) | -0.0000 (0.0000) | 0.0005*** (0.0001)          | 0.0008** (0.0003)  |
| Distancetocapital   | 0.0000** (0.0000)   | 0.0000** (0.0000)  | 0.0000** (0.0000)  | 0.0000** (0.0000)  | 0.0000 (0.0000)     | 0.0000** (0.0000)  | 0.0000** (0.0000) | 0.0000 (0.0000)    | 0.0000 (0.0000)  | 0.0000 (0.0000)             | 0.0000 (0.0000)    |
| Port                | -0.0402 (0.0406)    | -0.0406 (0.0430)   | -0.0111 (0.0399)   | -0.0383 (0.0406)   | 0.0126 (0.0125)     | -0.0547 (0.0428)   | -0.0057 (0.0287)  | -0.0057 (0.0058)   | 0.0122 (0.0107)  | -0.0278 (0.0277)            | 0.0205 (0.0348)    |
| PowerPlant          | 0.0143 (0.0100)     | 0.0130 (0.0114)    | 0.0236* (0.0124)   | 0.0133 (0.0101)    | 0.0110 (0.0066)     | 0.0133 (0.0100)    | 0.0069 (0.0079)   | 0.0059 (0.0052)    | 0.0034 (0.0030)  | 0.0075 (0.0085)             | 0.0010 (0.0051)    |
| Pre   ColonialInst. | -0.1064*** (0.0394) | -0.1140** (0.0431) | -0.1101** (0.0455) | -0.1025** (0.0392) | -0.0108 (0.0107)    | -0.0986** (0.0387) | -0.0786* (0.0403) | -0.0070 (0.0085)   | -0.0037 (0.0050) | -0.0168 (0.0114)            | -0.0399 (0.0405)   |
| Observations        | 5,682               | 5,682              | 5,682              | 5,682              | 5,682               | 5,682              | 5,682             | 5,682              | 5,682            | 5,682                       | 5,682              |
| R-squared           | 0.3878              | 0.3044             | 0.2024             | 0.3831             | 0.0516              | 0.3885             | 0.2176            | 0.0259             | 0.0295           | 0.2055                      | 0.1681             |

```yaml
# pdf-reading table artifact
table_index: 5
page: 22
cleaned_md: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_005.cleaned.md
csv: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_005.csv
tex: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_005.tex
agent_json: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_005.agent.json
crop: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_005.crop.png
verification_flags: []
```


Table A.4: Correlation between natural disaster indicators and district level characteristics - Spillover e ↵ ect)

|                   | (1) N ( Dis )           | (2) N ( LargeDis )      | (3) N ( SmallDis )      | (4) N ( ClimDis )   | (5) N ( GeoDis )           | (6) N ( Flood )           | (7) N ( Storm )          | (8) N ( Quake )          | (9) N ( Slide )           | (10) N ( Wildfire )           | (11) N ( Drought )   |
|-------------------|-------------------------|-------------------------|-------------------------|---------------------|----------------------------|---------------------------|--------------------------|--------------------------|---------------------------|-------------------------------|----------------------|
| Area              | -0.0000* (0.0000)       | -0.0000** (0.0000)      | -0.0000 (0.0000)        | -0.0000* (0.0000)   | -0.0000 (0.0000)           | -0.0000 (0.0000)          | -0.0000 (0.0000)         | -0.0000 (0.0000)         | -0.0000 (0.0000)          | -0.0000 (0.0000)              | -0.0000 (0.0000)     |
| PopDensity        | 0.0000 (0.0000)         | 0.0000 (0.0000)         | 0.0000 (0.0000)         | 0.0000 (0.0000)     | 0.0000*** (0.0000)         | -0.0000 (0.0000)          | 0.0000 (0.0000)          | -0.0000 (0.0000)         | 0.0000*** (0.0000) 0.0073 | 0.0000** (0.0000)             | -0.0000* (0.0000)    |
| Temperature       | 0.0048 (0.0041)         | 0.0048 (0.0041)         | 0.0742*** (0.0084)      | 0.0048 (0.0041)     | 0.0064 (0.0139)            | 0.0313*** (0.0072)        | 0.0312* (0.0175)         | 0.0067 (0.0109)          | (0.0131)                  | -0.0480*** (0.0104)           | 0.0829*** (0.0101)   |
| Precipitation     | 0.0010* (0.0005)        | 0.0010** (0.0005)       | 0.0034*** (0.0009)      | 0.0010* (0.0005)    | 0.0061*** (0.0008)         | 0.0023* (0.0012)          | 0.0036** (0.0016)        | 0.0015** (0.0007)        | 0.0059*** (0.0008)        | 0.0019** (0.0007)             | -0.0010 (0.0017)     |
| Elevation         | 0.0001*** (0.0000)      | 0.0001*** (0.0000)      | 0.0004*** (0.0000)      | 0.0001*** (0.0000)  | 0.0003*** (0.0001)         | 0.0002*** (0.0001)        | 0.0003*** (0.0001)       | 0.0005*** (0.0001)       | 0.0003*** (0.0001)        | -0.0002*** (0.0001)           | 0.0006*** (0.0001)   |
| Ruggedness        | -0.0005* (0.0003)       | -0.0005* (0.0003)       | -0.0004 (0.0005)        | -0.0005* (0.0003)   | -0.0011*** (0.0003) 0.0003 | -0.0011** (0.0005) 0.0027 | -0.0007 (0.0006) -0.0014 | -0.0008* (0.0005) 0.0019 | -0.0010*** (0.0004)       | 0.0004 (0.0006)               | 0.0002 (0.0006)      |
| NTL               | -0.0001 (0.0013)        | -0.0001 (0.0013)        | 0.0011 (0.0022)         | -0.0001 (0.0013)    | (0.0017)                   | (0.0022) 0.0219           | (0.0031) 0.0513          | (0.0021) 0.0795**        | 0.0006 (0.0018)           | 0.0024 (0.0019)               | 0.0022 (0.0027)      |
| MineCount         | 0.0118 (0.0097)         | 0.0070 (0.0073)         | 0.0447 (0.0400)         | 0.0118 (0.0097)     | 0.0355 (0.0248) 0.1134     | (0.0229) 0.1227           | (0.0515)                 | (0.0379) 0.2004*         | 0.0090 (0.0193)           | 0.0419 (0.0363)               | 0.0418 (0.0388)      |
| CroplandShare     | 0.0741 (0.0552)         | 0.0740 (0.0553)         | 0.0343 (0.0757)         | 0.0741 (0.0552)     | (0.1170)                   | (0.1006)                  | 0.1982** (0.0979)        | (0.1093) 0.0004          | 0.1197 (0.1134)           | -0.0836 (0.1067)              | 0.1356 (0.1029)      |
| PrimaryRoadKM     | 0.0001** (0.0001)       | 0.0001** (0.0001)       | 0.0006* (0.0003)        | 0.0001** (0.0001)   | 0.0009 (0.0006)            | 0.0003* (0.0002)          | 0.0008 (0.0007)          | (0.0006)                 | 0.0008* (0.0004)          | 0.0010 (0.0006)               | 0.0008** (0.0003)    |
| SecondaryRoadKM   | 0.0001** (0.0000)       | 0.0001** (0.0000)       | 0.0005*** (0.0001)      | 0.0001** (0.0000)   | 0.0003 (0.0002) -0.0000    | 0.0002** (0.0001) 0.0000  | 0.0002 (0.0003)          | -0.0000 (0.0003)         | 0.0004*** (0.0001) 0.0000 | 0.0004 (0.0003)               | 0.0003* (0.0002)     |
| Distancetocapital | 0.0000 (0.0000) -0.0298 | 0.0000 (0.0000) -0.0281 | 0.0000 (0.0000) -0.0332 | 0.0000 (0.0000)     | (0.0000) -0.0615           | (0.0000) -0.0010          | 0.0000 (0.0000)          | 0.0000 (0.0000)          | (0.0000) -0.0473          | -0.0000** (0.0000) -0.1286*** | 0.0000 (0.0000)      |
| Port              | (0.0202)                | (0.0200)                | (0.0602)                | -0.0298 (0.0202)    | (0.0560)                   | (0.0285)                  | -0.0076 (0.0311)         | -0.0069 (0.0244)         | (0.0553)                  | (0.0400)                      | 0.0467 (0.0418)      |
| PowerPlant        | -0.0243* (0.0141)       | -0.0247* (0.0140)       | 0.0036 (0.0078)         | -0.0243* (0.0141)   | 0.0240** (0.0117)          | -0.0042 (0.0168)          | -0.0022 (0.0084)         | 0.0071 (0.0063)          | 0.0182 (0.0113)           | -0.0284** (0.0137)            | -0.0046 (0.0078)     |
| Pre               | -0.0140                 | -0.0149                 | -0.0325                 | -0.0140             | 0.0422                     | -0.0992                   | -0.1150**                | 0.0030                   | 0.0865                    | -0.0632                       | -0.1129**            |
|   ColonialInst.   | (0.0148)                | (0.0146)                | (0.0292)                | (0.0148)            | (0.0553)                   | (0.0702)                  | (0.0490)                 | (0.0343)                 | (0.0519)                  | (0.0781)                      | (0.0552)             |
| Observations      |                         |                         |                         |                     | 5,682                      | 5,682                     |                          |                          |                           | 5,682                         | 5,682                |
|                   | 5,682                   | 5,682                   | 5,682                   | 5,682               |                            |                           | 5,682 0.3320             | 5,682                    | 5,682                     |                               | 0.4924               |
| R-squared         | 0.1187                  | 0.1206                  | 0.7658                  | 0.1187              | 0.4685                     | 0.3790                    |                          | 0.3699                   | 0.4547                    | 0.1763                        |                      |

```yaml
# pdf-reading table artifact
table_index: 6
page: 23
cleaned_md: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_006.cleaned.md
csv: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_006.csv
tex: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_006.tex
agent_json: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_006.agent.json
crop: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_006.crop.png
verification_flags: []
```


Outcome variables are binary variables indicating the presence (=1) or absence (=0) of a natural disaster event in the given district over the sample period. Standard errors are clustered at the country level. *** p &lt; 0.01, ** p &lt; 0.05, * p &lt; 0.1

Table A.5: Temporal and spatial autocorrelation of natural disasters

|                           | (1) DIS i,t      | (2) NDIS i,t                                      | (3) DIS i,t        |
|---------------------------|------------------|---------------------------------------------------|--------------------|
| DIS i,t   1               | 0.0021 (0.0133)  |                                                   | 0.0087 (0.0132)    |
| DIS i,t   2               | -0.0203 (0.0150) |                                                   |                    |
| DIS i,t   3 NDIS i,t      | -0.0085 (0.0133) |                                                   | 0.0176*** (0.0040) |
| NDIS i,t   1 NDIS i,t   2 |                  | 0.0103 (0.0199) -0.0011 (0.0213) -0.0171 (0.0155) | 0.0048 (0.0066)    |
| NDIS i,t   3              |                  |                                                   |                    |
| Observations District FE  | 172,376          | 172,376 YES                                       | 184,264 YES        |
|                           | YES              |                                                   |                    |
| Country ⇥ Year FE         | YES              | YES                                               | YES                |

```yaml
# pdf-reading table artifact
table_index: 7
page: 24
cleaned_md: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_007.cleaned.md
csv: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_007.csv
tex: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_007.tex
agent_json: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_007.agent.json
crop: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_007.crop.png
verification_flags: []
```


DIS is a binary variable indicating the presence (=1) or absence (=0) of a natural disaster event in the given district in the given time period. NDIS is a binary variable indicating the presence (=1) or absence (=0) of a natural disaster event, in any one of the district's neighbours, within the given time period. Neighbourhood is based on the altitude-adjusted inverse distance matrix, truncated at 500km. Disasters exclude droughts. Conley (1999) clustered standard errors, accounting for spatial correlation up to 500km and temporal correlation up to 1 period are in parentheses. *** p &lt; 0.01, ** p &lt; 0.05, * p &lt; 0.1

## A.3 Direct e ↵ ect of natural disasters on conflict at the district ⇥ month level

The EM-DAT data contains information about the date of the natural disaster event and we use this information to build a dataset at the district ⇥ month level. Figure A.5 presents the results of an event study analysis to estimate the direct e ↵ ect of natural disasters on conflict using monthly data. We observe that the direct e ↵ ect materialises in the contemporary month itself, and persists for up to two years.

At the district ⇥ year level estimates in Table 1, the direct e ↵ ect is not statistically significant in the contemporary year, and only becomes statistically significant in t + 1. To examine this discrepancy, we conduct a test in Table A.6, where we re-estimate the direct e ↵ ect of natural disasters on conflict at the district ⇥ year level, and add the di ↵ erent sets of fixed e ↵ ects stepwise. In Column (1) we include district fixed e ↵ ects only, and the e ↵ ect is negative and statistically significant, indicating that the e ↵ ect materialises contemporaneously. However, when we add country ⇥ year fixed e ↵ ects in Column (2), the statistical significance disappears. In Column (2) we include both sets of fixed e ↵ ects along with previous period's natural disaster indicator. Here, the negative e ↵ ect is statistically significant at the 10% level.

These results suggest that the pattern of negative e ↵ ect of natural disasters on conflict does exist in the contemporary time period, but the inclusion of a relatively conservative set of country ⇥ year fixed e ↵ ects results in a p-value below the standard threshold of statistical significance.

Figure A.5: Event study of the e ↵ ect of natural disasters on conflict - at the district ⇥ month level

<!-- image -->

Notes: Figure shows event study estimates of the e ↵ ect of natural disasters on conflict, at the district ⇥ month level. Estimates include district and year ⇥ month fixed e ↵ ects. Dots show the estimated coe   cients while vertical lines show the 90% confidence intervals based on standard errors clustered at the country ⇥ year level.

Table A.6: Direct e ↵ ects of natural disasters on conflict at the year level - Stepwise addition of controls

|                   | (1) Conflict i,t    | (2) Conflict i,t   | (3) Conflict i,t   |
|-------------------|---------------------|--------------------|--------------------|
| DIS i,t           | -0.0129*** (0.0046) | -0.0023 (0.0035)   | -0.0026 (0.0035)   |
| Observations      | 190,208 YES         | 190,208 YES        | 184,264 YES        |
| District FE       |                     |                    | -0.0053*           |
| DIS i,t   1       |                     |                    | (0.0030)           |
| Country ⇥ Year FE | NO                  | YES                | YES                |

```yaml
# pdf-reading table artifact
table_index: 8
page: 27
cleaned_md: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_008.cleaned.md
csv: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_008.csv
tex: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_008.tex
agent_json: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_008.agent.json
crop: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_008.crop.png
verification_flags: []
```


Conflict and DIS are binary variables indicating the presence (=1) or absence (=0) of a battle resulting in at least one death, and natural disaster event, respectively, in the given district in the given time period. Disasters exclude droughts. () present country ⇥ year clustered standard errors. *** p &lt; 0.01, ** p &lt; 0.05, * p &lt; 0.1

## B Robustness checks

Table B.1: Dynamic di ↵ erence-in-di ↵ erences estimates as per de Chaisemartin and D'Haultfœuille (2024)

|                      | Conflict i,t    | Conflict i,t    | Conflict i,t       | Conflict i,t       |
|----------------------|-----------------|-----------------|--------------------|--------------------|
|                      | Panel 1: Direct | Panel 1: Direct | Panel 2: Spillover | Panel 2: Spillover |
|                      | Coe ↵ .         | SE              | Coe ↵ .            | SE                 |
| DIS i,t              | -0.0067**       | (0.0033)        |                    |                    |
| DIS i,t   1          | -0.0070*        | (0.0041)        |                    |                    |
| Avg Direct Effect    | -0.0122**       | (0.0061)        |                    |                    |
| NDIS i,t             |                 |                 | 0.0082**           | (0.0041)           |
| NDIS i,t   1         |                 |                 | 0.0089*            | (0.0054)           |
| Avg Spillover Effect |                 |                 | 0.0120*            | (0.0062)           |

```yaml
# pdf-reading table artifact
table_index: 9
page: 28
cleaned_md: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_009.cleaned.md
csv: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_009.csv
tex: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_009.tex
agent_json: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_009.agent.json
crop: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_009.crop.png
verification_flags: []
```


This table presents dynamic di ↵ erence-in-di ↵ erences estimates as per de Chaisemartin and D'Haultfœuille (2024), estimated separately for direct and spillover treatments. Total number of observations considered is 184,264. Conflict i,t is a binary variable indicating the presence (=1) or absence (=0) of a battle resulting in at least one death in district i in year y . DIS i,t and DIS i,t   1 are binary variables indicating the presence (=1) or absence (=0) of a natural disaster event in district i in years y and t   1, respectively. NDIS i,t is a binary variable indicating the presence (=1) or absence (=0) of a natural disaster event, in any one of district i 's neighbours in year y . Neighbourhood is based on the altitude-adjusted inverse geodesic distance network truncated at 500km. For the direct e ↵ ect estimation, NDIS i,t and Conflict i,t   1 are included as controls. For the spillover e ↵ ect estimation DIS i,t and Conflict i,t   1 are included as controls. Estimates include district and year fixed e ↵ ects. Disasters exclude droughts. The e ↵ ects were calculated using the did m ultiplegt d yn command in Stata 18. *** p &lt; 0.01, ** p &lt; 0.05, * p &lt; 0.1

Table B.2: Alternative spatial models

|                               | (1) Conflict i,t GNS          | (2) Conflict i,t SLX          |
|-------------------------------|-------------------------------|-------------------------------|
| DIS i,t                       | -0.0019 { 0.0027 } (0.0031)   | -0.0028 { 0.0030 } (0.0035)   |
| DIS i,t 1                     | -0.0049**                     | -0.0056**                     |
|                               | { 0.0025 }                    | { 0.0028 }                    |
|                               | (0.0025)                      | (0.0029)                      |
| NDIS i,t                      | 0.0044 { 0.0028 } (0.0029)    | 0.0055* { 0.0033 } (0.0035)   |
| NDIS i,t   1                  | 0.0097*** { 0.0028 } (0.0032) | 0.0104*** { 0.0033 } (0.0037) |
| Conflict i,t   1              | 0.2315*** { 0.0105 } (0.0126) | 184,264                       |
| Observations Distance Cut-o ↵ | 184,264 500km                 | 500km                         |
| District FE                   | YES                           | YES                           |
| Country Year                  | YES                           | YES                           |
| ⇥                             |                               |                               |
| NConflict i,t NConflict i,t   | YES                           | NA                            |
|   1                           | YES                           | NA                            |

```yaml
# pdf-reading table artifact
table_index: 10
page: 29
cleaned_md: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_010.cleaned.md
csv: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_010.csv
tex: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_010.tex
agent_json: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_010.agent.json
crop: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_010.crop.png
verification_flags: []
```


Conflict i,t is a binary variable indicating the presence (=1) or absence (=0) of a battle resulting in at least one death in district i in year t . DIS i,t and DIS i,t   1 are binary variables indicating the presence (=1) or absence (=0) of a natural disaster event in district i in years y and t   1, respectively. NDIS i,t ( NConflict i,t ) are binary variable indicating the presence (=1) or absence (=0) of a natural disaster event (battle), in any one of district i 's neighbours in year t . Neighbourhood is based on the altitude-adjusted inverse geodesic distance network, truncated at 500km. Disasters exclude droughts. {} present Conley (1999) clustered standard errors, accounting for spatial correlation up to 500km and temporal correlation up to 1 period, while ( ) present standard errors clustered at the country ⇥ year level. *** p &lt; 0.01, ** p &lt; 0.05, * p &lt; 0.1

Table B.3: E ↵ ect of natural disasters including droughts

|                   | (1) Conflict i,t   | (2) Conflict i,t   |
|-------------------|--------------------|--------------------|
| DIS i,t           | -0.0018 (0.0029)   | -0.0018 (0.0029)   |
| DIS i,t   1       | -0.0018            | -0.0019            |
| NDIS i,t          | (0.0029)           | (0.0028)           |
|                   |                    | 0.0081*** (0.0031) |
| NDIS i,t   1      |                    | 0.0112***          |
|                   |                    | (0.0032)           |
| Observations      | 184,264            | 184,264            |
| Distance Cuto ↵   | NA                 | 500km              |
| District FE       | YES                | YES                |
| Country ⇥ Year FE | YES                | YES                |
| NConflict i,t     | NA                 | YES                |
| NConflict i,t   1 | NA                 | YES                |

```yaml
# pdf-reading table artifact
table_index: 11
page: 30
cleaned_md: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_011.cleaned.md
csv: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_011.csv
tex: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_011.tex
agent_json: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_011.agent.json
crop: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_011.crop.png
verification_flags: []
```


Conflict and DIS are binary variables indicating the presence (=1) or absence (=0) of a conflict resulting in at least one death, and natural disaster event, respectively, in the given district in the given time period. NDIS ( NConflict ) is a binary variable indicating the presence (=1) or absence (=0) of a natural disaster event (conflict ), in any one of the district's neighbours, within the given time period. Neighbourhood is based on the altitude-adjusted inverse distance matrix, truncated at 500km. Conley (1999) clustered standard errors, accounting for spatial correlation up to 500km and temporal correlation up to 1 period, are in parentheses. *** p &lt; 0.01, ** p &lt; 0.05, * p &lt; 0.1

Table B.4: Restricting the sample from 2000-2020

|                   | (1) Conflict i,t   | (2) Conflict i,t   |
|-------------------|--------------------|--------------------|
| DIS i,t           | -0.0012 (0.0037)   | -0.0010 (0.0037)   |
| DIS i,t   1       | -0.0051            | -0.0053            |
| NDIS              | (0.0032)           | (0.0032)           |
| i,t               |                    | 0.0020 (0.0038)    |
| NDIS i,t 1        |                    | 0.0100***          |
|                   |                    | (0.0038)           |
| Observations      | 118,880            | 118,880            |
| Distance Cuto ↵   | NA                 | 500km              |
| District FE       | YES                | YES                |
| Country ⇥ Year FE | YES                | YES                |
| NConflict i,t     | NA                 | YES                |
| NConflict i,t   1 | NA                 | YES                |

```yaml
# pdf-reading table artifact
table_index: 12
page: 31
cleaned_md: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_012.cleaned.md
csv: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_012.csv
tex: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_012.tex
agent_json: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_012.agent.json
crop: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_012.crop.png
verification_flags: []
```


Conflict and DIS are binary variables indicating the presence (=1) or absence (=0) of a conflict resulting in at least one death, and natural disaster event, respectively, in the given district in the given time period. NDIS ( NConflict ) is a binary variable indicating the presence (=1) or absence (=0) of a natural disaster event (conflict ), in any one of the district's neighbours, within the given time period. Neighbourhood is based on the altitude-adjusted inverse distance matrix, truncated at 500km. Disasters exclude droughts. Sample is restricted to years 2000-2020. Conley (1999) clustered standard errors, accounting for spatial correlation up to 500km and temporal correlation up to 1 period, are in parentheses. *** p &lt; 0.01, ** p &lt; 0.05, * p &lt; 0.1

Table B.5: Estimates by disaster category

| Disaster Category             | (1) Conflict i,t Large   | (2) Conflict i,t Small   | (3) Conflict i,t Climatic   | (4) Conflict i,t Geologic   |
|-------------------------------|--------------------------|--------------------------|-----------------------------|-----------------------------|
| DIS i,t                       | -0.0014 (0.0035)         | -0.0021 (0.0043)         | -0.0023 (0.0030)            | -0.0123 (0.0233)            |
| DIS i,t   1                   | -0.0032 (0.0034)         | -0.0061 (0.0039)         | -0.0059** (0.0028)          | 0.0049 (0.0200)             |
| NDIS i,t                      | 0.0044 (0.0042)          | 0.0064** (0.0027)        | 0.0062* (0.0033)            | 0.0147 (0.0144)             |
| NDIS i,t   1                  | 0.0172*** (0.0040)       | 0.0013 (0.0028)          | 0.0125*** (0.0033)          | 0.0017 (0.0114)             |
| Observations Distance Cut-o ↵ | 155,494 500km            | 139,480 500km            | 182,576 500km               | 97,752 500km                |
| District FE                   | YES                      | YES                      | YES                         | YES                         |
| Country ⇥ Year FE             | YES                      | YES                      | YES                         | YES                         |
| NConflict i,t                 | YES                      | YES                      | YES                         | YES                         |
| NConflict i,t   1             | YES                      | YES                      | YES                         | YES                         |

```yaml
# pdf-reading table artifact
table_index: 13
page: 32
cleaned_md: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_013.cleaned.md
csv: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_013.csv
tex: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_013.tex
agent_json: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_013.agent.json
crop: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_013.crop.png
verification_flags: []
```


Conflict i,t is a binary variable indicating the presence (=1) or absence (=0) of a conflict resulting in at least one death in district i in year t . DIS i,t and DIS i,t   1 are binary variables indicating the presence (=1) or absence (=0) of a natural disaster event in district i in years y and t   1, respectively. NDIS i,t ( NConflict i,t ) are binary variable indicating the presence (=1) or absence (=0) of a natural disaster event (conflict), in any one of district i 's neighbours in year t . Large disasters are those that either ( i ) kills at least 1000 people, or ( ii ) a ↵ ects at least 100,000 people in total, or ( iii ) causes damages of at least one billion (real) dollars, while remaining disasters are classified as Small . Geologic disasters include landslides, and earthquakes. Climatic disasters include floods, cyclones, hurricanes and storms. Neighbourhood is based on the altitude-adjusted inverse geodesic distance network, truncated at 500km. Disasters exclude droughts. Conley (1999) clustered standard errors, accounting for spatial correlation up to 500km and temporal correlation up to 1 period, are in parentheses. *** p &lt; 0.01, ** p &lt; 0.05, * p &lt; 0.1

Table B.6: Estimates by disaster type

| DisasterType                            | (1) Conflict i,t Flood   | (2) Conflict i,t Landslide   | (3) Conflict i,t Earthquake   | (4) Conflict i,t Drought   | (5) Conflict i,t Storm   | (6) Conflict i,t Wildfire   |
|-----------------------------------------|--------------------------|------------------------------|-------------------------------|----------------------------|--------------------------|-----------------------------|
| DIS i,t                                 | -0.0038 (0.0031)         | 0.0130 (0.0344)              | -0.0231 (0.0210)              | 0.0049 (0.0075)            | 0.0165 (0.0108)          | -0.0055 (0.0160)            |
| DIS i,t   1                             | -0.0071** (0.0029)       | -0.0137 (0.0252)             | -0.0061 (0.0255)              | 0.0227** (0.0102)          | 0.0066 (0.0095)          | 0.0008 (0.0183)             |
| NDIS i,t                                | 0.0085** (0.0036)        | -0.0015 (0.0235)             | 0.0290** (0.0136)             | 0.0116* (0.0070)           | -0.0046 (0.0052)         | 0.0130* (0.0073)            |
| NDIS i,t   1                            | 0.0150*** (0.0036)       | -0.0042 (0.0158)             | 0.0107 (0.0111)               | 0.0234*** (0.0081)         | 0.0027 (0.0050)          | 0.0200** (0.0082)           |
| Observations Distance Cut-o District FE | 173,266 500km YES        | 90,997 500km YES             | 87,744 500km YES              | 107,325 500km YES          | 106,166 500km YES YES    | 87,390 YES                  |
| ↵                                       |                          |                              |                               |                            |                          | 500km                       |
| Country ⇥ Year FE                       | YES                      | YES                          | YES                           | YES                        |                          | YES                         |
| NConflict i,t                           | YES                      | YES                          | YES                           | YES                        | YES                      | YES                         |
| NConflict i,t   1                       | YES                      | YES                          | YES                           | YES                        | YES                      | YES                         |

```yaml
# pdf-reading table artifact
table_index: 14
page: 33
cleaned_md: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_014.cleaned.md
csv: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_014.csv
tex: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_014.tex
agent_json: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_014.agent.json
crop: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_014.crop.png
verification_flags: []
```


Conflict i,t is a binary variable indicating the presence (=1) or absence (=0) of a conflict resulting in at least one death in district i in year t . DIS i,t and DIS i,t   1 are binary variables indicating the presence (=1) or absence (=0) of a natural disaster event in district i in years y and t   1, respectively. NDIS i,t ( NConflict i,t ) are binary variable indicating the presence (=1) or absence (=0) of a natural disaster event (conflict), in any one of district i 's neighbours in year t . Neighbourhood is based on the altitude-adjusted inverse geodesic distance network, truncated at 500km. Disasters exclude droughts. Conley (1999) clustered standard errors, accounting for spatial correlation up to 500km and temporal correlation up to 1 period, are in parentheses. *** p &lt; 0.01, ** p &lt; 0.05, * p &lt; 0.1

Table B.7: Direct and spillover e ↵ ects of SPEI

|                   | (1) Conflict i,t   | (2) Conflict i,t   |
|-------------------|--------------------|--------------------|
| SPEI i,t          | 0.0121*** (0.0041) | 0.0029 (0.0044)    |
| SPEI i,t   1      | 0.0042             | -0.0045            |
| NSPEI i,t         | (0.0039)           | (0.0042)           |
|                   |                    | 0.0236*** (0.0082) |
| NSPEI             |                    | 0.0219***          |
| i,t   1           |                    | (0.0081)           |
| Observations      | 172,376            | 172,376            |
| Distance Cut-o ↵  | NA                 | 500km              |
| District FE       | YES                | YES                |
| Country ⇥ Year FE | YES                | YES                |
| NConflict i,t     | NA                 | YES                |
| NConflict i,t   1 | NA                 | YES                |

```yaml
# pdf-reading table artifact
table_index: 15
page: 34
cleaned_md: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_015.cleaned.md
csv: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_015.csv
tex: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_015.tex
agent_json: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_015.agent.json
crop: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_015.crop.png
verification_flags: []
```


Conflict is a binary variable indicating the presence (=1) or absence (=0) of a conflict resulting in at least one death in the given district in the given time period. SPEI is the Standardised Precipitation-Evapotranspiration Index for the district, while NSPEI is the spatial lag of the SPEI index for district's neighbours for the given year. NConflict is a binary variable indicating the presence (=1) or absence (=0) of a conflict in any one of the district's neighbours. Neighbourhood is based on the altitude-adjusted inverse distance matrix, truncated at 500km. Conley (1999) clustered standard errors, accounting for spatial correlation up to 500km and temporal correlation up to 1 period, are in parentheses. *** p &lt; 0.01, ** p &lt; 0.05, * p &lt; 0.1

Table B.8: Estimates by conflict type

| Conflict Type                | (1) Conflict i,t State   | (2) Conflict i,t Non   State   | (3) Conflict i,t Onesided   |
|------------------------------|--------------------------|--------------------------------|-----------------------------|
| DIS i,t                      | -0.0002 (0.0022)         | -0.0002 (0.0019)               | -0.0007 (0.0019)            |
| DIS i,t   1                  | -0.0034* (0.0020)        | -0.0005 (0.0019)               | -0.0036* (0.0019)           |
| NDIS i,t                     | 0.0031 (0.0028)          | 0.0024 (0.0016)                | -0.0002 (0.0021)            |
| NDIS i,t   1                 | 0.0049* (0.0027)         | 0.0041** (0.0016)              | 0.0032 (0.0022)             |
| Observations                 | 184,264                  | 184,264 500km                  | 184,264 500km               |
| Distance Cut-o ↵ District FE | 500km YES                | YES                            | YES                         |
| Country ⇥ Year FE            | YES                      | YES                            | YES                         |
| NConflict i,t                | YES                      | YES                            | YES                         |
| NConflict i,t   1            | YES                      | YES                            | YES                         |

```yaml
# pdf-reading table artifact
table_index: 16
page: 35
cleaned_md: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_016.cleaned.md
csv: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_016.csv
tex: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_016.tex
agent_json: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_016.agent.json
crop: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_016.crop.png
verification_flags: []
```


Conflict i,t is a binary variable indicating the presence (=1) or absence (=0) of a conflict resulting in at least one death in district i in year t . DIS i,t and DIS i,t   1 are binary variables indicating the presence (=1) or absence (=0) of a natural disaster event in district i in years y and t   1, respectively. NDIS i,t ( NConflict i,t ) are binary variable indicating the presence (=1) or absence (=0) of a natural disaster event (conflict), in any one of district i 's neighbours in year t . Neighbourhood is based on the altitude-adjusted inverse geodesic distance network, truncated at 500km. Disasters exclude droughts. Conley (1999) clustered standard errors, accounting for spatial correlation up to 500km and temporal correlation up to 1 period, are in parentheses. *** p &lt; 0.01, ** p &lt; 0.05, * p &lt; 0.1

Table B.9: ACLED vs UCDP comparison

|                       | (1) ACLED V iolence i,t   | (2) UCDP V iolence i,t   | (3) Pooled V iolence i,t   |
|-----------------------|---------------------------|--------------------------|----------------------------|
| DIS i,t               | -0.0014 (0.0042)          | -0.0019 (0.0033)         | -0.0008 (0.0046)           |
| DIS i,t   1           | -0.0013                   | -0.0058* (0.0031)        | -0.0026                    |
| NDIS                  | (0.0042)                  |                          | (0.0045)                   |
| i,t                   | 0.0108** (0.0042)         | 0.0045 (0.0037)          | 0.0118** (0.0046)          |
| NDIS i,t   1          | 0.0102**                  | 0.0113***                | 0.0149***                  |
|                       | (0.0042)                  | (0.0036)                 | (0.0045)                   |
| Observations          | 136,712                   | 136,712                  | 136,712                    |
| Distance Cuto ↵       | 500km                     | 500km                    | 500km                      |
| District FE           | YES                       | YES                      | YES                        |
| Country ⇥ Year FE     | YES                       | YES                      | YES                        |
| N ( Outcome ) i,t     | YES                       | YES                      | YES                        |
| N ( Outcome ) i,t   1 | YES                       | YES                      | YES                        |

```yaml
# pdf-reading table artifact
table_index: 17
page: 36
cleaned_md: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_017.cleaned.md
csv: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_017.csv
tex: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_017.tex
agent_json: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_017.agent.json
crop: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_017.crop.png
verification_flags: []
```


DIS is a binary variable indicating the presence (=1) or absence (=0) of a natural disaster event in the given district in the given time period. The outcome variable in Column (1) is a binary variable indicating the presence (=1) or absence (=0) of a violent event as per the ACLED database. The outcome variable in Column (2) is a binary variable indicating the presence (=1) or absence (=0) of a violent event as per the UCDP database, for the same sample as in Column (1). The outcome variable in Column (3) is a binary variable indicating the presence (=1) or absence (=0) of a violent event as per either the ACLED or the UCDP database. NDIS and N ( Outcome ) are binary variables indicating the presence (=1) or absence (=0) of a natural disaster event or the outcome variable of interest, respectively, in any one of the district's neighbours. Neighbourhood is based on the altitude-adjusted inverse distance matrix, truncated at 500km. Conley (1999) clustered standard errors, accounting for spatial correlation up to 500km and temporal correlation up to 1 period, are in parentheses. *** p &lt; 0.01, ** p &lt; 0.05, * p &lt; 0.1

Table B.10: Analysis for districts with area  55km 2 and using Dartmouth Flood Observatory (DFO) data at the Grid cell level

|                       | Districts  55km 2 area   | Districts  55km 2 area   | DFO data & Grid cells   | DFO data & Grid cells   |
|-----------------------|---------------------------|---------------------------|-------------------------|-------------------------|
|                       | (1) Conflict i,t          | (2) Conflict i,t          | (3) Conflict i,t        | (4) Conflict i,t        |
| DIS i,t               | 0.0004                    | 0.0005                    |                         |                         |
|                       | (0.0034)                  | (0.0034)                  |                         |                         |
|   1                   | (0.0031)                  | (0.0031)                  |                         |                         |
| NDIS i,t              | 0.0038                    | 0.0039                    |                         |                         |
| NDIS i,t   1          | (0.0041) 0.0101**         | (0.0041) 0.0102**         |                         |                         |
|                       | (0.0040)                  | (0.0040)                  |                         |                         |
| Flood i,t             |                           |                           | -0.0075                 | -0.0075                 |
| Flood i,t   1         |                           |                           | -0.0106                 | -0.0107                 |
| NFlood i,t            |                           |                           | (0.0079)                | (0.0079)                |
|                       |                           |                           | 0.0035**                | 0.0033**                |
| NFlood i,t   1        |                           |                           | (0.0014) (0.0014)       | (0.0014) (0.0014)       |
|                       |                           |                           | 0.0039***               | 0.0038***               |
| Observations          | 156,922                   | 156,922                   | 320,385                 | 320,385                 |
| Distance Cut-o ↵      | 500km                     | 500km                     | 500km                   | 500km                   |
| District/Grid cell FE | YES                       | YES                       | YES                     | YES                     |
| Country ⇥ Year FE     | YES                       | YES                       | YES                     | YES                     |
| NConflict i,t         | NO                        | YES                       | NO                      | YES                     |
| NConflict i,t   1     | NO                        | YES                       | NO                      | YES                     |

```yaml
# pdf-reading table artifact
table_index: 18
page: 37
cleaned_md: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_018.cleaned.md
csv: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_018.csv
tex: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_018.tex
agent_json: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_018.agent.json
crop: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_018.crop.png
verification_flags: []
```


Columns (1) and (2) replicate the baseline analysis for districts with area  55km 2 . Columns (3) and (4) replicate the baseline analysis, at the grid cell level, using data on floods from the DFO. Conflict , DIS and Flood are binary variables indicating the presence (=1) or absence (=0) of a battle resulting in at least one death, natural disaster event or flood, respectively, in the given district in the given time period. NDIS , NConflict and NFlood are binary variables indicating the presence (=1) or absence (=0) of a natural disaster event, battle or flood, in any one of the district's neighbours. Disasters exclude droughts.() present Conley (1999) clustered standard errors, accounting for spatial correlation up to 500km and temporal correlation up to 1 period. *** p &lt; 0.01, ** p &lt; 0.05, * p &lt; 0.1

Table B.11: Conflict onset and termination

|                   | (1) Onset i,t   | (2) Termination i,t   |
|-------------------|-----------------|-----------------------|
| DIS i,t           | -0.0018         | -0.0007               |
| DIS i,t   1       | (0.0015)        | (0.0014)              |
|                   | -0.0025         | -0.0003               |
|                   | (0.0016)        | (0.0015)              |
| Observations      | 146,805         | 161,534               |
| District FE       | YES             | YES                   |
| Country ⇥ Year FE | YES             | YES                   |

```yaml
# pdf-reading table artifact
table_index: 19
page: 38
cleaned_md: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_019.cleaned.md
csv: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_019.csv
tex: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_019.tex
agent_json: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_019.agent.json
crop: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_019.crop.png
verification_flags: []
```


Onset is a binary indicator = 0 in periods with no conflict events; = 1 in the first time period a district experiences a conflict; and missing in subsequent time periods. Termination is a binary indicator = 0 in periods of conflict; = 1 in the first period with no conflict; and missing in subsequent time periods. DIS is a binary variable indicating the presence (=1) or absence (=0) of a natural disaster event in the given district in the given time period. Disasters exclude droughts. Conley (1999) clustered standard errors, accounting for spatial correlation up to 500km and temporal correlation up to 1 period, are in parentheses. *** p &lt; 0.01, ** p &lt; 0.05, * p &lt; 0.1

Table B.12: Alternative distance cut-o ↵ s

|                   | (1) Conflict i,t   | (2) Conflict i,t   | (3) Conflict i,t   | (4) Conflict i,t   | (5) Conflict i,t   |
|-------------------|--------------------|--------------------|--------------------|--------------------|--------------------|
| DIS i,t           | -0.0016 (0.0026)   | -0.0032 (0.0027)   | -0.0028 (0.0028)   | -0.0025 (0.0029)   | -0.0027 (0.0030)   |
| DIS i,t   1       | -0.0047* (0.0025)  | -0.0057** (0.0026) | -0.0059** (0.0028) | -0.0058** (0.0028) | -0.0056** (0.0028) |
| NDIS i,t          | -0.0022 (0.0020)   | 0.0045** (0.0022)  | 0.0053** (0.0026)  | 0.0045 (0.0029)    | 0.0057* (0.0033)   |
| NDIS i,t   1      | -0.0007 (0.0019)   | 0.0027 (0.0022)    | 0.0054** (0.0026)  | 0.0086*** (0.0029) | 0.0105*** (0.0033) |
| Observations ↵    | 184,264            | 184,264 200km      | 184,264 300km      | 184,264 400km      | 184,264 500km      |
| Distance Cuto     | 100km              | YES                | YES                | YES                | YES                |
| District FE       | YES                |                    |                    |                    |                    |
| Country ⇥ Year FE | YES                | YES                | YES                | YES                | YES                |
| NConflict i,t     | YES                | YES                | YES                | YES                | YES                |
| NConflict i,t   1 | YES                | YES                | YES                | YES                | YES                |

```yaml
# pdf-reading table artifact
table_index: 20
page: 39
cleaned_md: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_020.cleaned.md
csv: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_020.csv
tex: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_020.tex
agent_json: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_020.agent.json
crop: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_020.crop.png
verification_flags: []
```


Conflict and DIS are binary variables indicating the presence (=1) or absence (=0) of a conflict resulting in at least one death, and natural disaster event, respectively, in the given district in the given time period. NDIS ( NConflict ) is a binary variable indicating the presence (=1) or absence (=0) of a natural disaster event (conflict), in any one of the district's neighbours, within the given time period. Neighbourhood is based on the altitudeadjusted inverse distance matrix, truncated at the indicated distance cut-o ↵ . Disasters exclude droughts. Conley (1999) clustered standard errors, accounting for spatial correlation up to 500km and temporal correlation up to 1 period, are in parentheses. *** p &lt; 0.01, ** p &lt; 0.05, * p &lt; 0.1

Table B.13: Alternative connectivity networks

| Connectivity                | (1) Contiguity     | (2) Ethnicity      | (3) Roads          | (4) Inverse Distance (no altitude adjusment)   |
|-----------------------------|--------------------|--------------------|--------------------|------------------------------------------------|
|                             | Conflict i,t       | Conflict i,t       | Conflict i,t       | Conflict i,t                                   |
| DIS i,t                     | -0.0007 (0.0029)   | -0.0024 (0.0030)   | -0.0032 (0.0030)   | -0.0027 (0.0030)                               |
| DIS i,t   1                 | -0.0058** (0.0028) | -0.0058** (0.0028) | -0.0064** (0.0028) | -0.0056** (0.0028)                             |
| NDIS i,t                    | -0.0017 (0.0024)   | -0.0006 (0.0024)   | 0.0053** (0.0021)  | 0.0057* (0.0033)                               |
| NDIS i,t   1                | 0.0025 (0.0025)    | 0.0019 (0.0025)    | 0.0040* (0.0021)   | 0.0105*** (0.0033)                             |
| Observations                | 184,264 NA         | 184,264 NA         | 184,264 500km      | 184,264 500km YES                              |
| Distance Cut-o ↵            | YES                | YES                | YES                |                                                |
| District FE Country Year FE | YES                |                    | YES                | YES                                            |
| ⇥                           |                    | YES                |                    |                                                |
| NConflict i,t               | YES                | YES                | YES                | YES                                            |
| NConflict i,t               | YES                | YES                | YES                | YES                                            |
| 1                           |                    |                    |                    |                                                |

```yaml
# pdf-reading table artifact
table_index: 21
page: 40
cleaned_md: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_021.cleaned.md
csv: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_021.csv
tex: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_021.tex
agent_json: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_021.agent.json
crop: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_021.crop.png
verification_flags: []
```


Conflict and DIS are binary variables indicating the presence (=1) or absence (=0) of a battle resulting in at least one death, an d natural disaster event, respectively, in the given district in the given time period. NDIS ( NConflict ) is a binary variable indicating the presence (=1) or absence (=0) of a natural disaster event (battle), in any one of the district's neighbours, defined as per contiguity (Column 1), ethnicity (Column 2), inverse road distance (Column 3) and inverse geodesic distance with no altitude adjustment (Column 4). The contiguity network identifies neighbours with whom district i shares a common border. The ethnicity network identifies whether the majority ethnic group (as per Murdock (1959)) in districts i and j are the same. The inverse road distance network is based on the Open Street Map data on major roads in Africa as of 2016, and is truncated at 500km. Disasters exclude droughts. present Conley (1999) clustered standard errors, accounting for spatial correlation up to 500km and temporal correlation up to 1 period, while () present country ⇥ year clustered standard errors. *** p &lt; 0.01, ** p &lt; 0.05, * p &lt; 0.1

Table B.14: Incorporating country connectivity networks

|                           | (1) Conflict i,t   | (2) Conflict i,t   | (3) State Conflict i,t   | (4) Non   State Conflict i,t   | (5) Onesided Conflict i,t   |
|---------------------------|--------------------|--------------------|--------------------------|--------------------------------|-----------------------------|
| DIS i,t                   | -0.0019            | -0.0016            | -0.0001                  | 0.0005                         | -0.0004                     |
| DIS i,t   1               | (0.0030) -0.0059** | (0.0030) -0.0059** | (0.0022) -0.0036*        | (0.0020) -0.0008               | (0.0019) -0.0043**          |
| NDIS i,t (within country) | -0.0004 (0.0035)   | -0.0002 (0.0035)   | -0.0003 (0.0028)         | -0.0022 (0.0017)               | 0.0011 (0.0021)             |
| NDIS i,t 1                | 0.0038 (0.0032)    | 0.0042 (0.0032)    | 0.0013                   | 0.0026* (0.0016)               | 0.0006                      |
|   (within country)        |                    |                    | (0.0026)                 |                                | (0.0022)                    |
| NDIS i,t                  |                    | 0.0039             | 0.0012                   | 0.0024*                        | -0.0003                     |
| (Outside country) NDIS    |                    | (0.0028)           | (0.0022)                 | (0.0015)                       | (0.0018)                    |
| i,t   1 (Outside country) |                    | 0.0055* (0.0028)   | 0.0016 (0.0022)          | 0.0021 (0.0015)                | 0.0024 (0.0019)             |
| Observations              |                    |                    |                          | 184,264                        | 184,264                     |
|                           | 184,264            | 184,264            | 184,264                  |                                |                             |
| Distance Cut-o ↵          | 500km              | 500km              | 500km                    | 500km                          | 500km                       |
| District FE               | YES                | YES                | YES                      | YES                            | YES                         |
| Country ⇥ Year FE         | YES                | YES                | YES                      | YES                            | YES                         |
| NConflict i,t             | YES                | YES                | YES                      | YES                            | YES                         |
| NConflict i,t   1         | YES                | YES                | YES                      | YES                            | YES                         |

```yaml
# pdf-reading table artifact
table_index: 22
page: 41
cleaned_md: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_022.cleaned.md
csv: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_022.csv
tex: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_022.tex
agent_json: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_022.agent.json
crop: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_022.crop.png
verification_flags: []
```


Conflict and DIS are binary variables indicating the presence (=1) or absence (=0) of a battle resulting in at least one death, an d natural disaster event, respectively, in the given district in the given time period. NDIS ( within country ) is a binary variable indicating the presence (=1) or absence (=0) of a natural disaster event, in any one of the district's neighbours, within 500km, and within country borders. NDIS outside country ) is a binary variable indicating the presence (=1) or absence (=0) of a natural disaster event, in any one of the district's neighbours,within 500km but outside country borders. Disasters exclude droughts. () present Conley (1999) clustered standard errors, accounting for spatial correlation up to 500km and temporal correlation up to 1 period. *** p &lt; 0.01, ** p &lt; 0.05, * p &lt; 0.1

Table B.15: Natural disasters and economic activity

|                   | (1) Light i,t   | (2) Conflict i,t   |
|-------------------|-----------------|--------------------|
| DIS i,t           | -0.0215         | -0.0024            |
|                   | (0.0258)        | (0.0027)           |
| DIS i,t   1       | 0.0066          | -0.0057**          |
| NDIS i,t          | 0.0260          | 0.0043             |
|                   | (0.0244)        | (0.0028)           |
| NDIS i,t   1      | -0.0083         | 0.0097***          |
|                   | (0.0256)        | (0.0029)           |
| Observations      | 166,432         | 166,432            |
| Distance Cuto ↵   | 500km           | 500km              |
| District FE       | YES             | YES                |
| Country ⇥ Year FE | YES             | YES                |
| Controls          | YES             | YES                |

```yaml
# pdf-reading table artifact
table_index: 23
page: 42
cleaned_md: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_023.cleaned.md
csv: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_023.csv
tex: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_023.tex
agent_json: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_023.agent.json
crop: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_023.crop.png
verification_flags: []
```


Disaster is a binary variable indicating the presence (=1) or absence (=0) of a natural disaster event in the given district in the given time period. NDIS is a binary variable indicating the presence (=1) or absence (=0) of a natural disaster event, in any one of the district's neighbours, within the given time period. Neighbourhood is based on the altitude-adjusted inverse distance matrix, truncated at 500km. Light represents the average value of night-time lights in the given district for the given time period. Controls for Column (1) are NLight i,t , NLight i,t   1 and Light i,t   1 . Controls for Column (2) are Light i,t , Conflict i,t   1 , NLight i,t , NLight i,t   1 , NConflict i,t and NConflict i,t   1 . Conley (1999) clustered standard errors, accounting for spatial correlation of up to 500km and temporal correlation up to 1 period, are in parentheses. *** p &lt; 0.01, ** p &lt; 0.05, * p &lt; 0.1

Table B.16: Heterogeneity by nighttime light, mining and agriculture

|                                                                    | (1) Z=Light Conflict i,t   | (2) Z=Light Conflict i,t                                     | (3) Z=Agri Conflict i,t   | (4) Z=Agri Conflict i,t                               | (5) Z=Mine Conflict i,t   | (6) Z=Mine Conflict i,t                             |
|--------------------------------------------------------------------|----------------------------|--------------------------------------------------------------|---------------------------|-------------------------------------------------------|---------------------------|-----------------------------------------------------|
| DIS i,t ⇥ No Z i                                                   | 0.0067                     | 0.0070                                                       | 0.0003                    | -0.0008                                               | -0.0032                   | -0.0025                                             |
|                                                                    | (0.0045)                   | (0.0047)                                                     | (0.0044)                  | (0.0044)                                              | (0.0076)                  | (0.0073) -0.0003                                    |
| DIS i,t ⇥ Low Z i                                                  | -0.0049 (0.0037)           | -0.0055 (0.0037)                                             | -0.0042 (0.0037)          | -0.0051 (0.0037) -0.0021                              | 0.0006 (0.0073) 0.0010    | (0.0071)                                            |
| DIS i,t ⇥ High Z i                                                 | -0.0053 (0.0062)           | -0.0051 (0.0061)                                             | -0.0027 (0.0043)          | 0.0023 (0.0043)                                       | -0.0018                   | -0.0014                                             |
| DIS i,t   1 ⇥ No Z i                                               | 0.0071*                    | 0.0088**                                                     |                           | (0.0043)                                              | (0.0071)                  | (0.0073)                                            |
|                                                                    | (0.0042)                   | (0.0042)                                                     | 0.0027 (0.0042)           |                                                       | (0.0076)                  | -0.0005                                             |
|                                                                    | -0.0080**                  | -0.0096***                                                   | -0.0087**                 | -0.0095***                                            | -0.0033                   | (0.0074) -0.0049                                    |
| DIS i,t   1 ⇥ Low Z i DIS i,t   1 ⇥ High Z i                       | (0.0037) -0.0081           | (0.0037) -0.0067                                             | (0.0036) -0.0074*         | (0.0036) -0.0075*                                     | (0.0074) -0.0113*         | (0.0071) -0.0114*                                   |
| NDIS i,t Low Z i                                                   |                            | (0.0033) 0.0049                                              |                           | (0.0035) 0.0070** (0.0035)                            |                           | (0.0062) 0.0054                                     |
| ⇥ NDIS i,t ⇥ High Z i                                              |                            | (0.0039) 0.0060 (0.0046) -0.0045 (0.0037) 0.0137*** (0.0039) |                           | 0.0020 (0.0046) 0.0093*** (0.0036) 0.0115*** (0.0035) |                           | (0.0061)                                            |
| NDIS i,t   1 ⇥ No Z i NDIS i,t   1 ⇥ Low Z i NDIS i,t   1 ⇥ High Z |                            | 0.0071 (0.0046)                                              | 184,264                   | 0.0109** (0.0045) 184,264                             |                           | 0.0132** (0.0066) 0.0143** (0.0061) 0.0094 (0.0072) |
| NDIS i,t No Z i                                                    | (0.0060)                   | (0.0059) 0.0016                                              | (0.0040)                  | (0.0039) 0.0093***                                    | (0.0067) 184,264          | (0.0068) 0.0001 -0.0039                             |
| ⇥                                                                  | YES                        | 184,264 YES                                                  |                           | YES                                                   | YES                       | (0.0062) YES                                        |
|                                                                    |                            | YES                                                          |                           | YES                                                   |                           | YES                                                 |
| Observations District FE Country-Year FE                           | 184,264                    |                                                              | YES                       |                                                       | YES                       | 184,264                                             |
|                                                                    | YES                        |                                                              | YES                       | YES                                                   | YES                       |                                                     |
| NConflict i,t                                                      | YES                        | YES                                                          |                           |                                                       |                           | YES                                                 |
| NConflict i,t 1                                                    | YES                        |                                                              | YES                       |                                                       |                           |                                                     |
|                                                                    |                            | YES                                                          | YES                       | YES                                                   | YES                       | YES                                                 |

```yaml
# pdf-reading table artifact
table_index: 24
page: 43
cleaned_md: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_024.cleaned.md
csv: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_024.csv
tex: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_024.tex
agent_json: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_024.agent.json
crop: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_024.crop.png
verification_flags: []
```


 

Conflict and DIS are binary variables indicating the presence (=1) or absence (=0) of a conflict resulting in at least one death, and natural disaster event, respectively, in the given district in the given time period. NDIS ( NConflict ) is a binary variable indicating the presence (=1) or absence (=0) of a natural disaster event (conflict), in any one of the district's neighbours. Disasters exclude droughts. The set of districts is divided as no, low or high levels of activity based on binary indicators that capture the intensity of Nightttime Light, Mining and Agricultural activity. () present Conley (1999) clustered standard errors, accounting for spatial correlation up to 500km and temporal correlation up to 1 period. *** p &lt; 0.01, ** p &lt; 0.05, * p &lt; 0.1

Table B.17: Estimates by OFDA receipt-status of natural disasters

|                    | (1) Conflict i,t          |
|--------------------|---------------------------|
| DIS i,t            | -0.0030 (0.0033)          |
| DIS i,t ⇥ Aid      | 0.0037 (0.0070)           |
| DIS i,t   1        | -0.0078** (0.0031)        |
| DIS i,t   1 ⇥ Aid  | 0.0125* (0.0068)          |
| NDIS i,t           | 0.0063*                   |
| NDIS i,t ⇥ Aid     | (0.0034) -0.0034 (0.0041) |
| NDIS i,t   1       | 0.0128*** (0.0035)        |
| NDIS i,t   1 ⇥ Aid | -0.0136*** (0.0041)       |
| Observations       | 184,264                   |
| Distance Cut-o ↵   | 500km                     |
| District FE        | YES                       |
| Country ⇥ Year FE  | YES                       |
| NConflict i,t      | YES                       |
| NConflict i,t   1  | YES                       |

```yaml
# pdf-reading table artifact
table_index: 25
page: 44
cleaned_md: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_025.cleaned.md
csv: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_025.csv
tex: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_025.tex
agent_json: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_025.agent.json
crop: /Users/billytulungen/PhD Project/5. main literature/1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.tables/table_025.crop.png
verification_flags: []
```


Conflict and DIS are binary variables indicating the presence (=1) or absence (=0) of a conflict resulting in at least one death, and natural disaster event, respectively, in the given district in the given time period. NDIS ( NConflict ) is a binary variable indicating the presence (=1) or absence (=0) of a natural disaster event (conflict), in any one of the district's neighbours. Disasters exclude droughts. Aid is a binary indicator that identifies whether or not the natural disaster, whether in district i or in the neighbouring districts, received foreign aid from the OFDA. () present Conley (1999) clustered standard errors, accounting for spatial correlation up to 500km and temporal correlation up to 1 period. *** p &lt; 0.01, ** p &lt; 0.05, * p &lt; 0.1

## C A possible theoretical mechanism

In this section, we provide a possible mechanism of our empirical results, which show how a negative shock on a district negatively a ↵ ects the battle on this district, but also a ↵ ects the neighbouring districts.

## C.1 The general model

Players, districts, and battles Consider a set of players (which can be local military forces or militia) and di ↵ erent possible battles between them. The network represents the nodes (players) and the links (battles) between them. We use n = 1 , 2 , 3 , · · · , i, j, · · · , to denote players and ↵ = a, b, c, · · · , to denote battles. The set of players is denoted by N , with N = |N|   2, and the set of battles by T , with T = |T |   1.

Network We use an N ⇥ T matrix   = (   ↵ i ) to represent the battle structure. Specifically, we let   ↵ i = 1 if player i is part of battle ↵ ; otherwise   ↵ i = 0. Each player can be part of multiple battles and di ↵ erent battles may involve di ↵ erent subsets of players. Let N ↵ = { i 2 N :   ↵ i = 1 } ✓ N denote the set of participants (players) in battle ↵ . Let n ↵ = |N ↵ |   2 denote its cardinality. Similarly, let T i = { ↵ 2 T :   ↵ i = 1 } ✓ T denote the set of battles that player i takes part in. Let t i = |T i |   1 denote the cardinality. Clearly, i 2 N ↵ if and only if ↵ 2 T i .

Consider the following figure, which represents a star network:

Figure C.1: A star network

<!-- image -->

The matrix   representing the network depicted in Figure C.1 is given by:

<!-- formula-not-decoded -->

where rows correspond to players and columns to battles. We see that player 1 engages in a battle with players 2 and 3; whereas, player 2 engages in battle a with player 1 and player 3 engages in battle b with player 1. We have: N = { 1 , 2 , 3 } , T = { a, b } , N a = { 1 , 2 } , N b = { 1 , 3 } , T 1 = { a, b } , T 2 = { a } , T 3 = { b } .

Districts From the network, we can aggregate the players and the battles to obtain a district . Thus, a district corresponds to a battle and we assume that, in each district, only one battle can take place. We can define a connectivity matrix ⌦ =( ! ab ) such that ! ab 2 [0 , 1] if a link exists between two districts a and b and ! ab = 0 otherwise. For example, in the star network of Figure C.1, there are two districts: district a , which encompasses players 1 and 2 and where battle a takes place, and district b , which is made of players 1 and 3, and where battle b takes place, so that ! ab &gt; 0. This can be represented as follows:

Figure C.2: A star network

<!-- image -->

Of course, any other district representation can be made from Figure C.1. In the empirical analysis, a district was defined by its geographical position and there will be a link between two districts if there is a major road between them and thus ! ab &gt; 0. 5 For exam-

5 In the empirical analysis, we also used the inverse distance between two districts to define a link between them.

ple, in Figure C.2, there are two districts a and b and they are geographically adjacent to each other (i.e., there is a major road between them). In that case, there are two layers of proximity, which involve di ↵ erent actors: ( i ) the Conflict proximity where, as in Figure C.1, a link is when two players have a battle with each other; this is captured by the matrix   , ( ii ) the geographical proximity where, as in Figure C.2, there is a link between two districts when they are spatially adjacent to each other; this is captured by the matrix ⌦ .

Payo ↵ s Taking the battle structure   as given, player i 's strategy is to choose a nonnegative e ↵ ort x ↵ i for each battle ↵ 2 T i she is involved in. Thus, player i 's strategy is a vector x i = { x ↵ i } ↵ 2 T i 2 R t i + . Given player i 's strategy x i , we denote x = ( x 1 , · · · , x n ) 2 R ¯ n + as the whole strategy profile, and x ↵ = { x ↵ i } i 2 N ↵ 2 R n a + as the e ↵ ort vector in battle ↵ . Here ¯ n = P ↵ 2 T n ↵ = P i 2 N t i = P i 2 N , ↵ 2 T   ↵ i denote the dimension of strategy profile x .

The payo ↵ function of player i 2 N is equal to:

<!-- formula-not-decoded -->

which is just the net expected value of winning the battle(s). Indeed, in (C.1), p ↵ i ( x ↵ ) is the probability of winning battle ↵ for player i . It is given by the following Tullock CSF:

<!-- formula-not-decoded -->

Moreover, each battle ↵ generates a benefit v ↵ &gt; 0 for the player who wins the battle. This value might vary across battles. Finally, there is a total cost of C i ( x i ), which depends on all the e ↵ orts player i exerts in each battle she is involved in.

Note that, in the data (Section 2), we only observe the total battle at the district level and the geographical link between districts and analyze how a negative shock (disaster) on a district a ↵ ects the total battle in the di ↵ erent districts that are spatially connected. We do

not, however, observe the players involved in battles in each district. Consider Figure C.2. In our model, this translates by studying how a decrease in v a (the value of battle a ) a ↵ ects x a 1 + x a 2 , the total battle in district a , and x b 1 + x b 3 , the total battle in the (spatially) adjacent district b .

Nash equilibrium Let us solve the Nash equilibrium of this game for any network and any player. We are interested in the pure strategy Nash equilibrium of this battle game. A strategy profile x ⇤ = ( x ⇤ 1 , · · · , x ⇤ n ) is an equilibrium of the battle game if for every player i 2 N ,

<!-- formula-not-decoded -->

This model is very general because it incorporates any network structure, the best response functions are non-linear but, more importantly, each agent is involved in many battles. We can still show that the equilibrium exists and is unique for any network structure and give conditions for which the equilibrium e ↵ orts are strictly positive. It is, however, di   -cult to explicitly characterize the Nash equilibrium of this game and to derive comparative statics results. Because we want to provide a mechanism of our empirical results, we would like to derive some properties of this equilibrium for specific networks that we could test empirically. We will mainly consider the star network of Figure C.1 or Figure C.2 because it is tractable and still provides all the intuition we need for our empirical analysis. 6

The key aspect of our model is that agents are involved in many battles . This will explain why, after a negative shock, such as a disaster, agents shift their e ↵ ort to other battles and can, thus, explain the propagation of shocks in path-connected districts. We can derive abstract comparative statics results for general network structures but, to understand how a shock propagates to other districts, we need to focus on specific networks.

6 In Section C.3, we provide similar results for a line network with more agents and more battles.

## C.2 Star network

## C.2.1 The model

Consider the star network depicted in Figure C.1 where ↵ = a, b (two battles and three players). Given the network structure, the strategies of the players are: x 1 = ( x a 1 , x b 1 ), x 2 = ( x a 2 ) and x 3 = ( x b 3 ). To keep the model tractable, we assume that the cost function is quadratic so that each player's payo ↵ can be written as:

<!-- formula-not-decoded -->

## C.2.2 Equilibrium analysis

Even in this simple network structure, closed-form expressions of the Nash equilibrium e ↵ orts are not possible, but we can use the first-order conditions (FOCs) of players to characterize the Nash equilibrium. Let

<!-- formula-not-decoded -->

<!-- formula-not-decoded -->

<!-- formula-not-decoded -->

<!-- formula-not-decoded -->

We have the following results: 7

Proposition 1. Consider the star network depicted in Figure C.1 and the payo ↵ functions given by (C.4) . Then, there exists a unique interior Nash equilibrium ( x a ⇤ 1 , x b ⇤ 1 , x a ⇤ 2 , x a ⇤ 3 ) that simultaneously solves:

<!-- formula-not-decoded -->

Given the existence, uniqueness, and interiority of the Nash equilibrium, we are interested in the e ↵ ect on the shock of the valuations v a and v b on the battle levels of each district. Note that the system (C.9) is highly non-linear and, therefore, there are no explicit expressions for the equilibrium. Instead, we apply the implicit function theorem to the system (C.9) in order to derive the comparative statics results. Before performing these exercises, the following lemma will help us interpret our results.

Lemma 1. For v &gt; 0 , s &gt; 0 , define

<!-- formula-not-decoded -->

For each y &gt; 0 , there exists a unique maximizer x ⇤ ( y ) = arg max x&gt; 0 z ( x, y ) . Moreover, x ⇤ ( y ) is first increasing, then decreasing in y with sign ⇣ @ x ⇤ @ y ⌘ = sign ( x ⇤   y ) .

We can see from equations (C.5)-(C.8) that Lemma 1 describes the best response function x ⇤ ( · ). In particular, Lemma 1 shows that x ⇤ ( · ) first increases with y up to the maximum, which occurs at x ⇤ = y , and then decreases. There is therefore a non-monotonic bell shaped

7 All the proofs of the theoretical model can be found in Appendix C.5.

relationship between the e ↵ orts of two players involved in the same battle. Figure C.3 depicts this relationship.

<!-- image -->

To see the implication of this Lemma, for example, consider the first-order condition of x a 2 , that is, F 3 ( x a ⇤ 1 , x a ⇤ 2 ) = 0. Using Lemma 1, we know that the sign of @ x a ⇤ 2 @ x a 1 is the same as the sign of ( x a ⇤ 2   x a ⇤ 1 ) and that the relationship is bell-shaped where the maximum occurs at x a ⇤ 2 = x a ⇤ 1 . Indeed, when x a ⇤ 1 &lt; x a ⇤ 2 , which means that player 1 is 'weak' because p a 2 ( x a 1 , x a 2 ) = x a 2 / ( x a 1 + x a 2 ), the probability of winning battle a for player 2, is greater than 50%, then player 2's best response to an increase of x a ⇤ 1 , is to increase her e ↵ ort x a 2 . By contrast, when x a ⇤ 1 &gt; x a ⇤ 2 , we are on the decreasing part of the relationship because player 2 is now the 'weak'player in battle a because she has a lower chance of winning the battle. Therefore, when player 1 increases her e ↵ ort, player 2's best response is to decrease her e ↵ ort. Indeed, player 2 knows that her marginal chance of winning the battle is lower and thus basically gives up by reducing her e ↵ ort.

Observe that Lemma 1 provides the best response function of a player within an isolated battle and, hence, abstracts from the general equilibrium e ↵ ects, that is, the link between battles through the cost function. In our model, a player may have multiple battles, For example, for player 1, who is involved in battles a and b , her cost function, C 1 ( x a 1 , x b 1 ) = s 1 2 ( x a 1 + x b 1 ) 2 , is convex in her total e ↵ ort x a 1 + x b 1 . This implies that increasing e ↵ ort in one

battle leads to higher marginal cost of e ↵ ort in the other battle, that is, @ 2 C 1 @ x a 1 @ x b 1 = s 1 &gt; 0. This is not captured by Lemma 1, but we need to take this into account in the calculation of our comparative statics results.

## C.2.3 Comparative statics: Negative shock on a district

As stated above, we do not observe the players involved in each battle in each district in the data. However, we observe the total battle in each district. Consider Figure C.2. In this section, we will study how a decrease in v a , i.e., a negative shock on district a , a ↵ ects x a 1 + x a 2 , the total battle in district a , and x b 1 + x b 3 , the total battle in the (spatially) adjacent district b . 8 To understand the mechanism behind the results, we will also study how a decrease in v a a ↵ ects the e ↵ ort of each player involved in each battle.

Proposition 2. Consider the star network depicted in Figures C.1 and C.2 and the payo ↵ functions given by (C.4) . When v a , the value of battle a , decreases,

1. both players 1 and 2 decrease their e ↵ orts in battle a , that is, @ x a ⇤ 1 @ v a &gt; 0 and @ x a ⇤ 2 @ v a &gt; 0 ,
2. the total battle intensity in district a reduces, that is, @ ( x a ⇤ 1 + x a ⇤ 2 ) @ v a &gt; 0 ,
3. player 1 increases her e ↵ ort in battle b , that is, @ x b ⇤ 1 @ v a &lt; 0 ,
4. the total e ↵ ort of players involved in battles a and b decreases, that is, @ ( x a ⇤ 1 + x b ⇤ 1 ) @ v a &gt; 0 ,
5. the e ↵ ect on the e ↵ ort of player 3 in battle b is ambiguous, that is, @ x b ⇤ 3 @ v a T 0 . Particularly, sign @ x b ⇤ 3 @ v a = sign ( x b ⇤ 1   x b ⇤ 3 ) .
6. the total battle intensity in district b increases, that is, @ ( x b ⇤ 1 + x b ⇤ 3 ) @ v a &lt; 0 .

8 Without loss of generality, we focus on district a as the analysis for district b is similar because of the symmetry of the locations of these two districts.

The first result of this proposition is straightforward. When v a , the value of battle a , decreases, both players involved in battle a spend less e ↵ ort in that battle and, thus, x a 1 and x a 2 decrease. This leads to the fact that the total e ↵ ort in battle a is reduced (result 2).

Moreover, because C 1 ( x a 1 , x a 2 ), player 1's cost, and v b , the value of battle b , are fixed, player 1's incentive in battle b is higher because lower x a 1 decreases her marginal cost in battle b . Indeed, e ↵ orts x a 1 and x b 1 are strategic substitutes because

<!-- formula-not-decoded -->

consequently, when v a decreases, player 1 increases x b 1 , her e ↵ ort in battle b (result 3). However, the aggregate e ↵ ort of player 1 still goes down as the decrease in battle a dominates the increase in battle b (result 4).

The fifth result of this proposition is more complex and one needs to use Lemma 1 to understand this result. Indeed, when v a decreases, player 1 decreases her e ↵ ort in battle a and increases x b 1 , her e ↵ ort in battle b . However, player 3's e ↵ ort in battle b , depends on whether she is 'weak'or 'strong'in that battle. By the Chain rule,

<!-- formula-not-decoded -->

By Lemma 1, sign @ x b ⇤ 3 @ x b ⇤ 1 = sign ( x b ⇤ 3   x b ⇤ 1 ), therefore, sign @ x b ⇤ 3 @ v a = sign ( x b ⇤ 1   x b ⇤ 3 ). Intuitively, if player 3 is 'weak', for example, because she has a very high marginal cost s 3 , so that her e ↵ ort x b ⇤ 3 is lower than x b ⇤ 1 , then a decrease in v a will increase player 1's e ↵ ort in battle b x b ⇤ 1 . As a best response, player 3 lowers her e ↵ ort x b ⇤ 3 . The opposite occurs if player 3 is 'strong'in battle b .

The last result, where the intensity of the total battle in district b reduces, is because

the direct e ↵ ect of a decrease in v a on battle a for player 1 is stronger than the indirect e ↵ ect on battle b for player 3, even when the latter leads to more e ↵ ort.

In summary, a negative shock to district a (i.e., a decrease in v a ) leads to a smaller battle in district a but a bigger battle in district b . Player 1's total e ↵ ort decreases whereas player 3's e ↵ ort can increase or decrease. The first result demonstrates that a negative local shock on district a has an e ↵ ect on the adjacent district b through the general equilibrium e ↵ ect. The mechanism behind this result is that the central player (or the player involved in many battles) must re-allocate e ↵ orts in both battles in order to maximize total payo ↵ , whereas other players must respond optimally.

In Figure C.4, we illustrate our results by plotting the four e ↵ orts of the di ↵ erent players when v a increases. 9 Consistent with Proposition 2, an increase in v a leads to a big increase for the players in district a , that is both x a 2 , the e ↵ ort of player 2 in battle a (blue curve) and x a 1 , the e ↵ ort of player 1 in battle a (red curve) increase. We can also see that the e ↵ ect of an increase of v a is much smaller for the adjacent district b because x b 1 (dotted orange curve) slightly decreases, whereas x b 3 (solid black curve) is nearly una ↵ ected. This is because, in this example, the e ↵ ect of v a does not spill over to player 3 involved in another battle.

9 We use the following values for the parameters: v b = 1, s 1 = 0 . 35, s 2 = 0 . 35, and s 3 = 0 . 7.

Figure C.4: The e ↵ ect of an increase of v a on the e ↵ ort of each agent involved in battles in the network described in Figure C.1

<!-- image -->

More generally, our comparative statics results highlight the importance of three aspects of the model: ( i ) the cost linkage for a player/district participating in multiple battles, ( ii ) the relative position of a district within a given battle, and ( iii ) the non-monotonic best response function of each player.

## C.3 More complex network structure: A line network

Consider the following figure, which represents a line network with four players and three battles:

Figure C.5: A line network with four players and three battles

<!-- image -->

Observe that this network is similar to the one depicted in Figure C.1; however, we added a link between players 2 and 4 and battle c.

The matrix   representing the network depicted in Figure C.5 is given by:

<!-- formula-not-decoded -->

where rows correspond to players and columns to battles. We have: N = { 1 , 2 , 3 , 4 } , T = { a, b, c } , N a = { 1 , 2 } , N b = { 1 , 3 } , N c = { 2 , 4 } , T 1 = { a, b } , T 2 = { a, c } , T 3 = { b } , and T 4 = { c } .

Districts From the network, we can aggregate the players and the battles to obtain a district. In the line network of Figure C.5, there can be four districts, each corresponding to a battle: districts a, b, c, d . This network with districts can be represented as follows:

Figure C.6: A line network with three districts

<!-- image -->

As stated above, in the data, we only observe the total conflict at the district level and the geographical link between districts. In our model, let us study how a decrease in v b , a negative shock on district b (disaster) a ↵ ects the total conflict in the di ↵ erent districts a, b, c . In particular, we would like to show how a decreases in v b (district located at the extreme right of the line network) a ↵ ects the total conflict x c 2 + x c 4 in district c (district located at the extreme left of the line network), even if districts b and c are not adjacent and involved di ↵ erent agents.

As above, to keep the model tractable, we assume that the cost function is quadratic; hence, each player's payo ↵ can be written as:

<!-- formula-not-decoded -->

We have the following result: 10

Proposition 3. Consider the line network depicted in Figures C.5 and C.6 and the payo ↵ functions given by (C.12) . When v b , the value of battle b , decreases,

1. both players 1 and 3 decrease their e ↵ orts in battle b , that is, @ x b ⇤ 1 @ v b &gt; 0 and @ x b ⇤ 3 @ v b &gt; 0 , and the total battle intensity in district b is reduced, that is, @ ( x b ⇤ 1 + x b ⇤ 3 ) @ v b &gt; 0 ;
2. player 1 increases her e ↵ ort in battle a , that is, @ x a ⇤ 1 @ v b &lt; 0 , but her total e ↵ ort decreases, that is, @ ( x a ⇤ 1 + x b ⇤ 1 ) @ v a &gt; 0 ;
3. the e ↵ ect on the e ↵ ort of player 2 in battle a and in battle c as well as on her total e ↵ ort is ambiguous. Particularly, sign @ x a ⇤ 2 @ v b = sign ( x a ⇤ 1   x a ⇤ 2 ) , sign @ x c ⇤ 2 @ v b = sign ( x a ⇤ 2   x a ⇤ 1 ) , and sign @ ( x a ⇤ 2 + x c ⇤ 2 ) @ v b = sign ( x a ⇤ 1   x a ⇤ 2 ) ;
4. the total battle intensity in district a increases, that is, @ ( x a ⇤ 1 + x a ⇤ 2 ) @ v b &lt; 0 .
5. the e ↵ ect on the e ↵ ort of player 4 in battle c as well as the total e ↵ ect on battle c is ambiguous. Particularly, sign @ x c ⇤ 4 @ v b = sign ( x a ⇤ 1   x a ⇤ 2 )( x c ⇤ 2   x c ⇤ 4 ) and sign @ ( x c ⇤ 2 + x c ⇤ 4 ) @ v b = sign ( x a ⇤ 2   x a ⇤ 1 ) .

10 Even though it is more cumbersome, the proof of Proposition 3 is similar to that of Proposition 2 and is thus omitted.

The results of this proposition are similar to that of Proposition 2 since the e ↵ ect of a negative shock on the district negatively a ↵ ects the e ↵ orts of the agents involved in this district and, thus, the total conflict in this district (part 1), but it also propagates to other districts, depending on the origin of the shock (i.e., how far a district is located from the district that experiences the shock) and whether a player is 'weak' or 'strong' in the battle she is involved in. This is a general pattern that holds whenever the network does not have a cycle; for example, a tree network.

Interestingly, because the network depicted in Figure C.5 is longer than the one in Figure C.1, Proposition 3 shows that a negative shock (such as a natural disaster) in district b , located at the extreme right of the network, a ↵ ects the e ↵ ort of agent 4, located at the extreme left of the network, and thus the conflict in district c , which is not adjacent to district b . Indeed, some agents are involved in two battles. Thus, when deciding how much e ↵ ort to devote to each battle/district, they evaluate their relative strength and their relative chances of winning a battle and decide to exert more e ↵ ort in battles they have the highest chances of winning. However, when there is a negative shock in a given district, the value of winning a battle goes down and thus agents shift their e ↵ ort to the other battle they are involved in. For example, when v b decreases, agent 1 decreases her e ↵ ort in battle b but increases it in battle a . This negative shock propagates to other agents and battles who are path-connected in the network but has a lower e ↵ ect on them. This is why a decrease of v b a ↵ ects the e ↵ ort of agent 4 but the agent 4's e ↵ ort will increase or decrease depending her relative strength compared to agent 2, who is involved in the same battle as agent 4 (battle c ), but also on the relative strength of agent 2 compared to agent 1 in battle a (part 5 of Proposition 3). This is the propagation of the shock on district b , which first directly a ↵ ects the agents involved in district b , that is, agents 1 and 3, and then indirectly a ↵ ects the other path-connected agents, that is, first, agent 2, who is in conflict with agent 1 in battle a and, then, agent 4, who is in conflict with agent 2 in battle c .

## C.4 Discussion

## C.4.1 Mechanism consistent with our model

Even though our model is based on a very specific network structure (the star and the line network), we believe that the intuition and the prediction of the model carry over qualitatively to more complex network structures. Thus, our model is able to provide a simple mechanism that explains ( i ) how a negative shock (a natural disaster in the data) on a given district negatively a ↵ ects the total battle in this district and ( ii ) how this negative shock a ↵ ects the total battle in the (spatially) adjacent districts. Our model shows that ( i ) when a natural disaster occurs in a district, the agents involved in a conflict in this district will decrease their e ↵ ort because there are less resources to grab. Consequently, ( ii ) these agents will shift their e ↵ ort to spatially adjacent districts, thereby increasing the conflict in these districts; the e ↵ ect will fade away for districts located further away from the district directly a ↵ ected by the disaster. Our model also predicts that the intensity of the conflict in spatially adjacent districts will depend on the relatively strength of the agents involved in the conflicts in these districts. Another prediction of our model is that more 'valuable' districts (higher v ↵ ), that is, districts with more economic activity, agricultural land, or mineral mines are more likely to be worth fighting over, to capture local rents from economic activity or mineral resources or for strategic reasons. If a disaster hits those districts, the damages are likely to be higher and therefore the benefits of fighting might be lower as well.

Our empirical results are in accordance with the predictions of the model. First, ( i ) we show in Table 1 and Figure A.4 that the occurrence of a natural disaster in a district reduces the battle probability in this district. Moreover, ( ii ) in Table 1, we show that the occurrence of a natural disaster in a given district leads to a positive and significant battle spillovers to districts that are linked by major road network and geographic proximity. Finally, in Figure 1(b), we show that the battle di ↵ usion occurs if the neighboring district is an agricultural

district.

## C.4.2 Other possible mechanisms

First, when interpreting the negative e ↵ ect of a natural disaster in a district on fighting in that district, two interpretations are possible: 'incapacitation' or an 'economic loss' channel. Incapacitation means that if there is a flood, then nobody can fight. Economic loss would mean that the shock decreases the value of production in that district. In our empirical analysis, we showed the floods are the most prominent type of natural disaster in our sample (see Table A.1). This means that we have an incapacitation e ↵ ect (at least in the short run), because it makes it impossible for conflicts to operate.

Our model only o ↵ ers one possible mechanism, that is, when there is a negative shock (e.g., floods) in a district, central players relocate their forces and thus spread the conflicts to path-connected districts. From our empirical analysis, it is hard to infer whether rebels relocate because fighting has become complicated or simply because their targets have moved. Other mechanisms may be at work. For example, it is possible that, following a negative shock, populations may migrate in response to these shocks. Indeed, a natural disaster that a ✏ icts an area may produce a wave of refugees and movement of people who subsequently heighten frictions and escalate violence in another adjacent areas. Given that we have aggregate data, we cannot test whether this mechanism or the one proposed by our model is at work.

## C.5 Proofs of the Theoretical Model

Proof of Proposition 1 : The existence and uniqueness result of the Nash equilibrium result of this proposition follows directly from Theorems 1 and 2 in Xu et al. (2022). Indeed, the cost function is quadratic, and therefore convex and strongly monotone, and

the Tullock contest success function (CSF), given by (C.2), satisfies the assumption on the CSF assumption in Xu et al. (2022). This shows the existence and uniqueness of the Nash equilibrium. Moreover, Xu et al. (2022) also show the unique equilibrium satisfies the property that every conflict contains at least two contestants with positive e ↵ orts. Since, in the star depicted in Figure C.1, each conflict only has two contestants, this unique equilibrium is interior. 2

Proof of Lemma 1: It is easily verified that @ 2 z ( x,y ) @ x 2 &lt; 0 so that z is strictly concave in x . Moreover,

<!-- formula-not-decoded -->

<!-- formula-not-decoded -->

so there exists a unique x ⇤ ( y ) such that @ z @ x ( x ⇤ ( y ) , y ) = 0. Clearly such x ⇤ is the maximizer by the concavity of z .

Moreover, by the implicit function theorem,

<!-- formula-not-decoded -->

<!-- formula-not-decoded -->

<!-- formula-not-decoded -->

This completes the proof of the lemma.

and

Since so

2

Proof of Proposition 2 : By applying the implicit function theorem to system (C.9) for the parameter v a , we obtain:

<!-- formula-not-decoded -->

<!-- formula-not-decoded -->

<!-- formula-not-decoded -->

<!-- formula-not-decoded -->

Note that M is just the Jacobian matrix of system (C.9) with respect to ( x a 1 , x b 1 , x a 2 , x b 3 ).

where with

We can easily verify that the sign of the determinant of M is given by:

<!-- formula-not-decoded -->

We apply the Cramer's rule to compute each component of the left-hand side (LHS) of (C.13). After some simplifications, we obtain:

<!-- formula-not-decoded -->

<!-- formula-not-decoded -->

<!-- formula-not-decoded -->

<!-- formula-not-decoded -->

<!-- formula-not-decoded -->

<!-- formula-not-decoded -->

This completes the proof of the proposition.

2