# Paper Revision Map — Staggered DiD (window-aligned first exposure)
Date: 2026-07-04
Scope: `6. paper/main.tex` staggered-DiD numbers & narrative → align to the final
verified spec. All new numbers verified via Stata MCP (see session log
`2026-07-03_staggered-estimator-recheck.md` + memory `project-staggered-final-windowed`).

## What changed in the analysis
- Treatment timing corrected: **window-aligned first exposure** (cohort = first PODES
  wave whose May enumeration is AFTER the first MMI≥VI event). Fixes calendar mis-timing
  that (with the 2008 conflict-definition break) produced a spurious t−1 pre-trend.
- **conflict_warga** added as the definition-consistent comparability outcome, shown
  beside **conflict_any** (composite). Pre-trends are clean on the consistent outcome.
- Third estimator **Sun–Abraham** added; **HonestDiD** breakdown reported.
- New table: `tables/tab_staggered_windowed_nb2005.tex` (replaces `tab_staggered_nb2005.tex`).

## Headline change (IMPORTANT — author framing decision)
Old headline: CS ATT **−0.044***** = **170%** of a 2.6% baseline; clean parallel trends.
New (conflict_any = recommended primary): CS ATT **−0.0288*** ** (SE 0.0087), N=223,026,
= **~111%** of the 2.6% baseline. Sun–Abraham Tp0 −0.0242***, Tp1 −0.0221***.
The effect is **partly lagged** (csdid Tp0 noisy, effect firms at Tp1/Tp2; SA Tp0 sig).
The "170% of baseline" and "puzzlingly large" framing must soften to "~110% of baseline,
economically large but moderate."

## Number swap table (old → new; grep line refs in main.tex)
| main.tex line(s) | OLD | NEW |
|---|---|---|
| 87 (abstract) | −4.4 pp, SE 0.009, z=−4.92, p<0.001 | −2.9 pp, SE 0.009 (0.0087), z=−3.31, p=0.001 |
| 88–89 (abstract) | 170 percent of baseline | ~110 percent of baseline (2.6%) |
| 90, 131, 477, 497, 520, 660, 670, 764 | Wald p = 0.608 | Pre\_avg p = 0.64 (conflict\_any) / 0.71 (conflict\_warga); leads n.s. |
| 124–125 | 4.4 pp / baseline 2.6% | 2.9 pp / baseline 2.6% |
| 519–520 | CS ATT −0.044***, SE 0.009, z=−4.92, N=205,290 | −0.0288***, SE 0.0087, z=−3.31, N=223,026 |
| 517 | TWFE −0.030***, N=214,965 | TWFE (windowed, warga) −0.027***, SE 0.004; (recompute for conflict\_any if used) |
| 533–534 | 4.4 pp, CI [−6.2,−2.7], 170% | 2.9 pp, CI [−4.6,−1.2], ~110% |
| 615 | CS ATT −0.044 | −0.029 |
| 519 tab ref | `\input{tables/tab_staggered_nb2005.tex}` | `\input{tables/tab_staggered_windowed_nb2005.tex}` |
| 660–661 | pre-trend Wald 0.608 | leads n.s.; Pre\_avg p=0.64 (any)/0.71 (warga) |
| 666–667 | Tp0–Tp4 range −0.040 to −0.055 | Tp1 −0.041, Tp2 −0.030 (conflict\_any); note lag |
| 670 | reps=500; N=205,290 | analytical dripw SE; N=223,026 |
| 679, 714, 929 | −4.4 pp | −2.9 pp; drop "170 percent" |

## New robustness paragraph to ADD (verified)
- **Timing/measurement:** window-aligned first exposure corrects calendar mis-timing
  (~21% of treated villages, 1,282/5,998, first-observed one wave too early).
- **Comparability:** on the definition-consistent `conflict_warga`, parallel-trends leads
  are clean (SA Tm3 p=0.78, Tm2 p=0.53) and the effect holds (SA Tp0 −0.0139***, Tp1
  −0.0137***); csdid pooled ATT −0.012 (p=0.11, effect concentrated at Tp1 −0.023***).
- **HonestDiD (Rambachan–Roth):** RM restriction breakdown **M̄ ≈ 1.0** for both outcomes
  (effect survives a post-treatment violation as large as the biggest pre-period movement).

## Framing decision needed from author
1. Primary outcome: recommend **conflict_any** (matches estimand "any communal conflict";
   −0.029***), with **conflict_warga** as the identification-validity/comparability check.
2. How to present the **lagged** effect (Tp0 vs Tp1) — SA gives significant immediate; csdid
   lagged. Recommend an event-study-forward narrative.
3. Whether to also re-run **dCdH** on conflict_warga (currently D_interval + conflict_any).

## Do NOT forget
- Regenerate/replace the primary table `\input` to the windowed table.
- The old `tab_staggered_nb2005.tex` is now superseded.
- csdid calendar do-files were overwritten by the windowed versions; recover from git if a
  calendar comparison is wanted.
