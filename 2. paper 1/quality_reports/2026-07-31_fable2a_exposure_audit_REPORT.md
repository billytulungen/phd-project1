# Fable-2A Adversarial Audit: ShakeMap -> Treatment Construction (Exposure/GIS)

Date: 2026-07-31
Auditor: fable2a (independent adversarial segment audit)
Scope: ShakeMap raster -> zonal stats -> annual MMI -> lags/windows in 12b; KRB in_sample; PGA path.
Out of scope: PODES cleaning, crosswalk, match rates, IPE-vs-ShakeMap validation (audited by others today).

STATUS: COMPLETE. Every number below comes from a tool execution run today
(diagnostic scripts `1. dofiles/diagnostics/zz_fable2a_*.py`, existing production logs).
Items not confirmable by execution are labeled BELUM TERVERIFIKASI.

## VERDICT SUMMARY (by attack item)

1. **Aggregation rule** — Order VERIFIED: mean MMI per village per event (zonal), then max
   across events within calendar year; recomputation reproduces the live
   `mmi_event_native_b2005.csv` to the last digit on 5 spot-check events. BUT the mean is
   NOT area-weighted (unweighted pixel-CENTER mean, `all_touched` unset), and villages
   intersecting zero pixel centers are silently dropped -> **CRITICAL finding C1**.
2. **Nodata and units** — SAFE. 999.0 fallback verified harmless on all 349 nodata=None MMI
   rasters (no value outside [0,12] anywhere sampled); MMI is on the 1-10 scale. The PGA
   log/linear autodetect and the %g reading were validated pixel-by-pixel against each
   event's own MMI raster; the six extreme-max rasters (up to 848) are genuine %g offshore
   model extremes, NOT a repeat of the 100x bug. No village-level PGA exceeds 99.2%g.
3. **CRS** — Rasters carry NO CRS (.flt/.hdr, no .prj); pipeline implicitly assumes
   EPSG:4326. Empirically consistent (degree-valued bounds; exact reproduction). Bounding-box
   prefilter is inclusive (bbox overlap is a necessary condition for intersection) and cannot
   drop a legitimately intersecting village. MINOR: add an assertion.
4. **Timing** — The HEADLINE path is correctly enumeration-aligned: `exposure_windowed_p2005.csv`
   (May-to-May windows) and the first-exposure cohorts (12d / 10_build_event_assignment,
   May-1 cutoffs) use true event dates; the primary p2005 panel has waves 2005-2024 only
   (verified: 62,283 x 7), so the Aug-2002 issue is moot for it. BUT the calendar-year
   L1/L2/L3 and the misleadingly named `D_exposure_interval` in 12b are badly mistimed
   (quantified below) -> **MAJOR M1**. The stale docs still call L1 "primary".
5. **KRB / in_sample** — VERIFIED correct: kelas_num 3 = "Menengah", 4 = "Tinggi" in the
   source GPKG; in_sample = area-weighted DOMINANT class in {3,4}; 49,793 of 72,744 polygons
   in_sample==1; median KRB coverage 1.00; only 78 in_sample villages have <50% total KRB
   cover; 30 with no cover. Rule is defensible. MINOR: single UTM zone 49S used for
   all-Indonesia areas.
6. **Thresholds** — D_mmi6 on the village mean is only mildly conservative: within-village
   pixel spread (max-mean) median 0.02 MMI, p99 0.25-0.61; a pixel-max rule would add only
   +1.8% to +7.6% treated villages on the spot-check events. Second-order next to C1.

## Live pipeline (verified against 00_master_paper1_nb2005.do)

- A.4  `04b_build_peta_nb2005.do` -> shells `gis/build_peta_2005_from2014.py` -> `3. temp/peta_desa_2005.gpkg`
- A.5a `gis/04a_mmi_spatial_join_native.py` -> `3. temp/mmi_annual_raster_native_b2005.csv`, `mmi_event_native_b2005.csv`
- A.6a `gis/04b_krb_spatial_join_native.py` -> `4. cleandata/krb_flag_native_b2005.csv`
- A.8  `gis/10_build_event_assignment.py` (true event dates, May-1 cutoffs)
- A.10 `12_reanchor2005/12b_merge_mmi_p2005.do` -> `podes_mmi_p2005_b2005.dta` (L1/L2/L3 calendar lags + D_exposure_interval)
- B3.8 `33_pga_windowed_robust_nb2005.do` (input `4. cleandata/pga_event_raw.csv` from `gis/04a_pga_spatial_join.py`)
- NOT in master: `gis/06_build_exposure_windowed.py` (May-aligned windows, keyed id_parent_2003 — legacy b2003 path)

## Findings (running list)

### F1 [pending severity] — "Area-weighted mean" claim is not what rasterstats computes
`04a_mmi_spatial_join_native.py:23,120,143-148`: `zonal_stats(..., stats=["mean","count"], nodata=...)`
is called with DEFAULT `all_touched=False` and no weighting. The mean is an UNWEIGHTED average of
pixels whose CENTERS fall inside the polygon, not an area-weighted mean. Docstring and CLAUDE.md
say "area-weighted". Consequence: (a) doc claim wrong; (b) villages smaller than ~1 pixel can
intersect ZERO pixel centers -> `count==0` -> row dropped (line 154) -> village silently becomes
a zero-exposure control in 12b Step 5 zero-fill. Magnitude to be quantified below.

### F2 [pending] — Calendar-year lag vs May enumeration window (timing)
`12b_merge_mmi_p2005.do:86-110`: L1 = annual MMI at calendar year `field_year - 1`.
For a May-2005 enumeration the intended 12-month window is May2004-Apr2005; calendar-2004 L1
excludes Jan-Apr 2005 (0-4 months pre-enumeration) and includes Jan-Apr 2004 (13-16 months).
`D_exposure_interval` (Step 6, lines 121-150) is ALSO calendar-binned: `_eq_year > prev_fy
& _eq_year <= wave_year - 1`, so it drops all events in the previous wave's calendar year that
occurred AFTER the previous enumeration (e.g. Sep-Dec 2002 for the 2002->2005 interval) and all
events Jan-Apr of the wave year itself. It inherits, not fixes, the calendar artifact.
The correctly-timed May-1-cutoff assignment exists only in `10_build_event_assignment.py`
(staggered/event backbone) and in the retired `06_build_exposure_windowed.py` (id_parent_2003).
Quantification vs true event dates below.

### F3 [pending] — PGA robustness path uses centroid sampling at 2003-parent boundaries
`04a_pga_spatial_join.py`: single-pixel CENTROID sample per village (documented), keyed
`id_parent_2003`, polygons `3. temp/peta_desa_2003.gpkg`. `33_pga_windowed_robust_nb2005.do:39-73`
merges this m:1 on id_parent_2003 onto `analysis_panel_nb2005.dta`. So the PGA robustness column
differs from the primary treatment in THREE ways at once (measure, aggregation rule, boundary
vintage), while the table note says "keeping everything else fixed".

### F4 [pending] — nodata fallback 999.0; log/linear PGA autodetect
`04a_mmi_spatial_join_native.py:126`: `nodata = src.nodata if ... else 999.0`.
`04a_pga_spatial_join.py:198,204`: same fallback; log-scale detection = any sampled value < -0.5.
Verification against actual .hdr vintages below.

### F5 [pending] — KRB in_sample = area-weighted DOMINANT class in {3,4}
`04b_krb_spatial_join_native.py:144-179`: per-village dominant kelas_num by intersected area
(EPSG:32749 for all Indonesia), `in_sample = kelas_num in {3,4}`, NA if no cover.
To verify: kelas_num->label mapping (3=Medium, 4=High?), share of borderline villages.

### F6 [pending] — D_mmi6 on village MEAN is conservative
Quantification of within-village pixel spread on spot-check events below.

## Verified numbers

### V1. Raster inventory (zz_fable2a_raster_inventory.py, executed 2026-07-31)
- 1,672 mmi_mean.flt rasters. Declared nodata: 999.0 for 1,323; **None for 349**.
- The 999.0 fallback in `04a_mmi_spatial_join_native.py:126` is SAFE: full scan of all 349
  None-nodata MMI rasters found ZERO values outside [0,12]; 40-raster random scan also clean.
  MMI is on the 1-10 intensity scale everywhere sampled (max observed 10.0, 2012 event).
- **All rasters have CRS=None** (.flt/.hdr without .prj). The pipeline implicitly assumes
  EPSG:4326; bounds are degree-valued and consistent with lon/lat. Works, but unasserted.
- Pixel sizes vary by vintage: 0.00833 deg (~0.86 km2), 0.01667 deg (~3.44 km2),
  0.03333 deg (~13.8 km2 — the 2004 Aceh and 2005 Nias mega-events).

### V2. PGA units (zz_fable2a_pga2012_units.py + zz_fable2a_wald_units_check.py, executed)
- 1,323 log-scale (ln g) vs 349 linear rasters; autodetect threshold (-0.5) separates them
  cleanly in the scans run.
- 6 linear rasters have max>150 "%g" (up to 848.5, 2012 M8.6): SUSPICIOUS but RESOLVED —
  pixel-level comparison of Wald-1999 MMI vs each event's own mmi_mean.flt shows the %g
  reading fits (bias +0.2..+1.2 MMI) while a cm/s2 reading misfits badly (-2.4..-3.4).
  The 848%g pixels are offshore near-fault model extremes, not a unit error.
  2012 official raster = exactly 100x its own pga.shp contours (g), confirming %g.
- VERDICT: no repeat of the 100x PGA bug in the current code path.

### V3. Zonal spot-check (zz_fable2a_zonal_spotcheck.py, executed; 3 events)
- Reproduction: recomputed zonal means match the live `mmi_event_native_b2005.csv`
  EXACTLY (max|diff| = 0.000000; row counts identical) for usp000ej1c (Yogya 2006),
  usp000h237 (Padang 2009), us10007ghm (Pidie Jaya 2016). Live CSV = current code.
- **Small-village dropout (F1) CONFIRMED AND MATERIAL** (production call uses default
  all_touched=False, pixel-CENTER rule, unweighted mean — NOT area-weighted):
  - Yogya 2006 (px 0.00833): 556/15,775 in-bbox villages got count==0; 20 of them have
    all_touched mean>=6 (vs 304 treated).
  - Padang 2009 (px 0.01667): 1,821/11,719 dropped; **272 with mean>=6** (vs 1,168 treated).
  - Pidie Jaya 2016 (px 0.00833): 1,236/6,913 dropped; **403 with mean>=6** (vs 705
    treated = **+57% of the treated set misclassified as unexposed** for this event).
  These villages are silently zero-filled in 12b Step 5 and become never/not-yet-treated
  controls in the first-exposure assignment (10_build_event_assignment reads the same CSV).
- Village sizes vs pixel: 7.6% of the 72,744 valid polygons are smaller than one 0.00833-deg
  pixel; 34.6% smaller than one 0.01667-deg pixel; 70.5% smaller than one 0.03333-deg pixel.
- **Threshold conservatism (F6) is MINOR**: within-village pixel spread max-mean has median
  0.02, p99 0.25-0.61 MMI. Villages with pixel-max>=6 but mean<6: +7.6% (Yogya), +6.7%
  (Padang), +1.8% (Pidie Jaya) relative to the treated count. ShakeMap fields are smooth at
  village scale; the mean-vs-max choice is second-order next to the dropout issue above.

### V4. Mega-event dropout (zz_fable2a_zonal_2004aceh.py, executed) — THE CRITICAL ONE
The two largest earthquakes in the sample use coarse 0.03333-deg rasters (~13.8 km2 pixels;
70.5% of villages are smaller than one such pixel):
- **Aceh 2004-12-26 M9.1** (official20041226005853450_30): 8,274 of 14,965 in-bbox villages
  (55%) return count==0 under the production pixel-center rule; **2,010 of the dropped have
  all_touched mean>=6, versus only 598 treated recorded**. ~77% of plausibly MMI>=VI villages
  are missing from the recorded exposure for this event.
- **Nias 2005-03-28 M8.6** (official20050328160936530_30): 9,723 of 18,237 dropped; **3,857
  dropped with mean>=6 versus 3,154 recorded** (>50% missed).
Live CSV rows match the recomputed covered counts exactly (6,691 and 8,514), confirming the
production output embodies this dropout. Consequence: thousands of strongly-shaken villages
carry NO exposure record, are zero-filled in 12b (L*_has_mmi_record=0), and are NOT assigned
to any cohort by 10_build_event_assignment / 12d (both read the same event CSV) — they sit in
the comparison group as never/not-yet-treated neighbors of treated villages in the same
districts. Direction: attenuation of the ATT plus spatially correlated misclassification.
(Note: the `has_mmi_record` flag cannot catch this — these villages HAVE geometry and are
simply between pixel centers; their zero-fill is indistinguishable from "no footprint".)

### V5. Timing quantification (zz_fable2a_timing_check.py, executed)
From true event dates in `mmi_event_native_b2005.csv` (11,637 strong village-event rows,
169 events), comparing three D6 timing rules per village-wave:
- Calendar L1 (12b's primary lag) vs w0 (12-month pre-enumeration window, the documented
  intent): total treated 2,413 vs 4,863; **disagreement 4,208 village-waves = 86.5% of
  w0-treated**. vs w1 (fully-pre-outcome window): disagreement 116% of w1-treated.
- **Nias 2005-03-28 (3,154 villages, MMI>=6) occurred 34 days before the May-2005
  enumeration and is INVISIBLE to wave-2005 L1** (it sits in calendar 2005); it re-enters
  only as L3 of wave 2008. 42.2% of all strong village-event rows fall in Jan-Apr.
- `D_exposure_interval` (12b Step 6, calendar years strictly between waves): misses **4,655
  of 9,976 (46.7%) truly interval-exposed village-waves** (zero spurious), including Nias
  (3,104 for 2002->2005) and the 2021-01-14 Mamuju event (779 of 920 for 2018->2021),
  because it excludes both endpoint calendar years. It is labeled "windowed" but is NOT
  enumeration-aligned.
- The live headline inputs are CLEAN: `exposure_windowed_p2005.csv` (May-aligned, built from
  the native event dump; renamed to *_nb2005 by M1) and first-exposure cohorts with May-1
  cutoffs. Panel waves verified 2005-2024 only, so no Aug-2002 window applies.
- 12b log (fresh 2026-07-31 06:21) verified: N=435,981; in_sample=299,201; L1 record share
  50.94%; L1_D_mmi6 treated 1,824 (0.61%); D_exposure_interval exposed 3,899 — consistent
  with the calendar-rule counts above (i.e., roughly half the true interval exposure).

### V6. KRB (zz_fable2a_krb_check.py, executed)
kelas_num->label: 1=Sangat Rendah, 2=Rendah, 3=Menengah, 4=Tinggi (8,453 polygons).
krb_flag_native_b2005.csv: 72,744 rows; in_sample 1=49,793, 0=22,921, NA=30; classes 3/4 map
one-to-one into in_sample==1. krb_area_frac among in_sample==1: median 1.00, only 78 (0.2%)
below 0.5. The Medium/High definition in the code matches the documented rule.

### V7. PGA path (logs + zz_fable2a checks + pga_event_raw.csv)
- pga_event_raw.csv: 1,905,398 rows; village-level max 99.2%g; derived MMI max 9.28; 1.098%
  of rows >=VI. No implausible village values.
- 33_pga_windowed_robust log verified: PGA column reproduces the negative result
  (e.g., TWFE no-controls -0.0128 (0.0030), N=299,201; CS ATT -0.0125, p=0.0015).
- BUT the PGA treatment differs from the primary in three ways at once: centroid single-pixel
  sample (not zonal mean), 2003-vintage polygons (peta_desa_2003.gpkg), and a string-equality
  merge of true id_parent_2003 codes onto the panel's RENAMED native-2005 ids (M1 drop-in).
  Measured: 2,702 of 14,360 (18.8%) strong-PGA villages have no matching panel id and silently
  become controls; whether the remaining 81.2% string-matches all attach to the SAME physical
  village across vintages is BELUM TERVERIFIKASI (depends on 2003->2005 code stability;
  crosswalk is the sibling audit's scope). The tab_pga_robust note "keeping everything else
  fixed" overstates comparability.

### V8. Pipeline gaps (filesystem scan)
- 1,679 event folders; 7 lack mmi_mean.flt (all 2013, M5.2-5.6, mostly offshore; mi.shp
  present but the native script has no shp fallback) — excluded from exposure entirely. MINOR.
- The skip-audit code in 04a (added 2026-07-31) postdates the live CSV (Jul 12):
  `mmi_skipped_no_raster_b2005.csv` does not exist yet. Its counts are BELUM TERVERIFIKASI
  until the next 47-min re-run.
- The builder of the live headline exposure input, `06_build_exposure_windowed_p2005.py`,
  lives in `1. dofiles/_archive/helpers_unused/12_reanchor2005/` and is NOT called by the
  master (the master only asserts the CSV exists). The master therefore cannot regenerate
  the primary exposure input from the event dump. Replication gap.

## RANKED FINDINGS

### CRITICAL
- **C1. Small-village dropout in zonal statistics** (`gis/04a_mmi_spatial_join_native.py:143-156`).
  Default `all_touched=False` pixel-center rule + no fallback for polygons hitting zero pixel
  centers. On the coarse 2004/2005 mega-event rasters this misclassifies the MAJORITY of
  strongly-shaken small villages as unexposed (Aceh 2004: 2,010 missed vs 598 recorded;
  Nias 2005: 3,857 vs 3,154; also Pidie Jaya 2016: 403 vs 705; Padang 2009: 272 vs 1,168).
  Propagates into ALL downstream treatments (annual, windowed, cohorts). Consequence:
  attenuated ATT and spatially clustered control contamination.
  Fix candidates: `all_touched=True`, or centroid-fallback for count==0 polygons, or
  rasterstats' exact weighted stats; then re-run 04a (47 min) and rebuild downstream.

### MAJOR
- **M1. Mistimed calendar-lag variables still shipped and documented as primary**
  (`12_reanchor2005/12b_merge_mmi_p2005.do:86-150`). L1 disagrees with the documented
  12-month pre-enumeration window on 86.5% of treated village-waves; `D_exposure_interval`
  misses 46.7% of true between-enumeration exposure (Nias, Mamuju). Headline windowed/cohort
  tables are clean, but `L_mmi_mean` is used live in `09_displacement_rings_nb2005.do:111`
  (B4.6) as a conditioning variable, and `.claude/rules/paper1-quickref.md` still documents
  L1/L_D_mmi6 as "Primary treatment (use in main tables)". Retire or rename these variables
  (e.g., suffix `_calbin`) and fix the docs.
- **M2. PGA robustness cross-vintage key + centroid sampling** (`33_pga_windowed_robust_nb2005.do:39-73`,
  `gis/04a_pga_spatial_join.py`). 18.8% of strong-PGA villages unmatched into the panel;
  same-village attachment for matches unverified; single-pixel sampling. Rebuild the PGA
  exposure at native-2005 boundaries with the same zonal rule to make the "only the measure
  changes" claim true.
- **M3. Headline exposure builder archived** (`_archive/helpers_unused/12_reanchor2005/
  06_build_exposure_windowed_p2005.py` -> `3. temp/exposure_windowed_p2005.csv`, vintage
  Jul 27). Restore to the live tree and add a master step; otherwise replication fails from raw.

### MINOR
- m1. "Area-weighted" wording in `04a_mmi_spatial_join_native.py` docstring/log and root
  CLAUDE.md is inaccurate (unweighted pixel-center mean).
- m2. Rasters have no CRS; add an explicit bounds/CRS assertion before zonal_stats.
- m3. 349 rasters with nodata=None; the 999.0 fallback verified safe today — keep, but assert.
- m4. 7 ShakeMap folders without mmi_mean.flt (2013, M<=5.6) excluded; mi.shp fallback possible.
- m5. Mean-based D_mmi6 conservatism small (+1.8% to +7.6% would-be treated under max rule).
- m6. KRB areas computed in EPSG:32749 for the whole archipelago; distortion in the far east;
  majority rule locally robust, but an equal-area CRS (e.g., EPSG:6933) would be cleaner.

## Diagnostic scripts written (all read-only, prefix zz_fable2a_)
- `1. dofiles/diagnostics/zz_fable2a_raster_inventory.py`
- `1. dofiles/diagnostics/zz_fable2a_pga2012_units.py`
- `1. dofiles/diagnostics/zz_fable2a_wald_units_check.py`
- `1. dofiles/diagnostics/zz_fable2a_zonal_spotcheck.py`
- `1. dofiles/diagnostics/zz_fable2a_zonal_2004aceh.py`
- `1. dofiles/diagnostics/zz_fable2a_timing_check.py`
- `1. dofiles/diagnostics/zz_fable2a_krb_check.py`
