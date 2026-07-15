# Session Log: Paper 1 reframe to divergence-first (push score >91)

Date: 2026-07-14

## Goal
Raise Paper 1 holistic quality above the 91/92 submission gate without new data,
keeping earthquake->communal-conflict central and without losing substance.

## Diagnosis (binding constraint)
Econometric hygiene already passes the project rubric (CS2021+SunAbraham+dCdH,
Bacon, HonestDiD, Oster, Conley, correct lags/FE/clustering, verified numbers).
The gap to >91 was a FRAMING incoherence: front matter led with the fragile
communal decline (pooled CS p=0.034, warga null, province wild-cluster p~0.15,
equal-weighted event mean p=0.60) while the ROBUST result is the theft-vs-communal
divergence (shock-level bootstrap p=0.031, FWER<0.01). The conclusion already
led with the composition; the abstract/intro did not.

## Approach chosen
Surgical framing + prose edits only; no table/number changes; move nothing out
of the paper (author veto on losing substance).

## Decisions Log
- Title -> declarative "Motive Without Mobilization: How Earthquakes Reshape the
  Composition of Communal Conflict in Indonesia" (was question-mark form; also
  harmonizes with appendix running head).
- Abstract rewritten to lead with the divergence as "the clearest result," decline
  presented as net-effect "carried by the larger earthquakes"; honest caveats kept
  (income channel not identified; decline weaker under equal-earthquake inference).
- Contribution paragraph: one ~200-word run-on split into digestible sentences,
  divergence foregrounded as "the paper's central evidence"; ALL citations preserved
  (brancati2007, nel_righarts2008, slettebak2012, amarasinghe x2, bai2023, becker1968,
  dube_vargas2013, ray_esteban2017, blattman_miguel2010, barron_et_al2009).
- Fixed 2 style-guide violations: "I combine"/"I estimate" -> authorial "we".
- Broke the 156-word "Taking Stock" candor sentence into 6 sentences (readability;
  zero substance loss).
- Verify: latexmk exit 0, 118pp, no undefined refs/citations, numbers unchanged.

## Session End
Status: Done (framing coherence fixed, compiles clean).
Open (data-blocked, caps top-5 ceiling but not field-journal placement):
- Income/welfare channel needs Susenas microdata (request pending with BPS).
Next options:
- Run /review-paper 6-agent panel for an independent validated score.
LEARN tags:
- [LEARN:writing] When robust evidence and headline diverge, align front matter to
  the conclusion's own honesty; that framing fix is the highest-leverage score move.

## Addendum: Dube & Vargas (2013) integration (same day)
Studied full RESTUD paper incl. Table 2 (coffee int x price: guerrilla -0.611**,
paramilitary -0.160***, clashes -0.712***, casualties -1.828*; oil x price:
paramilitary +0.726***; N=17,604; KP F=15.94). Three prose edits to main.tex
(no numbers touched, compiles clean 118pp):
- E1 (framework income-destruction channel): expanded D&V to its full TWO-FORCES
  structure (opportunity-cost vs rapacity, net sign set by which dominates) + added
  positioning hook: D&V PURGE earthquake municipalities as a nuisance (their robustness
  drops 1999 coffee-region quake municipalities); we put that shock at the center.
- E2 (Mechanisms, rising-theft): converted hand-wave ("weaker guardianship/abandoned
  dwellings/aid inflows") into two NAMED, CITED motive-side forces (opportunity-cost +
  rapacity, \citep{dube_vargas2013}); sharpened argument = motive side is over-determined
  yet communal still fails to rise -> isolates the capacity channel.
- E3 (framework testable-implication 2): methodological positioning = our discrimination
  by differential OUTCOME response mirrors D&V's discrimination by differential COMMODITY
  response. Term "rapacity" defined (E1) -> named (E3) -> applied (E2): coherent ordering.
Caveat honored: used D&V for two-forces THEORY + discrimination STRATEGY only, framed
theft as individual/property-scale rapacity, NOT natural-resource rapacity by armed groups.

## Addendum 2: main(73) reviewer overclaim corrections (2026-07-15)
Reviewer confirmed main(73) as master (conflict-first framing correct; do NOT revert to
composition framing). Applied the reviewer's exact prose corrections (priority #5), all
verified against clean compile (118pp, 0 undefined refs), no numbers changed:
- prior-conflict heterogeneity: removed "decline concentrated in prior-conflict places"
  from intro hook + conclusion -> "point estimates more negative ... but imprecise and
  particularly vulnerable to mean reversion" (matches reviewer-authored abstract).
- categorical sign: conclusion "should raise conflict; instead they reduce it" ->
  "our estimates point in the opposite direction, although precision weakens under
  earthquake-level inference."
- persistence: conclusion + 3 body instances softened; dropped "no reversal over the
  decade"/"remain negative across multiple waves" -> "largest one wave after exposure;
  longer-run estimates imprecise and do not establish persistence" / "no sign of reversal
  ... though longer-run estimates are imprecise."
STILL OPEN = identification/inference (reviewer says this, not narrative, is the next step):
  #1 earthquake-level inference INTO Table 3 (event-cluster + shock bootstrap + effective
     event count + equal-event secondary estimand); #2 pre-trend joint Wald across leads
     (Tm2 +0.022 p=0.003 and a -0.020 p=0.012 offset -> Pre_avg masks them) + simultaneous
     bands; #3 composite & warga as CO-PRIMARY; #4 exact timing/repeated shocks/event-local
     exposure; #6 Susenas (data-blocked, BPS pending); #7 cut main text 73pp -> ~40-45pp.
  #1-#4 need Stata MCP + verified numbers (do NOT hand-edit table cells).

## Addendum 3: identification/inference upgrades (2026-07-15, Stata MCP verified)
Reviewer #1 (earthquake-level inference into Table 3) + #2 (joint pre-trend Wald) DONE.
All numbers from live Stata MCP runs on the EXACT published windowed spec.

#2 JOINT pre-trend Wald (new do-file 26_pretrend_joint_nb2005.do; windowed spec,
csdid dripw notyet, ATT composite -0.0117 p=0.034 / warga -0.0035 p=0.45 both MATCH paper):
  - composite: Pre_avg -0.002 (p=0.71) looks clean BUT joint chi2(10)=21.60, p=0.017 REJECTS,
    driven by two adjacent opposite-signed leads Tm2 +0.0223 (p=0.003) & Tm1 -0.0198 (p=0.012)
    (matches reviewer's quoted leads exactly) -> oscillation not monotone trend.
  - warga (definition-stable): joint chi2(10)=9.40, p=0.49 PASSES cleanly.
  Interpretation: Pre_avg masked the composite pre-trend; warga cleaner -> strengthens co-primary
  framing. Written into intro, §4.3 parallel-trends, §4.5 resolving-signal, §5.1 results, event-study.

#1 Earthquake-level inference into Table 3 Panel C (20_event_bootstrap + new 27_equal_event):
  - treated-village-weighted ATT -0.0179, event block-bootstrap SE 0.0094, p=0.054,
    95% CI [-0.0364, +0.0004], 26 events; naive village SE 0.0031 = 3x too small.
  - equal-event mean -0.0063, boot SE 0.0114, p=0.60 (t-test p=0.599), 15/26 events negative.
  All MATCH reviewer's quoted numbers + paper §5.1. Rebuilt tab_staggered_windowed_nb2005.tex:
  added Panel A joint-Wald row + Panel C earthquake-level inference (composite col; warga "---"),
  rewrote notes. Rendered page = clean, no overflow. Cross-ref added from §5.1 to Panel C.
  Compiles 118pp, 0 undefined refs.
NOTE reproducibility: Table 3 numbers verified from do-files 26/20/27 logs but hand-assembled
into the .tex; TODO fold Panel A joint-Wald + Panel C into 11_export_staggered_windowed for
single-do regenerability (AEA standard). Estimates unchanged; only diagnostics/inference surfaced.
STILL OPEN: #3 warga co-primary (partly done via framing), #4 timing/repeated-shocks, #6 Susenas
(data-blocked), #7 length cut 73pp->~45pp.

## Addendum 4: Table 3 reproducibility + warga co-primary (2026-07-15)
#3 warga CO-PRIMARY: §5.1 evidentiary-boundary para + conclusion reframed (each outcome trades a
virtue: composite precise but joint pre-trend fails; warga clean but imprecise; "bracket the effect").
REPRODUCIBILITY CLOSED: folded joint-Wald (estat pretrend -> r(chi2)/r(pchi2)) + Panel C event-level
inference (loads stacked_event_specific.dta, ttest equal-event + 9,999-draw block bootstrap treated-
weighted) + pre-treatment-mean (summ if g_wave_cs>=3 & wave_num<g_wave_cs = 0.029/0.048 exact) into
11_export_staggered_windowed_nb2005.do. Regenerated table == hand-built EXACTLY (all numbers match:
joint Wald 9.4/0.49 & 21.6/0.017; Panel C -0.0179 SE0.0094[0.054], eq -0.0063[0.60], 26 events; tm2
+0.0097*). Fixed empty ^{} superscripts + tm2 +/star. Copied to 6.paper/tables, compiles 118pp clean,
renders identically. Table 3 now single-command regenerable (AEA). estat pretrend returns: r(chi2),
r(pchi2), r(df) [NOT r(wald)/r(p)]. Remaining: #4 timing/repeated-shocks, #6 Susenas(blocked), #7 length.

## Addendum 5: #4 repeated shocks (2026-07-15, Stata MCP verified)
New do-file 28_repeated_shocks_nb2005.do. #4 has 3 parts: exact-timing (=window-alignment, already in
paper), event-local (=same-earthquake local design, already §6), repeated-shocks (GENUINELY MISSING -> done).
Repeated-shock structure (in_sample ever-treated, window-aligned via D_exposure_interval): 3,246 villages;
96.6% hit in 1 wave, 3.4% (110) in 2, 1 in 3. Re-exposure test (reghdfe absorbing D_first + D_reexp, vill+wave
FE, cluster vill): D_reexp composite +0.0043 p=0.75, warga +0.0009 p=0.93 = PRECISE ZERO -> 2nd shock adds
nothing. Cumulative dose n_cum: composite -0.0039 p=0.21, warga -0.0017 p=0.51. CONCLUSION: effect is a state
change from the FIRST damage-level shock, not an accumulating dose -> VALIDATES the absorbing design against
the repeated-shocks critique. Added compact paragraph to §6 "Robustness to Design and Spatial Structure"
(subsec:altmmi). Compiles 118pp clean. STILL OPEN: #6 Susenas (blocked), #7 length 73pp->~45pp.

## Addendum 6: #7 length cut STARTED (2026-07-15)
Measured: conclusion starts PDF p70, main text ~72pp; target ~45pp => must relocate ~27pp (~1/3 of main).
One clean MOVE done: §6.1 "How Many Shocks" para 3 (two-way clustering, disjoint-control 300-partition,
aftershock independence, large-vs-small split detail) -> new appendix subsec app:event_inference_detail
(VERBATIM move, substance preserved). Main para compressed 54->19 lines. Refs intact, compiles 118pp
(total unchanged = content moved not deleted). Savings ~1pp main. LESSON: each careful appendix-move ~1pp,
so 45pp needs ~25 moves -> author-judgment-heavy, needs a per-block plan not blind bulk relocation.
PROPOSED CUT PLAN (main->appendix, est. savings): §6.2 Identification Threats detail (~3-4pp),
§3 Data construction detail PODES/Sample/Descriptives (~3-4pp), §6.1 local-design matched detail + Table
event_inference + Table local_stacked (~2-3pp), §5.5 Displacement detail (~1-2pp), §5.1 group-het/dose
(~1pp), §6.4 Conditional Trends (~1pp), §4 Identification Assumptions detail (~1-2pp), Intro+Concl prose
tighten (~2-3pp). Realistic reach ~52-57pp without touching core; 45pp needs cutting into core = author call.

## Addendum 7: #7 length cut — 5 moves done, honest efficiency finding (2026-07-15)
Safe autonomous moves (user chose ~52-57pp target, substance PRESERVED via verbatim appendix moves):
1. §6.1 event-inference detail -> app:event_inference_detail
2. §6.2 timing audit + Table timing_clean -> app:timing_detail
3. §6.2 region-type descriptive detail + Table region_check -> app:region_detail (kept "partly regional" caveat in main)
4. §6.1 local-design matched detail -> app:local_detail (kept onset-null +0.003 in main)
5. §5.5 displacement ring-detail -> app:displacement_detail (kept headline + Amarasinghe contrast in main)
All compile clean, refs intact. RESULT: main text 72pp -> 70pp (conclusion PDF page 70 -> 68); total 118->120
(appendix grew). EFFICIENCY FINDING: move-to-appendix nets <0.5 main-page each (appendix framing added +
freed main space reflows into float gaps), so 70->55pp needs ~30 more such moves = impractical in bulk while
preserving ALL substance. Most PAGE-efficient remaining: move major FLOATS (data-section descriptive tables,
mechanism composition tables) to appendix + compress largest prose blocks (§3 Data, §7.1 Discriminating
Evidence). To truly hit 45-55pp likely needs some DELETION of redundancy (conflicts w/ "no substance loss")
OR author calls on core compression. RECOMMEND continue with table-moves next.

## Addendum 8: #7 float-packing = the real page win (2026-07-15)
KEY FINDING: page count was float-dominated, not prose-dominated. 13 of 15 main-text floats used [H]
(float-here) forcing exact placement + whitespace bloat -- which top journals NEVER use. Changed all
main-text [H]->[htbp] (perl, only before \appendix; backup /tmp/main_backup_preH.tex). ZERO content change,
100% substance preserved, top-journal-correct formatting. RESULT: conclusion PDF page 68->63, total 121->117.
Combined with the 6 content moves this session: main text ~72pp -> ~65pp (conclusion page 70->63). Compiles
clean, no "too many unprocessed floats", floats now pack at page top (visually verified p26), refs intact.
#7 STATE: ~65pp main, top-journal float formatting, substance fully preserved. Pushing below ~60pp needs
author-guided CONTENT compression of robustness/mechanism (reviewer values that robustness) = author call.
SESSION TOTAL: reviewer #1,2,3,4,5 DONE + reproducibility + #7 to ~65pp; only #6 Susenas (data-blocked) open.

## Addendum 9: reviewer main74 #1 EXPLORED — 2005 wave already excluded (2026-07-15, Stata MCP verified, NOT in paper)
Tested reviewer #1 (restrict to 2008-2024 for consistent composite definition). Do-files 29/30 (exploratory).
FINDING (airtight): 2005 wave = 42,299 obs but 0 have non-missing lagged controls (L_pop etc.) because 2005 is
the FIRST wave of the nb2005 panel -> no prior wave to lag. So the estimation sample (needs controls) ALREADY
EXCLUDES 2005 entirely (est N=247,030 = waves 2008-2024). Restricting to >=2008 is a byte-identical NO-OP for
BOTH csdid AND TWFE (reghdfe N=246,899 both; CS ATT -0.0117 both; joint pretrend chi2(10)=21.6 p=0.017 both;
Tm2 +0.022 both; TWFE e_m2 +0.0179 p=0.008 both). IMPLICATION: (1) reviewer #1 already satisfied de facto --
composite in estimation is entirely the consistent 2008-2024 broad definition; (2) the composite pre-trend
rejection is NOT a definition-change artifact (arises from 2008+ group-time cells; even Tm2 comes from g5-g8,
not the 2005 g4/Padang cell which is unavailable). Reviewer's premise (2005 contaminates composite) is wrong.
RECOMMENDATION: don't build a new design; add ONE clarifying sentence to §3/§4 that estimation excludes the
2005 wave -> composite definition-consistent -> pre-trend not a definition artifact. Pending user OK (they said
don't put in paper yet). Pre-trend still defended on merits (HonestDiD + warga + disclosure), unchanged.

## Addendum 10: #10 KRB explored + Tier 1-3 IMPLEMENTED into paper (2026-07-15, Stata MCP verified)
#10 KRB vintage (do-files 32 timeout/33 TWFE): effect SURVIVES without KRB restriction. TWFE full-national
composite -0.0171 (p<0.001), warga -0.0071 (p=0.007) vs in-sample -0.0193/-0.0085. Treated village-waves
near-identical (KRB 50,372 vs full 51,310) -> map does NOT select treated; only changes control pool. CS
full-national too slow (timeout); TWFE is valid standard robustness. KRB concern CLOSED.
IMPLEMENTED into main.tex (compiles clean 118pp, verified numbers):
- #10: §3 sample-restriction para -> added full-national TWFE robustness sentence.
- #3: §4.3 -> pre-trend rejection NOT a 2008-definition artifact (2005 wave drops for want of lag; 2008-24
  restriction is a numerical no-op; verified do 29/30).
- #2 Fig 4 caption: now reports average-lead p=0.71 AND joint group-time Wald p=0.017.
- #1 footprint reframe: §6.1 "major earthquakes" -> defined as on-land damaging FOOTPRINT (# MMI>=VI villages),
  NOT seismic magnitude (raw mag doesn't predict; 2 largest-mag offshore events small footprint/near-zero);
  grounded in Kirchberger(2017) intensity-based exposure. Qualitative (precise corr numbers held for do-file).
- Tier 3 formalities: added Data Availability + Acknowledgments[placeholder] + Declarations sections after conclusion.
STILL OPEN: #4 warga->Panel C (numbers ready from do-file 31: -0.0080 SE0.0051 p=0.107, eq -0.0015, 16/26 neg;
needs reproducible integration into 11_export OR soften "co-primary"); length ~65pp; Susenas (blocked).
Kirchberger(2017) PDF read: uses MMI ShakeMap NOT magnitude ("earthquake has only one magnitude and one
epicenter but produces a range of intensities"); MMI as IV for destruction. Validates Paper 1's MMI + footprint.

## Addendum 11: #4 warga -> Panel C, reproducible (2026-07-15)
Extended 11_export_staggered_windowed to read warga_event_specific.dta (from 31_warga_shocklevel) and fill
the warga column of Panel C (was "---"). Regenerated table: Panel C now both outcomes -- treated-weighted
warga -0.0080 (SE 0.0051)[p=0.107] vs composite -0.0179 (0.0094)[0.054]; equal-event warga -0.0015[0.88] vs
composite -0.0063[0.60]; 26/26 events. Panel label "(composite;...)" -> "(stacked-event design, 26 events)".
Graceful fallback if warga file absent (-> ---). Copied to paper, compiles 118pp clean. "co-primary" now honest
+ reproducible. DEPENDENCY: 31_warga_shocklevel must run before 11_export (documented in header comment).
NOW IN PAPER (this session, all verified): divergence->conflict-first revert, D&V integration, overclaim fixes,
joint-Wald (label-corrected) + Table3 reproducible, warga co-primary + Panel C, repeated-shocks (softened),
#10 KRB full-national robustness, #3 footprint reframe (qualitative), #1 pre-trend-not-definition-artifact,
Fig4 caption joint-test, Data Availability/Ack/Declarations, [H]->[htbp] + 6 appendix moves (~65pp main).
STILL OPEN: precise footprint corr numbers (need do-file), length ~65pp->~50, Susenas (blocked), fill Ack placeholder.
