# Session Log: Q1 Checklist Phases 1-2
Date: 2026-07-06
Plan: quality_reports/plans/2026-07-06_jde-referee-response.md (superseded by Q1 checklist plan in .claude/plans)

## Goal
Execute Phases 1-2 of the user's Q1 submission checklist (A-F): tone softening,
repositioning, and the new empirics battery (LOCO/LOEO, balance, low-intensity
placebo, wild bootstrap, RI wiring).

## Decisions Log
- [Phase 1] All Section-E verbatim replacements applied: "as good as random" →
  conditional-identification sentence; "entire baseline hazard" → "large
  reduction relative to the low baseline incidence" (4 locations); "specific to
  organized collective fighting" → "disrupts inputs more central to collective
  violence than to individual property crime"; ACLED → "mixed external
  comparison, partly different construct". Claims scoped to "reported communal
  conflict within KRB Medium/High". b2003 = diagnostic-only sentence verbatim.
  ACLED subsection retitled "External Event-Data Comparison: Mixed Evidence".
  SNPK main text reduced to one sentence; detail moved to app:snpk. TWFE
  de-emphasis sentence added. PGA removed from robustness → new app:pga_note.
  Mechanism framing: "mechanism-consistent evidence, not a formal mediation
  decomposition".
- [Phase 2 builders] gis/08_build_firstexp_loeo_lowint.py: event attribution
  (padang2009=959 villages, yogya=304, lombok=348, palu=295, cianjur=150) +
  low-intensity pseudo-cohorts (39,908; usable G3-8 ≈9,450). Stata cross-check:
  0 g_wave mismatches vs existing build.
- [LOCO/LOEO] 08_loco_loeo_nb2005.do (12 csdid, no-controls so all 6 cohorts
  estimable). First run aborted r(198): matrix subscript inside di → use el().
  ALL 12 estimates negative, p≤0.002, range −0.0140..−0.0247 vs benchmark
  −0.0187; drop-Padang(-cohort/-event) → −0.0153/−0.0146 still p≤0.001;
  drop-G6 → −0.0247. Equal-weight cohort avg −0.0190 (indep-approx SE 0.0046).
- [Balance] 08_balance_boottest_nb2005.do: 10 vars at 2005 wave, evtreat
  (2,928) vs never; ALL normalized diffs < 0.15 (max 0.145 puskesmas, −0.128
  distance). Imbens-Wooldridge 2009 cite verified via Crossref/AEA.
- [boottest] reghdfe 2-FE unsupported → areg + i.wave_num fallback. Province
  (18 clusters, Webb, 9,999 reps): conflict_any p=0.081, warga p=0.011.
  roodman_et_al2019 cite verified via Crossref (SJ 19(1):4-60).
- [Low-intensity placebo] NOT a clean null: ATT −0.0115*** (SE 0.0033, PT
  p=0.12, N=65,233). Reported honestly: extends dose-response downward
  ([3,5) −0.0115 < VI −0.027 < VII −0.031), consistent with measured spatial
  spillover (−0.016); qualifies pure venue-destruction story → qualification
  added to Contact-disruption paragraph.
- [RI] Was MISSING from paper entirely despite verified run; re-ran
  gis/08_permutation.py fresh (β −0.0203, placebo SD 0.0025, p<0.0005, 2,000
  draws) and added to new subsec:placebo_ri.
- Compile clean: 62 pages, zero undefined refs.

## Session End
Status: Phases 1-2 DONE. Phase 3 pending (alt-MMI zonal stats re-run, maps +
timeline, boundary-harmonization appendix, section restructure to D-order,
final the-editor pass).
Open questions:
- Low-intensity non-null: user may want it framed differently (currently
  honest-qualification framing).
- Section restructure (D) deliberately deferred until Phase 3 tables exist.
LEARN tags:
- [LEARN:stata] Matrix subscripts _s[1,1] fail inside di with %fmt; use el().
- [LEARN:stata] boottest incompatible with reghdfe 2+ absorbed FEs; use
  areg + i.wave dummies.
- [LEARN:verification] Verified analyses can be entirely absent from the
  paper (RI was); sweep memory-vs-manuscript before submission.
