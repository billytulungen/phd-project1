# Referee report: "Earthquakes and Communal Conflict: Evidence from Indonesian Villages" (v2, November 2026)

Target journal: World Development (Tier C in `publication-bar.md`). Second verdict: Journal of Development Economics (Tier B).

Basis of this report. I read `6. paper/main.tex` and the rendered `main.pdf` (45 pages) in full before opening any internal report. I then read `1. dofiles/c02_estimasi.py`, `c00_konfig.py`, `c03_honestdid.do`, `c04_boottest.do`, every result CSV in `5. output/tables/`, the logs in `2. log/`, `quality_reports/PAP_v2.md` and `log_deviasi_v2.md`. I did not re-run any code; "verified" below means the printed number traces to a CSV or log line in the package, "unverified" means it does not. Nothing in the paper or the code was edited.

## 1. What the paper does

Seven Indonesian earthquakes (2006–2023) are linked to seven PODES waves. Within each earthquake, village units shaken at MMI ≥ VII are compared with units in the same province shaken at IV–V, in the change in the village head's yes/no report of a mass fight between the wave before and the wave after. The equal-weight average over episodes is −0.47 pp, interval [−3.79; 2.68], on a baseline of 3.57 percent. A conditional (ANCOVA) estimator gives −1.38 [−2.95; 0.83]. The first stage, observable for four episodes, is +51 pp. No mechanism or moderator passes the multiple-testing rule. The paper calls its contribution a bound.

The work is careful and unusually candid. The replication chain is clean: all nine tables in `6. paper/tables/` are byte-identical to `5. output/tables/`, the independent recomputation in `c08_cek_independen.csv` matches to four decimals, and the PAP hash printed in Appendix C equals `shasum PAP_v2.md` (verified). My concerns are about what the result means, about one identification diagnostic the paper averages away, and about how the inference is described.

## 2. Desk-reject screen

World Development.
1. Sent out from the abstract and introduction? Uncertain, roughly even odds. The trigger is the abstract's own last sentence ("can discipline claims of large increases ... but not claims of moderate effects in either direction") next to "No pre-registered mechanism or heterogeneity test survives". An editor reads that as an uninformative null. The introduction's opening promise (two literatures disagree in sign; "which prediction holds ... is an empirical matter") is not kept by the paper, which the Limitations section admits (line 349).
2. In the journal's conversation? Yes. De Juan, Pierskalla and Schwarz (2020, WD 126) on aid and social conflict after the Nepal earthquake, and Silverio-Murillo et al. (2024, WD 182) on earthquakes and crime; also Bai and Li (2021, WD 138). All three are cited.
3. Design acceptable to WD referees today? Yes in form. Within-earthquake intensity, shock-level inference, pre-trend power and sensitivity analysis exceed what most WD disaster and conflict papers offer. The problem is informativeness, not acceptability.

Journal of Development Economics.
1. Sent out? No. A bound that excludes only increases above 75 percent of the baseline, with a minimum detectable effect of 107 percent and no mechanism, would be desk-rejected.
2. In the journal's conversation? Only loosely. JDE's disaster papers concern economic outcomes (Caruso and Miller 2015; Kirchberger 2017; Cinque, Gehrke and Reiners 2026, the last cited here). Its conflict papers rest on many shocks and high-frequency geocoded events. I cite the first two from memory and they should be checked before use.
3. Design acceptable? The gradient is, the power is not. Seven episodes with a triennial binary outcome cannot meet the bar "credible to the field's best referees" for a null.

## 3. Main concerns

### 3.1 The confirmatory result does not discriminate among the positions the paper sets up, and the "bound" framing overstates what is delivered

The interval runs from −106 to +75 percent of the baseline. Every effect size the paper cites (15 percent rise in assault in Mexico, 30 percent fall in burglary in Chile, the Nepal declines) lies inside it, as line 349 says. No study in the paper's own literature review claims an increase of 75 percent in village communal violence, so the excluded region is one nobody defended. The introduction nevertheless opens by promising to settle a sign dispute, and the contribution sentence (line 61) says the design "separates" the paper from earlier studies. Under the project's own rule (CLAUDE.md §8.3) this is a promise larger than the content.

The paper does contain more informative pre-specified quantities, but treats them as footnotes: the conditional estimator (randomization SD 1.00 against 1.74), inverse-variance episode weights (−0.67 [−2.03; 0.62]), the all-pre-wave baseline (−0.18 [−2.99; 2.34]) and the eleven-episode VI expansion (+0.43 [−2.37; 3.20]). All four exclude increases of roughly 17 to 90 percent of baseline, and three exclude decreases larger than about 57 to 84 percent.

Requests, all feasible with existing output:
- Rewrite the hook and contribution so that they promise what is delivered: a validated exposure measure, a bounded null, and an account of what a triennial village census can identify.
- Present the pre-specified estimands side by side in one figure, each labelled with its status in the plan, without promoting any to confirmatory.
- State once, in the introduction, that the interval contains all published effect sizes.

### 3.2 Identification: the negative sign comes from two episodes whose treated units had a transient pre-period spike, and the averaged lead plot hides it

The paper reports averaged leads (Figure 3; +0.55 pp at k = −2) and a joint test that does not reject (p = 0.90). The per-episode leads in `c02_per_episode.csv` tell a different story that the text never mentions:

| Episode | lead k = −2 (pp) | τ_e (pp) | τ_e, conditional (pp) |
|---|---|---|---|
| Palu 2018 | +12.42 | −7.38 | +0.63 |
| Lombok 2018 | +2.16 | −4.59 | −1.95 |
| West Sumatra 2009 | −5.29 | +9.16 | +2.60 |
| Maluku 2023 | −4.84 | +0.33 | −7.29 |

In Palu, treated units rose 12.4 pp relative to comparison units between 2014 and 2018 and then fell 7.4 pp between 2018 and 2021. That is a spike followed by reversal in the largest negative contribution. West Sumatra is the mirror image in its twenty comparison units. The first difference attributes both reversals to the earthquake. The paper's own bracket argument (lines 231, 293) says as much in general terms, but it keeps the first difference as the main estimand "because the fixed differences ... are plausibly permanent" while stating two sentences earlier that pre-period gaps in this outcome "mostly reverse". The evidence for that reversal is cited from the earlier version (slope −0.92) and is not re-estimated on the present sample.

Related points:
- Balance. Treated units differ by 1.10 standard deviations in hazard-zone status and −0.39 in ethnic mix (Table 3). The hazard split is −1.90 against +1.64 (Table 7). Composition differences of this size make differential trends plausible.
- Pre-trend power. The 0.34 and 0.92 figures are computed for trends of 2.28 and 4.55 pp, which are half and all of the placebo-pair baseline (4.55), not of the 3.57 baseline used everywhere else. In the paper's own units the test has power 0.34 against a trend worth 64 percent of the baseline and 0.92 against one worth 127 percent. The abstract and lines 53, 307 and 351 say "half the baseline" and "the full baseline".
- West Sumatra. Two or three comparison villages move the seven-episode average by about 1.3 pp (9.16/7) and by 1.0 pp relative to the whole-footprint alternative. The same-province rule is defensible (the first stage reverses from −3.1 to +59.5, a convincing point). Equal weights for an episode with 20 comparison units are not. A minimum of ten comparison units is too low for a contrast of proportions near 5 percent.
- COVID. The direct test (+0.36) uses the treated-type and comparison-type units of Yogyakarta, West Sumatra, Cianjur and Maluku across 2018→2021. It can show that such villages did not diverge in the pandemic in general. It cannot test whether the pandemic interacted with reconstruction in Lombok and Palu. "The pandemic does not account for them" (line 59) is stronger than the test.
- Horizons. The estimand averages windows that open 4 to 11 months after the shock with two that open at 20 to 22 months. The phase split (+1.73 against −5.99) shows the average mixes two different quantities.

Requests: per-episode event-study panels in place of or beside Figure 3; an explicit paragraph on Palu's lead; the gap-reversal slope re-estimated on the present placebo pairs; power restated against the 3.57 baseline; the sensitivity analysis also per episode or without Palu; a higher comparison-unit minimum reported as a check.

### 3.3 Inference: the procedure is a placebo-in-time test, and its reference distribution includes post-earthquake wave pairs

I checked `pasangan_layak` (c02_estimasi.py lines 339–366) and the contamination call in `Pasangan.__init__` (line 145). The construction does what the paper says: the actual pair is never drawn (line 345), pairs whose post window contains the main shock are skipped (line 356), the episode's own earthquake counts as a contaminant in every placebo pair, and ten treated and ten comparison units must survive. The actual contrast therefore cannot leak into the placebo distribution. That part is sound.

Three properties are not disclosed and matter for reading the interval.

First, placebo pairs may lie after the earthquake. From `c02_pasangan_plasebo.csv`: all four of Yogyakarta's eligible pairs are post-earthquake (2011–14 through 2021–24), three of West Sumatra's four, and one of Pidie Jaya's four; eight of the thirty eligible pairs in total. These are valid placebos only if the earthquake has no effect on the treated-comparison difference from about four years onward, which Limitations (line 361) lists as untested. For Yogyakarta there is no pre-earthquake placebo at all.

Second, the test and the interval are centred on the placebo mean (`fisher`, lines 510–518). The reported interval is est − μ ± q, so it is centred at −0.55, not at the −0.47 the text calls the estimate. The sensitivity intervals are likewise built on centred coefficients (−0.33 rather than the "target −0.57" in the text and in the Figure A2 note; only the Table 5 note says so).

Third, calling this a Fisher inversion "under a constant additive effect" (line 263) suggests re-randomized treatment. Treatment is never re-assigned; time is. The valid description is a placebo-in-time test whose null distribution is the dispersion of the same units' treated-comparison differences across other wave pairs. That requires exchangeability across pairs that carry their own breaks (2008→2011 nagari form and assault wording, 2011→2014 location wording, 2018→2021 pandemic; only the last is excluded in a variant). Draws are independent across episodes although actual pairs are shared (Lombok and Palu; Cianjur and Maluku).

Smaller inference points: the direct COVID rows take their p-values and intervals from the placebo distribution of τ (line 680 falls back to `D["tau"]`), though they use three or four episodes; the table note says so, the text does not. M-C rests on 64 distinct placebo values. "3.6 effective shocks" is the inverse Herfindahl under unit weights (log: "equal weights 7; unit weights 3.59"); the main estimand uses equal weights, yet Table 4 prints 3.59 under columns (1) and (2) and the abstract attaches it to the main result.

The jackknife and wild-bootstrap intervals ([−5.25; 4.31], [−4.73; 4.46]) are wider than the randomization interval. With the points above, the more defensible headline bound on increases is nearer 4.3–4.5 pp (about 120–125 percent of baseline) than 2.68 pp.

Requests: a table of placebo pairs per episode marked pre or post; the randomization result restricted to pre-earthquake pairs (six episodes); the interval centre stated; the procedure renamed; the widest of the three intervals used for the bound, or a reason given for preferring the narrowest.

## 4. Secondary points

1. Framework and tests. Section 3 says each mechanism yields one prediction. For M-C the tested prediction is displacement into felt villages, not the stated channel (state presence raising the cost of violence in damaged villages). PODES records police posts and security arrangements; either test presence directly or say it is untested. "A zero also certifies that the main comparison group is free of this spillover" (line 90) cannot stand: the test has three episodes and a minimum detectable effect of 157 percent of baseline.
2. The phase prediction. Lines 339 and 371 say the framework predicts cohesion early and contests later. Section 3 never states that ordering (it is in the PAP, §10 row H). Add it to the framework or stop attributing it.
3. First stage. The abstract should say four of seven episodes. "86 points at VIII and above" rests on two episodes with no standard error. Monotonicity fails in Maluku and is flat in Yogyakarta, which the text reports but the introduction does not.
4. Bracketing argument. No citation is given for the claim that the two estimators bracket the truth; add the source after verifying it (the internal note names Ding and Li 2019).
5. Three baselines (3.57, 4.17, 4.55) are each called "the baseline". Label them.
6. Deaths in fights (−0.53 on a baseline of 0.33) and non-response (−0.25 on 0.20) exceed their baselines in absolute value; say what that means for a mean-over-members outcome.
7. The two "more clearly negative" rows (certain classification, alternative grid) get a full paragraph in the introduction though they are outside the confirmatory family and one crosses zero on leave-one-out. One sentence is enough.
8. Complete the AI-use declaration; verify the journal's abstract and length limits (abstract 254 words; about 11,700 words before the appendix).

## 5. Number audit

Sources: E = `c02_estimasi.csv`; P = `c02_per_episode.csv`; M = `c02_mde.csv`; H = `c03_honestdid.csv`; D = `c09_dekomposisi_v1.csv`; A = `A_atrisi_crosswalk.csv`; C1 = `C1_tabel_episode.csv`. Line numbers refer to `main.tex`.

| # | Number in paper | Line | Source and value | Status |
|---|---|---|---|---|
| 1 | τ = −0.47 [−3.79; 2.68], p 0.78 | 35, 53, 287 | E `tau`: −0.4736; −3.790; 2.682; 0.775 | match |
| 2 | baseline 3.57 | 35 | E `dasar_pra_pp` 3.574 | match |
| 3 | 75% of baseline | 35 | 2.6815/3.5738 = 75.0% | match |
| 4 | first stage 51 / 50.6, comparison mean 20.4, SE 9.4 | 35, 51, 283 | E `F_T` 50.56; 20.35; 9.44 | match |
| 5 | 34 at VI, 47.5 at VII, 86.3 at VIII+ | 51, 283 | E 33.97; 47.48; 86.29 (VIII+ on 2 episodes) | match |
| 6 | τ^A = −1.38 [−2.95; 0.83], p 0.30, LOO [−2.04; −0.40] | 35, 55, 291 | E `tau_A` | match |
| 7 | 23% and 83% of baseline | 291 | 0.831/3.574 = 23.3; 2.952/3.574 = 82.6 | match |
| 8 | "half the randomization standard deviation" | 55 | 1.0007/1.7439 = 0.57 | loose |
| 9 | 1,382 treated, 6,069 comparison; 70% in two episodes | 193 | P sums 1,382 and 6,069; (536+430)/1,382 = 69.9% | match |
| 10 | 37 additional reports | 53, 369 | 0.026815 × 1,382 = 37.1 | match |
| 11 | MDE 4.88 pp, 107%; 2.80 pp, 62% | 53, 265 | M 4.883; 107.2; 2.802; 61.5 | match |
| 12 | placebo baseline 4.55; 1,930 distinct values | 263, 265 | M 4.554; 1930 | match |
| 13 | Wald W 0.59, p 0.90 | 53, 307 | `c02_pratren_wald.csv` 0.594; 0.898 | match |
| 14 | power 0.34 and 0.92; 2.28 pp; E[τ̂ given pass] 2.92 | 35, 307 | `c02_daya_pratren.csv` 0.337; 0.916; 2.277; 2.922 | numbers match; "half the baseline" is half of 4.55, i.e. 64% of 3.57 (MISMATCH of definition) |
| 15 | leads +0.55, −0.31, −1.31, −2.16 with intervals | 307 | E `lead_m2`…`lead_m5` | match |
| 16 | six-episode τ −0.57 [−4.27; 3.51], baseline 4.17 | 307 | E `tau_lead7` | match |
| 17 | sensitivity [−4.47; 3.81], [−6.88; 6.26], [−10.83; 10.30]; 150%, 247% | 53, 321 | H rm/ri rows; 6.26/4.17 = 150.1; 10.30/4.17 = 247.0 | match |
| 18 | breakdown 0.2 (randomization), 0 (jackknife); [−4.92; 4.27] | 321 | H fine grid: ub 0.0412 at 0.1, 0.0443 at 0.2; jk ub 0.0427 at 0 | match |
| 19 | "target −0.57" for the sensitivity intervals | Fig. A2 note | intervals use `b_terpusat_ri` = −0.33 | MISMATCH (text vs construction) |
| 20 | jackknife SE 1.95; bootstrap p 0.83 [−4.73; 4.46]; normal [−3.89; 2.94] | 287 | E; `c04_boottest.csv` | match |
| 21 | weighted by treated units +0.91 [−5.57; 6.42] | 287 | E `tau_bobot_T` | match |
| 22 | episode contrasts +0.10, +9.16, −1.40, −4.59, −7.38, +0.47, +0.33 | 293 | P | match |
| 23 | leave-one-out: −2.08, +0.68, +0.21, others −0.32 to −0.63 | 293 | recomputed from P | match |
| 24 | West Sumatra 11.7→4.2 (20 units), 3.4→5.1 (430) | 59, 293 | D 11.67→4.17; 3.45→5.11 | match |
| 25 | "2,982 felt units in neighbouring provinces" | 59 | D `n_C_jejak` 2,982 is the whole footprint including the 20 same-province units; other provinces are 2,991 by the episode rule (C1) | MISMATCH of description (lines 325 and 436 word it correctly) |
| 26 | earlier specification −1.42 [−4.13; 1.38]; B12 −1.46 | 59, 291 | E `tau_v1_cw2`, `tau_v1_b12` | match |
| 27 | whole footprint −1.44 [−4.33; 1.52]; 7.15 and 1.02 | 325 | E `R8_C_seluruh_jejak`; D | match |
| 28 | "Mean rather than maximum ... moves the estimate by −0.25" | 325, 436 | E main −0.474, maximum −0.727: the mean makes the estimate 0.25 less negative | MISMATCH (sign) |
| 29 | "Fisher inversion changes the interval by about 0.1 points at each end" | 325 | lower end 0.10, upper end 0.26 | MISMATCH (upper end) |
| 30 | without West Sumatra −2.08 [−5.32; 1.26] | 59, 293 | E `R1_tanpa_sumbar` | match |
| 31 | COVID rows +2.62, +0.36, +1.93 with intervals | 329 | E `R3_*` | match |
| 32 | thresholds +1.02, −0.92, +0.43; dose +1.76, +0.05, −3.62; slope −0.29 | 329 | E | match |
| 33 | −5.11 [−11.90; −0.09], LOO [−7.76; 1.25], SE 6.4; −3.40 [−8.36; 0.37] | 331 | E `R5_pasti`, `R5_alt_shakemap` | match |
| 34 | remaining robustness list (14 numbers) | 331 | E, all rows | match |
| 35 | "all but four rows lie within 2.3 points" | 329 | exceptions: 2.62, −5.11, −3.40, 1.93 | match |
| 36 | M-A 8.43 [0.11; 14.97], p 0.046, q 0.138 | 57, 335 | E; `c06_bh.csv` | match |
| 37 | "a fall in assault of 2.37" | 335 | E `MAp_penganiayaan` −2.3645; Table 6 prints −2.36 | MISMATCH (rounding) |
| 38 | M-B +0.59 on 0.12; MDE 1.93, 678% | 335 | E; M | match |
| 39 | aid 60.8 [45.4; 70.4] on 14.8; district 50.8 | 335 | E `MBp_*` | match |
| 40 | M-C −2.19 [−6.77; 2.97]; felt vs below IV −0.84 | 335 | E | match |
| 41 | M-D −0.21 on 6.27, SE 0.42 | 335 | E `MD_musyawarah` /100 | match |
| 42 | phase +1.73 and −5.99 | 339 | E `H_fase_*` | match |
| 43 | heterogeneity −1.85, +2.86 (p 0.995), −3.97 | 343 | E `HET_*` | match |
| 44 | 3.6 effective shocks, attached to the main estimand | 35, Table 4 | log line 33: unit weights 3.59, equal weights 7 | number matches; label MISMATCH |
| 45 | 69,955; 69,608; 99.50%; 0.26–0.36%; 95.6%; 1.03; largest 67 | 102 | A | match |
| 46 | "The 347 lineages lost" | 102 | `A_sisa_atrisi_pemenang.csv`: 347 base villages | MISMATCH (unit: villages, not lineages) |
| 47 | 2.2% (2008) and 3.4% (2014) outside any base lineage | 102 | A: 1 − 0.9782; 1 − 0.9661 | match |
| 48 | Papua 166, Mamasa 24, Buru 23, Muara Enim 22 | 102 | 166 and 23 in CSV; 24 and 22 only in `A_atrisi_crosswalk.md` line 60 | match (two from a report, not a CSV) |
| 49 | 68,992 units; 480,775 unit-waves; 1.8%→11.9% | 104 | `c01_sampel.log` line 5 | match |
| 50 | balance figures (0.26/0.23, 0.54/0.69, 0.77/0.37, 60/158 km) | 197 | `c02_keseimbangan.csv` | match |
| 51 | 18 treated less 11 (North Sumatra); 37 less 17 (West Sumatra) | 191 | `C1_daya_uji.md` lines 27, 31; no CSV or log | traced to a report only |
| 52 | Figure 1 panel titles "T = 436", "C = 1,966" | Fig. 1 | C1 counts before the non-missing filter; Table 3 has 430 and 1,958 | MISMATCH between figure and table |
| 53 | −1.44 [−4.50; 1.62] and the other earlier-version numbers | 59, 428 | `PAP_v2.md` §0 only; not reproducible inside this package | unverified here |
| 54 | interval reported around "the estimate −0.47" | 287 | centred at est − placebo mean = −0.55 | undisclosed |

Of 54 items, 43 match outright. The discrepancies are items 14, 19, 25, 28, 29, 37, 44, 46 and 52, with 8 loose and 54 undisclosed. None changes a headline number.

## 6. Claims audit

| Claim | Class | Kernel or reason |
|---|---|---|
| The census registers the exposure (+51 pp, rising with band) | narrower | Four of seven episodes; VIII+ on two; not monotone in Maluku, flat in Yogyakarta |
| τ = −0.47 [−3.79; 2.68] | holds | As a computed quantity |
| Under parallel trends, increases above 75% of baseline are excluded | narrower | Depends on the narrowest of three intervals and on post-earthquake placebo pairs; jackknife and bootstrap put the bound near 120–125% |
| No decrease is excluded | holds | |
| Conditional estimator negative in every leave-one-out sample, interval contains zero | holds | |
| First difference is the right main estimand because gaps are permanent | not established | The paper itself says gaps mostly reverse; Palu's +12.4 pp lead shows it; reversal slope not re-estimated here |
| Leads are jointly indistinguishable from zero | narrower | True of the average; individual episodes have leads of +12.4, −5.3, −4.8 pp |
| Power 0.92 against a full-baseline trend, 0.34 against half | narrower | Baselines are 4.55, i.e. 127% and 64% of 3.57 |
| Sensitivity intervals at M̄ = 0.5 and 1 | holds | Arithmetic verified; built on centred coefficients |
| "The pandemic does not account for" Lombok and Palu | narrower | No differential pandemic change in other episodes' units; an interaction with recovery is untested |
| Opportunity-cost channel not established (q = 0.138) | holds | |
| Aid reaches damaged villages 61 pp more often | narrower | Two episodes |
| Contest-over-aid channel untestable with the cause code | holds | MDE 678% of baseline |
| No displacement; the zero "certifies" the comparison group | not established | Three episodes, 64 placebo values, MDE 157%; "not detected" is the most that can be said |
| Felt villages do not detectably change | holds | As "not detected" |
| No moderator passes | holds | Trivially: MDEs are 225–560% of baseline |
| Framework predicts cohesion early, contests late; data show the reverse | not established | Prediction absent from Section 3; the late group is the two pandemic, high-pre-level episodes |
| The gap to the earlier estimate comes from West Sumatra's comparison group | holds | `c09_dekomposisi_v1.csv` |
| Earlier whole-footprint first stage for West Sumatra measured the form | holds | −3.1 against +59.5 |
| Inference is randomization inference at the level of the shock | narrower | A placebo-in-time test; 8 of 30 eligible pairs are post-earthquake |
| "Seven earthquakes and 3.6 effective shocks" | narrower | 3.6 belongs to the unit-weighted secondary estimand |
| Contribution: a bound that disciplines claims of large increases | narrower | The excluded region contains no published estimate; what survives is measurement validation plus a bounded null |
| Less item non-response after the earthquake, "consistent with more complete recording" | holds | Weak: p = 0.09 |
| Estimand, sample and inference fixed before the actual pairs were opened | holds | Hash verified; the plan is results-informed, as stated |

## 7. Writing, tables and figures

Exposed working. The paper reads in places as a compliance report on its plan. Before the appendix, "the plan" appears 17 times, "pre-analysis plan" 6, "earlier specification/version/analysis" 12. The results-informed status is told five times (title footnote, introduction, Section 5.4 last sentence, Section 5.8, Section 6.4, then Appendix B). One paragraph in Section 5 and Appendix B suffice. Section 6.4 belongs in the appendix; the introduction paragraph on the earlier version (line 59) should go.

Pre-empted objections and machine register, examples: "The plan is not blind" (49); "this is a property of the questionnaire, not of the earthquakes" (51); "the stable negative sign of the bracket is a dependence on the estimator, not an effect" (55); "Neither belongs to the confirmatory family" (55, 331); "which is not the same as refuted" (273); "what cannot be claimed is confirmatory status in the sense of a blind registry" (277); "both movements are part of the result" (367); "rules out no decrease" (abstract).

Density. The introduction carries about 45 numbers, including two sensitivity intervals, q-values and leave-one-out ranges. The second robustness paragraph (line 331) is one sentence with 15 estimates. The attrition paragraph (102) and the first identification paragraph (245) each run past 250 words.

Terms that drift: unit, village, village unit, lineage; episode, earthquake; mass fight, fight, communal violence, communal conflict, collective violence; conditional estimator, companion estimator, ANCOVA bracket; randomization interval, Fisher interval, RI interval; points, percentage points; treated, damaged; comparison, felt.

Tables. The same five-line sample note is repeated under seven tables. Table 3 Panel B is forced into Panel A's columns with merged cells, so balance numbers sit under headers such as "VI excl." and "Leads". Table 4 puts the randomization SD in parentheses where readers expect a standard error. Table 6 Panel B mixes counts and percentage points in one column and shows a p-value of 0.000 from a two-episode placebo distribution. Three sideways tables are set in script size and are hard to read on screen. Table A1's note refers to "PAP v2 §12", which a journal reader cannot follow.

Figures. Figure 1 occupies about a third of its page; the seven maps are too small to read, and their counts differ from Table 3 (item 52). Figure 2's count labels overlap the markers for four episodes. Figure A1's in-panel annotations collide with the bars. Figures 3 and A2 leave half a page blank. A per-episode version of Figure 3 is the one figure the paper lacks.

Remaining LaTeX issues: three overfull boxes of 4–6 pt in table notes; the AI declaration is a placeholder.

## 8. Verdicts

World Development: major revision if sent out, with a real risk of desk rejection in the present framing. The data work and transparency are above the journal's norm. The revision must (1) reframe the contribution to what is established, (2) show the per-episode pre-period evidence and deal with the reversal problem openly, and (3) describe the inference accurately and report the bound from the more conservative interval.

Journal of Development Economics: reject. The design cannot detect an effect the size of the baseline and the outcome is observed once every three years; no revision with these data changes that. More episodes or a monthly conflict measure would be needed.

Tier ready now: Tier C, conditional on the revision above. It is not ready for Tier B.

The three changes that most raise the chance at World Development, in order: rewrite the abstract, hook and contribution around the validated exposure and the bounded null, cutting the plan narration to one place; add per-episode event-study panels with an honest treatment of Palu and West Sumatra; restate the inference as a placebo-in-time test with the pre-earthquake-only variant and the conservative bound.

Risks a hostile referee would still raise: low persistence of a yes/no report makes any two-wave contrast mostly noise (answerable only in part, by the conditional estimator and the all-pre-wave baseline); the first stage is unobserved for the two episodes that drive the sign (not answerable with PODES); pandemic overlap (not answerable with PODES); modelled intensity with population-dependent felt reports (partly answered by the certain-classification and alternative-grid rows, which move the estimate by several points and so cut both ways).
