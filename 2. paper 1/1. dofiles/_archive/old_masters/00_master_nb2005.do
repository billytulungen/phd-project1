version 19
clear all
unicode encoding set "utf-8"
set more off
capture log close

* ==============================================================================
* 00_master_nb2005.do
* Purpose : Runs full pipeline for baseline nb2005 (PRIMARY) only.
*
* Pipeline order:
*   [0]   fetch_usgs_catalog.py          → usgs_earthquakes_indonesia.csv
*   [1]   download_shakemap.py           → mmi_mean.flt + pga_mean.flt per event
*   [2]   02_build_crosswalk_nb2005.do   → chain_crosswalk_nb2005.csv
*   [3]   03_clean_podes_nb2005.do       → podes_panel_b2005_harmonized.dta
*   [4]   04_build_peta_b2003.do         → peta_desa_2003.gpkg (prerequisite for [4b])
*   [4b]  04b_build_peta_nb2005.do       → peta_desa_2005.gpkg
*   [5]   05_mmi_join_b2003.do           → mmi_annual_raster_only.csv (shared)
*   [5b]  05b_pga_join_b2003.do          → pga_annual_raster_only.csv (shared)
*   [5c]  05c_mmi_join_nb2005.do         → mmi_annual_raster_native_b2005.csv
*   [6]   06_krb_join_b2003.do           → krb_desa_raw.csv (shared)
*   [6b]  06b_krb_convert_b2003.do       → krb_flag_b{year}.csv (shared)
*   [6c]  06c_krb_join_nb2005.do         → krb_flag_native_b2005.csv
*   [7]   04_mmi_merge.do "nb2005"       → podes_mmi_b2005.dta (inline)
*   [7b]  07b_merge_nb2005.do            → podes_mmi_native_b2005.dta
*   [8]   08_analysis_main_nb2005.do     → tab_main_nb2005.tex
*   [9]   08_analysis_staggered_nb2005.do→ tab_dcdh_nb2005.xlsx
*   [10]  08_robustness_placebo_nb2005.do→ tab_fe_robustness_nb2005.tex
*   [11]  08_robustness_honestdid_nb2005.do → fig_honestdid_nb2005_*.pdf
*   [12]  08_robustness_acled_nb2005.do  → tab_acled_robustness_nb2005.tex
*   [13]  10_figures_nb2005.do           → fig_eventstudy_nb2005.pdf
*         10b_figures_year_nb2005.do     → fig_eventstudy_year_nb2005.pdf
*
* BASELINE: nb2005 — native 2005 boundaries (PRIMARY), 7 waves (2005–2024)
*   Dataset: 4. cleandata/podes_mmi_native_b2005.dta
*
* Usage:
*   cd "/Users/billytulungen/PhD Project/2. paper 1"
*   do "1. dofiles/00_master_nb2005.do"
*
*   To skip steps whose outputs already exist: set skip_N = 1 in SKIP FLAGS.
*   To re-run analysis only (data pipeline complete): set skip_0–skip_7b = 1.
* ==============================================================================

* ── Root directory ────────────────────────────────────────────────────────────
local root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`root'"

* ── Python interpreter (gis-env — required for all spatial scripts) ───────────
local GIS_PYTHON "/Users/billytulungen/gis-env/bin/python3"

* ── Log ───────────────────────────────────────────────────────────────────────
capture mkdir "2. log"
local logts = subinstr(subinstr("$S_DATE $S_TIME", " ", "_", .), ":", "-", .)
log using "2. log/00_master_nb2005_`logts'.log", replace text

di as text _newline(2) _dup(70) "="
di as text "00_master_nb2005.do  START  $S_DATE  $S_TIME"
di as text "Root: `root'"
di as text "Baseline: nb2005 (PRIMARY — native 2005 boundaries, 7 waves)"
di as text _dup(70) "="


* ==============================================================================
* SKIP FLAGS — set to 1 to skip a step
* ==============================================================================

local skip_0   = 1   // [0]   fetch USGS earthquake catalog
local skip_1   = 1   // [1]   download ShakeMap rasters
local skip_2   = 1   // [2]   build nb2005 chain crosswalk
local skip_3   = 1   // [3]   clean PODES — nb2005 panel
local skip_4   = 1   // [4]   build 2003 village boundary file
local skip_4b  = 1   // [4b]  build native 2005 village boundary file
local skip_5   = 1   // [5]   spatial join: MMI raster × b2003 polygons (shared)
local skip_5b  = 1   // [5b]  spatial join: PGA raster × b2003 polygons (shared)
local skip_5c  = 1   // [5c]  spatial join: MMI raster × nb2005 native polygons
local skip_6   = 1   // [6]   spatial join: KRB × b2003 polygons (shared)
local skip_6b  = 1   // [6b]  convert KRB → krb_flag_b{year}.csv (shared)
local skip_6c  = 1   // [6c]  spatial join: KRB × nb2005 native polygons
local skip_7   = 1   // [7]   merge MMI+PGA → podes_mmi_b2005.dta
local skip_7b  = 1   // [7b]  merge native KRB+MMI → podes_mmi_native_b2005.dta
local skip_8   = 0   // [8]   main TWFE analysis (LPM)
local skip_9   = 1   // [9]   staggered DiD
local skip_10  = 1   // [10]  robustness: placebo + TWFE variants
local skip_11  = 1   // [11]  robustness: HonestDiD sensitivity
local skip_12  = 1   // [12]  robustness: ACLED alternative outcome
local skip_13  = 1   // [13]  figures: event study
local skip_14  = 1   // [14]  heterogeneity: warga salvage + polarization vs fractionalization


* ==============================================================================
* [0] Fetch earthquake catalog from USGS API
* ==============================================================================

di as text _newline(2) _dup(70) "-"
di as text "[0] FETCH USGS EARTHQUAKE CATALOG"
di as text _dup(70) "-"

if `skip_0' {
    di as text "  SKIPPED (skip_0=1)"
}
else {
    capture confirm file "00. rawdata/Earthquake/usgs_earthquakes_indonesia.csv"
    if _rc == 0 {
        di as text "  usgs_earthquakes_indonesia.csv already exists — skipping."
    }
    else {
        di as text "  Running fetch_usgs_catalog.py ..."
        shell "`GIS_PYTHON'" "00. rawdata/Earthquake/fetch_usgs_catalog.py"
        confirm file "00. rawdata/Earthquake/usgs_earthquakes_indonesia.csv"
        di as text "  [0] DONE"
    }
}


* ==============================================================================
* [1] Download ShakeMap rasters from USGS
*     Runtime: several hours (parallel downloads; can be interrupted and resumed)
* ==============================================================================

di as text _newline(2) _dup(70) "-"
di as text "[1] DOWNLOAD SHAKEMAP RASTERS"
di as text _dup(70) "-"

if `skip_1' {
    di as text "  SKIPPED (skip_1=1)"
}
else {
    di as text "  Running download_shakemap.py ..."
    shell "`GIS_PYTHON'" "00. rawdata/Earthquake/download_shakemap.py"
    di as text "  [1] DONE"
}


* ==============================================================================
* [2] Build nb2005 chain crosswalk (waves 2005–2024 only)
*     Output: 3. temp/chain_crosswalk_nb2005.csv
* ==============================================================================

di as text _newline(2) _dup(70) "-"
di as text "[2] BUILD CHAIN CROSSWALK — nb2005"
di as text _dup(70) "-"

if `skip_2' { di as text "  SKIPPED (skip_2=1)" }
else { do "1. dofiles/02_build_crosswalk_nb2005.do" }


* ==============================================================================
* [3] Clean PODES — nb2005 panel (waves 2005–2024)
*     Output: 4. cleandata/podes_panel_b2005_harmonized.dta
*     Runtime: ~45 min
* ==============================================================================

di as text _newline(2) _dup(70) "-"
di as text "[3] CLEAN PODES — nb2005 PANEL"
di as text _dup(70) "-"

if `skip_3' { di as text "  SKIPPED (skip_3=1)" }
else { do "1. dofiles/03_clean_podes_nb2005.do" }


* ==============================================================================
* [4] Build 2003 village boundary file (prerequisite for [4b])
*     Output: 3. temp/peta_desa_2003.gpkg
* ==============================================================================

di as text _newline(2) _dup(70) "-"
di as text "[4] BUILD 2003 VILLAGE BOUNDARY FILE"
di as text _dup(70) "-"

if `skip_4' { di as text "  SKIPPED (skip_4=1)" }
else { do "1. dofiles/04_build_peta_b2003.do" }


* ==============================================================================
* [4b] Build native 2005 village boundary file
*      Output: 3. temp/peta_desa_2005.gpkg (build_peta_native.py runs all 3)
* ==============================================================================

di as text _newline(2) _dup(70) "-"
di as text "[4b] BUILD NATIVE 2005 VILLAGE BOUNDARY FILE"
di as text _dup(70) "-"

if `skip_4b' { di as text "  SKIPPED (skip_4b=1)" }
else { do "1. dofiles/04b_build_peta_nb2005.do" }


* ==============================================================================
* [5] Spatial join: MMI raster × b2003 polygons → mmi_annual_raster_only.csv
*     Output shared across all baselines
*     Runtime: ~20–60 min
* ==============================================================================

di as text _newline(2) _dup(70) "-"
di as text "[5] SPATIAL JOIN: MMI RASTER × b2003 POLYGONS (shared output)"
di as text _dup(70) "-"

if `skip_5' { di as text "  SKIPPED (skip_5=1)" }
else { do "1. dofiles/05_mmi_join_b2003.do" }


* ==============================================================================
* [5b] Spatial join: PGA raster × b2003 polygons → pga_annual_raster_only.csv
*      Output shared across all baselines
* ==============================================================================

di as text _newline(2) _dup(70) "-"
di as text "[5b] SPATIAL JOIN: PGA RASTER × b2003 POLYGONS (shared output)"
di as text _dup(70) "-"

if `skip_5b' { di as text "  SKIPPED (skip_5b=1)" }
else { do "1. dofiles/05b_pga_join_b2003.do" }


* ==============================================================================
* [5c] Spatial join: MMI raster × nb2005 native polygons
*      Output: 3. temp/mmi_annual_raster_native_b2005.csv
*      Runtime: ~8 min
* ==============================================================================

di as text _newline(2) _dup(70) "-"
di as text "[5c] SPATIAL JOIN: MMI RASTER × nb2005 NATIVE POLYGONS"
di as text _dup(70) "-"

if `skip_5c' { di as text "  SKIPPED (skip_5c=1)" }
else { do "1. dofiles/05c_mmi_join_nb2005.do" }


* ==============================================================================
* [6] Spatial join: KRB seismic zones × b2003 polygons → krb_desa_raw.csv
*     Output shared across all baselines
* ==============================================================================

di as text _newline(2) _dup(70) "-"
di as text "[6] SPATIAL JOIN: KRB × b2003 POLYGONS (shared output)"
di as text _dup(70) "-"

if `skip_6' { di as text "  SKIPPED (skip_6=1)" }
else { do "1. dofiles/06_krb_join_b2003.do" }


* ==============================================================================
* [6b] Convert krb_desa_raw.csv → krb_flag_b{year}.csv
*      Output shared across all baselines
* ==============================================================================

di as text _newline(2) _dup(70) "-"
di as text "[6b] CONVERT KRB → krb_flag_b{year}.csv (shared output)"
di as text _dup(70) "-"

if `skip_6b' { di as text "  SKIPPED (skip_6b=1)" }
else { do "1. dofiles/06b_krb_convert_b2003.do" }


* ==============================================================================
* [6c] Spatial join: KRB × nb2005 native polygons → krb_flag_native_b2005.csv
* ==============================================================================

di as text _newline(2) _dup(70) "-"
di as text "[6c] SPATIAL JOIN: KRB × nb2005 NATIVE POLYGONS"
di as text _dup(70) "-"

if `skip_6c' { di as text "  SKIPPED (skip_6c=1)" }
else { do "1. dofiles/06c_krb_join_nb2005.do" }


* ==============================================================================
* [7] Merge MMI+PGA → podes_mmi_b2005.dta (prerequisite for [7b])
*     Calls 04_mmi_merge.do "nb2005" — produces only the b2005 baseline
* ==============================================================================

di as text _newline(2) _dup(70) "-"
di as text "[7] MERGE MMI+PGA → podes_mmi_b2005.dta"
di as text _dup(70) "-"

if `skip_7' {
    di as text "  SKIPPED (skip_7=1)"
}
else {
    capture confirm file "4. cleandata/podes_mmi_b2005.dta"
    if _rc == 0 {
        di as text "  podes_mmi_b2005.dta already exists — skipping."
    }
    else {
        di as text "  Running 04_mmi_merge.do nb2005..."
        do "1. dofiles/gis/04_mmi_merge.do" "nb2005"
        confirm file "4. cleandata/podes_mmi_b2005.dta"
        di as text "  [7] DONE"
    }
}


* ==============================================================================
* [7b] Merge native KRB + native MMI → podes_mmi_native_b2005.dta
*      Output: 4. cleandata/podes_mmi_native_b2005.dta  ← ACTIVE DATASET
* ==============================================================================

di as text _newline(2) _dup(70) "-"
di as text "[7b] MERGE NATIVE KRB+MMI → podes_mmi_native_b2005.dta"
di as text _dup(70) "-"

if `skip_7b' { di as text "  SKIPPED (skip_7b=1)" }
else { do "1. dofiles/07b_merge_nb2005.do" }


* ==============================================================================
* [8] Main analysis — TWFE LPM  (baseline: nb2005)
*     Output: 5. output/tables/tab_main_nb2005.tex
* ==============================================================================

di as text _newline(2) _dup(70) "-"
di as text "[8] MAIN ANALYSIS — TWFE LPM  (baseline: nb2005)"
di as text _dup(70) "-"

if `skip_8' { di as text "  SKIPPED (skip_8=1)" }
else { do "1. dofiles/08_analysis_main_nb2005.do" }


* ==============================================================================
* [9] Staggered DiD  (baseline: nb2005)
*     Output: 5. output/tables/tab_dcdh_nb2005.xlsx
* ==============================================================================

di as text _newline(2) _dup(70) "-"
di as text "[9] STAGGERED DiD  (baseline: nb2005)"
di as text _dup(70) "-"

if `skip_9' { di as text "  SKIPPED (skip_9=1)" }
else { do "1. dofiles/08_analysis_staggered_nb2005.do" }


* ==============================================================================
* [10] Robustness: placebo + TWFE variants  (baseline: nb2005)
*      Output: 5. output/tables/tab_fe_robustness_nb2005.tex
* ==============================================================================

di as text _newline(2) _dup(70) "-"
di as text "[10] ROBUSTNESS: PLACEBO + TWFE VARIANTS  (baseline: nb2005)"
di as text _dup(70) "-"

if `skip_10' { di as text "  SKIPPED (skip_10=1)" }
else { do "1. dofiles/08_robustness_placebo_nb2005.do" }


* ==============================================================================
* [11] Robustness: HonestDiD sensitivity  (baseline: nb2005)
*      Output: 5. output/figures/fig_honestdid_nb2005_*.pdf
*      Runtime: ~20–40 min
* ==============================================================================

di as text _newline(2) _dup(70) "-"
di as text "[11] ROBUSTNESS: HonestDiD SENSITIVITY  (baseline: nb2005)"
di as text _dup(70) "-"

if `skip_11' { di as text "  SKIPPED (skip_11=1)" }
else { do "1. dofiles/08_robustness_honestdid_nb2005.do" }


* ==============================================================================
* [12] Robustness: ACLED alternative conflict outcome  (baseline: nb2005)
*      Output: 5. output/tables/tab_acled_robustness_nb2005.tex
* ==============================================================================

di as text _newline(2) _dup(70) "-"
di as text "[12] ROBUSTNESS: ACLED ALTERNATIVE OUTCOME  (baseline: nb2005)"
di as text _dup(70) "-"

capture confirm file "3. temp/acled_village_year.csv"
if _rc != 0 {
    di as text "  WARNING [12]: acled_village_year.csv not found — step auto-skipped."
    local skip_12 = 1
}

if `skip_12' { di as text "  SKIPPED (skip_12=1)" }
else { do "1. dofiles/08_robustness_acled_nb2005.do" }


* ==============================================================================
* [13] Figures: event study  (baseline: nb2005)
*      Output: 5. output/figures/fig_eventstudy_nb2005.pdf
*              5. output/figures/fig_eventstudy_year_nb2005.pdf
* ==============================================================================

di as text _newline(2) _dup(70) "-"
di as text "[13] FIGURES: EVENT STUDY  (baseline: nb2005)"
di as text _dup(70) "-"

if `skip_13' {
    di as text "  SKIPPED (skip_13=1)"
}
else {
    do "1. dofiles/10_figures_nb2005.do"
    do "1. dofiles/10b_figures_year_nb2005.do"
}


* ==============================================================================
* [14] Heterogeneity: warga salvage + polarization vs fractionalization
*      (Bellemare 2020 sec 6.3; standalone, NOT folded into the MHT family)
*      Output: 5. output/tables/tab_het_warga_nb2005.tex
*              5. output/tables/tab_het_pvsf_nb2005.tex
* ==============================================================================

di as text _newline(2) _dup(70) "-"
di as text "[14] HETEROGENEITY: WARGA SALVAGE + POLARIZATION vs FRACTIONALIZATION"
di as text _dup(70) "-"

if `skip_14' {
    di as text "  SKIPPED (skip_14=1)"
}
else {
    do "1. dofiles/09_het_warga_and_pvsf_nb2005.do"
}


* ==============================================================================
* FINAL SUMMARY
* ==============================================================================

di as text _newline(2) _dup(70) "="
di as text "PIPELINE COMPLETE  $S_DATE  $S_TIME"
di as text "Baseline: nb2005 (PRIMARY — native 2005 boundaries, 7 waves 2005–2024)"
di as text _dup(70) "="

capture log close
