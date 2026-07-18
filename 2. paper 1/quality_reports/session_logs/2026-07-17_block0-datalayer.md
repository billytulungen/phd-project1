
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
