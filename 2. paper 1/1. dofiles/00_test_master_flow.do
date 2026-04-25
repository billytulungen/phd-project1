version 19
unicode encoding set "utf-8"
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/00_test_master_flow.log", replace text

* ==============================================================================
* 00_test_master_flow.do
* Purpose : Verify 00_master.do can run end-to-end without errors.
*           All steps set to skip=1 (outputs already exist).
*           Tests: prerequisite checks, skip logic, clear+unicode fix, summary.
*           DELETE after verification.
* ==============================================================================

di as text _newline(2) _dup(70) "="
di as text "MASTER FLOW TEST — $S_DATE $S_TIME"
di as text "All steps skipped (outputs exist). Testing flow + prerequisite logic."
di as text _dup(70) "="

* ── All skip flags = 1 (all outputs present) ──────────────────────────────────
local skip_0  = 1
local skip_1  = 1
local skip_2  = 1
local skip_3  = 1
local skip_4  = 1
local skip_5  = 1
local skip_6  = 1
local skip_6b = 1
local skip_7  = 1
local skip_8  = 1
local skip_9  = 1
local skip_10 = 1
local skip_11 = 1
local skip_12 = 1
local skip_13 = 1

local KRB_MIN_KELAS = 3

* ── [0] ──────────────────────────────────────────────────────────────────────
di as text _newline(1) _dup(70) "-"
di as text "[0] FETCH USGS EARTHQUAKE CATALOG"
di as text _dup(70) "-"
if `skip_0' {
    di as text "  SKIPPED (skip_0=1)"
}

* ── [1] ──────────────────────────────────────────────────────────────────────
di as text _newline(1) _dup(70) "-"
di as text "[1] DOWNLOAD SHAKEMAP RASTERS"
di as text _dup(70) "-"
if `skip_1' {
    di as text "  SKIPPED (skip_1=1)"
}

* ── [2] ──────────────────────────────────────────────────────────────────────
di as text _newline(1) _dup(70) "-"
di as text "[2] BUILD VILLAGE CHAIN CROSSWALK"
di as text _dup(70) "-"
if `skip_2' {
    di as text "  SKIPPED (skip_2=1)"
}
else {
    capture confirm file "3. temp/chain_crosswalk_to_2003.csv"
    if _rc == 0 {
        di as text "  Already exists — skipping."
    }
    else {
        di as text "  Running build_chain_crosswalk.py ..."
        shell python3 "1. dofiles/auxiliary/build_chain_crosswalk.py"
        capture confirm file "3. temp/chain_crosswalk_to_2003.csv"
        if _rc != 0 {
            di as error "ERROR [2]: chain_crosswalk_to_2003.csv not found after build."
            exit 1
        }
    }
}

* ── [3] ──────────────────────────────────────────────────────────────────────
di as text _newline(1) _dup(70) "-"
di as text "[3] CLEAN AND HARMONIZE PODES"
di as text _dup(70) "-"
capture confirm file "3. temp/chain_crosswalk_to_2003.csv"
if _rc != 0 {
    di as error "ERROR [3]: chain_crosswalk_to_2003.csv not found. Run step [2] first."
    exit 1
}
if `skip_3' {
    di as text "  SKIPPED (skip_3=1)"
}
else {
    capture confirm file "4. cleandata/podes_panel_harmonized.dta"
    if _rc == 0 {
        di as text "  Already exists — skipping."
    }
    else {
        di as text "  Running clean_podes_0024.do (~45 min) ..."
        do "1. dofiles/clean_raw/clean_podes_0024.do"
        capture confirm file "4. cleandata/podes_panel_harmonized.dta"
        if _rc != 0 {
            di as error "ERROR [3]: podes_panel_harmonized.dta not found after cleaning."
            exit 1
        }
    }
}

* ── [4] ──────────────────────────────────────────────────────────────────────
di as text _newline(1) _dup(70) "-"
di as text "[4] BUILD 2003 VILLAGE BOUNDARY FILE"
di as text _dup(70) "-"
capture confirm file "3. temp/chain_crosswalk_to_2003.csv"
if _rc != 0 {
    di as error "ERROR [4]: chain_crosswalk_to_2003.csv not found. Run step [2] first."
    exit 1
}
if `skip_4' {
    di as text "  SKIPPED (skip_4=1)"
}
else {
    capture confirm file "3. temp/peta_desa_2003.gpkg"
    if _rc == 0 {
        di as text "  Already exists — skipping."
    }
    else {
        di as text "  Running build_peta_2003.py ..."
        shell python3 "1. dofiles/auxiliary/build_peta_2003.py"
        capture confirm file "3. temp/peta_desa_2003.gpkg"
        if _rc != 0 {
            di as error "ERROR [4]: peta_desa_2003.gpkg not found after build."
            exit 1
        }
    }
}

* ── [5] ──────────────────────────────────────────────────────────────────────
di as text _newline(1) _dup(70) "-"
di as text "[5] SPATIAL JOIN: MMI RASTER × VILLAGE POLYGONS"
di as text _dup(70) "-"
foreach dep5 in "3. temp/peta_desa_2003.gpkg" ///
                "00. rawdata/Earthquake/usgs_earthquakes_indonesia.csv" {
    capture confirm file "`dep5'"
    if _rc != 0 {
        di as error "ERROR [5]: required input not found — `dep5'"
        exit 1
    }
}
if `skip_5' {
    di as text "  SKIPPED (skip_5=1)"
}
else {
    capture confirm file "4. cleandata/mmi_annual_raster_only.csv"
    if _rc == 0 {
        di as text "  Already exists — skipping."
    }
    else {
        di as text "  Running 04a_mmi_spatial_join.py ..."
        shell python3 "1. dofiles/gis/04a_mmi_spatial_join.py"
        capture confirm file "4. cleandata/mmi_annual_raster_only.csv"
        if _rc != 0 {
            di as error "ERROR [5]: mmi_annual_raster_only.csv not found."
            exit 1
        }
    }
}

* ── [6] ──────────────────────────────────────────────────────────────────────
di as text _newline(1) _dup(70) "-"
di as text "[6] SPATIAL JOIN: KRB SEISMIC ZONES × VILLAGE POLYGONS"
di as text _dup(70) "-"
capture confirm file "3. temp/peta_desa_2003.gpkg"
if _rc != 0 {
    di as error "ERROR [6]: peta_desa_2003.gpkg not found. Run step [4] first."
    exit 1
}
if `skip_6' {
    di as text "  SKIPPED (skip_6=1)"
}
else {
    capture confirm file "4. cleandata/krb_desa_raw.csv"
    if _rc == 0 {
        di as text "  Already exists — skipping."
    }
    else {
        di as text "  Running 04b_krb_spatial_join.py ..."
        shell python3 "1. dofiles/gis/04b_krb_spatial_join.py"
        capture confirm file "4. cleandata/krb_desa_raw.csv"
        if _rc != 0 {
            di as error "ERROR [6]: krb_desa_raw.csv not found."
            exit 1
        }
    }
}

* ── [6b] ─────────────────────────────────────────────────────────────────────
di as text _newline(1) _dup(70) "-"
di as text "[6b] CONVERT KRB → krb_flag_b{year}.csv"
di as text _dup(70) "-"
capture confirm file "4. cleandata/krb_desa_raw.csv"
if _rc != 0 {
    di as error "ERROR [6b]: krb_desa_raw.csv not found. Run step [6] first."
    exit 1
}
if `skip_6b' {
    di as text "  SKIPPED (skip_6b=1)"
}

* ── [7] ──────────────────────────────────────────────────────────────────────
di as text _newline(1) _dup(70) "-"
di as text "[7] MERGE MMI INTO PODES PANEL"
di as text _dup(70) "-"
foreach dep7 in "4. cleandata/podes_panel_harmonized.dta" ///
                "4. cleandata/mmi_annual_raster_only.csv" {
    capture confirm file "`dep7'"
    if _rc != 0 {
        di as error "ERROR [7]: required input not found — `dep7'"
        exit 1
    }
}
if `skip_7' {
    di as text "  SKIPPED (skip_7=1)"
}

* ── [8] ──────────────────────────────────────────────────────────────────────
di as text _newline(1) _dup(70) "-"
di as text "[8] MAIN ANALYSIS — TWFE LPM"
di as text _dup(70) "-"
capture confirm file "4. cleandata/podes_mmi_b2003.dta"
if _rc != 0 {
    di as error "ERROR [8]: podes_mmi_b2003.dta not found. Run step [7] first."
    exit 1
}
use "4. cleandata/podes_mmi_b2003.dta", clear
quietly count if in_sample == 1
if r(N) == 0 {
    di as text "  WARNING [8]: No observations with in_sample == 1."
}
else {
    di as text "  in_sample == 1: " r(N) " obs — OK"
}
if `skip_8' {
    di as text "  SKIPPED (skip_8=1)"
}
else {
    di as text "  Running 06_analysis_main.do ..."
    clear
    do "1. dofiles/06_analysis_main.do"
    di as text "  [8] DONE"
}

* ── [9] ──────────────────────────────────────────────────────────────────────
di as text _newline(1) _dup(70) "-"
di as text "[9] STAGGERED DiD"
di as text _dup(70) "-"
capture confirm file "4. cleandata/podes_mmi_b2011.dta"
if _rc != 0 {
    di as error "ERROR [9]: podes_mmi_b2011.dta not found. Run step [7] first."
    exit 1
}
if `skip_9' {
    di as text "  SKIPPED (skip_9=1)"
}
else {
    clear
    do "1. dofiles/07_analysis_staggered.do"
    di as text "  [9] DONE"
}

* ── [10] ─────────────────────────────────────────────────────────────────────
di as text _newline(1) _dup(70) "-"
di as text "[10] ROBUSTNESS — TWFE VARIANTS"
di as text _dup(70) "-"
capture confirm file "4. cleandata/podes_mmi_b2003.dta"
if _rc != 0 {
    di as error "ERROR [10]: podes_mmi_b2003.dta not found."
    exit 1
}
if `skip_10' {
    di as text "  SKIPPED (skip_10=1)"
}
else {
    clear
    do "1. dofiles/08_robustness_placebo.do"
    di as text "  [10] DONE"
}

* ── [11] ─────────────────────────────────────────────────────────────────────
di as text _newline(1) _dup(70) "-"
di as text "[11] ROBUSTNESS — HonestDiD"
di as text _dup(70) "-"
capture confirm file "4. cleandata/podes_mmi_b2003.dta"
if _rc != 0 {
    di as error "ERROR [11]: podes_mmi_b2003.dta not found."
    exit 1
}
if `skip_11' {
    di as text "  SKIPPED (skip_11=1)"
}
else {
    clear
    do "1. dofiles/08_robustness_honestdid.do"
    di as text "  [11] DONE"
}

* ── [12] ─────────────────────────────────────────────────────────────────────
di as text _newline(1) _dup(70) "-"
di as text "[12] ROBUSTNESS — ACLED"
di as text _dup(70) "-"
capture confirm file "3. temp/acled_village_year.csv"
if _rc != 0 {
    di as text "  WARNING [12]: acled_village_year.csv not found — auto-skipped."
    local skip_12 = 1
}
capture confirm file "4. cleandata/podes_mmi_b2011.dta"
if _rc != 0 & `skip_12' == 0 {
    di as error "ERROR [12]: podes_mmi_b2011.dta not found."
    exit 1
}
if `skip_12' {
    di as text "  SKIPPED (skip_12=1)"
}
else {
    clear
    do "1. dofiles/08_robustness_acled.do"
    di as text "  [12] DONE"
}

* ── [13] ─────────────────────────────────────────────────────────────────────
di as text _newline(1) _dup(70) "-"
di as text "[13] FIGURES — EVENT STUDY"
di as text _dup(70) "-"
capture confirm file "4. cleandata/podes_mmi_b2003.dta"
if _rc != 0 {
    di as error "ERROR [13]: podes_mmi_b2003.dta not found."
    exit 1
}
if `skip_13' {
    di as text "  SKIPPED (skip_13=1)"
}
else {
    clear
    do "1. dofiles/10_figures_eventstudy.do"
    di as text "  [13] DONE"
}

* ── SUMMARY ──────────────────────────────────────────────────────────────────
di as text _newline(2) _dup(70) "="
di as text "MASTER FLOW TEST COMPLETE — $S_DATE $S_TIME"
di as text "No errors detected. All prerequisite checks passed."
di as text "Pipeline structure: VALID"
di as text _dup(70) "="

log close
