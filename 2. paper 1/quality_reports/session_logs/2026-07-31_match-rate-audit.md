# Session Log: Match-rate audit of the Paper 1 cleaning pipeline
Date: 2026-07-31
Report: quality_reports/2026-07-31_match_rate_audit_REPORT.md

## Goal
Answer "what is the match rate once the data are clean (PODES crosswalked, MMI
merged)?" with verified numbers, and fix whatever the audit turns up.

## Approach
Read the chain end to end (clean_podes_0024 → 02 crosswalk → 12a collapse →
04a/04b GIS joins → 12b merge → M1 drop-in), then measure every join live rather
than quoting existing logs. Two new diagnostic do-files were written so the
numbers are reproducible instead of one-off.

Alternatives rejected:
- Quoting the 97.80% from the 2026-07-27 `12a` log and stopping. That figure is
  only the crosswalk join; it says nothing about geometry or exposure coverage,
  and the interesting failure was downstream.
- Rebuilding exposure to recover the 7 rasterless 2013 events. Measured first:
  the largest village-mean MMI they can produce is 4.30, so no treatment
  indicator moves. Rebuilding would have cost a 47-minute GIS re-run plus the
  whole downstream battery for zero change to any dummy specification.

## Decisions Log
- [05:37] `levelsof` on 60k string ids blows the macro limit; replaced with
  `bysort ... keep if _n==1`.
- [06:11] Pre-aggregate has duplicate `id_raw_str` inside wave 2005 (130 doubled,
  6 tripled); the roster merge must be `m:1`, not `1:1`.
- [06:19] Attrition is NOT random: villages present in the crosswalk survive at
  93.92%, villages absent survive at 18.87%. That single split accounts for 36%
  of all dropped villages. Recorded as an open item, not fixed, because
  recovering them needs fuzzy matching and would change every paper number.
- [06:20] Confirmed via the USGS ComCat API that the five largest pre-2013
  events lacking a ShakeMap genuinely have no `shakemap` product. The gap is
  USGS archive coverage, not a downloader bug. Verified the cliff: M>=5.5
  coverage is 41-68% before 2013 and exactly 100% from 2013 on.
- [06:21] Decided to make the exposure zero-fill auditable in-panel
  (`has_geometry`, `L{1,2,3}_has_mmi_record`) rather than only in the log, since
  CLAUDE.md §8 already lists a measured-vs-imputed robustness row as owed.
- [06:30] Invariance check passed: `12e_battery_p2005` reproduces
  `d6_w1` b=-0.0084 se=0.0029 N=289,303 and warga -0.0052/0.0025 exactly, so the
  panel rebuild is estimate-neutral.

## Session End
Status: Done.

Files changed:
- `1. dofiles/gis/04a_mmi_spatial_join_native.py` — three separate skip counters,
  named logging of downloaded-but-rasterless events, audit CSV.
- `1. dofiles/12_reanchor2005/12b_merge_mmi_p2005.do` — `has_geometry` and
  `L{1,2,3}_has_mmi_record` flags, hard assert against fabricated zeros entering
  the estimation sample, coverage lines in the log.
- New: `1. dofiles/diagnostics/zz_diag_matchrate_p2005.do`,
  `1. dofiles/diagnostics/zz_diag_cw_attrition_p2005.do`.
- Regenerated (identical dimensions + 4 flags): `podes_mmi_p2005_b2005.dta`,
  `podes_mmi_native_b2005.dta`, `analysis_panel_nb2005.dta`.

Open questions for next session:
- Recover the 2,821 crosswalk-missing 2005 villages via fuzzy matching? Author
  decision; changes every number.
- Add the measured-vs-imputed exposure robustness column now that the flag
  exists, and disclose the pre-2013 ShakeMap gap in the data section.

LEARN tags:
- [LEARN:data] "Match rate" for this pipeline is four different numbers
  (crosswalk 97.80%, balance 87.79%, geometry 99.40%, exposure record 50.94%).
  Never quote one without saying which.
- [LEARN:verify] Measure materiality before rebuilding. The rasterless-event
  defect was real and the fix was a log change, because the events could not
  cross any threshold.
