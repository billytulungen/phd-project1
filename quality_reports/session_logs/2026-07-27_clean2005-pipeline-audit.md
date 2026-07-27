# Session Log: Audit of the raw → clean pipeline at the 2005 baseline
Date: 2026-07-27
Report: `2. paper 1/quality_reports/2026-07-27_clean2005_pipeline_audit.md`

## Goal
Verify that the cleaning chain producing the analysis panel at the 2005 baseline is correct.

## Approach
Read-only audit in five Stata passes rather than a re-run of the cleaner. Static code
reading first to locate candidate defects, then a live MCP probe for each one, so every
claim in the report rests on tool output. Chain audited:
`clean_podes_0024.do → 12a_collapse_podes_p2005.do → 12b_merge_mmi_p2005.do → M1_dropin_2005_inputs.do`.

Rejected: re-running `clean_podes_0024.do` end to end. The from-raw reproduction was
already verified byte-identical on 2026-07-25 and file mtimes are consistent
(preaggregate Jul 24 23:02 → p2005_harmonized Jul 25 11:04 → native Jul 25 11:09).
Reproducing the published main table exactly was used as the downstream integrity check
instead.

## Decisions Log
- [08:19] `levelsof` on 80k village ids overflows the macro (r198). Switched to `egen tag`.
- [08:21] Pre-aggregate `count` (625,897) exceeds `tab` total (625,240) → 657 rows carry a
  missing `year_podes`. `12a:51` uses `keep if year_podes >= 2005`, and missing satisfies
  `>=` in Stata, so these enter the collapse. Probed rather than assumed.
- [08:24] All 657 are prov 13/91/94, all with `conflict_intergroup` missing → PODES 2011
  nagari. Confirmed at [08:34] that all 657 parents are missing wave 2011, exactly.
- [08:24] Attrition denominator matters. 80,944 unbalanced villages is the wrong base — it
  is inflated by self-parented unmatched rows. Reframed against the PODES 2005 universe
  (68,566), giving 90.17% retention rather than an alarming 76%.
- [08:24] `(max)` collapse over pemekaran children reproduces `1−(1−p)^k` almost exactly in
  the data. Decided this needed a causal test, not just a description, since
  `n_raw_villages` trends upward and could confound.
- [08:30] Contamination test on the calendar-lag spec showed a 13.5% artifact share. Then
  noticed the paper's actual headline is the *windowed* spec, so re-ran against `d6_w1`.
  Correct target gives 1.6% — the earlier number would have overstated the problem.
- [08:34] My reproduction of `d6_w1` = −0.0090*** (0.0031), N=243,440 matches
  `tab_main_windowed_nb2005.tex` exactly. Pipeline integrity confirmed downstream.
- [08:38] Root cause located: `clean_podes_0024.do:11322` orders `year` after `type`, and
  line 11340 renames `varlist type-conflict_intergroup`. The desa branch at 11665 protects
  `year` and carries an explicit warning comment; the nagari branch does not.
- [08:38] Simulated both repairs on the real pre-aggregate. Year fix alone recovers nothing
  (61,826 → 61,826) because the nagari outcome is still missing. Both together give 62,283,
  prov 13 292 → 749. This ordering matters for the fix plan.

## Session End
Status: Done (audit only — no production code changed).

Findings, ranked: (1) West Sumatra 67% absent, from the nagari `year` rename plus the
unharmonized `r1101` conflict gate; (2) pemekaran `(max)`-collapse artifact, real but worth
1.6% of the headline; (3) wave-2008 covariate holes, already routed around by `$ctrl_base`;
(4) 1.37% `fallback_2003` anchor impurity; (5) `D_exposure_interval` excludes every wave
year from every window.

Open questions:
- Does the PODES 2011 nagari questionnaire's `r1101` series actually support the same
  warga/desa/suku decomposition as the desa `r1301` series? Needs a layout audit before
  the recovery fix can be written.
- `police` is also unharmonized for nagari, so recovered villages would carry a missing
  `L_police` at wave 2014. Decide whether to impute, drop the cell, or drop the control.

LEARN tags:
- [LEARN:stata] `keep if x >= N` retains missing, since missing exceeds any number. Any
  wave/year filter needs `& !mi(x)`. Two such filters in this pipeline cancelled each
  other, which hid the defect.
- [LEARN:stata] `foreach v of varlist a-z` binds to *current variable order*. An `order`
  statement placed earlier silently changes which variables a rename loop captures.
- [LEARN:audit] Test a construction artifact against the specification the paper actually
  publishes. The same artifact was 13.5% of the calendar-lag estimate and 1.6% of the
  windowed headline.
