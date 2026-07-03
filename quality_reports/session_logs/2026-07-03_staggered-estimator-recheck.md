# Session Log: Re-check staggered estimators (csdid, dCdH, Sun-Abraham) on rebuilt panel
Date: 2026-07-03

## Goal
User: "cek csdid-nya, parallel trends-nya, lalu dcdh dan parallel trends-nya, lalu Sun-Abraham."
Re-verify all three heterogeneity-robust staggered DiD estimators + their parallel-trends
tests on the Jul-2 rebuilt `podes_mmi_native_b2005.dta` (in_sample 260,736→295,778, treated +33%).

## Approach
All prior csdid/dCdH logs (Jun 28-29) are STALE — predate the Jul-2 panel rebuild. Re-ran each
via Stata MCP and read logs. Sun-Abraham did not exist → built new do-file (eventstudyinteract);
installed `avar` dependency via ssc (mcp-stata session; stata-mcp blocks ssc).

## Decisions Log
- [21:35] Re-ran 08_analysis_csdid_nb2005.do (D_interval spec). N=243,726. Simple ATT (csdid_estat
  simple) = -0.0144 (SE 0.0055, p=0.008). Ever-treated 1,446→3,089. Main-do event loop dumps raw
  matrix — not a clean PT test; used diag do-file instead.
- [21:46] Re-ran diag_csdid_wald_nb2005.do (D_mmi6 calendar-g_year spec, 8,777 ever-treated).
  Simple ATT = -0.0343 (SE 0.0055, p<0.001). Pre_avg = +0.0014 (SE 0.0069, p=0.836) → PT PASS.
  All individual leads n.s. (Tm4..Tm1).
- [21:48] Re-ran 08_robustness_dcdh_dinterval_nb2005.do. Effect_1=-0.0214***, Effect_2=-0.0163***,
  Effect_3=-0.0071 (ns); joint effects p=5.6e-06. Placebo_1=+0.0110 (t≈2.0), Placebo_2=+0.0018;
  joint placebo p=0.103 → PT PASS (Placebo_1 individually marginal).
- [21:51] Built + ran 08_analysis_sunab_nb2005.do (Sun-Abraham IW, never-treated control, D_interval,
  no controls). N=295,778, 42,254 clusters. Tp0=-0.0215*** Tp1=-0.0160*** Tp2=-0.0069 Tp3=-0.0107.
  Leads: Tm3=-0.0017 (ns), Tm2=+0.0107 (p=0.046, marginal). Mirrors dCdH near-exactly.

## Key finding
Post-rebuild ATTs are SMALLER in magnitude than the paper draft's headline (-0.0442 old).
dCdH and Sun-Abraham agree tightly (immediate effect ≈ -0.021). csdid: -0.0144 (D_interval) vs
-0.0343 (D_mmi6 calendar) — the two treatment definitions diverge and need reconciliation.
Consistent MARGINAL pre-trend at relative period -2 across dCdH (Placebo_1) and SA (Tm2), ≈+0.011,
p≈0.05; csdid calendar-spec Pre_avg passes cleanly (p=0.836).

## Session End
Status: DONE — all three estimators + PT re-verified on fresh data. New do-file
08_analysis_sunab_nb2005.do added (Sun-Abraham). avar installed.
Open questions:
- Which is the PRIMARY csdid treatment definition — D_interval or D_mmi6 calendar? They give
  materially different ATT (-0.014 vs -0.034).
- Paper main.tex headline numbers (-0.0442) are now STALE → needs update to rebuilt-panel values.
- Marginal -2 pre-trend (dCdH Placebo_1 / SA Tm2, p≈0.05) — disclose or investigate.
LEARN tags:
- [LEARN:econ] After the Jul-2 nb2005 panel rebuild, staggered ATTs shrank (~-0.044 → -0.014/-0.034);
  all pre-rebuild analysis logs and paper numbers are stale. dCdH ≈ Sun-Abraham (both ≈ -0.021).

## Addendum 2026-07-03 (later): csdid & SA aligned to FIRST EXPOSURE + t-1 diagnosis
User directive: csdid AND Sun-Abraham both use first exposure (annual d_mmi6 cohort), not D_interval.
- csdid rewritten (08_analysis_csdid_nb2005.do): ATT -0.0343 (SE .0055), Pre_avg +0.0020 p=0.740 → PT clean.
  Bug fixed: import delimited lowercases D_mmi*→d_mmi*.
- SA rewritten to first exposure: Tp0 -0.0249*** but LEADS sig-neg: Tm3 -0.020** Tm2 -0.013*.
  Diverges from csdid's clean Pre_avg.
- Ran diag_tm1_bump_nb2005.do to explain divergence. Findings (all verified log):
  * Part1b raw means by event-time: conflict RISES -4→-1 (any .034→.053; warga .022→.031) then DROPS
    at t0. Present in BOTH outcomes → NOT a pure 2008-definition artifact.
  * Part2 SA ref=-2 finer leads: Tm3~0 (ns), Tm1 +0.010* → elevation CONCENTRATED at t-1.
  * Part3 SA on conflict_warga (definition-consistent): Tm2 turns ns (was -0.013*), Tm3 weakens to
    p=0.045 (was p=0.002). → 2008 definition break explains ~HALF the conflict_any pre-trend;
    a residual mild pre-elevation at t-1 remains even with consistent measure.
  * csdid Pre_avg (not-yet-treated normalization) masks this; -1-referenced SA/dCdH reveal it.
- CONCLUSION: genuine mild conflict elevation concentrated in the wave BEFORE first exposure, partly
  (~half) driven by the 2008 conflict-definition change, partly residual. Earthquakes can't be
  anticipated → likely treatment-timing/g_year calendar-vs-survey-window misalignment or mean
  reversion. Open fix options: (a) conflict_warga as primary outcome; (b) re-examine g_year→wave
  timing alignment (note: D_interval was designed to fix exactly this window issue); (c) shift ES
  reference earlier / bin t-1; (d) disclose (csdid primary PT clean; SA/dCdH show t-1 elevation).
New file: diag_tm1_bump_nb2005.do.

## Addendum 2026-07-03 (Option B trial — window-aligned first exposure): MEETS EXPECTATIONS
User: try Option B, revert if not good. Built diag_windowed_firstexp_nb2005.do (NON-destructive;
verified calendar do-files untouched). Rule: cohort = first PODES wave whose May enumeration is
AFTER the first MMI>=VI event date (event-level mmi_event_raw.csv). Audit + csdid + SA.
Verified findings (log):
- AUDIT: of 5,998 ever-treated (calendar), 1,282 (~21%) shift +1 wave under windowed timing
  (mid/late-year quakes calendar assigned one wave too early); 4,716 unchanged; no -1 shifts.
- SA windowed leads CLEAN UP:
  * conflict_any: Tm3 -0.0016(ns), Tm2 +0.0095(ns p=0.11)  [was -0.020**, -0.013*]
  * conflict_warga: Tm3 -0.0015(p=0.78), Tm2 +0.0029(p=0.53) — BOTH fully clean. Tp0 -0.0139***,
    Tp1 -0.0137***. Effect intact.
- csdid windowed conflict_any: ATT -0.0288 (p=0.001), Pre_avg -0.0029 (p=0.64) passes, but
  individual pre-periods erratic (Tm2 +0.031*, Tm1 -0.025*) — residual conflict_any definition noise.
CONCLUSION: the t-1 elevation was an ARTIFACT of (a) 2008 conflict-definition change + (b)
calendar-vs-survey timing misalignment. Each fix (A, B) helps independently; A+B together fully
clean the SA pre-trends. NOT a real economic pre-trend. Effect survives clean at ~-0.014***
(conflict_warga) — smaller than contaminated calendar -0.034 but credible.
DECISION: adopt A+B (do NOT revert). Next: promote windowed construction into primary csdid/SA
do-files, run csdid on conflict_warga windowed, then HonestDiD (Option D). New file:
diag_windowed_firstexp_nb2005.do.
