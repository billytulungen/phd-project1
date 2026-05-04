version 19
clear all
unicode encoding set "utf-8"
set more off
capture log close

* ==============================================================================
* 00_master_nb2008.do
* Purpose : Runs full pipeline for baseline nb2008 (robustness) only.
*
* Pipeline order:
*   [0]   fetch_usgs_catalog.py           → usgs_earthquakes_indonesia.csv
*   [1]   download_shakemap.py            → mmi_mean.flt + pga_mean.flt per event
*   [2]   02_build_crosswalk_nb2008.do    → chain_crosswalk_nb2008.csv
*   [3]   03_clean_podes_nb2008.do        → podes_panel_b2008_harmonized.dta
*   [4]   04_build_peta_b2003.do          → peta_desa_2003.gpkg (prerequisite for [4b])
*   [4b]  04b_build_peta_nb2008.do        → peta_desa_2008.gpkg
*   [5]   05_mmi_join_b2003.do            → mmi_annual_raster_only.csv (shared)
*   [5b]  05b_pga_join_b2003.do           → pga_annual_raster_only.csv (shared)
*   [5c]  05c_mmi_join_nb2008.do          → mmi_annual_raster_native_b2008.csv
*   [6]   06_krb_join_b2003.do            → krb_desa_raw.csv (shared)
*   [6b]  06b_krb_convert_b2003.do        → krb_flag_b{year}.csv (shared)
*   [6c]  06c_krb_join_nb2008.do          → krb_flag_native_b2008.csv
*   [7]   04_mmi_merge.do "nb2008"        → podes_mmi_b2008.dta (inline)
*   [7b]  07b_merge_nb2008.do             → podes_mmi_native_b2008.dta
*   [8]   08_analysis_main_nb2008.do      → tab_main_nb2008.tex
*   [9]   08_analysis_staggered_nb2008.do → tab_dcdh_nb2008.xlsx
*   [10]  08_robustness_placebo_nb2008.do → tab_fe_robustness_nb2008.tex
*   [11]  08_robustness_honestdid_nb2008.do → fig_honestdid_nb2008_*.pdf
*   [12]  08_robustness_acled_nb2008.do   → tab_acled_robustness_nb2008.tex
*   [13]  10_figures_nb2008.do            → fig_eventstudy_nb2008.pdf
*         10b_figures_year_nb2008.do      → fig_eventstudy_year_nb2008.pdf
*
* BASELINE: nb2008 — native 2008 boundaries, 6 waves (2008–2024)
*   Dataset: 4. cleandata/podes_mmi_native_b2008.dta
*
* Usage:
*   cd "/Users/billytulungen/PhD Project/2. paper 1"
*   do "1. dofiles/00_master_nb2008.do"
*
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
log using "2. log/00_master_nb2008_`logts'.log", replace text

di as text _newline(2) _dup(70) "="
di as text "00_master_nb2008.do  START  $S_DATE  $S_TIME"
di as text "Root: `root'"
di as text "Baseline: nb2008 (robustness — native 2008 boundaries, 6 waves)"
di as text _dup(70) "="


* ==============================================================================
* SKIP FLAGS — set to 1 to skip a step
* ==============================================================================

local skip_0   = 1
local skip_1   = 1
local skip_2   = 1
local skip_3   = 1
local skip_4   = 1
local skip_4b  = 1
local skip_5   = 1
local skip_5b  = 1
local skip_5c  = 1
local skip_6   = 1
local skip_6b  = 1
local skip_6c  = 1
local skip_7   = 1
local skip_7b  = 1
local skip_8   = 0
local skip_9   = 1
local skip_10  = 1
local skip_11  = 1
local skip_12  = 1
local skip_13  = 1


* ==============================================================================
* [0] Fetch earthquake catalog
* ==============================================================================

di as text _newline(2) _dup(70) "-"
di as text "[0] FETCH USGS EARTHQUAKE CATALOG"
di as text _dup(70) "-"

if `skip_0' {
    di as text "  SKIPPED (skip_0=1)"
}
else {
    capture confirm file "00. rawdata/Earthquake/usgs_earthquakes_indonesia.csv"
    if _rc == 0 { di as text "  Already exists — skipping." }
    else {
        shell "`GIS_PYTHON'" "00. rawdata/Earthquake/fetch_usgs_catalog.py"
        confirm file "00. rawdata/Earthquake/usgs_earthquakes_indonesia.csv"
    }
}


* ==============================================================================
* [1] Download ShakeMap rasters
* ==============================================================================

di as text _newline(2) _dup(70) "-"
di as text "[1] DOWNLOAD SHAKEMAP RASTERS"
di as text _dup(70) "-"

if `skip_1' { di as text "  SKIPPED (skip_1=1)" }
else { shell "`GIS_PYTHON'" "00. rawdata/Earthquake/download_shakemap.py" }


* ==============================================================================
* [2]–[7b] Data pipeline — nb2008
* ==============================================================================

di as text _newline(2) _dup(70) "-"
di as text "[2] BUILD CHAIN CROSSWALK — nb2008"
di as text _dup(70) "-"
if `skip_2' { di as text "  SKIPPED" }
else { do "1. dofiles/02_build_crosswalk_nb2008.do" }

di as text _newline(2) _dup(70) "-"
di as text "[3] CLEAN PODES — nb2008 PANEL  (~45 min)"
di as text _dup(70) "-"
if `skip_3' { di as text "  SKIPPED" }
else { do "1. dofiles/03_clean_podes_nb2008.do" }

di as text _newline(2) _dup(70) "-"
di as text "[4] BUILD 2003 VILLAGE BOUNDARY FILE"
di as text _dup(70) "-"
if `skip_4' { di as text "  SKIPPED" }
else { do "1. dofiles/04_build_peta_b2003.do" }

di as text _newline(2) _dup(70) "-"
di as text "[4b] BUILD NATIVE 2008 VILLAGE BOUNDARY FILE"
di as text _dup(70) "-"
if `skip_4b' { di as text "  SKIPPED" }
else { do "1. dofiles/04b_build_peta_nb2008.do" }

di as text _newline(2) _dup(70) "-"
di as text "[5] SPATIAL JOIN: MMI RASTER × b2003 POLYGONS (shared)"
di as text _dup(70) "-"
if `skip_5' { di as text "  SKIPPED" }
else { do "1. dofiles/05_mmi_join_b2003.do" }

di as text _newline(2) _dup(70) "-"
di as text "[5b] SPATIAL JOIN: PGA RASTER × b2003 POLYGONS (shared)"
di as text _dup(70) "-"
if `skip_5b' { di as text "  SKIPPED" }
else { do "1. dofiles/05b_pga_join_b2003.do" }

di as text _newline(2) _dup(70) "-"
di as text "[5c] SPATIAL JOIN: MMI RASTER × nb2008 NATIVE POLYGONS"
di as text _dup(70) "-"
if `skip_5c' { di as text "  SKIPPED" }
else { do "1. dofiles/05c_mmi_join_nb2008.do" }

di as text _newline(2) _dup(70) "-"
di as text "[6] SPATIAL JOIN: KRB × b2003 POLYGONS (shared)"
di as text _dup(70) "-"
if `skip_6' { di as text "  SKIPPED" }
else { do "1. dofiles/06_krb_join_b2003.do" }

di as text _newline(2) _dup(70) "-"
di as text "[6b] CONVERT KRB → krb_flag_b{year}.csv (shared)"
di as text _dup(70) "-"
if `skip_6b' { di as text "  SKIPPED" }
else { do "1. dofiles/06b_krb_convert_b2003.do" }

di as text _newline(2) _dup(70) "-"
di as text "[6c] SPATIAL JOIN: KRB × nb2008 NATIVE POLYGONS"
di as text _dup(70) "-"
if `skip_6c' { di as text "  SKIPPED" }
else { do "1. dofiles/06c_krb_join_nb2008.do" }

di as text _newline(2) _dup(70) "-"
di as text "[7] MERGE MMI+PGA → podes_mmi_b2008.dta"
di as text _dup(70) "-"
if `skip_7' {
    di as text "  SKIPPED"
}
else {
    capture confirm file "4. cleandata/podes_mmi_b2008.dta"
    if _rc == 0 { di as text "  podes_mmi_b2008.dta already exists — skipping." }
    else {
        do "1. dofiles/gis/04_mmi_merge.do" "nb2008"
        confirm file "4. cleandata/podes_mmi_b2008.dta"
    }
}

di as text _newline(2) _dup(70) "-"
di as text "[7b] MERGE NATIVE KRB+MMI → podes_mmi_native_b2008.dta"
di as text _dup(70) "-"
if `skip_7b' { di as text "  SKIPPED" }
else { do "1. dofiles/07b_merge_nb2008.do" }


* ==============================================================================
* [8]–[13] Analysis — nb2008
* ==============================================================================

di as text _newline(2) _dup(70) "-"
di as text "[8] MAIN ANALYSIS — nb2008"
di as text _dup(70) "-"
if `skip_8' { di as text "  SKIPPED" }
else { do "1. dofiles/08_analysis_main_nb2008.do" }

di as text _newline(2) _dup(70) "-"
di as text "[9] STAGGERED DiD — nb2008"
di as text _dup(70) "-"
if `skip_9' { di as text "  SKIPPED" }
else { do "1. dofiles/08_analysis_staggered_nb2008.do" }

di as text _newline(2) _dup(70) "-"
di as text "[10] ROBUSTNESS: PLACEBO — nb2008"
di as text _dup(70) "-"
if `skip_10' { di as text "  SKIPPED" }
else { do "1. dofiles/08_robustness_placebo_nb2008.do" }

di as text _newline(2) _dup(70) "-"
di as text "[11] ROBUSTNESS: HonestDiD — nb2008"
di as text _dup(70) "-"
if `skip_11' { di as text "  SKIPPED" }
else { do "1. dofiles/08_robustness_honestdid_nb2008.do" }

di as text _newline(2) _dup(70) "-"
di as text "[12] ROBUSTNESS: ACLED — nb2008"
di as text _dup(70) "-"
capture confirm file "3. temp/acled_village_year.csv"
if _rc != 0 {
    di as text "  WARNING [12]: acled_village_year.csv not found — step auto-skipped."
    local skip_12 = 1
}
if `skip_12' { di as text "  SKIPPED" }
else { do "1. dofiles/08_robustness_acled_nb2008.do" }

di as text _newline(2) _dup(70) "-"
di as text "[13] FIGURES: EVENT STUDY — nb2008"
di as text _dup(70) "-"
if `skip_13' {
    di as text "  SKIPPED"
}
else {
    do "1. dofiles/10_figures_nb2008.do"
    do "1. dofiles/10b_figures_year_nb2008.do"
}


* ==============================================================================
* FINAL SUMMARY
* ==============================================================================

di as text _newline(2) _dup(70) "="
di as text "PIPELINE COMPLETE  $S_DATE  $S_TIME"
di as text "Baseline: nb2008 (robustness — native 2008 boundaries, 6 waves 2008–2024)"
di as text _dup(70) "="

capture log close
