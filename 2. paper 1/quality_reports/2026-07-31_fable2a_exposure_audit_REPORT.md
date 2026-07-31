# Fable-2A Adversarial Audit: ShakeMap -> Treatment Construction (Exposure/GIS)

Date: 2026-07-31
Auditor: fable2a (independent adversarial segment audit)
Scope: ShakeMap raster -> zonal stats -> annual MMI -> lags/windows in 12b; KRB in_sample; PGA path.
Out of scope: PODES cleaning, crosswalk, match rates, IPE-vs-ShakeMap validation (audited by others today).

STATUS: IN PROGRESS — findings appended as verified. Anything marked BELUM TERVERIFIKASI
has not yet been confirmed by execution.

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

(to be appended)
