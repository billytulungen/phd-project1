version 19
unicode encoding set "utf-8"
set more off
capture log close

* ==============================================================================
* 00_master.do
* Purpose : Master runner — jalankan seluruh pipeline dari raw data ke analisis
*
* Urutan wajib:
*   [0]  fetch_usgs_catalog.py       → usgs_earthquakes_indonesia.csv
*   [1]  download_shakemap.py        → mmi_mean.flt per event
*   [2]  build_chain_crosswalk.py    → chain_crosswalk_to_2003.csv
*   [3]  clean_podes_0024.do         → podes_panel_harmonized.dta
*   [4]  build_peta_2003.py          → peta_desa_2003.gpkg
*   [5]  04a_mmi_spatial_join.py     → mmi_annual_raster_only.csv
*   [6]  04b_krb_spatial_join.py     → krb_desa_raw.csv
*   [6b] konversi krb (Stata)        → krb_flag_b{year}.csv
*   [7]  04_mmi_merge.do             → podes_mmi_b{year}.dta
*   [8]  06_analysis_main.do         → tab_main.tex, tab_descriptive.tex, draft_main.docx
*   [9]  07_analysis_staggered.do    → tab_dcdh_results.xlsx, tab_estimator_comparison.tex
*   [10] 08_robustness_placebo.do    → tab_fe_robustness.tex
*   [11] 08_robustness_honestdid.do  → fig_honestdid_*.pdf
*   [12] 08_robustness_acled.do      → tab_acled_robustness.tex
*   [13] 10_figures_eventstudy.do    → fig_eventstudy.pdf
* ==============================================================================

* Cara pakai (full replication):
*   cd "/Users/billytulungen/PhD Project/2. paper 1"
*   do "1. dofiles/00_master.do"
*
*   Untuk skip step yang outputnya sudah ada: set skip_N = 1 di SKIP FLAGS.
*   Rekomendasi untuk re-run analisis saja: skip_0=1 sampai skip_7=1.
* ==============================================================================

* ── Root directory ────────────────────────────────────────────────────────────
local root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`root'"

* ── Log ───────────────────────────────────────────────────────────────────────
capture mkdir "2. log"
local logts = subinstr(subinstr("$S_DATE $S_TIME", " ", "_", .), ":", "-", .)
log using "2. log/00_master_`logts'.log", replace text

di as text _newline(2) _dup(70) "="
di as text "00_master.do  START  $S_DATE  $S_TIME"
di as text "Root: `root'"
di as text _dup(70) "="


* ==============================================================================
* SKIP FLAGS — set = 1 untuk lewati step yang outputnya sudah ada
* ==============================================================================

local skip_0  = 0   // [0]  fetch USGS catalog
local skip_1  = 0   // [1]  download ShakeMap rasters
local skip_2  = 0   // [2]  build chain crosswalk
local skip_3  = 0   // [3]  clean PODES
local skip_4  = 0   // [4]  build peta desa 2003
local skip_5  = 0   // [5]  spatial join MMI × desa
local skip_6  = 0   // [6]  spatial join KRB × desa (Python)
local skip_6b = 0   // [6b] konversi krb_desa_raw.csv → krb_flag_b{year}.csv
local skip_7  = 0   // [7]  merge MMI ke PODES panel
local skip_8  = 0   // [8]  analisis utama TWFE (regresi)
local skip_9  = 0   // [9]  staggered DiD — dCdH main estimator
local skip_10 = 0   // [10] robustness: TWFE variants + Province×Wave FE + event study
local skip_11 = 0   // [11] robustness: HonestDiD sensitivity (Rambachan & Roth 2023)
local skip_12 = 0   // [12] robustness: ACLED alternative outcome
local skip_13 = 0   // [13] figures: 4-panel event study

* KRB threshold: in_sample = 1 jika kelas_num >= KRB_MIN_KELAS
* 1=Sangat Rendah, 2=Rendah, 3=Menengah, 4=Tinggi
* Per CLAUDE.md: "medium and high seismic hazard zones" → kelas_num >= 3
local KRB_MIN_KELAS = 3


* ==============================================================================
* [0] Fetch earthquake catalog dari USGS API
*     Output: 00. rawdata/Earthquake/usgs_earthquakes_indonesia.csv
* ==============================================================================

di as text _newline(2) _dup(70) "-"
di as text "[0] FETCH USGS CATALOG"
di as text _dup(70) "-"

if `skip_0' {
    di as text "  SKIPPED (skip_0=1)"
}
else {
    capture confirm file "00. rawdata/Earthquake/usgs_earthquakes_indonesia.csv"
    if _rc == 0 {
        di as text "  usgs_earthquakes_indonesia.csv sudah ada — skip."
        di as text "  (Hapus file atau skip_0=0 untuk re-fetch)"
    }
    else {
        di as text "  Running fetch_usgs_catalog.py ..."
        shell python3 "00. rawdata/Earthquake/fetch_usgs_catalog.py"

        capture confirm file "00. rawdata/Earthquake/usgs_earthquakes_indonesia.csv"
        if _rc != 0 {
            di as error "ERROR [0]: CSV tidak ditemukan setelah fetch. Cek koneksi & log Python."
            exit 1
        }
        di as text "  [0] DONE"
    }
}


* ==============================================================================
* [1] Download ShakeMap rasters
*     Output: .../gempa bumi exposure/{decade}/{year}/{event_id}/mmi_mean.flt
*     Runtime: beberapa jam (paralel, bisa diinterupsi & dilanjutkan)
* ==============================================================================

di as text _newline(2) _dup(70) "-"
di as text "[1] DOWNLOAD SHAKEMAP RASTERS"
di as text _dup(70) "-"

if `skip_1' {
    di as text "  SKIPPED (skip_1=1)"
}
else {
    di as text "  Running download_shakemap.py ..."
    di as text "  (Event yang mmi_mean.flt-nya sudah ada di-skip otomatis)"
    shell python3 "00. rawdata/Earthquake/download_shakemap.py"
    di as text "  [1] DONE (cek 2. log/ untuk detail coverage)"
}


* ==============================================================================
* [2] Build chain crosswalk desa → id_parent_2003
*     Output: 3. temp/chain_crosswalk_to_2003.csv
* ==============================================================================

di as text _newline(2) _dup(70) "-"
di as text "[2] BUILD CHAIN CROSSWALK"
di as text _dup(70) "-"

if `skip_2' {
    di as text "  SKIPPED (skip_2=1)"
}
else {
    capture confirm file "3. temp/chain_crosswalk_to_2003.csv"
    if _rc == 0 {
        di as text "  chain_crosswalk_to_2003.csv sudah ada — skip."
    }
    else {
        di as text "  Running build_chain_crosswalk.py ..."
        shell python3 "1. dofiles/auxiliary/build_chain_crosswalk.py"

        capture confirm file "3. temp/chain_crosswalk_to_2003.csv"
        if _rc != 0 {
            di as error "ERROR [2]: chain_crosswalk_to_2003.csv tidak ditemukan."
            exit 1
        }
        di as text "  [2] DONE"
    }
}


* ==============================================================================
* [3] Clean PODES + bangun balanced panel
*     Butuh: chain_crosswalk_to_2003.csv [2]
*     Output: 4. cleandata/podes_panel_harmonized.dta
*     Runtime: ~45 menit
* ==============================================================================

di as text _newline(2) _dup(70) "-"
di as text "[3] CLEAN PODES + BUILD PANEL"
di as text _dup(70) "-"

capture confirm file "3. temp/chain_crosswalk_to_2003.csv"
if _rc != 0 {
    di as error "ERROR [3]: chain_crosswalk_to_2003.csv belum ada. Jalankan [2] dulu."
    exit 1
}

if `skip_3' {
    di as text "  SKIPPED (skip_3=1)"
}
else {
    capture confirm file "4. cleandata/podes_panel_harmonized.dta"
    if _rc == 0 {
        di as text "  podes_panel_harmonized.dta sudah ada — skip."
    }
    else {
        di as text "  Running clean_podes_0024.do (~45 menit) ..."
        do "1. dofiles/clean_raw/clean_podes_0024.do"

        capture confirm file "4. cleandata/podes_panel_harmonized.dta"
        if _rc != 0 {
            di as error "ERROR [3]: podes_panel_harmonized.dta tidak ada setelah cleaning."
            exit 1
        }
        di as text "  [3] DONE"
    }
}


* ==============================================================================
* [4] Build peta desa 2003 (dissolve BPS 2014 → batas 2003)
*     Butuh: chain_crosswalk_to_2003.csv [2]
*     Output: 3. temp/peta_desa_2003.gpkg
* ==============================================================================

di as text _newline(2) _dup(70) "-"
di as text "[4] BUILD PETA DESA 2003"
di as text _dup(70) "-"

capture confirm file "3. temp/chain_crosswalk_to_2003.csv"
if _rc != 0 {
    di as error "ERROR [4]: chain_crosswalk_to_2003.csv belum ada. Jalankan [2] dulu."
    exit 1
}

if `skip_4' {
    di as text "  SKIPPED (skip_4=1)"
}
else {
    capture confirm file "3. temp/peta_desa_2003.gpkg"
    if _rc == 0 {
        di as text "  peta_desa_2003.gpkg sudah ada — skip."
    }
    else {
        di as text "  Running build_peta_2003.py ..."
        shell python3 "1. dofiles/auxiliary/build_peta_2003.py"

        capture confirm file "3. temp/peta_desa_2003.gpkg"
        if _rc != 0 {
            di as error "ERROR [4]: peta_desa_2003.gpkg tidak ditemukan."
            exit 1
        }
        di as text "  [4] DONE"
    }
}


* ==============================================================================
* [5] Spatial join: ShakeMap raster × peta desa → MMI tahunan per desa
*     Butuh: peta_desa_2003.gpkg [4] + CSV [0] + rasters [1]
*     Output: 4. cleandata/mmi_annual_raster_only.csv
*     Runtime: ~20–60 menit
* ==============================================================================

di as text _newline(2) _dup(70) "-"
di as text "[5] SPATIAL JOIN MMI × PETA DESA"
di as text _dup(70) "-"

foreach dep5 in "3. temp/peta_desa_2003.gpkg" ///
                "00. rawdata/Earthquake/usgs_earthquakes_indonesia.csv" {
    capture confirm file "`dep5'"
    if _rc != 0 {
        di as error "ERROR [5]: `dep5' belum ada."
        exit 1
    }
}

if `skip_5' {
    di as text "  SKIPPED (skip_5=1)"
}
else {
    capture confirm file "4. cleandata/mmi_annual_raster_only.csv"
    if _rc == 0 {
        di as text "  mmi_annual_raster_only.csv sudah ada — skip."
    }
    else {
        di as text "  Running 04a_mmi_spatial_join.py ..."
        shell python3 "1. dofiles/gis/04a_mmi_spatial_join.py"

        capture confirm file "4. cleandata/mmi_annual_raster_only.csv"
        if _rc != 0 {
            di as error "ERROR [5]: mmi_annual_raster_only.csv tidak ditemukan."
            exit 1
        }
        di as text "  [5] DONE"
    }
}


* ==============================================================================
* [6] Spatial join: KRB seismic hazard zones × peta desa
*     Butuh: peta_desa_2003.gpkg [4]
*     Output: 4. cleandata/krb_desa_raw.csv
*     Runtime: ~5–15 menit
*
*     Script: 04b_krb_spatial_join.py
*     Metode: area-weighted majority → kelas dominan per desa
*     Kelas: 1=Sangat Rendah, 2=Rendah, 3=Menengah, 4=Tinggi
* ==============================================================================

di as text _newline(2) _dup(70) "-"
di as text "[6] SPATIAL JOIN KRB × PETA DESA"
di as text _dup(70) "-"

capture confirm file "3. temp/peta_desa_2003.gpkg"
if _rc != 0 {
    di as error "ERROR [6]: peta_desa_2003.gpkg belum ada. Jalankan [4] dulu."
    exit 1
}

if `skip_6' {
    di as text "  SKIPPED (skip_6=1)"
}
else {
    capture confirm file "4. cleandata/krb_desa_raw.csv"
    if _rc == 0 {
        di as text "  krb_desa_raw.csv sudah ada — skip."
    }
    else {
        di as text "  Running 04b_krb_spatial_join.py ..."
        shell python3 "1. dofiles/gis/04b_krb_spatial_join.py"

        capture confirm file "4. cleandata/krb_desa_raw.csv"
        if _rc != 0 {
            di as error "ERROR [6]: krb_desa_raw.csv tidak ditemukan."
            exit 1
        }
        di as text "  [6] DONE"
    }
}


* ==============================================================================
* [6b] Konversi krb_desa_raw.csv → krb_flag_b{year}.csv
*
*      04b_krb_spatial_join.py menghasilkan krb_desa_raw.csv dengan kolom:
*        id_parent_2003, krb_kelas_num (1–4), krb_kelas (string), ...
*
*      04_mmi_merge.do membutuhkan krb_flag_b{year}.csv dengan kolom:
*        id_parent_2003, krb_medium_high (=1 jika in_sample)
*
*      Threshold (KRB_MIN_KELAS): per CLAUDE.md "medium and high" = kelas_num >= 3
*        1 = Sangat Rendah → in_sample = 0
*        2 = Rendah        → in_sample = 0
*        3 = Menengah      → in_sample = 1  ← threshold default
*        4 = Tinggi        → in_sample = 1
*
*      krb_flag sama untuk semua baselines karena key = id_parent_2003
* ==============================================================================

di as text _newline(2) _dup(70) "-"
di as text "[6b] KONVERSI KRB → krb_flag_b{year}.csv (threshold kelas_num >= `KRB_MIN_KELAS')"
di as text _dup(70) "-"

capture confirm file "4. cleandata/krb_desa_raw.csv"
if _rc != 0 {
    di as error "ERROR [6b]: krb_desa_raw.csv belum ada. Jalankan [6] dulu."
    exit 1
}

if `skip_6b' {
    di as text "  SKIPPED (skip_6b=1)"
}
else {
    preserve
        import delimited "4. cleandata/krb_desa_raw.csv", ///
            clear varnames(1) stringcols(_all)

        * id_parent_2003: zero-pad ke 10 karakter
        gen str10 _id_tmp = string(real(id_parent_2003), "%010.0f")
        replace id_parent_2003 = _id_tmp if !missing(real(id_parent_2003))
        drop _id_tmp

        destring krb_kelas_num, replace force

        * in_sample = 1 jika kelas_num >= KRB_MIN_KELAS (Menengah atau Tinggi)
        gen byte krb_medium_high = (krb_kelas_num >= `KRB_MIN_KELAS') ///
            if !missing(krb_kelas_num)

        keep id_parent_2003 krb_kelas_num krb_medium_high
        duplicates drop id_parent_2003, force

        quietly count if krb_medium_high == 1
        di as text "  in_sample=1 (kelas_num>= `KRB_MIN_KELAS'): " r(N) " desa"
        quietly count if krb_medium_high == 0
        di as text "  in_sample=0: " r(N) " desa"
        quietly count if missing(krb_medium_high)
        di as text "  Tidak ter-cover KRB: " r(N) " desa (in_sample=.)"

        * Export satu file, pakai untuk semua baselines (key = id_parent_2003)
        foreach y in 2003 2005 2008 2011 {
            export delimited using "4. cleandata/krb_flag_b`y'.csv", replace
            di as text "  Saved: 4. cleandata/krb_flag_b`y'.csv"
        }
    restore
    di as text "  [6b] DONE"
}


* ==============================================================================
* [7] Merge MMI ke PODES panel + konstruksi L1/L2/L3 lag
*     Butuh: podes_panel_harmonized.dta [3] + mmi_annual_raster_only.csv [5]
*            + krb_flag_b{year}.csv [6b]
*     Output: 4. cleandata/podes_mmi_b{year}.dta
* ==============================================================================

di as text _newline(2) _dup(70) "-"
di as text "[7] MERGE MMI → PODES + KONSTRUKSI LAG"
di as text _dup(70) "-"

foreach dep7 in "4. cleandata/podes_panel_harmonized.dta" ///
                "4. cleandata/mmi_annual_raster_only.csv" {
    capture confirm file "`dep7'"
    if _rc != 0 {
        di as error "ERROR [7]: `dep7' belum ada."
        exit 1
    }
}

* KRB opsional — [7] tetap jalan tapi in_sample = missing
local krb_warn = 0
foreach y in 2003 2005 2008 2011 {
    capture confirm file "4. cleandata/krb_flag_b`y'.csv"
    if _rc != 0 local krb_warn = 1
}
if `krb_warn' {
    di as text "  WARNING: krb_flag_b{year}.csv tidak lengkap — in_sample akan missing."
    di as text "  Pastikan [6] dan [6b] sudah selesai sebelum interpretasi regresi."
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
* [8] Analisis utama — TWFE regresi (LPM)
*     Butuh: podes_mmi_b2003.dta [7]
*     Output: 5. output/tables/*.tex, 5. output/drafts/*.docx
*
*     CATATAN: Jika in_sample missing (KRB belum selesai), hasil regresi
*              tidak bisa diinterpretasi sebagai final estimates.
* ==============================================================================

di as text _newline(2) _dup(70) "-"
di as text "[8] ANALISIS UTAMA"
di as text _dup(70) "-"

capture confirm file "4. cleandata/podes_mmi_b2003.dta"
if _rc != 0 {
    di as error "ERROR [8]: podes_mmi_b2003.dta belum ada. Jalankan [7] dulu."
    exit 1
}

* Cek in_sample sebelum lanjut
use "4. cleandata/podes_mmi_b2003.dta", clear
quietly count if in_sample == 1
if r(N) == 0 {
    di as text ""
    di as text "  *** WARNING [8]: in_sample == 1 tidak ada! ***"
    di as text "  Selesaikan [6] dan [6b] sebelum interpretasi hasil."
}
else {
    di as text "  in_sample==1: " r(N) " obs — OK"
}

if `skip_8' {
    di as text "  SKIPPED (skip_8=1)"
}
else {
    di as text "  Running 06_analysis_main.do ..."
    do "1. dofiles/06_analysis_main.do"
    di as text "  [8] DONE"
}


* ==============================================================================
* [9] Staggered DiD — de Chaisemartin & D'Haultfoeuille (MAIN ESTIMATOR)
*     Butuh: podes_mmi_b{year}.dta [7]
*     Output: 5. output/tables/tab_dcdh_results.xlsx, 2. log/07_analysis_staggered.log
*
*     NOTE: did_multiplegt_dyn requires evenly-spaced time → wave_num used.
*           Main spec: no controls (feasible for all baselines, N up to ~260k).
*           Robustness b2011: with controls (N ~5k, feasible runtime).
*           Cohort 2008 excluded (Helsinki Peace Accord confounding).
* ==============================================================================

di as text _newline(2) _dup(70) "-"
di as text "[9] STAGGERED DiD (dCdH MAIN ESTIMATOR)"
di as text _dup(70) "-"

capture confirm file "4. cleandata/podes_mmi_b2011.dta"
if _rc != 0 {
    di as error "ERROR [9]: podes_mmi_b2011.dta belum ada. Jalankan [7] dulu."
    exit 1
}

if `skip_9' {
    di as text "  SKIPPED (skip_9=1)"
}
else {
    di as text "  Running 07_analysis_staggered.do ..."
    di as text "  WARNING: b2003/2005/2008 tanpa controls ~5-20 mnt per baseline."
    do "1. dofiles/07_analysis_staggered.do"
    di as text "  [9] DONE"
}


* ==============================================================================
* [10] Robustness — TWFE variants, Province×Wave FE, event study specs A & B
*      Butuh: podes_mmi_b{year}.dta [7]
*      Output: 5. output/tables/tab_fe_robustness.tex
*              2. log/08_robustness_placebo.log
*
*      Specs:
*        A. Baseline TWFE (village + wave FE)
*        B. Triple DiD: Province × Wave FE (absorb regional trends)
*        C. dCdH b2011 with controls (feasible N ~5k)
*        D. Event study ± 3 waves, Specs A & B side by side
* ==============================================================================

di as text _newline(2) _dup(70) "-"
di as text "[10] ROBUSTNESS — TWFE VARIANTS + PROVINCE×WAVE FE + EVENT STUDY"
di as text _dup(70) "-"

capture confirm file "4. cleandata/podes_mmi_b2003.dta"
if _rc != 0 {
    di as error "ERROR [10]: podes_mmi_b2003.dta belum ada. Jalankan [7] dulu."
    exit 1
}

if `skip_10' {
    di as text "  SKIPPED (skip_10=1)"
}
else {
    di as text "  Running 08_robustness_placebo.do ..."
    do "1. dofiles/08_robustness_placebo.do"
    di as text "  [10] DONE"
}


* ==============================================================================
* [11] Robustness — HonestDiD sensitivity analysis
*      Butuh: podes_mmi_b{year}.dta [7] + dCdH results [9]
*      Output: 5. output/figures/fig_honestdid_{baseline}_{method}.{pdf,png}
*              2. log/08_robustness_honestdid.log
*
*      Methods: DeltaSD (FLCI) and DeltaRM (C-LF) for all 4 baselines
*      Generates 8 figures (4 baselines × 2 methods), each saved as PDF + PNG
*
*      NOTE: Requires did_multiplegt_dyn results from [9]. Run [9] first.
*            Pre-trend failures (p_jointplacebo significant) motivate this step.
* ==============================================================================

di as text _newline(2) _dup(70) "-"
di as text "[11] ROBUSTNESS — HonestDiD SENSITIVITY (Rambachan & Roth 2023)"
di as text _dup(70) "-"

capture confirm file "4. cleandata/podes_mmi_b2003.dta"
if _rc != 0 {
    di as error "ERROR [11]: podes_mmi_b2003.dta belum ada. Jalankan [7] dulu."
    exit 1
}

if `skip_11' {
    di as text "  SKIPPED (skip_11=1)"
}
else {
    di as text "  Running 08_robustness_honestdid.do ..."
    di as text "  WARNING: Re-runs did_multiplegt_dyn for all 4 baselines (~20-40 mnt)."
    do "1. dofiles/08_robustness_honestdid.do"
    di as text "  [11] DONE"
}


* ==============================================================================
* [12] Robustness — ACLED alternative outcome
*      Butuh: 3. temp/acled_village_year.csv (ACLED geo-matched ke village level)
*             podes_mmi_b2018.dta or analysis_panel.dta
*      Output: 5. output/tables/tab_acled_robustness.tex
*              2. log/08_robustness_acled.log
*
*      Coverage: ACLED available 2015–2024 → overlaps PODES 2018, 2021, 2024 only
*      NOTE: Pastikan acled_village_year.csv sudah dibuat (geo-match di QGIS/Python)
*            sebelum menjalankan step ini.
* ==============================================================================

di as text _newline(2) _dup(70) "-"
di as text "[12] ROBUSTNESS — ACLED ALTERNATIVE OUTCOME"
di as text _dup(70) "-"

capture confirm file "3. temp/acled_village_year.csv"
if _rc != 0 {
    di as text "  WARNING [12]: acled_village_year.csv belum ada."
    di as text "  Buat dulu dari ACLED data via geo-match (QGIS/Python)."
    di as text "  Step ini di-skip otomatis."
    local skip_12 = 1
}

if `skip_12' {
    di as text "  SKIPPED (skip_12=1)"
}
else {
    di as text "  Running 08_robustness_acled.do ..."
    do "1. dofiles/08_robustness_acled.do"
    di as text "  [12] DONE"
}


* ==============================================================================
* [13] Figures — 4-panel event study (Spec A vs Spec B)
*      Butuh: podes_mmi_b2003.dta [7]
*      Output: 5. output/figures/fig_eventstudy.pdf
*              5. output/figures/fig_eventstudy_{spec}_{baseline}.pdf (4 panels)
*              2. log/10_figures_eventstudy.log
*
*      Spec A: village + wave FE (baseline TWFE)
*      Spec B: village + province×wave FE (absorbs regional trends)
*      Both: ± 3 wave windows, 95% CI, cohort 2008 excluded
* ==============================================================================

di as text _newline(2) _dup(70) "-"
di as text "[13] FIGURES — 4-PANEL EVENT STUDY"
di as text _dup(70) "-"

capture confirm file "4. cleandata/podes_mmi_b2003.dta"
if _rc != 0 {
    di as error "ERROR [13]: podes_mmi_b2003.dta belum ada. Jalankan [7] dulu."
    exit 1
}

if `skip_13' {
    di as text "  SKIPPED (skip_13=1)"
}
else {
    di as text "  Running 10_figures_eventstudy.do ..."
    do "1. dofiles/10_figures_eventstudy.do"
    di as text "  [13] DONE"
}


* ==============================================================================
* RINGKASAN AKHIR
* ==============================================================================

di as text _newline(2) _dup(70) "="
di as text "PIPELINE SELESAI  $S_DATE  $S_TIME"
di as text _dup(70) "="
di as text ""
di as text "Final datasets:"
di as text "  4. cleandata/podes_mmi_b2003.dta  ← panel utama (8 waves)"
di as text "  4. cleandata/podes_mmi_b2005.dta"
di as text "  4. cleandata/podes_mmi_b2008.dta"
di as text "  4. cleandata/podes_mmi_b2011.dta"
di as text ""
di as text "Output tables:"
di as text "  5. output/tables/tab_main.tex                  ← TWFE main results [8]"
di as text "  5. output/tables/tab_descriptive.tex           ← descriptive stats [8]"
di as text "  5. output/tables/tab_dcdh_results.xlsx         ← dCdH estimator [9]"
di as text "  5. output/tables/tab_estimator_comparison.tex  ← TWFE/CSDID/dCdH [9]"
di as text "  5. output/tables/tab_fe_robustness.tex         ← province×wave FE [10]"
di as text "  5. output/tables/tab_acled_robustness.tex      ← ACLED outcome [12]"
di as text ""
di as text "Output figures:"
di as text "  5. output/figures/fig_eventstudy.pdf           ← 4-panel event study [13]"
di as text "  5. output/figures/fig_honestdid_*.pdf          ← HonestDiD bounds [11]"
di as text ""
di as text "Drafts:"
di as text "  5. output/drafts/draft_main.docx"
di as text ""
di as text "Pipeline steps:"
di as text "  [0]–[7]  Data & GIS: raw → podes_mmi_b{year}.dta"
di as text "  [8]      TWFE main analysis"
di as text "  [9]      Staggered DiD (dCdH MAIN ESTIMATOR + CSDID + TWFE comparison)"
di as text "  [10]     Robustness: Province×Wave FE, event study specs"
di as text "  [11]     Robustness: HonestDiD sensitivity"
di as text "  [12]     Robustness: ACLED outcome (requires acled_village_year.csv)"
di as text "  [13]     Figures: 4-panel event study"

log close
