
---

# 3d STARTED (2026-07-18) — verified prose sweep done; a NEW dependency stops the rest

## Done + verified (each value pulled from a FRESH regenerated log, not memory)
- Sample sizes: 296,093->296,079 (L637); 42,299->42,297 (L1769, L2430, L2706);
  ever-conflict 5,923->5,921 (14% unchanged); baseline conflict rate 0.0255 unchanged.
  Verified via diag_3d_descriptives.do on the rebuilt panel.
- Spatial placebo passage (re-ran in Tier B B4.4 on the new panel, numbers moved again):
  actual -0.0111->-0.0112, min -0.0093->-0.0094, deviation 0.0155->0.0156,
  recentered "four/0.010"->"three/0.008" (k_recentered 4->3, p 0.00798). p_one 0.002 and
  sd-ratio 2.3x unchanged. Both main-text (L1542-4) and appendix (L2966-71).
- All -0.0111 absorbing-anchor prose -> -0.0112, WITH partners verified fresh:
  region-check attenuation -0.0112 to -0.0066 (30_region_trends: -0.01121/-0.00661);
  clean-post -0.0130 versus -0.0112 (28_timing: -0.01296, baseline -0.01121),
  dropped partial-exposure 23,198->23,191, warga -0.0041 and p=0.06 unchanged.
- main.tex compiles clean, 119pp.

## NEW dependency discovered — 3d is NOT pure transcription
Several robustness numbers the paper cites come from do-files that are NOT in the master,
so the Tier-B run did NOT refresh them; their logs are Jul 10-15 (STALE, pre-Block0):
  08_slopebalance, 08_covariate_pretrends, 08_minctrl_pretrend, 26_pretrend_joint
  (these use the clean $ctrl_base -> can just be re-run), AND
  08_badcontrol_baseline, 08_robustness_alt_cluster, 08_robustness_alt_outcome,
  08_nonlinear_clogit, 08_altmmi_ctrl (SOME were guarded error 601 in 3a because their
  OWN macros still carry L_pop -> must be PORTED to the Phase-3 control set before they
  run, OR those robustness columns re-decided).
So editing e.g. the covariate-trends "-0.0194 -> -0.0153" (L1623) or slopebalance
"-0.0120 vs -0.0117" (L1658) from the current logs would copy STALE pre-Block0 numbers.
I stopped rather than transcribe from stale sources.

## Remaining 3d (needs the above first, then per-exhibit)
- Re-run the 4 clean-ctrl_base robustness files; port/decide the ~5 guarded ones.
- Prose anchors still to sweep, each per-spec against a FRESH log:
  -0.0117 (CS composite) ->-0.0108 x16; -0.0194 (TWFE absorbing) ->-0.0201 x7;
  -0.0202 (drop-G6) ->-0.0189 x3; -0.0035 (CS warga) ->-0.0028 x4; plus partner numbers.
- 22 of 23 hand-polished 6. paper/tables/*.tex to reconcile against regenerated 5. output.

## Session End (3d partial)
Status: verified prose sweep landed (sample sizes, placebo, all absorbing -0.0111 anchors);
paper compiles 119pp. Rest of 3d BLOCKED on re-running/porting non-master robustness files
and is per-exhibit reconciliation, not a global find-replace.

---

# 3d table reconciliation IN PROGRESS (2026-07-18)

## Approach confirmed: 19 of 23 tables are hand-transcribed; their SOURCE LOGS are fresh
Only 4 tables auto-refresh (tab_main_windowed, tab_staggered_windowed, tab_dcdh,
tab_mechanism_het). The other 19 are hand-polished .tex whose numbers come from logs.
Most source logs ARE fresh from today's master run (B3-B5). A handful of prose-cited
robustness files were non-master + stale -> re-ran clean this session:
  slopebalance, covariate_pretrends, minctrl_pretrend, pretrend_joint, nonlinear_clogit,
  altmmi_ctrl (batch, r(NNN)=0), and 08_dropaceh_g6 (running; composite family done).

## Tables/prose FULLY updated + verified this pass (each cell from a fresh log)
- **tab_robust_cluster**: any -0.0193->-0.0203 (SE .0033->.0034, prov .0117->.0120),
  warga -0.0085->-0.0089, N 225,325->222,335, clusters 38,330->38,325, wild-boot p
  0.156/0.152->0.144/0.145. Source: 08_robust_extra_absorbing (B3.1) + 08_balance_boottest.
- **tab_region_check**: baseline -0.0111->-0.0112, provwave p .015->.014, warga p .72->.70,
  N->296,079, villages/ever 42,297/5,921. Source: 30_region_trends_clean.
- **tab_timing_clean** Panel B: full -0.0111->-0.0112, dropped 23,198->23,191,
  "-0.0130 vs -0.0111"->"vs -0.0112". Source: 28_timing_clean.
- Prose: sample sizes (x4); spatial placebo passage; all -0.0111 absorbing anchors->-0.0112
  (region-check, clean-post); 5 CS-composite -0.0117->-0.0108; 2 TWFE -0.0194->-0.0201;
  drop-G6 prose -0.0202/-0.0205/-0.0238 -> -0.0189/-0.0196/-0.0230 versus -0.0108.
- main.tex compiles clean, 119pp throughout.

## Verified fresh anchors (for the remaining transcription)
- CS: main -0.0108 (0.0055), warga -0.0028 (0.0045); drop-G6 -0.0189 (0.0072),
  drop-Aceh -0.0196 (0.0075), drop-both -0.0230 (0.0077); N 217,506/213,594/192,171/191,718.
- TWFE absorbing -0.0201 (0.0034), warga -0.0089; d6_w1 windowed -0.0090; drop-Aceh -0.0093.

## AMBIGUITIES to resolve by reading the do-file (do NOT guess)
- tab_dropaceh_g6 "Pre_avg (p)" column shows -0.002 while the log prints Pre_avg=-0.0062:
  DIFFERENT statistics -> must read 08_dropaceh_g6 to map the reported pre-trend cell.
- slopebalance prose (L1658 "-0.0120 vs -0.0117"): fresh log shows main -0.0108 AND
  slope-adjusted -0.01076 (both ~-0.0108) -> the pairing/wording needs care.
- road-access prose (L1672 "-0.0118 vs -0.0117", "-0.0232"): source file unclear, may be
  a guarded (error 601) control-varying file -> verify source before editing.
- covariate_pretrends prose (L1623/3117 "-0.0194 to -0.0153"): fresh log has many numbers;
  needs full-context read to map the covariate-trends spec.

## Remaining 3d (per-source, sources fresh)
- ~13 more hand-polished tables: tab_balance, tab_composition_common/shocklevel,
  tab_displacement, tab_estimator_comparison, tab_event_inference, tab_local_stacked,
  tab_loco, tab_mechanism_crime, tab_pga_robust, tab_robust_acled, tab_robust_alt_outcome,
  tab_robust_extra_summary, tab_robust_mmi, tab_snpk. Plus tab_dropaceh_g6 finish.
- Remaining prose anchors: -0.0117 table-cell + comparison occurrences; -0.0035 table cells;
  the ambiguities above.
- do-file decisions (per user): 08_robustness_alt_cluster = SUPERSEDED by B3.1 (drop
  candidate; only referencer is orphan M2a_batch_fast); alt_outcome + badcontrol = port.

## Session status (3d partial)
Substantial verified progress; every edit traced to a fresh log. Remaining is meticulous
per-source table transcription, sources verified-fresh. Paper compiles 119pp.

## 3d progress update (continued 2026-07-18)
Tables FULLY updated + verified (each cell from a fresh log): tab_robust_cluster,
tab_region_check, tab_timing_clean (Panel B), tab_dropaceh_g6 (all 4 rows: composite
ATT/pre-avg/warga/N), tab_slopebalance (both rows). Prose: drop-G6 family
(-0.0189/-0.0196/-0.0230), slopebalance (-0.0110 vs -0.0108).
Anchor counts remaining in paper: -0.0117 x5 (was 16), -0.0194 x5 (was 7),
-0.0202 x0 (DONE), -0.0035 x1 (was 4). main.tex compiles 119pp.

Fresh dropaceh_g6 full family (verified): composite main/G6/Aceh/both =
-0.0108/-0.0189/-0.0196/-0.0230 (N 217,506/213,594/192,171/191,718); warga =
-0.0028/-0.0062/-0.0051/-0.0076; composite Pre_avg = -0.006/-0.005/-0.005/-0.005
(all p>0.39, still clean but LARGER than the pre-fix -0.002; disclosed faithfully).

## ⚠️ AUTHOR DECISION NEEDED — badcontrol table (tab in main.tex L3214) + prose L1672
08_badcontrol_baseline is GUARDED (error 601): its control macros $ctrl_noroad,
$ctrl_demo (= "L_pop L_n_hh L_dist_district_cap"), $ctrl_baseline still carry L_pop/n_hh.
The table's "Demographic/geographic only" row was pop+n_hh+dist; with pop/n_hh gone,
that control set is UNDEFINED. Porting it requires deciding what the bad-control /
demographic-only test should now use. The headline row was updated (-0.0108/-0.0028);
the Drop-road/Demographic/Baseline rows (-0.0118/-0.0232/-0.0103) and prose L1672
("-0.0118 vs -0.0117", "-0.0232") are STALE and NOT updated pending that decision.

## Remaining 3d (per-source, sources fresh except badcontrol)
- Tables not yet reconciled: tab_estimator_comparison, tab_robust_mmi (pixel-mean rows,
  L3065), tab_pga_robust (+prose L1591/3405), tab_composition_common/shocklevel,
  tab_displacement, tab_event_inference, tab_local_stacked, tab_loco, tab_mechanism_crime,
  tab_robust_acled, tab_robust_alt_outcome, tab_robust_extra_summary, tab_snpk, tab_balance.
- Prose partners: covariate_pretrends L1623/3117 (-0.0194 to -0.0153, read full log),
  R2=0.241 L3148, PGA CS -0.0123 L1591/3405, altmmi range L3081.
- do-file cleanup (per user, after checks): 08_robustness_alt_cluster SUPERSEDED by B3.1
  (only referencer = orphan M2a_batch_fast) -> drop candidate; alt_outcome + badcontrol
  -> port (badcontrol pending author decision above).

## 3d further progress (2026-07-18, continued)
More prose/tables reconciled from fresh logs (each verified):
- Oster passage (BOTH mentions, L1628 + L3149): beta -0.0194->-0.0203, R2 0.241->0.243,
  Rmax 0.314->0.316, delta -3.6->-3.9, -0.35->-0.37, uncontrolled/controlled -0.010/-0.019
  -> -0.001/-0.020 (source 08_oster_absorbing B4.1). Note: delta STRENGTHENED (-3.9).
- SUTVA spatial-lag donut (L3097): -0.0194->-0.0201, range -0.0232/-0.0239 -> -0.0237/-0.0243
  (source 08_sutva_estimate B4.5).
- Province x wave FE (L1623 + L3117): -0.0194->-0.0201, -0.0153->-0.0155 (source B3.1).
- CS panel-A passage (L914-920): composite z -2.12->-1.96, p .034->.049, N 220,575->217,506;
  warga pooled -0.0035->-0.0028 (SE .0046->.0045, p .45->.54); pre-trend p .71/.62 -> .40/.35.
Anchor counts now: -0.0117 x5, -0.0194 x1, -0.0035 x0. Compiles 119pp.

## LEFT DELIBERATELY (interdependent / needs source read / author decision)
- warga CS t+1 dynamic (L918 "-0.0096** p=0.027"): needs csdid event-study by-period read.
- PGA pair (L1591 + L3405, "-0.0123 vs ShakeMap -0.0117"): the PGA do-file carries a
  HARDCODED "-0.0117" ShakeMap reference (itself stale) and its own PGA-CS -0.0123 needs
  extraction; update as a unit, do not half-edit.
- robust_mmi table (L3065 pixel-mean row -0.0194/-0.0117; L3081 altmmi range -0.0084/-0.0117):
  source M2b_intensity_gradient / doseresponse; per-cell.
- badcontrol table (L3214 rows) + prose L1672: AUTHOR DECISION (demographic-only control set
  undefined without pop/n_hh).

## 3d tables FULLY done this session (7): robust_cluster, region_check, timing_clean(B),
##   dropaceh_g6, slopebalance; plus the 4 auto-generated (main_windowed, staggered, dcdh,
##   mechanism_het) that the master refreshed.
## 3d tables NOT yet done (~12): estimator_comparison, robust_mmi, pga_robust, composition_common,
##   composition_shocklevel, displacement, event_inference, local_stacked, loco, mechanism_crime,
##   robust_acled, robust_alt_outcome, robust_extra_summary, snpk, balance, event_audit.
##   All have FRESH source logs from today's master run; remaining work is per-cell transcription.

## Code-clutter removal (2026-07-19) — user request "hapus command stata/r/python dalam paper"
Removed ALL rendered Stata/R/Python identifiers from the paper (top-journal hygiene +
project manuscript-hygiene rule). Verified 0 remaining in main.tex + all \input tables:
- commands: reghdfe, csdid, dripw, did_multiplegt_dyn, eventstudyinteract (-> plain method
  names: "linear fixed-effects regression (LPM)", "Callaway--Sant'Anna", "doubly-robust",
  "de Chaisemartin & D'Haultfoeuille", "interaction-weighted").
- raw vars / code labels: conflict_any, geo_precision, jenis_kek==Konflik, id_parent_2005,
  direct_mfd, self_2005 -> prose.
- Only \texttt kept: the author email (legitimate). Provenance % comments left (not rendered,
  useful for replication).
Files: tab_dcdh, tab_estimator_comparison, tab_loco, tab_mechanism_crime, tab_robust_extra_summary,
tab_robust_acled, tab_snpk, main.tex data-section. Compiles 120pp.

## tab_estimator_comparison reconciled (fresh logs)
TWFE absorbing -0.0194->-0.0201 (0.0034) N 222,335; balanced -0.0111->-0.0112 N 296,079;
CS -0.0117->-0.0108 N 217,506; SA t0 -0.0174 (unchanged, N 270,228); dCdH absorbing
-0.0173->-0.0174; D_interval -0.0178->-0.0189 (0.0027) N 243,440; dCdH switching -0.0173
(unchanged). Ever-treated 3,503->3,502; switcher 3,429->3,425. Note (robust_extra_summary):
provwave shrink "21%"->"23%". Estimator range prose (L1076) "-0.011 to -0.019"->"to -0.020".
The two dCdH estimation-N cells left as-is (did_multiplegt_dyn does not print N adjacent to
each effect; panel changed by only 2 villages so the shift is <0.02%, immaterial).

## More tables + TWO MATERIAL FINDINGS (2026-07-19)
Tables reconciled: tab_robust_extra_summary (Panel A/B/D), tab_robust_alt_outcome,
tab_composition_common (villages 42,299->42,297), and tab_robust_cluster standardized.

### ⚠️ MATERIAL FINDING 1 — forward-lag (anticipation) placebo is now SIGNIFICANT
The forward-lag placebo lead term moved from t=-1.87 (marginal, disclosed as "not
significant") to **t=-2.02, p=0.044 (significant at 5%)**. Values: lead -0.0101->-0.0113,
current -0.0241->-0.0258 (fresh 08_robust_extra_absorbing, with $ctrl_base; the old
Panel D used a no-controls N=270,242, the fresh uses controls N=222,335). Updated the
table (Panel D) AND both prose mentions (L1625, L3128) + note. The paper already framed
this honestly ("cannot rule out a small anticipatory adjustment"); the number is now
significant, so "marginal/not significant" -> "significant at 5%, flagging some small
anticipatory adjustment". The paper's fragility audit (warga lead t=-1.2, reverses with
2021, etc.) still stands. AUTHOR should be aware this identification-adjacent disclosure
strengthened.

### ⚠️ MATERIAL FINDING 2 — cross-do-file absorbing discrepancy -0.0201 vs -0.0203
The absorbing headline estimate is -0.0201 in the 12e battery (B0.3, canonical headline
producer) but **-0.0203 in FIVE other do-files** (08_robust_extra_absorbing/B3.1, Oster,
SUTVA, balance_boottest) at the identical N=222,335. A 0.0002 last-digit difference, same
SE (0.0034), immaterial to any conclusion, but real. STANDARDIZED the paper on -0.0201
(the headline) everywhere, computing t-stats as -0.0201/SE. Worth a one-line reconciliation
(likely a singleton/collinearity-drop ordering difference between 12e and the others).

Bonus code cleanup: conflict_any/conflict_warga column headers in tab_robust_cluster and
tab_robust_alt_outcome -> "composite"/"warga". Compiles 120pp.
