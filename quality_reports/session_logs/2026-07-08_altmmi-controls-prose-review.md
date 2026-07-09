# Session Log: Alt-MMI with Controls + Author-Voice Prose Review Support
Date: 2026-07-08
Plan: approved via user selection (background session, AskUserQuestion)

## Goal
Close two open threads from 2026-07-07 JDE push: (1) re-run the 5 alternative
MMI constructions WITH the headline control set ($ctrl_base) so the altmmi
table is apples-to-apples with the headline csdid −0.029; (2) pre-flag all new
prose (reframe, eq:production, G6-Aceh, conditional-PT, external validity,
title) via proofreader + AI-pattern detection so the author-voice review is fast.

## Approach
- New do-file `08_altmmi_ctrl_nb2005.do`: identical to `08_altmmi_nb2005.do`
  but adds `$ctrl_base` (9 lagged controls, exactly as in
  `08_analysis_csdid_nb2005.do` line 35) to every reghdfe and csdid call.
  Outcome conflict_any (matches existing altmmi table). Run via Stata MCP,
  read log, extract verified numbers.
- Prose: git-diff main.tex against pre-session commit to isolate new prose;
  proofreader agent + /avoid-ai-writing detection-only; deliver flagged list.
- Expect Pre_avg ≈ cleaner with controls (conditional PT); no-controls runs
  show +0.011 drift (known, disclosed — do not panic).

## Decisions Log
- [start] Controls version added as NEW do-file (not edit in place) so the
  no-controls log/results remain reproducible as committed.
- [--:--] Proofreader subagent FAILED (Claude session limit); prose review
  done inline instead. AI-pattern detect + number verification completed.
- [--:--] FACTUAL FIX in main.tex ~415: "native 2005 village boundaries /
  constant-boundary 2005 village" was WRONG — 02_build_crosswalk_nb2005.do
  filters chain_crosswalk_to_2003 to waves>=2005, so the unit is the constant
  2003 parent in BOTH baselines; nb2005 = wave window, not boundary vintage.
  Fig captions + app:boundary were already correct. Paragraph rewritten.
- [--:--] FALSE ALARM resolved: theft "+0.062" (main.tex ~1566) is the
  WITH-CONTROLS run (0.0622, se .0163, 11_export_mechanism_windowed log),
  distinct from 6.1pp = 0.0608 no-controls. No edit. BUT with-controls theft
  Pre_avg = +0.108 p=0.01 — disclosure gap flagged for author (item 2 of
  quality_reports/2026-07-08_prose_flags_author_review.md).
- [--:--] Alt-MMI+controls partial results: mean rebuild csdid −0.0288
  p=0.0009 Pre_avg p=0.64 = EXACT headline reproduction (sanity mismatch 0);
  max csdid −0.0146 p=0.039 (weaker, 5% level); TWFE mean −0.0266 / max
  −0.0246 / med −0.0264, all t>7.7.
- Prose flag report written: quality_reports/2026-07-08_prose_flags_author_review.md
- [--:--] ALT-MMI + CONTROLS COMPLETE (08_altmmi_ctrl_nb2005.log, 0 errors):
  csdid+ctrl ATT: mean −0.0288*** (=headline exactly) / med −0.0283*** /
  cent −0.0260*** / droplarge −0.0278*** / max −0.0146** (p=.039);
  TWFE+ctrl −0.0246..−0.0266 all t>7.3; ALL conditional Pre_avg clean
  (p=.28..−.73) — with controls the battery converges to headline AND
  pre-trends clean up (vs unconditional +0.011). Max = weakest (5% level).
- [--:--] USER CORRECTIONS session 2: (a) boundary q: VERIFIED HYBRID —
  exposure/KRB on native-2005 polygons (peta_desa_2005.gpkg, id_parent_2005,
  04b_build_peta_nb2005.do + 04_mmi_merge_native.do), but panel unit = 2003
  parent (clean_podes_0024 Stage 2 note: "true b2005 would use id_parent_2005
  anchors"). (b) Kalimantan in fig 1 = REAL DATA: 490 in-sample villages in
  prov 64 (E/N Kalimantan, Tarakan faults) per PVMBG KRB; dropping them =
  sample change, needs author decision. (c) 10_maps script rewritten for 2005
  geometry + legend below map — NOT YET RUN (user halted execution).
  (d) PODES-2002 sweep in paper requested — NOT STARTED.
  (e) Match-rate ID question (94.1% uses which parent?) — INTERRUPTED,
  unanswered; NOTE: 94.1% figure in main.tex ~411 refers to b2003 8-wave
  balanced panel on id_parent_2003; per-wave 93.8-99.1 rates from JDE session
  need source re-verification.
- [--:--] MOBILIZATION CHANNEL (user request via external advice): full raw
  audit DONE — rd_pass (r901b2/r1002c/r1001b2, 7 waves), signal
  (r911/r910/r1007b/r1005b/r1005c; 2011+2014 coding REVERSED 1=weak 2=strong
  0=none, verified from distributions), light_street (r502a/r502b; 2018
  3-cat redesign = level break). Builder 09_build_mech_mobilization.py →
  mech_mobilization_nb2005.csv (470,836 rows; levels sane: signal_strong
  .43→.85, rd_pass_any .90→.98, light .60→.88). Monitoring vars (police,
  siskam_build, n_linmas) already exist from earlier builders.
  09_mech_mobilization_nb2005.do launched (csdid no-controls + TWFE ×5).
- [10:17] First mech run FAILED r(4) (unicode set with data in memory from
  reused MCP session); fixed by moving clear all BEFORE unicode; relaunched.
  [LEARN:stata-mcp] background sessions reuse state — always clear all first.
- [10:35] MOBILIZATION RESULTS (log clean, 0 errors, N=274,288):
  * signal_strong: csdid ATT −0.0310*** (p=.0002), Pre_avg p=.31 CLEAN,
    treated pre-mean .682, Post_avg −0.049; TWFE +0.028 WRONG SIGN =
    staggered bias on trending outcome (signal .43→.85) — same pattern as
    placebos, heterogeneity-robust estimator required. ★ KEY channel-2 result.
  * signal_none: ATT +0.0127** (p=.026) consistent direction BUT Pre_avg
    +0.032 p<.001 FAILS (treated remoter pre-exposure) — caveat/appendix.
  * rd_pass_any: ATT −0.001 (p=.80) precise null, PT clean; pre-mean .95
    (ceiling). rd_pass_allyr: −0.007 (p=.22), PT clean. Passability margin
    does not move; quality margin does (rd_asph Post −0.061*** covtrends).
  * light_street: ATT +0.044*** POSITIVE with failed PT (+0.027 p=.0003) —
    reconstruction/electrification + state presence, not disruption;
    downgrade (S-input reading possible but PT-failed).
  Files: 09_build_mech_mobilization.py, mech_mobilization_nb2005.csv,
  09_mech_mobilization_nb2005.do/.log.
- [11:0x] OPUS AGENT paper insertion DONE: subsec:mech_mobilization +
  tab:mech_mobilization (main, 3 rows) + app:mech_mobilization (signal_none,
  light_street + disclosure); compile 81 pp, 0 errors, 0 undefined refs;
  medium-run caveat + claim-limiter verbatim per author instruction.
- [11:3x] SOCIAL-CAPITAL battery (user request; 09_build_mech_socialcapital.py
  -> mech_socialcapital_nb2005.csv; 09_mech_socialcapital_nb2005.do; log clean):
  karang_taruna (2018-24): ATT +0.0125 p=.28, PT CLEAN p=.71 -> null (youth
  orgs neither fall nor rise; 3 waves, low power, appendix). sport_any: ATT
  -0.0134 p=.021 BUT Pre_avg +0.011 p=.017 mild FAIL -> appendix w/ caveat.
  n_sport (p=.88, PT fail) & ihs_lembaga (p=.31, PT fail): unusable nulls.
  ANTI-CONFOUNDER answer = existing gotong_any precise null (p=.41, PT clean)
  + ln_worship null (PT clean) + karang_taruna null: NO solidarity surge, NO
  social-capital collapse -> conflict decline not explained by solidarity.
  Coding trap: sports items BPS odd/even pair codes (bela diri 7/8 in
  2005/2008), odd=ada parity rule. Balai desa: no consistent item, dropped.
  n_lembaga builder 0-vs-missing pre-2018 handled in do-file.
- [11:5x] SOCIAL-CAPITAL SUBSECTION inserted (Opus agent + independently
  verified compile): subsec:mech_socialcapital (line 1878) "Social Capital and
  Post-Disaster Solidarity" as alternative-explanation test; main table
  tab:mech_socialcapital (gotong/worship/karang_taruna, all clean-null);
  app:mech_socialcapital (sport_any, n_sport, ihs_lembaga, PT-fail + disclosure).
  Compile 85 pp, 0 errors, 0 undefined refs (I re-verified via pdfinfo+main.log,
  not just agent report). All 4 "---" are table placeholders/note, none in prose.
  Framing: "no evidence of a medium-run increase in measured collective
  activities" (author-safe phrasing), scope disclaimer (no short-run/trust),
  dark-side tie to eq:production C,M + title. Cites aldrich2012 +
  yanagizawadrott2014 (both pre-existing in bib).
- [12:xx] REFEREE POINTS B/C/D/E (user, session 3):
  E DONE: abstract "identifies which input the shock removes" ->
    "helps distinguish which inputs are most likely to bind"; intro twin
    claim (line 211) softened to "helps distinguish...most likely to disrupt".
  D DONE: 3 prose spots softened "dCdH placebo passes (p=0.10)" -> "does not
    reject at conventional levels, though the first placebo coefficient is
    positive and significant (disclosed in Panel B)". Table already showed
    Placebo1=0.011** honestly (tab_dcdh_nb2005.tex).
  B DONE: identification Parallel-trends para reworded to lead with
    CONDITIONAL parallel trends "after accounting for observable pre-treatment
    differences in growth and infrastructure trajectories"; removed "a clear
    pass"; points to covtrends. covtrends subsection already careful.
  C RUNNING: 08_badcontrol_baseline_nb2005.do — headline csdid re-run under
    control sets that cannot be post-treatment bad controls: (1) baseline
    covariates FIXED at 2005 (time-invariant, pre-treatment for all g>=3),
    (2) drop rd_asph (it is a mechanism outcome), (3) demographic/geo only
    (pop, hh, dist). x2 outcomes. Rationale: rd_asph used as lagged control
    AND shown falling 6.1pp post-treatment = bad control; baseline-fixed
    covariates answer it empirically. Paragraph pending results.
  C DONE (08_badcontrol_baseline_nb2005.do, log clean, verified from CSV):
    conflict_any ATT by control set — headline lagged −0.0288***/Pre p=.64;
    DROP rd_asph −0.0284***/Pre p=.78 (clean, key: result not through road
    control); DEMO-only (pop/hh/dist) −0.0328***/Pre p=.78 (clean, demographic
    controls do the PT-cleaning not infra); baseline-2005-fixed −0.0250***
    BUT Pre +0.014 p=.001 FAILS (level-match cannot remove growth-trend slope
    → why time-varying path used, disclosed honestly). warga: base −0.012
    (p=.11, = paper line 1496 already), demo −0.0164***. New subsec:badcontrol
    "Are the Covariates Bad Controls?" + tab:badcontrol after covtrends;
    added angrist_pischke2009 to bib. Framing: DR base-period balancing (not
    post-treatment structural) + drop-rd_asph + demo-only both clean.
    Compile 86 pp, 0 err, 0 undef ref/cite (verified pdfinfo+main.log).
- [12:xx] REVIEWER main(8) round (user session 4): items 6/7/9 already done
  earlier this session (bad-control subsec, overclaim, dCdH). NEW fixes:
  * Item 8 conceptual "requires G alone" -> "far less coordination-intensive
    and less dependent on inter-group contact... theft loads mainly on G";
    also softened "if, and only if" -> "when".
  * Item 7b abstract "raises economic motives for disorder while destroying
    the capacity to organize it" -> "reveals economic stress while weakening
    the capacity to organize collective violence" (no Susenas yet).
  * Item 5 BOUNDARY CONSISTENCY (reviewer #1 technical point) RESOLVED:
    verified truth = BOTH b2003 & nb2005 use id_parent_2003 analysis unit;
    "native 2005" = EXPOSURE-measurement geometry (MMI/KRB on native-2005
    polygons then aggregated to 2003 parent), NOT the unit. Swept 6 spots:
    table note+caption "nb2005 (native 2005 boundaries)"->"nb2005 (2005-2024)";
    mech/placebo notes "2005 parent"->"constant 2003-parent"; "Why nb2005"
    appendix rewritten to state both baselines share 2003-parent unit and
    differ in wave window + exposure geometry (source of "nb" label); ACLED
    note "native village boundaries"->"native 2005 village polygons"
    (correct = exposure geometry). Compile 86 pp, 0 err, 0 undef.
  * Item 10 (length, 86pp too long for JDE main) + Item 11 (Susenas) = flagged
    to user, NOT done (length = author-judgment restructuring; Susenas blocked).
- [12:xx] JOURNAL-REALISM review (user session 5): user target = "mudah
  dimengerti & menarik bagi pembaca/reviewer" (NOT locked to one journal;
  keep framing general+clear). Chose "eksekusi sekarang" for trim.
  Language fixes DONE directly:
  * theft/composition: added caveat after "outcome discrimination, not
    mediation" — "shift in the COMPOSITION of village-level social disorder,
    not individual-level substitution; PODES records incidence not
    perpetrators, so we do not claim the same people substitute." (user's
    explicit request: social disorder shifts in composition).
  * external validity (para "How far do the results travel?") already
    mechanism-based ("production-function logic is portable... what should
    not be extrapolated is the net sign") — no change needed, confirmed.
  MEASUREMENT: main text = ~65 pp (Conclusion ends ~p65, appendix p66-87
  = ~22pp already online-appendix-shaped). Need ~15pp trim from main.
  TRIM LAUNCHED (Opus agent): relocate 7 robustness subsections (Leave-One-Out,
  Placebo/RI, Alt-MMI thresholds, Exposure/alt-MMI, SUTVA, Coef-stability/Conley,
  Rare-outcome clogit) to new app:robust_detail; condense HonestDiD + Covariate
  Trajectories to pointers to existing appendices. KEEP: Parallel Trends,
  Alt-Clustering summary, Bad-Controls, Taking Stock, ALL Mechanisms. Target
  main text <=53pp. NUMBERS UNCHANGED (relocation only).
- [13:xx] TRIM DONE (Opus agent): 7 robustness subsections relocated to new
  Appendix F "Additional Robustness Detail" (app:robust_detail) + HonestDiD/
  Covariate Trajectories condensed to pointers. Main text 65->59 pp (Conclusion
  p57, appendix p60); total 90 pp; 0 err/undef. KEPT: Parallel Trends,
  Alt-Clustering, Bad-Controls, Taking Stock, ALL Mechanisms. Numbers unchanged
  (pure relocation). Did NOT reach 53pp target — remaining gap needs touching
  Mechanisms (selling point, user said keep) — flagged, not done.
- [13:xx] ARROWS NARRATED (user: "pada paper tidak menggunakan ->"): all 9
  arrow instances removed. main.tex: conceptual causal chain (damage->income
  ->oppcost->conflict rewritten as prose), wave_num mapping (2002->1...
  narrated), ACLED note (->  -> "produces"). tables: tab_dcdh + tab_estimator
  "0->1->0" -> "from 0 to 1 and back to 0". Verified 0 arrows remain anywhere;
  compile 0 err/undef, 90 pp.
- [13:xx] USER DECISION: drop b2003 baseline entirely (uses nb2005/2005-2024).
  VERIFIED the 2005-start justification is factually sound (quickref was WRONG):
  raw layout PODES 2003 (field 2002) v1703 = "Konflik setahun terakhir" (BROAD
  konflik) + v1704a "Jenis konflik"; PODES 2005 r1202a = "adakah perkelahian
  massal" (SPECIFIC mass brawl); 2008+ = composite. So 2002 measures broad
  "konflik", 2005+ measures "perkelahian massal" = genuine outcome-comparability
  reason to exclude 2002. [LEARN:quickref-error] paper1-quickref.md crosswalk
  wrongly labels 2002 v1703 as "mass brawl question direct" — it is actually
  broad "Konflik". Corrected here.
  TRIM AGENT (Opus) launched: full removal of b2003 from paper (6 prose spots +
  entire app:b2003 section with tab:main_b2003 + 2 event-study figs), reframe
  "Why nb2005 primary" -> "Why analysis begins in 2005" on questionnaire-
  comparability grounds only. Numbers unchanged.
- [13:xx] b2003 REMOVAL verified: main.tex 0 b2003 mentions; agent missed the
  DISPLAYED table tab_estimator_comparison.tex note (line 39 "b2003 baseline
  fails PT... confined to appendix") -> I removed it. Two unused table files
  (tab_twfe_dl_summary, tab_robust_crossbaseline) still have b2003 columns but
  are NOT \input anywhere -> harmless to paper, flagged for replication cleanup.
  Final: 0 b2003 in any displayed content; 88 pp; 0 err/undef. New justification
  paragraph "Why the analysis begins in 2005" = questionnaire-comparability only
  (v1703 broad konflik vs r1202a perkelahian massal). Main text still ends p57,
  appendix p60.
- [14:xx] MECHANISMS de-dup + CONSISTENCY FIX (continuing trim per reviewer):
  FOUND CONTRADICTION: old "Direct Evidence" subsec claimed gotong royong
  "rises 2.2pp = emergency mobilization" (TWFE) while new Social Capital subsec
  reports gotong CS null (+0.003, p=.41) = "no solidarity surge". Verified CS
  event-study path is MESSY (Tm1 +0.051***, Tm3 -0.074**, simple ATT null) so
  the TWFE emergency-mobilization reading is NOT supported. RESOLVED: removed
  the superseded "Direct Evidence" direct-outcomes block (tab:mechanism_direct
  + gotong/worship/linmas/migration discussion) - gotong/worship now
  authoritative in Social Capital (CS-based), linmas/migration failed PT.
  Kept heterogeneity interactions, renamed to subsec "Suggestive Heterogeneity"
  (subsec:mech_het), REORDERED to END of Mechanisms (after Social Capital) so
  order = Discriminating -> Channels -> Communication -> Social Capital ->
  Heterogeneity -> External. No orphan refs; tab_mechanism_direct file now
  unused (harmless). Main text 59->~57pp; total 86pp; 0 err/undef.
  This fix removes a reviewer red-flag (self-contradiction on gotong royong).
- [14:xx] TRIM (b) Results/Channels per user "commit lalu lanjut (b)":
  COMMIT: auto-commit hook already committed all session work (main.tex clean,
  do-files tracked). NOTE: maps script committed in rewritten 2005-geometry form
  but UNRUN (figures still from old 2003 script, match captions) -> flagged as
  separate cleanup, not blocking. Trims (numbers unchanged):
  * Goodman-Bacon prose condensed to 2 sentences + Bacon FIGURE moved to
    app:robust_detail.
  * nonlinearity paragraph + calendar-artifact paragraph condensed.
  * Channels Consistent: contact-disruption + recovery paragraphs tightened.
  * Benchmark TWFE sidewaystable (tab:main_nb2005) MOVED to app:robust_detail
    (distributed-lag numbers stay in prose; ref -> "Appendix Table").
  RESULT: main text 57->56 pp (appendix start 60->57 across b2003+mech+trim(b)),
  total 87, 0 err/undef. Down from 65pp at session start.
  STOPPED at 56pp: remaining Results tables/figures (estimator-comparison
  table+figure = centerpiece; dCdH table = placebo disclosure; event study)
  are core; cutting to 53 would hollow Results = author judgment call.
- [19:0x] MAPS REDESIGN (user: "warna kontras+profesional, Indonesia terlihat"):
  rewrote 10_maps_timeline_nb2005.py -> now uses 2003 geometry (id_parent_2003,
  peta_desa_2003.gpkg, 68,816 polys = estimation unit; RESOLVES prior 2005-script
  inconsistency). Full Indonesia drawn as FILLED light-grey landmass (not faint
  points) so archipelago clearly visible; analysis sample in strong blue
  (#1f5fa8) high-contrast professional; treated map: 2-tone grey (rest of
  Indonesia + hazard zone) + Okabe-Ito cohort dots + epicenter stars.
  simplify(0.002) topology-preserving so counts UNCHANGED: in_sample==1 = 37,845
  (matches caption exactly), outside 30,971. Legend below map (proxy patches).
  Ran + visually verified both maps. Captions updated: "dot/representative
  point" -> "constant 2003 boundary polygon"; script name REMOVED per user;
  treated caption grey-background wording fixed. Figures auto-used via
  graphicspath ../5. output/figures/. Compile 87pp, 0 err/undef.
- [19:xx] REVIEWER main(12) priorities P1-P5 DONE (concrete wording):
  P1 parallel trends: "aggregate Wald test passes comfortably" -> "does not
     reject; This is not a perfectly clean visual pass" + "no monotonic trend"
     (Event Study subsec; individual-lead disclosure already present).
  P2 dCdH note (tab_estimator_comparison): "dCdH placebos n.s." -> "dCdH joint
     placebo p=0.10 (Placebo1 positive, sig.)".
  P3 bad-control: "variables that do not lie on any post-shock causal path" ->
     "parsimonious demographic/geographic set less directly tied to the
     proposed communication and contact mechanisms".
  P5 abstract: "the shock suppresses the...inputs" -> "the evidence is most
     consistent with the shock weakening the...inputs"; intro "while suppressing"
     -> "while, on this evidence, weakening". Remaining 2 "suppress" are OK
     (theoretical framing + production-function math property).
  P4 boundary consistency: already clean (0 "native 2005 boundaries" remain).
  OPEN: P6 submission package (data availability/replication/COI/funding/ethics)
  needs author info; P7 Susenas blocked (BPS pending). Compile 87pp 0 err/undef.
- [20:xx] REVIEWER main(14) work-order items DONE:
  Item1 parallel-trends "passes" -> "does not reject differential pre-trends
    after conditioning..." (intro verbatim reviewer version + Sec6.1 + appendix
    fig caption). Item2 bad-control (done). Item3 boundary Table4/dcdh note ->
    "2005-2024 window on constant 2003-parent boundaries" (only dcdh displayed;
    other native-2005 tables unused). Item6 +2 sentences: no mediation shares,
    no theft-as-control (bad control). Item7 event-study already main text +
    honest caveat added to caption. Item8 ACLED main text condensed, sidewaystable
    moved to app:acled_events.
  ★ Item4 drop-Aceh/G6 (08_dropaceh_g6_nb2005.do, log clean; tab:dropaceh_g6 in
    app:robust_detail): conflict_any main -0.0288***/Pre .64; dropG6 -0.0289***
    (IDENTICAL); dropAceh -0.0333*** (LARGER, Pre .47); dropboth -0.0347***.
    warga: main -0.012 (p.11), dropAceh -0.0136* (p.064), dropboth -0.0140*
    (p.062). Proves G6/Aceh floor-effect holds estimate TOWARD zero, not driving
    it. Main-text G6 para gets pointer sentence. Compile 89pp 0 err/undef.
  OPEN: Item5 entropy/slope balancing (ebalance NOT in approved package set;
    concern already covered by conditional-PT + demographic-only bad-control +
    drop-Aceh/G6 -> recommend skip or lighter pre-growth-control version).
    Item9 submission package (needs author funder/grant/IRB/repo details).
- [20:xx] REVIEWER main(15) "Wajib" + Bacon recheck DONE:
  BACON RE-VERIFIED from 08_bacon_absorbing_nb2005.log: Never_v_timing beta
  -0.0199 wt .9691 (96.9%); Timing beta -0.0329 wt .0309 (3.1%); reconcile to
  -0.0203 = TWFE coef exactly. Paper numbers CORRECT. Nuance: 3.1% is ALL
  timing (good+forbidden); forbidden subset even smaller -> "negligible" holds.
  Item1 (CRITICAL contradiction): Sec 4.4 "pre-period leads are individually
    insignificant" (contradicted Sec 5.5 Tm2/Tm1 sig) -> rewritten to "does not
    reject differential pre-trends... Individual composite leads remain noisy
    and move in opposite directions (Fig 5); warga & SA leads cleaner."
  Item2: intro "income destruction is not the dominant force" -> "the negative
    sign suggests income destruction alone is unlikely to be the dominant force".
  Item3: Goodman-Bacon softened both spots: intro "confirms...free of forbidden"
    -> "indicates TWFE benchmark not driven by forbidden"; Results "approximates
    a clean treated-versus-never design" -> "suggests TWFE not driven by
    forbidden; causal claim rests on not-yet-treated comparisons in CS(2021)"
    + clarified 3.1% is timing (forbidden = smaller subset).
  Item4: boundary consistency VERIFIED — 0 native-2005 in any displayed table.
  Compile 89pp, 0 err/undef. OPEN: Wajib-5 online-appendix divider (minor);
  rec-6 entropy balancing (package unavailable); rec-7 ext-validity sentence
  (paper already has portability para); opt Susenas/submission-package pending.
- [22:xx] SELF-REFEREE follow-up (user: tindaklanjuti yg tingkatkan kualitas;
  Susenas excluded pending data). 4 highest-value referee concerns addressed:
  M1 (reporting bias, most dangerous): elevated to first-class identification
    assumption "Measurement and reporting validity" in Sec 4 (theft rises on
    same form -> rules out general reporting collapse; points to full treatment).
  D3 (magnitude plausibility): +para in Results — rare coordination-intensive
    outcome -> large relative/small absolute; dose-responsive (Lombok G7 -5.1);
    conservative-CI 25% still meaningful.
  D4 (warga vs composite): explicit framing — composite=headline, warga=more
    conservative definition-consistent check; warga sig at dynamic t+1 & SA t0
    but pooled ATT p=0.11; no claim depends on warga aggregate significance.
  M2 (ACLED construct): structural argument added — ACLED & PODES have OPPOSITE
    post-disaster reporting biases (media/NGO flood treated villages -> ACLED
    inflates; busy officials -> PODES concern other way); divergence expected,
    guards against reporting-artifact reading. D1/D2/D5 already handled.
  Compile 91pp, 0 err/undef.
- [2026-07-09] POLARIZATION HETEROGENEITY built OFFICIAL + integrated (user
  request). Pipeline: gis/09_build_polarization.py (Bazzi ethnic Esteban-Ray
  2000/2010 + IPUMS 2000 religious Reynal-Querol; -> 3. temp/polarization_kab.csv,
  514 kab) + 09_mech_polarization_het_nb2005.do. VERIFIED results:
  TWFE interaction D_treat x std-polarization: ethnic 2000 -0.0088* (t-1.76),
  ethnic 2010 -0.0091** (t-2.00), RELIGIOUS 2000 -0.0195*** (t-3.55). Main
  effects ~-0.040***. Split-sample CS: ethnic HIGH -0.043***/LOW -0.033***;
  religious HIGH -0.038***/LOW -0.027***. All confirm: effect LARGER where
  polarization higher = validates inter-group C/M mechanism + strengthens M1
  (reporting can't vary with pre-treatment polarization). Religious stronger
  (Maluku/Poso context). PAPER: new para + tab:polar_het in subsec:mech_het,
  revised close, +montalvo_reynalquerol2005 bib. Compile 93pp 0 err/undef.
  Exploratory artifacts (exploratory_*_het.do, bazzi_polar_*.csv,
  ipums_relig_kab.csv) SUPERSEDED by official builder but kept.
  District welfare (INDO_DAPOER per-capita expenditure -6-7%) still exploratory,
  NOT yet in paper.
