version 19
clear all
unicode encoding set "utf-8"
set more off
capture log close

* ==============================================================================
* 00_master.do
* Purpose : Executes the full replication pipeline from raw data to final analysis
*
* Pipeline order:
*   [0]   fetch_usgs_catalog.py          → usgs_earthquakes_indonesia.csv
*   [1]   download_shakemap.py           → mmi_mean.flt + pga_mean.flt per event
*   [2]   build_chain_crosswalk.do       → chain_crosswalk_to_2003.csv  (Stata)
*   [3]   clean_podes_0024.do            → podes_panel_harmonized.dta
*   [4]   build_peta_2003.py             → peta_desa_2003.gpkg
*   [4b]  build_peta_native.py           → peta_desa_{2005,2008,2011}.gpkg
*   [5]   04a_mmi_spatial_join.py        → mmi_annual_raster_only.csv
*   [5b]  04a_pga_spatial_join.py        → pga_annual_raster_only.csv
*   [5c]  04a_mmi_spatial_join_native.py → 3. temp/mmi_annual_raster_native_b{2005,2008,2011}.csv
*   [6]   04b_krb_spatial_join.py        → krb_desa_raw.csv
*   [6b]  convert KRB zones (Stata)      → krb_flag_b{year}.csv
*   [6c]  04b_krb_spatial_join_native.py → krb_flag_native_b{2005,2008,2011}.csv
*   [7]   04_mmi_merge.do                → podes_mmi_b{year}.dta (id_parent_2003, MMI+PGA lags)
*   [7b]  04_mmi_merge_native.do         → podes_mmi_native_b{2005,2008,2011}.dta (native KRB+MMI)
*   [8]   06_analysis_main.do            → tab_main.tex, tab_descriptive.tex, draft_main.docx
*   [9]   07_analysis_staggered.do       → tab_dcdh_results.xlsx, tab_estimator_comparison.tex
*   [10]  08_robustness_placebo.do       → tab_fe_robustness.tex
*   [11]  08_robustness_honestdid.do     → fig_honestdid_*.pdf
*   [12]  08_robustness_acled.do         → tab_acled_robustness.tex
*   [13]  10_figures_eventstudy.do       → fig_eventstudy.pdf
*
* PRIMARY ANALYSIS DATASET (post-baseline decision 2026-04-28):
*   podes_mmi_native_b2005.dta  — native 2005 boundaries, best balance (max|StdDiff|=0.073)
*   podes_mmi_native_b2008.dta  — native 2008 boundaries (robustness)
*   podes_mmi_native_b2011.dta  — native 2011 boundaries (robustness)
*
* Usage:
*   cd "/Users/billytulungen/PhD Project/2. paper 1"
*   do "1. dofiles/00_master.do"
*
*   To skip steps whose outputs already exist: set skip_N = 1 in SKIP FLAGS.
*   To re-run analysis only (data pipeline complete): set skip_0–skip_7 = 1.
* ==============================================================================

* ── Root directory ────────────────────────────────────────────────────────────
local root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`root'"

* ── Python interpreter (gis-env — required for all spatial scripts) ───────────
local GIS_PYTHON "/Users/billytulungen/gis-env/bin/python3"

* ── Log ───────────────────────────────────────────────────────────────────────
capture mkdir "2. log"
local logts = subinstr(subinstr("$S_DATE $S_TIME", " ", "_", .), ":", "-", .)
log using "2. log/00_master_`logts'.log", replace text

di as text _newline(2) _dup(70) "="
di as text "00_master.do  START  $S_DATE  $S_TIME"
di as text "Root: `root'"
di as text _dup(70) "="


* ==============================================================================
* SKIP FLAGS — set to 1 to skip steps whose outputs already exist
* ==============================================================================

local skip_0  = 1   // [0]   fetch USGS earthquake catalog
local skip_1  = 1   // [1]   download ShakeMap rasters
local skip_2  = 1   // [2]   build village chain crosswalk (Stata do-file)
local skip_3  = 1   // [3]   clean and harmonize PODES waves
local skip_4  = 1   // [4]   build 2003 village boundary file
local skip_5  = 1   // [5]   spatial join: MMI raster × village polygons
local skip_5b = 1   // [5b]  spatial join: PGA raster × village polygons
local skip_6  = 1   // [6]   spatial join: KRB seismic zones × villages (Python)
local skip_6b = 1   // [6b]  convert krb_desa_raw.csv → krb_flag_b{year}.csv (Stata)
local skip_7  = 1   // [7]   merge MMI+PGA treatment into PODES panel; construct lags
local skip_4b = 1   // [4b]  build native village boundary files (2005/2008/2011)
local skip_5c = 1   // [5c]  spatial join: MMI rasters × native village polygons
local skip_6c = 1   // [6c]  spatial join: KRB × native village polygons
local skip_7b = 1   // [7b]  merge native KRB + native MMI into PODES panel
local skip_8  = 0   // [8]   main TWFE analysis (LPM)
local skip_9  = 1   // [9]   staggered DiD — TWFE + CS(2021) (07_analysis_staggered.do)
local skip_9b = 1   // [9b]  staggered DiD — TWFE + dCdH   (07b_analysis_staggered_dcdh.do)
local skip_10  = 1   // [10]   robustness: TWFE variants + Province×Wave FE + event study
local skip_10b = 1   // [10b]  robustness: extra checks (Province×Wave FE, balanced, drop AT, F-placebo)
local skip_11  = 1   // [11]   robustness: HonestDiD (L3_D_mmi6 event study, original)
local skip_11b = 1   // [11b]  robustness: HonestDiD CS2021-aligned (g_year TWFE)
local skip_11c = 1   // [11c]  robustness: HonestDiD dCdH (did_multiplegt_dyn)
local skip_12  = 1   // [12]   robustness: ACLED alternative conflict outcome
local skip_13  = 1   // [13]   figures: 4-panel event study

* KRB seismic hazard threshold: in_sample = 1 if kelas_num >= KRB_MIN_KELAS
* Classification: 1 = Very Low, 2 = Low, 3 = Moderate, 4 = High (PVMBG 2010)
* Per CLAUDE.md specification: "medium and high seismic hazard zones" = kelas_num >= 3
local KRB_MIN_KELAS = 3


* ==============================================================================
* EXTERNAL DATA GUARD (drive BILLY)
* ==============================================================================
* The ShakeMap raster tree lives on the external drive BILLY
* (/Volumes/BILLY/PhD-Archive); only a symlink is left at the old location. This
* file carries ~90 `capture confirm file` dependency guards, but every one of them
* checks a LOCAL intermediate: step [1] shells the downloader with no guard at all,
* and steps [5]/[5b]/[5c] read the raster tree with no guard either.
*
* Only these four steps touch the archive. The KRB layers used by [6]/[6c]
* (0. dataset/gis/gempa bumi/kawasan rawan gempa) are still on the internal disk,
* so they need no guard.
*
* Deliberately checked through the LOCAL path rather than /Volumes/BILLY: that also
* catches a symlink broken or deleted, and stays correct if the drive is renamed
* and the symlink repointed.
local need_ext = (`skip_1' == 0) | (`skip_5' == 0) | (`skip_5b' == 0) | (`skip_5c' == 0)
if `need_ext' {
    local EXT_SENTINEL "../0. dataset/gis/gempa bumi/gempa bumi exposure/2000an/2004/usp000cnd7/mmi_mean.flt"
    capture confirm file "`EXT_SENTINEL'"
    if _rc != 0 {
        di as error "ERROR [guard]: ShakeMap raster tree tidak terbaca -- `EXT_SENTINEL'"
        di as error "  External drive BILLY kemungkinan tidak ter-mount, atau symlink putus."
        di as error "  Steps [1]/[5]/[5b]/[5c] membutuhkannya. Mount /Volumes/BILLY lalu ulangi,"
        di as error "  atau set skip_1 = skip_5 = skip_5b = skip_5c = 1 untuk melewatinya."
        exit 1
    }
    di as text "  [guard] sumber data eksternal terkonfirmasi (drive BILLY ter-mount)."
}
else {
    di as text "  [guard] tidak ada step yang butuh drive eksternal; guard dilewati."
}


* ==============================================================================
* [0] Fetch earthquake catalog from USGS API
*     Output: 00. rawdata/Earthquake/usgs_earthquakes_indonesia.csv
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
        di as text "  (Delete file or set skip_0=0 to force re-fetch.)"
    }
    else {
        di as text "  Running fetch_usgs_catalog.py ..."
        shell "`GIS_PYTHON'" "00. rawdata/Earthquake/fetch_usgs_catalog.py"

        capture confirm file "00. rawdata/Earthquake/usgs_earthquakes_indonesia.csv"
        if _rc != 0 {
            di as error "ERROR [0]: CSV not found after fetch. Check network connection and Python log."
            exit 1
        }
        di as text "  [0] DONE"
    }
}


* ==============================================================================
* [1] Download ShakeMap rasters from USGS
*     Output: .../gempa bumi exposure/{decade}/{year}/{event_id}/mmi_mean.flt
*             .../gempa bumi exposure/{decade}/{year}/{event_id}/pga_mean.flt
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
    di as text "  (Events with an existing mmi_mean.flt are skipped automatically.)"
    shell "`GIS_PYTHON'" "00. rawdata/Earthquake/download_shakemap.py"
    di as text "  [1] DONE — see 2. log/ for detailed coverage report"
}


* ==============================================================================
* [2] Build village chain crosswalk: any wave → id_parent_2003
*     Output: 3. temp/chain_crosswalk_to_2003.csv
*
*     NOTE: This is a STATA DO-FILE (build_chain_crosswalk.do), not Python.
*     Includes Step 1b rescue map (ID2002/ID2003 remap for PODES 2003 field year
*     2002) and Step 5c global remap — these fixes bring panel balance to 94.1%.
* ==============================================================================

di as text _newline(2) _dup(70) "-"
di as text "[2] BUILD VILLAGE CHAIN CROSSWALK"
di as text _dup(70) "-"

if `skip_2' {
    di as text "  SKIPPED (skip_2=1)"
}
else {
    capture confirm file "3. temp/chain_crosswalk_to_2003.csv"
    if _rc == 0 {
        di as text "  chain_crosswalk_to_2003.csv already exists — skipping."
    }
    else {
        di as text "  Running build_chain_crosswalk.do ..."
        do "1. dofiles/auxiliary/build_chain_crosswalk.do"

        capture confirm file "3. temp/chain_crosswalk_to_2003.csv"
        if _rc != 0 {
            di as error "ERROR [2]: chain_crosswalk_to_2003.csv not found after build."
            exit 1
        }
        di as text "  [2] DONE"
    }
}


* ==============================================================================
* [3] Clean and harmonize PODES waves; construct balanced village panel
*     Requires: chain_crosswalk_to_2003.csv [2]
*     Output: 4. cleandata/podes_panel_harmonized.dta
*     Runtime: ~45 min
* ==============================================================================

di as text _newline(2) _dup(70) "-"
di as text "[3] CLEAN AND HARMONIZE PODES — BUILD BALANCED PANEL"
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
        di as text "  podes_panel_harmonized.dta already exists — skipping."
    }
    else {
        di as text "  Running clean_podes_0024.do (~45 min) ..."
        do "1. dofiles/clean_raw/clean_podes_0024.do"

        capture confirm file "4. cleandata/podes_panel_harmonized.dta"
        if _rc != 0 {
            di as error "ERROR [3]: podes_panel_harmonized.dta not found after cleaning."
            exit 1
        }
        di as text "  [3] DONE"
    }
}


* ==============================================================================
* [4] Build 2003 village boundary file (dissolve BPS 2014 boundaries to 2003 definitions)
*     Requires: chain_crosswalk_to_2003.csv [2]
*     Output: 3. temp/peta_desa_2003.gpkg
* ==============================================================================

di as text _newline(2) _dup(70) "-"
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
        di as text "  peta_desa_2003.gpkg already exists — skipping."
    }
    else {
        di as text "  Running build_peta_2003.py ..."
        shell "`GIS_PYTHON'" "1. dofiles/auxiliary/build_peta_2003.py"

        capture confirm file "3. temp/peta_desa_2003.gpkg"
        if _rc != 0 {
            di as error "ERROR [4]: peta_desa_2003.gpkg not found after build."
            exit 1
        }
        di as text "  [4] DONE"
    }
}


* ==============================================================================
* [4b] Build native village boundary files: 2005, 2008, 2011
*      Requires: BPS 2011 shapefile + DBF crosswalk files (1998-2013)
*                chain_crosswalk_to_2003.csv [2]
*      Output: 3. temp/peta_desa_2005.gpkg  (dissolved to 2005 boundaries)
*              3. temp/peta_desa_2008.gpkg  (dissolved to 2008 boundaries)
*              3. temp/peta_desa_2011.gpkg  (= 2011 shapefile directly)
*
*      Method: dissolve 2011 BPS polygons to each year's boundary definitions
*        using DBF columns: ID2005 (2005), IDPODES (2008), IDPODES11 (2011)
*      Runtime: ~3 min
* ==============================================================================

di as text _newline(2) _dup(70) "-"
di as text "[4b] BUILD NATIVE VILLAGE BOUNDARY FILES (2005, 2008, 2011)"
di as text _dup(70) "-"

capture confirm file "3. temp/peta_desa_2003.gpkg"
if _rc != 0 {
    di as error "ERROR [4b]: peta_desa_2003.gpkg not found. Run step [4] first."
    exit 1
}

if `skip_4b' {
    di as text "  SKIPPED (skip_4b=1)"
}
else {
    local missing4b = 0
    foreach yr4b in 2005 2008 2011 {
        capture confirm file "3. temp/peta_desa_`yr4b'.gpkg"
        if _rc != 0 local missing4b = 1
    }

    if !`missing4b' {
        di as text "  peta_desa_{2005,2008,2011}.gpkg all exist — skipping."
    }
    else {
        di as text "  Running build_peta_native.py ..."
        shell "`GIS_PYTHON'" "1. dofiles/gis/build_peta_native.py"

        local missing4b_post = 0
        foreach yr4b in 2005 2008 2011 {
            capture confirm file "3. temp/peta_desa_`yr4b'.gpkg"
            if _rc != 0 {
                di as error "  MISSING: peta_desa_`yr4b'.gpkg"
                local missing4b_post = 1
            }
            else {
                di as text "  OK: peta_desa_`yr4b'.gpkg"
            }
        }
        if `missing4b_post' exit 1
        di as text "  [4b] DONE"
    }
}


* ==============================================================================
* [5] Spatial join: ShakeMap MMI rasters × village polygons → annual village-level MMI
*     Requires: peta_desa_2003.gpkg [4] + usgs_earthquakes_indonesia.csv [0] + rasters [1]
*     Output: 4. cleandata/mmi_annual_raster_only.csv
*     Runtime: ~20–60 min
* ==============================================================================

di as text _newline(2) _dup(70) "-"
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
        di as text "  mmi_annual_raster_only.csv already exists — skipping."
    }
    else {
        di as text "  Running 04a_mmi_spatial_join.py ..."
        shell "`GIS_PYTHON'" "1. dofiles/gis/04a_mmi_spatial_join.py"

        capture confirm file "4. cleandata/mmi_annual_raster_only.csv"
        if _rc != 0 {
            di as error "ERROR [5]: mmi_annual_raster_only.csv not found after spatial join."
            exit 1
        }
        di as text "  [5] DONE"
    }
}


* ==============================================================================
* [5b] Spatial join: ShakeMap PGA rasters × village polygons → annual village-level PGA
*      Requires: peta_desa_2003.gpkg [4] + usgs_earthquakes_indonesia.csv [0] + rasters [1]
*      Output: 4. cleandata/pga_annual_raster_only.csv
*      Runtime: ~4 min (centroid sampling, faster than MMI polygon overlay)
*
*      Conversion: Wald et al. (1999) — PGA (%g) → MMI
*        pga_mmi_wald = 3.66 × log10(pga_mean × 9.80665) − 1.66
*      ShakeMap v3 (pre-2019): pga_mean.flt in %g (positive)
*      ShakeMap v4 (2019+):    pga_mean.flt in ln(%g) (negative) → script applies exp()
* ==============================================================================

di as text _newline(2) _dup(70) "-"
di as text "[5b] SPATIAL JOIN: PGA RASTER × VILLAGE POLYGONS"
di as text _dup(70) "-"

foreach dep5b in "3. temp/peta_desa_2003.gpkg" ///
                 "00. rawdata/Earthquake/usgs_earthquakes_indonesia.csv" {
    capture confirm file "`dep5b'"
    if _rc != 0 {
        di as error "ERROR [5b]: required input not found — `dep5b'"
        exit 1
    }
}

if `skip_5b' {
    di as text "  SKIPPED (skip_5b=1)"
}
else {
    capture confirm file "4. cleandata/pga_annual_raster_only.csv"
    if _rc == 0 {
        di as text "  pga_annual_raster_only.csv already exists — skipping."
    }
    else {
        di as text "  Running 04a_pga_spatial_join.py ..."
        shell "`GIS_PYTHON'" "1. dofiles/gis/04a_pga_spatial_join.py"

        capture confirm file "4. cleandata/pga_annual_raster_only.csv"
        if _rc != 0 {
            di as error "ERROR [5b]: pga_annual_raster_only.csv not found after spatial join."
            exit 1
        }
        di as text "  [5b] DONE"
    }
}


* ==============================================================================
* [5c] Spatial join: ShakeMap MMI rasters × native village polygons (2005/2008/2011)
*      Requires: peta_desa_{2005,2008,2011}.gpkg [4b]
*                usgs_earthquakes_indonesia.csv [0] + ShakeMap rasters [1]
*      Output: 3. temp/mmi_annual_raster_native_b2005.csv
*              3. temp/mmi_annual_raster_native_b2008.csv
*              3. temp/mmi_annual_raster_native_b2011.csv
*      Runtime: ~8 min (centroid sampling, 3 boundary sets × 2000–2024)
*
*      Aggregation: MEAN MMI per event, then MAX across events per calendar year.
*      Unit of key: id_parent_2005, id_parent_2008, id_parent_2011 respectively.
*      Aggregated back to id_parent_2003 in step [7b] (Stata).
* ==============================================================================

di as text _newline(2) _dup(70) "-"
di as text "[5c] SPATIAL JOIN: MMI RASTER × NATIVE VILLAGE POLYGONS (2005/2008/2011)"
di as text _dup(70) "-"

foreach dep5c in "3. temp/peta_desa_2005.gpkg" ///
                 "3. temp/peta_desa_2008.gpkg" ///
                 "3. temp/peta_desa_2011.gpkg" ///
                 "00. rawdata/Earthquake/usgs_earthquakes_indonesia.csv" {
    capture confirm file "`dep5c'"
    if _rc != 0 {
        di as error "ERROR [5c]: required input not found — `dep5c'. Run step [4b] first."
        exit 1
    }
}

if `skip_5c' {
    di as text "  SKIPPED (skip_5c=1)"
}
else {
    local missing5c = 0
    foreach yr5c in 2005 2008 2011 {
        capture confirm file "3. temp/mmi_annual_raster_native_b`yr5c'.csv"
        if _rc != 0 local missing5c = 1
    }

    if !`missing5c' {
        di as text "  mmi_annual_raster_native_b{2005,2008,2011}.csv all exist — skipping."
    }
    else {
        di as text "  Running 04a_mmi_spatial_join_native.py (~8 min) ..."
        shell "`GIS_PYTHON'" "1. dofiles/gis/04a_mmi_spatial_join_native.py"

        local missing5c_post = 0
        foreach yr5c in 2005 2008 2011 {
            capture confirm file "3. temp/mmi_annual_raster_native_b`yr5c'.csv"
            if _rc != 0 {
                di as error "  MISSING: mmi_annual_raster_native_b`yr5c'.csv"
                local missing5c_post = 1
            }
            else {
                di as text "  OK: mmi_annual_raster_native_b`yr5c'.csv"
            }
        }
        if `missing5c_post' exit 1
        di as text "  [5c] DONE"
    }
}


* ==============================================================================
* [6] Spatial join: KRB seismic hazard zones × village polygons
*     Requires: peta_desa_2003.gpkg [4]
*     Output: 4. cleandata/krb_desa_raw.csv
*     Runtime: ~5–15 min
*
*     Method: area-weighted majority — assigns the dominant KRB class to each village
*     Classes: 1 = Very Low, 2 = Low, 3 = Moderate, 4 = High (PVMBG 2010)
* ==============================================================================

di as text _newline(2) _dup(70) "-"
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
        di as text "  krb_desa_raw.csv already exists — skipping."
    }
    else {
        di as text "  Running 04b_krb_spatial_join.py ..."
        shell "`GIS_PYTHON'" "1. dofiles/gis/04b_krb_spatial_join.py"

        capture confirm file "4. cleandata/krb_desa_raw.csv"
        if _rc != 0 {
            di as error "ERROR [6]: krb_desa_raw.csv not found after spatial join."
            exit 1
        }
        di as text "  [6] DONE"
    }
}


* ==============================================================================
* [6b] Convert krb_desa_raw.csv → krb_flag_b{year}.csv
*
*      04b_krb_spatial_join.py produces krb_desa_raw.csv with columns:
*        id_parent_2003, krb_kelas_num (1–4), krb_kelas (string label), ...
*
*      04_mmi_merge.do requires krb_flag_b{year}.csv with columns:
*        id_parent_2003, krb_medium_high (= 1 if in_sample)
*
*      Sample restriction threshold (KRB_MIN_KELAS): kelas_num >= 3
*        1 = Very Low   → in_sample = 0
*        2 = Low        → in_sample = 0
*        3 = Moderate   → in_sample = 1  ← default threshold
*        4 = High       → in_sample = 1
*
*      The same KRB flag file is used for all baseline years (key = id_parent_2003).
* ==============================================================================

di as text _newline(2) _dup(70) "-"
di as text "[6b] CONVERT KRB → krb_flag_b{year}.csv (threshold: kelas_num >= `KRB_MIN_KELAS')"
di as text _dup(70) "-"

capture confirm file "4. cleandata/krb_desa_raw.csv"
if _rc != 0 {
    di as error "ERROR [6b]: krb_desa_raw.csv not found. Run step [6] first."
    exit 1
}

if `skip_6b' {
    di as text "  SKIPPED (skip_6b=1)"
}
else {
    preserve
        import delimited "4. cleandata/krb_desa_raw.csv", ///
            clear varnames(1) stringcols(_all)

        * Zero-pad id_parent_2003 to 10 characters (consistent with PODES panel)
        gen str10 _id_tmp = string(real(id_parent_2003), "%010.0f")
        replace id_parent_2003 = _id_tmp if !missing(real(id_parent_2003))
        drop _id_tmp

        destring krb_kelas_num, replace force

        * Assign in_sample = 1 for Moderate and High seismic hazard zones
        gen byte krb_medium_high = (krb_kelas_num >= `KRB_MIN_KELAS') ///
            if !missing(krb_kelas_num)

        keep id_parent_2003 krb_kelas_num krb_medium_high
        duplicates drop id_parent_2003, force

        quietly count if krb_medium_high == 1
        di as text "  in_sample=1 (kelas_num >= `KRB_MIN_KELAS'): " r(N) " villages"
        quietly count if krb_medium_high == 0
        di as text "  in_sample=0: " r(N) " villages"
        quietly count if missing(krb_medium_high)
        di as text "  Not covered by KRB map: " r(N) " villages (in_sample = .)"

        * Export one file per baseline year — content is identical across years
        foreach y in 2003 2005 2008 2011 {
            export delimited using "4. cleandata/krb_flag_b`y'.csv", replace
            di as text "  Saved: 4. cleandata/krb_flag_b`y'.csv"
        }
    restore
    di as text "  [6b] DONE"
}


* ==============================================================================
* [6c] Spatial join: KRB seismic hazard zones × native village polygons (2005/2008/2011)
*      Requires: peta_desa_{2005,2008,2011}.gpkg [4b]
*      Output: 4. cleandata/krb_flag_native_b2005.csv
*              4. cleandata/krb_flag_native_b2008.csv
*              4. cleandata/krb_flag_native_b2011.csv
*      Columns: id_parent_YYYY, krb_level, in_sample (1 = KRB Medium/High)
*
*      Method: area-weighted majority — same as [6], applied to native boundaries.
*      Used to assign in_sample flag at native resolution in step [7b].
* ==============================================================================

di as text _newline(2) _dup(70) "-"
di as text "[6c] SPATIAL JOIN: KRB ZONES × NATIVE VILLAGE POLYGONS (2005/2008/2011)"
di as text _dup(70) "-"

foreach dep6c in "3. temp/peta_desa_2005.gpkg" ///
                 "3. temp/peta_desa_2008.gpkg" ///
                 "3. temp/peta_desa_2011.gpkg" {
    capture confirm file "`dep6c'"
    if _rc != 0 {
        di as error "ERROR [6c]: required input not found — `dep6c'. Run step [4b] first."
        exit 1
    }
}

if `skip_6c' {
    di as text "  SKIPPED (skip_6c=1)"
}
else {
    local missing6c = 0
    foreach yr6c in 2005 2008 2011 {
        capture confirm file "4. cleandata/krb_flag_native_b`yr6c'.csv"
        if _rc != 0 local missing6c = 1
    }

    if !`missing6c' {
        di as text "  krb_flag_native_b{2005,2008,2011}.csv all exist — skipping."
    }
    else {
        di as text "  Running 04b_krb_spatial_join_native.py ..."
        shell "`GIS_PYTHON'" "1. dofiles/gis/04b_krb_spatial_join_native.py"

        local missing6c_post = 0
        foreach yr6c in 2005 2008 2011 {
            capture confirm file "4. cleandata/krb_flag_native_b`yr6c'.csv"
            if _rc != 0 {
                di as error "  MISSING: krb_flag_native_b`yr6c'.csv"
                local missing6c_post = 1
            }
            else {
                di as text "  OK: krb_flag_native_b`yr6c'.csv"
            }
        }
        if `missing6c_post' exit 1
        di as text "  [6c] DONE"
    }
}


* ==============================================================================
* [7] Merge MMI + PGA treatment into PODES panel; construct L1/L2/L3 lags
*     Requires: podes_panel_harmonized.dta [3]
*               mmi_annual_raster_only.csv [5]
*               pga_annual_raster_only.csv [5b]
*               krb_flag_b{year}.csv [6b]
*     Output: 4. cleandata/podes_mmi_b{year}.dta (one file per baseline year)
*             Variables: L1/L2/L3_mmi_mean, L1/L2/L3_D_mmi6,
*                        L1/L2/L3_pga_mean, L1/L2/L3_pga_mmi_wald, L1/L2/L3_D_pga_mmi6
* ==============================================================================

di as text _newline(2) _dup(70) "-"
di as text "[7] MERGE MMI + PGA INTO PODES PANEL + CONSTRUCT TREATMENT LAGS"
di as text _dup(70) "-"

foreach dep7 in "4. cleandata/podes_panel_harmonized.dta" ///
                "4. cleandata/mmi_annual_raster_only.csv" {
    capture confirm file "`dep7'"
    if _rc != 0 {
        di as error "ERROR [7]: required input not found — `dep7'"
        exit 1
    }
}

* PGA file is strongly recommended — warn but continue if absent
capture confirm file "4. cleandata/pga_annual_raster_only.csv"
if _rc != 0 {
    di as text "  WARNING [7]: pga_annual_raster_only.csv not found."
    di as text "  PGA variables (L1/L2/L3_pga_*) will be missing from output."
    di as text "  Run step [5b] to generate PGA data."
}

* KRB flag files are optional — step [7] runs but in_sample will be missing
local krb_warn = 0
foreach y in 2003 2005 2008 2011 {
    capture confirm file "4. cleandata/krb_flag_b`y'.csv"
    if _rc != 0 local krb_warn = 1
}
if `krb_warn' {
    di as text "  WARNING [7]: One or more krb_flag_b{year}.csv files not found."
    di as text "  in_sample will be missing until steps [6] and [6b] are complete."
    di as text "  Regression results cannot be interpreted as final estimates."
}

if `skip_7' {
    di as text "  SKIPPED (skip_7=1)"
}
else {
    di as text "  Running 04_mmi_merge.do ..."
    do "1. dofiles/gis/04_mmi_merge.do"

    local missing7 = 0
    foreach y in 2003 2005 2008 2011 {
        capture confirm file "4. cleandata/podes_mmi_b`y'.dta"
        if _rc != 0 {
            di as error "  MISSING: podes_mmi_b`y'.dta"
            local missing7 = 1
        }
        else {
            di as text "  OK: podes_mmi_b`y'.dta"
        }
    }
    if `missing7' exit 1
    di as text "  [7] DONE"
}


* ==============================================================================
* [7b] Merge native KRB + native MMI into PODES panel at native boundaries
*      Requires: podes_mmi_b{year}.dta [7]              (PODES at id_parent_2003)
*                mmi_annual_raster_native_b{year}.csv [5c] (native MMI from Python)
*                krb_flag_native_b{year}.csv [6c]         (native KRB assignment)
*                chain_crosswalk_to_2003.csv [2]
*      Output: 4. cleandata/podes_mmi_native_b2005.dta  ← PRIMARY ANALYSIS DATASET
*              4. cleandata/podes_mmi_native_b2008.dta  (robustness)
*              4. cleandata/podes_mmi_native_b2011.dta  (robustness)
*
*      Panel unit: id_parent_2003 throughout; only in_sample and MMI lags
*        use native YYYY boundaries (finer spatial resolution → more precise treatment)
*      Balance decision (2026-04-28):
*        nb2005: max|StdDiff|=0.073, LR chi²=222.91 — best balance across all 7 options
*        nb2008, nb2011: robustness checks
* ==============================================================================

di as text _newline(2) _dup(70) "-"
di as text "[7b] MERGE NATIVE KRB + NATIVE MMI → podes_mmi_native_b{year}.dta"
di as text _dup(70) "-"

foreach dep7b in "4. cleandata/podes_mmi_b2005.dta" ///
                 "3. temp/chain_crosswalk_to_2003.csv" {
    capture confirm file "`dep7b'"
    if _rc != 0 {
        di as error "ERROR [7b]: required input not found — `dep7b'"
        exit 1
    }
}

foreach yr7b in 2005 2008 2011 {
    capture confirm file "3. temp/mmi_annual_raster_native_b`yr7b'.csv"
    if _rc != 0 {
        di as text "  WARNING [7b]: mmi_annual_raster_native_b`yr7b'.csv not found."
        di as text "  Run step [5c] first to generate native MMI data."
    }
    capture confirm file "4. cleandata/krb_flag_native_b`yr7b'.csv"
    if _rc != 0 {
        di as text "  WARNING [7b]: krb_flag_native_b`yr7b'.csv not found."
        di as text "  Run step [6c] first to generate native KRB data."
    }
}

if `skip_7b' {
    di as text "  SKIPPED (skip_7b=1)"
}
else {
    di as text "  Running 04_mmi_merge_native.do ..."
    do "1. dofiles/auxiliary/04_mmi_merge_native.do"

    local missing7b = 0
    foreach yr in 2005 2008 2011 {
        capture confirm file "4. cleandata/podes_mmi_native_b`yr'.dta"
        if _rc != 0 {
            di as error "  MISSING: podes_mmi_native_b`yr'.dta"
            local missing7b = 1
        }
        else {
            di as text "  OK: podes_mmi_native_b`yr'.dta"
        }
    }
    if `missing7b' exit 1
    di as text "  [7b] DONE"
}


* ==============================================================================
* [8] Main analysis — Two-Way Fixed Effects LPM (reghdfe)
*     Baselines (all run by 06_analysis_main.do):
*       PRIMARY:    podes_mmi_native_b2005.dta [7b]  (max|StdDiff|=0.073)
*       Robustness: podes_mmi_native_b2008.dta [7b]
*                   podes_mmi_native_b2011.dta [7b]
*                   podes_mmi_b2003.dta        [7]   (id_parent_2003, 8 waves)
*
*     Output (per baseline):
*       5. output/tables/tab_main_nb2005.tex          ← PRIMARY
*       5. output/tables/tab_main_nb2008.tex
*       5. output/tables/tab_main_nb2011.tex
*       5. output/tables/tab_main_b2003.tex
*       5. output/tables/tab_descriptive_nb2005.tex
*       5. output/drafts/draft_main.docx
*
*     NOTE: If in_sample is missing, estimates cannot be interpreted as final.
* ==============================================================================

di as text _newline(2) _dup(70) "-"
di as text "[8] MAIN ANALYSIS — TWFE LPM  (all baselines)"
di as text _dup(70) "-"

* Primary dataset (hard stop)
capture confirm file "4. cleandata/podes_mmi_native_b2005.dta"
if _rc != 0 {
    di as error "ERROR [8]: podes_mmi_native_b2005.dta not found. Run step [7b] first."
    exit 1
}

* Robustness datasets (warn only — step still runs with primary if absent)
foreach dep8 in "podes_mmi_native_b2008.dta" "podes_mmi_native_b2011.dta" ///
                "podes_mmi_b2003.dta" {
    capture confirm file "4. cleandata/`dep8'"
    if _rc != 0 di as text "  WARNING [8]: 4. cleandata/`dep8' not found — robustness spec skipped."
}

* Verify sample restriction is non-empty (primary dataset)
use "4. cleandata/podes_mmi_native_b2005.dta", clear
quietly count if in_sample == 1
if r(N) == 0 {
    di as text "  *** WARNING [8]: in_sample == 0 for all obs in native_b2005. ***"
    di as text "  Complete steps [6c] and [7b] before interpreting regression output."
}
else {
    di as text "  in_sample == 1 (native_b2005, PRIMARY): " r(N) " obs — OK"
}

if `skip_8' {
    di as text "  SKIPPED (skip_8=1)"
}
else {
    di as text "  Running 06_analysis_main.do (all baselines) ..."
    clear
    do "1. dofiles/06_analysis_main.do"
    di as text "  [8] DONE"
}


* ==============================================================================
* [9] Staggered DiD — de Chaisemartin & D'Haultfoeuille (MAIN ESTIMATOR)
*     Baselines (all run by 07_analysis_staggered.do):
*       PRIMARY:    podes_mmi_native_b2005.dta [7b]  (7 waves: 2005–2024)
*       Robustness: podes_mmi_native_b2008.dta [7b]  (6 waves)
*                   podes_mmi_native_b2011.dta [7b]  (5 waves, + controls feasible)
*                   podes_mmi_b2003.dta        [7]   (8 waves, id_parent_2003)
*
*     Output (per baseline):
*       5. output/tables/tab_dcdh_nb2005.xlsx         ← PRIMARY
*       5. output/tables/tab_dcdh_nb2008.xlsx
*       5. output/tables/tab_dcdh_nb2011.xlsx
*       5. output/tables/tab_dcdh_b2003.xlsx
*       5. output/tables/tab_estimator_comparison.tex (TWFE / CS2021 / dCdH — all baselines)
*       2. log/07_analysis_staggered.log
*
*     NOTE: did_multiplegt_dyn requires evenly-spaced time → wave_num used.
*           Main spec: no controls (feasible for all baselines, N up to ~260k).
*           native_b2011 with controls: feasible (N ~200k in_sample).
*           Cohort 2008 excluded (Helsinki Peace Accord confounding).
*           Runtime: ~5–20 min per baseline without controls.
* ==============================================================================

di as text _newline(2) _dup(70) "-"
di as text "[9] STAGGERED DiD — dCdH MAIN ESTIMATOR  (all baselines)"
di as text _dup(70) "-"

* Primary dataset (hard stop)
capture confirm file "4. cleandata/podes_mmi_native_b2005.dta"
if _rc != 0 {
    di as error "ERROR [9]: podes_mmi_native_b2005.dta not found. Run step [7b] first."
    exit 1
}

* Robustness datasets (warn only)
foreach dep9 in "podes_mmi_native_b2008.dta" "podes_mmi_native_b2011.dta" ///
                "podes_mmi_b2003.dta" {
    capture confirm file "4. cleandata/`dep9'"
    if _rc != 0 di as text "  WARNING [9]: 4. cleandata/`dep9' not found — robustness spec skipped."
}

if `skip_9' {
    di as text "  SKIPPED (skip_9=1)"
}
else {
    di as text "  Running 07_analysis_staggered.do (all baselines, ~20–80 min total) ..."
    clear
    do "1. dofiles/07_analysis_staggered.do"
    di as text "  [9] DONE"
}


* ==============================================================================
* [9b] Staggered DiD — TWFE + de Chaisemartin & D'Haultfoeuille (2024)
*      Baselines (all run by 07b_analysis_staggered_dcdh.do):
*        PRIMARY:    podes_mmi_native_b2005.dta [7b]  (7 waves: 2005–2024)
*        Robustness: podes_mmi_native_b2008.dta [7b]  (6 waves)
*                    podes_mmi_native_b2011.dta [7b]  (5 waves)
*                    podes_mmi_b2003.dta        [7]   (8 waves: 2002–2024)
*
*      Treatment: D_interval = 1 if MMI≥VI in [enum(t-1)+1mo, enum(t)−1yr−1mo]
*        Monthly aggregation from mmi_event_raw.csv (event-level, raster-only)
*        Non-absorbing: villages can switch 0→1→0 across intervals
*      Time: wave_num (ordinal 1…N per baseline; required by did_multiplegt_dyn)
*
*      Output (per baseline):
*        5. output/tables/tab_dcdh_nb2005.tex          ← PRIMARY
*        5. output/tables/tab_dcdh_nb2008.tex
*        5. output/tables/tab_dcdh_nb2011.tex
*        5. output/tables/tab_dcdh_b2003.tex
*        5. output/tables/tab_dcdh_summary.tex         (TWFE + dCdH, all baselines)
*        5. output/figures/fig_eventstudy_dcdh_nb2005.pdf
*        2. log/07b_analysis_staggered_dcdh.log
*
*      Requires: mmi_event_raw.csv [5] (event-level ShakeMap, 219 MB)
*      Runtime: ~15–45 min total (Part 0 loads 219 MB CSV; dCdH ~5–10 min/baseline)
*      NOTE: Run alongside or after step [9] — parallel estimators, not dependent.
* ==============================================================================

di as text _newline(2) _dup(70) "-"
di as text "[9b] STAGGERED DiD — TWFE + dCdH  (all baselines)"
di as text _dup(70) "-"

capture confirm file "4. cleandata/podes_mmi_native_b2005.dta"
if _rc != 0 {
    di as error "ERROR [9b]: podes_mmi_native_b2005.dta not found. Run step [7b] first."
    exit 1
}
capture confirm file "4. cleandata/mmi_event_raw.csv"
if _rc != 0 {
    di as error "ERROR [9b]: mmi_event_raw.csv not found. Run step [5] first."
    exit 1
}

foreach dep9b in "podes_mmi_native_b2008.dta" "podes_mmi_native_b2011.dta" ///
                 "podes_mmi_b2003.dta" {
    capture confirm file "4. cleandata/`dep9b'"
    if _rc != 0 di as text "  WARNING [9b]: 4. cleandata/`dep9b' not found — robustness spec skipped."
}

if `skip_9b' {
    di as text "  SKIPPED (skip_9b=1)"
}
else {
    di as text "  Running 07b_analysis_staggered_dcdh.do (all baselines, ~15–45 min) ..."
    clear
    do "1. dofiles/07b_analysis_staggered_dcdh.do"
    di as text "  [9b] DONE"
}


* ==============================================================================
* [10] Robustness — TWFE variants, Province×Wave FE, event study specifications A and B
*      Baselines (all run by 08_robustness_placebo.do):
*        PRIMARY:    podes_mmi_native_b2005.dta [7b]
*        Robustness: podes_mmi_native_b2008.dta [7b]
*                    podes_mmi_native_b2011.dta [7b]
*                    podes_mmi_b2003.dta        [7]   (8-wave comparison)
*
*      Output (per baseline):
*        5. output/tables/tab_fe_robustness_nb2005.tex   ← PRIMARY
*        5. output/tables/tab_fe_robustness_nb2008.tex
*        5. output/tables/tab_fe_robustness_nb2011.tex
*        5. output/tables/tab_fe_robustness_b2003.tex
*        2. log/08_robustness_placebo.log
*
*      Specifications (per baseline):
*        A. Baseline TWFE (village FE + wave FE)
*        B. Triple DiD: Province × Wave FE (absorbs regional time trends)
*        C. dCdH variants (nb2011 only): conservative SE, same_switchers,
*                                         trends_nonparam(prov_id_2003), less_conservative_se
*        D. Event study ± 3 waves, Specifications A and B side by side
* ==============================================================================

di as text _newline(2) _dup(70) "-"
di as text "[10] ROBUSTNESS — TWFE VARIANTS + PROVINCE×WAVE FE  (all baselines)"
di as text _dup(70) "-"

* Primary dataset (hard stop)
capture confirm file "4. cleandata/podes_mmi_native_b2005.dta"
if _rc != 0 {
    di as error "ERROR [10]: podes_mmi_native_b2005.dta not found. Run step [7b] first."
    exit 1
}

* Robustness datasets (warn only)
foreach dep10 in "podes_mmi_native_b2008.dta" "podes_mmi_native_b2011.dta" ///
                 "podes_mmi_b2003.dta" {
    capture confirm file "4. cleandata/`dep10'"
    if _rc != 0 di as text "  WARNING [10]: 4. cleandata/`dep10' not found — robustness spec skipped."
}

if `skip_10' {
    di as text "  SKIPPED (skip_10=1)"
}
else {
    di as text "  Running 08_robustness_placebo.do (all baselines) ..."
    clear
    do "1. dofiles/08_robustness_placebo.do"
    di as text "  [10] DONE"
}


* ==============================================================================
* [11] Robustness — HonestDiD sensitivity analysis (Rambachan & Roth 2023)
*      Baselines (all run by 08_robustness_honestdid.do):
*        PRIMARY:    podes_mmi_native_b2005.dta [7b]
*        Robustness: podes_mmi_native_b2008.dta [7b]
*                    podes_mmi_native_b2011.dta [7b]
*                    podes_mmi_b2003.dta        [7]   (8-wave comparison)
*      Note: Re-runs event-study regression independently (no dependency on step [9] output)
*
*      Output (per baseline × method):
*        5. output/figures/fig_honestdid_sd_nb2005.{pdf,png}   ← PRIMARY (DeltaSD)
*        5. output/figures/fig_honestdid_nb2005_DeltaRM.{pdf,png}
*        5. output/figures/fig_honestdid_nb2008_{method}.{pdf,png}
*        5. output/figures/fig_honestdid_nb2011_{method}.{pdf,png}
*        5. output/figures/fig_honestdid_b2003_{method}.{pdf,png}
*        2. log/08_robustness_honestdid.log
*
*      Methods: DeltaSD (Fixed-Length CI) and DeltaRM (C-LF) — 8 figures total
*      NOTE: Re-runs event-study regression for all baselines (~20–40 min).
*            Significant p_jointplacebo from step [9] motivates this step.
* ==============================================================================

di as text _newline(2) _dup(70) "-"
di as text "[11] ROBUSTNESS — HonestDiD SENSITIVITY (Rambachan & Roth 2023)  (all baselines)"
di as text _dup(70) "-"

* Primary dataset (hard stop)
capture confirm file "4. cleandata/podes_mmi_native_b2005.dta"
if _rc != 0 {
    di as error "ERROR [11]: podes_mmi_native_b2005.dta not found. Run step [7b] first."
    exit 1
}

* Robustness datasets (warn only)
foreach dep11 in "podes_mmi_native_b2008.dta" "podes_mmi_native_b2011.dta" ///
                 "podes_mmi_b2003.dta" {
    capture confirm file "4. cleandata/`dep11'"
    if _rc != 0 di as text "  WARNING [11]: 4. cleandata/`dep11' not found — robustness spec skipped."
}

if `skip_11' {
    di as text "  SKIPPED (skip_11=1)"
}
else {
    di as text "  Running 08_robustness_honestdid.do (all baselines, ~20–40 min) ..."
    clear
    do "1. dofiles/08_robustness_honestdid.do"
    di as text "  [11] DONE"
}


* ==============================================================================
* [10b] Robustness — Extra checks: Province×Wave FE, balanced panel, drop AT, forward placebo
*       Output:
*         5. output/tables/tab_robust_extra_prov_wave_fe_{tag}.tex
*         5. output/tables/tab_robust_extra_balanced_{tag}.tex
*         5. output/tables/tab_robust_extra_drop_at_{tag}.tex
*         5. output/tables/tab_robust_extra_fplacebo_{tag}.tex
*         5. output/tables/tab_robust_extra_summary.tex
*         2. log/08_robustness_extra.log
* ==============================================================================

di as text _newline(2) _dup(70) "-"
di as text "[10b] ROBUSTNESS — EXTRA CHECKS  (all baselines)"
di as text _dup(70) "-"

capture confirm file "4. cleandata/podes_mmi_native_b2005.dta"
if _rc != 0 {
    di as error "ERROR [10b]: podes_mmi_native_b2005.dta not found. Run step [7b] first."
    exit 1
}

if `skip_10b' {
    di as text "  SKIPPED (skip_10b=1)"
}
else {
    di as text "  Running 08_robustness_extra.do (all baselines) ..."
    clear
    do "1. dofiles/08_robustness_extra.do"
    di as text "  [10b] DONE"
}


* ==============================================================================
* [11b] Robustness — HonestDiD CS2021-aligned (g_year TWFE event study)
*       Output:
*         5. output/figures/fig_honestdid_{rm,sd}_cs_{nb2005,nb2008,nb2011,b2003}.{pdf,png}
*         2. log/08_robustness_honestdid_cs.log
* ==============================================================================

di as text _newline(2) _dup(70) "-"
di as text "[11b] ROBUSTNESS — HonestDiD CS2021-ALIGNED  (all baselines)"
di as text _dup(70) "-"

capture confirm file "4. cleandata/podes_mmi_native_b2005.dta"
if _rc != 0 {
    di as error "ERROR [11b]: podes_mmi_native_b2005.dta not found. Run step [7b] first."
    exit 1
}

if `skip_11b' {
    di as text "  SKIPPED (skip_11b=1)"
}
else {
    di as text "  Running 08_robustness_honestdid_cs.do (all baselines) ..."
    clear
    do "1. dofiles/08_robustness_honestdid_cs.do"
    di as text "  [11b] DONE"
}


* ==============================================================================
* [11c] Robustness — HonestDiD dCdH (did_multiplegt_dyn, interval treatment)
*       Output:
*         5. output/figures/fig_honestdid_{rm,sd}_dcdh_{nb2005,nb2008,nb2011,b2003}.{pdf,png}
*         2. log/08_robustness_honestdid_dcdh.log
* ==============================================================================

di as text _newline(2) _dup(70) "-"
di as text "[11c] ROBUSTNESS — HonestDiD dCdH  (all baselines)"
di as text _dup(70) "-"

capture confirm file "4. cleandata/podes_mmi_native_b2005.dta"
if _rc != 0 {
    di as error "ERROR [11c]: podes_mmi_native_b2005.dta not found. Run step [7b] first."
    exit 1
}

if `skip_11c' {
    di as text "  SKIPPED (skip_11c=1)"
}
else {
    di as text "  Running 08_robustness_honestdid_dcdh.do (all baselines) ..."
    clear
    do "1. dofiles/08_robustness_honestdid_dcdh.do"
    di as text "  [11c] DONE"
}


* ==============================================================================
* [12] Robustness — ACLED alternative conflict outcome
*      Baselines (run by 08_robustness_acled.do — waves 2018/2021/2024 only):
*        PRIMARY:    podes_mmi_native_b2005.dta [7b]  (PODES panel + controls)
*        Robustness: podes_mmi_native_b2011.dta [7b]  (shorter panel comparison)
*                    podes_mmi_b2003.dta        [7]   (id_parent_2003 comparison)
*      Also requires: 3. temp/acled_village_year.csv
*
*      Output (per baseline):
*        5. output/tables/tab_acled_robustness_nb2005.tex   ← PRIMARY
*        5. output/tables/tab_acled_robustness_nb2011.tex
*        5. output/tables/tab_acled_robustness_b2003.tex
*        2. log/08_robustness_acled.log
*
*      Temporal coverage: ACLED available 2015–2024;
*        overlaps PODES waves 2018, 2021, 2024 only (3 waves, 3-year window).
*      NOTE: Prepare acled_village_year.csv via geo-matching (QGIS or Python).
*            Step skipped automatically if ACLED file absent.
* ==============================================================================

di as text _newline(2) _dup(70) "-"
di as text "[12] ROBUSTNESS — ACLED ALTERNATIVE CONFLICT OUTCOME  (all baselines)"
di as text _dup(70) "-"

capture confirm file "3. temp/acled_village_year.csv"
if _rc != 0 {
    di as text "  WARNING [12]: acled_village_year.csv not found."
    di as text "  Prepare this file from ACLED raw data via spatial geo-matching (QGIS or Python)."
    di as text "  Step [12] skipped automatically."
    local skip_12 = 1
}

if !`skip_12' {
    * Primary dataset (hard stop if ACLED is present)
    capture confirm file "4. cleandata/podes_mmi_native_b2005.dta"
    if _rc != 0 {
        di as error "ERROR [12]: podes_mmi_native_b2005.dta not found. Run step [7b] first."
        exit 1
    }
    * Robustness datasets (warn only)
    foreach dep12 in "podes_mmi_native_b2011.dta" "podes_mmi_b2003.dta" {
        capture confirm file "4. cleandata/`dep12'"
        if _rc != 0 di as text "  WARNING [12]: 4. cleandata/`dep12' not found — robustness spec skipped."
    }
}

if `skip_12' {
    di as text "  SKIPPED (skip_12=1)"
}
else {
    di as text "  Running 08_robustness_acled.do (all baselines) ..."
    clear
    do "1. dofiles/08_robustness_acled.do"
    di as text "  [12] DONE"
}


* ==============================================================================
* [13] Figures — event study (Specification A vs Specification B, all baselines)
*      Baselines (all run by 10_figures_eventstudy.do):
*        PRIMARY:    podes_mmi_native_b2005.dta [7b]
*        Robustness: podes_mmi_native_b2008.dta [7b]
*                    podes_mmi_native_b2011.dta [7b]
*                    podes_mmi_b2003.dta        [7]   (8-wave reference)
*
*      Output (per baseline):
*        5. output/figures/fig_eventstudy_nb2005.pdf   ← PRIMARY (combined 2×2 panel)
*        5. output/figures/fig_eventstudy_nb2008.pdf
*        5. output/figures/fig_eventstudy_nb2011.pdf
*        5. output/figures/fig_eventstudy_b2003.pdf
*        5. output/figures/fig_eventstudy_nb2005_specA.pdf   (individual specs)
*        5. output/figures/fig_eventstudy_nb2005_specB.pdf
*        2. log/10_figures_eventstudy.log
*
*      Spec A: village FE + wave FE (baseline TWFE)
*      Spec B: village FE + province×wave FE (absorbs regional time trends)
*      Both specifications: ± 3 wave window, 95% CI, cohort 2008 excluded
* ==============================================================================

di as text _newline(2) _dup(70) "-"
di as text "[13] FIGURES — EVENT STUDY  (all baselines)"
di as text _dup(70) "-"

* Primary dataset (hard stop)
capture confirm file "4. cleandata/podes_mmi_native_b2005.dta"
if _rc != 0 {
    di as error "ERROR [13]: podes_mmi_native_b2005.dta not found. Run step [7b] first."
    exit 1
}

* Robustness datasets (warn only)
foreach dep13 in "podes_mmi_native_b2008.dta" "podes_mmi_native_b2011.dta" ///
                 "podes_mmi_b2003.dta" {
    capture confirm file "4. cleandata/`dep13'"
    if _rc != 0 di as text "  WARNING [13]: 4. cleandata/`dep13' not found — this baseline skipped."
}

if `skip_13' {
    di as text "  SKIPPED (skip_13=1)"
}
else {
    di as text "  Running 10_figures_eventstudy.do (all baselines) ..."
    clear
    do "1. dofiles/10_figures_eventstudy.do"
    di as text "  [13] DONE"
}


* ==============================================================================
* FINAL SUMMARY
* ==============================================================================

di as text _newline(2) _dup(70) "="
di as text "PIPELINE COMPLETE  $S_DATE  $S_TIME"
di as text _dup(70) "="
di as text ""
di as text "PRIMARY ANALYSIS DATASET (post-baseline decision 2026-04-28):"
di as text "  4. cleandata/podes_mmi_native_b2005.dta — native 2005 boundaries (max|StdDiff|=0.073)"
di as text "  4. cleandata/podes_mmi_native_b2008.dta — native 2008 boundaries (robustness)"
di as text "  4. cleandata/podes_mmi_native_b2011.dta — native 2011 boundaries (robustness)"
di as text ""
di as text "id_parent_2003 boundary panels (robustness + staggered DiD):"
di as text "  4. cleandata/podes_mmi_b2003.dta  (baseline 2003 — 8 waves, id_parent_2003)"
di as text "  4. cleandata/podes_mmi_b2005.dta"
di as text "  4. cleandata/podes_mmi_b2008.dta"
di as text "  4. cleandata/podes_mmi_b2011.dta"
di as text "  (each contains MMI + PGA treatment lags L1/L2/L3)"
di as text ""
di as text "Key intermediate files:"
di as text "  4. cleandata/mmi_annual_raster_only.csv        [5]  ShakeMap MMI at 2003 boundaries"
di as text "  4. cleandata/pga_annual_raster_only.csv        [5b] ShakeMap PGA (Wald 1999)"
di as text "  3. temp/mmi_annual_raster_native_b2005.csv     [5c] ShakeMap MMI at native 2005 bounds"
di as text "  3. temp/mmi_annual_raster_native_b2008.csv     [5c] ShakeMap MMI at native 2008 bounds"
di as text "  3. temp/mmi_annual_raster_native_b2011.csv     [5c] ShakeMap MMI at native 2011 bounds"
di as text "  3. temp/chain_crosswalk_to_2003.csv            [2]  94.1% panel balance"
di as text "  3. temp/peta_desa_2005.gpkg                    [4b] native 2005 village boundaries"
di as text "  3. temp/peta_desa_2008.gpkg                    [4b] native 2008 village boundaries"
di as text "  3. temp/peta_desa_2011.gpkg                    [4b] native 2011 village boundaries"
di as text ""
di as text "Output tables (all steps produce one file per baseline — PRIMARY = nb2005):"
di as text "  5. output/tables/tab_main_nb2005.tex           [8]  TWFE main results (PRIMARY)"
di as text "  5. output/tables/tab_main_nb2008.tex           [8]  robustness baseline"
di as text "  5. output/tables/tab_main_nb2011.tex           [8]  robustness baseline"
di as text "  5. output/tables/tab_main_b2003.tex            [8]  id_parent_2003 comparison"
di as text "  5. output/tables/tab_descriptive_nb2005.tex    [8]  descriptive statistics"
di as text "  5. output/tables/tab_dcdh_nb2005.xlsx          [9]  dCdH estimator (PRIMARY)"
di as text "  5. output/tables/tab_dcdh_nb{2008,2011}.xlsx   [9]  dCdH robustness"
di as text "  5. output/tables/tab_dcdh_b2003.xlsx           [9]  dCdH 8-wave comparison"
di as text "  5. output/tables/tab_estimator_comparison.tex  [9]  TWFE / CS2021 / dCdH"
di as text "  5. output/tables/tab_fe_robustness_nb2005.tex [10]  Province×Wave FE (PRIMARY)"
di as text "  5. output/tables/tab_fe_robustness_nb{2008,2011,b2003}.tex  [10] robustness"
di as text "  5. output/tables/tab_acled_robustness_nb2005.tex  [12] ACLED outcome (PRIMARY)"
di as text "  5. output/tables/tab_acled_robustness_nb2011.tex  [12] ACLED robustness"
di as text ""
di as text "Output figures (per baseline — PRIMARY = nb2005):"
di as text "  5. output/figures/fig_eventstudy_nb2005.pdf   [13] event study (PRIMARY)"
di as text "  5. output/figures/fig_eventstudy_nb{2008,2011,b2003}.pdf  [13] robustness"
di as text "  5. output/figures/fig_honestdid_nb2005_DeltaSD.pdf  [11] HonestDiD (PRIMARY)"
di as text "  5. output/figures/fig_honestdid_nb2005_DeltaRM.pdf  [11]"
di as text "  5. output/figures/fig_honestdid_nb{2008,2011}_{method}.pdf  [11] robustness"
di as text ""
di as text "Advisor draft:"
di as text "  5. output/drafts/draft_main.docx"
di as text ""
di as text "Pipeline summary:"
di as text "  [0]–[1]  Raw inputs: USGS catalog + ShakeMap rasters (mmi_mean + pga_mean)"
di as text "  [2]      Village crosswalk: any wave → id_parent_2003 (94.1% balanced)"
di as text "  [3]      PODES cleaning: 8 waves harmonised → podes_panel_harmonized.dta"
di as text "  [4]      GIS: 2003 village boundary file (dissolve BPS 2014 → 2003 codes)"
di as text "  [4b]     GIS: native boundary files (2005/2008/2011 — dissolve BPS 2011 shapefile)"
di as text "  [5]      GIS: MMI spatial join at 2003 boundaries → mmi_annual_raster_only.csv"
di as text "  [5b]     GIS: PGA spatial join → pga_annual_raster_only.csv (Wald 1999)"
di as text "  [5c]     GIS: MMI spatial join at native 2005/2008/2011 boundaries"
di as text "  [6]–[6b] GIS: KRB zones at 2003 boundaries → in_sample flag"
di as text "  [6c]     GIS: KRB zones at native boundaries → krb_flag_native_b{year}.csv"
di as text "  [7]      Panel merge (2003 boundaries): PODES + MMI + PGA + KRB"
di as text "  [7b]     Panel merge (native boundaries): PODES + native MMI + native KRB"
di as text "  [8]      Main TWFE (LPM): all baselines; PRIMARY = native_b2005"
di as text "  [9]      Staggered DiD: dCdH + CS2021 + TWFE; all baselines"
di as text "  [10]     Robustness: Province×Wave FE, alt MMI thresholds; all baselines"
di as text "  [11]     Robustness: HonestDiD sensitivity (DeltaSD + DeltaRM); all baselines"
di as text "  [12]     Robustness: ACLED alternative outcome; nb2005 + nb2011 + b2003"
di as text "  [13]     Figures: event study Spec A vs Spec B; all baselines"

log close
