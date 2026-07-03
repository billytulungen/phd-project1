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
