# Session Log: Create 07b_analysis_staggered_dcdh.do
Date: 2026-05-06
Plan: /Users/billytulungen/.claude/plans/swift-coalescing-hearth.md

## Goal
Implement dCdH (de Chaisemartin & D'Haultfoeuille 2024) as second main estimator alongside CS(2021) for staggered DiD comparison across all 4 PODES baselines.

## Approach
Monthly aggregation from `mmi_event_raw.csv` (event-level, 219 MB) rather than annual interior-year approach. User requested enumeration-month-aware interval construction to capture boundary-year exposure (e.g., Nias aftershock Mar–Dec 2005 for wave 2008).

## Decisions Log
- [Plan] Initially planned annual interior-year approach (e.g., only 2006 for wave 2008 interval)
- [Plan revision] User: "apakah overlay rasternya sudah menyesuaikan dengan enumerasinya?" → switched to monthly aggregation. Annual MMI lags preserved.
- [Design] Boundary exclusion: exclude enum_month(t-1) and endpoint month → Start = June, End = April for May-enumerated waves. b2003 wave 2005: Sep2002–Apr2004 (20 months after Aug2002 enum).
- [Design] D_interval non-absorbing (can switch 0→1→0 across waves). Wave_num=1 D_interval forced to 0 after merge (no prior interval, never-treated).
- [Design] did_multiplegt_dyn effects/placebo counts: nb2005(4/2), nb2008(3/2), nb2011(2/1), b2003(4/2).
- [Result] D_interval construction: 1,676,704 raster rows → 305,299 village-wave cells (5,164 = D_interval=1).
- [Result] Run time: 2 min 44 sec. No r(NNN) errors.
- [Minor] e(N) not stored by did_multiplegt_dyn → N_dcdh shows "." in summary. Per-effect N visible in output table.

## Results (verified from log)
| Baseline | Ever-treated | TWFE β (D_interval) | dCdH Effect_1 | Placebo |
|---|---|---|---|---|
| nb2005 (PRIMARY) | 1,446 | −0.0134*** (0.0046) | −0.0218** (0.0069) | p=0.160 ✓ |
| nb2008 | 1,133 | −0.0156*** (0.0055) | −0.0217** (0.0079) | p=0.026 ⚠ |
| nb2011 | 686 | −0.0304*** (0.0073) | −0.0272** (0.0103) | Placebo_1 sig ⚠ |
| b2003 | 3,113 | −0.0184*** (0.0027) | −0.0191*** (0.0042) | p=0.015 ⚠ |

## Key Finding: CS(2021) vs dCdH Divergence
- CS(2021) gives sign-inconsistent estimates for nb2008/nb2011 (positive ATT vs negative TWFE)
- dCdH gives consistent negative estimates across ALL 4 baselines
- Root cause: CS(2021) uses absorbing D_treat; small cohorts in nb2008/nb2011 dominate ATT
- dCdH D_interval more appropriate for episodic seismic shocks (non-absorbing treatment)

## Session End
Status: Done — 07b created, run, verified. 00_master.do updated with skip_9b.

Output files:
- `5. output/tables/tab_dcdh_{nb2005,nb2008,nb2011,b2003}.tex`
- `5. output/tables/tab_dcdh_summary.tex`
- `5. output/figures/fig_eventstudy_dcdh_{nb2005,nb2008,nb2011,b2003}.pdf`
- `2. log/07b_analysis_staggered_dcdh.log`

Open questions:
- Estimator choice: CS(2021) vs dCdH (user decision pending)
- Parallel trends for nb2008/nb2011 with dCdH — borderline/significant pre-trends
- HonestDiD for nb2008/nb2011 once estimator chosen
- Robustness do-files (08a–08d) deferred until estimator choice

LEARN tags:
- [LEARN:identification] dCdH preferred over CS(2021) when treatment is episodic/non-absorbing (seismic shocks). CS(2021) ATT can flip sign when small cohorts dominate.
- [LEARN:data] mmi_event_raw.csv (219MB) available in 4. cleandata/ for monthly aggregation without re-running Python GIS step.
- [LEARN:stata] did_multiplegt_dyn does not store e(N) in the same way as reghdfe. Extract per-effect N from output table or e(N_switchers_Effect_1).
