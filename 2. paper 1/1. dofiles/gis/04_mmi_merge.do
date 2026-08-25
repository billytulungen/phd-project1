version 19
unicode encoding set "utf-8"
set more off
capture log close
* Akar proyek: hormati variabel lingkungan PROJECT_ROOT bila diset, jika tidak
* pakai jalur penulis. Ditambahkan 2026-08-25 supaya replikator tidak perlu
* menyunting ratusan berkas. CATATAN: Stata membaca env lewat sintaks
* `: environment NAMA`; "$PROJECT_ROOT" adalah makro global Stata, bukan env.
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/04_mmi_merge.log", replace text

* ==============================================================================
* 04_mmi_merge.do
* Purpose : (A) Export crosswalk CSVs for QGIS dissolve step (GIS_PIPELINE B1)
*           (B) Import MMI treatment panel and merge into PODES baselines
*           (C) Construct lagged treatment variables (unequally-spaced panel)
*           (D) Merge KRB seismic hazard flag; define in_sample restriction
*           (E) Import PGA treatment panel and merge alongside MMI (robustness)
*
* Input   : 4. cleandata/podes_panel_harmonized.dta          → baseline 2003
*           4. cleandata/podes_panel_b{y}_harmonized.dta     → baselines 2005/2008/2011
*           3. temp/chain_crosswalk_to_2003.csv              → for QGIS crosswalk export
*           4. cleandata/mmi_annual_raster_only.csv          → Python output (04a_mmi_spatial_join.py)
*                Columns: id_parent_2003, year, mmi_mean, D_mmi6,
*                         n_events_with_mmi, window_start, window_end
*                Note: mmi_mean = MAX across events within calendar year (aggregated in Python)
*                      D_mmi6   = 1 if mmi_mean >= 6.0
*                      Villages with no earthquake in a year are NOT in this CSV (MMI=0 by absence)
*                      Lags L1/L2/L3 are assigned relative to field_year (actual enumeration year)
*           4. cleandata/pga_annual_raster_only.csv          → Python output (04a_pga_spatial_join.py)
*                Columns: id_parent_2003, year, pga_mean, pga_mmi_wald, D_pga_mmi6,
*                         n_events_with_pga, window_start, window_end
*                Note: pga_mean = MAX PGA (%g) across events in year
*                      pga_mmi_wald = Wald et al. (1999): 3.66*log10(pga_mean*9.80665) - 1.66
*                      D_pga_mmi6   = 1 if pga_mmi_wald >= 6.0 (robustness check)
*           4. cleandata/krb_flag_b{y}.csv                   → QGIS output (GIS Part B3)
*
* Output  : 3. temp/crosswalk_b{y}.csv                       → feed into QGIS (Part B1)
*           4. cleandata/podes_mmi_b{y}.dta                  → final panel; ready for 06_analysis
*                Includes both MMI and PGA lagged variables.
*
* GIS pipeline reference : 1. dofiles/gis/GIS_PIPELINE.md
* CLAUDE.md rule         : MMI = mean within event → max across events within calendar year
*                          Aggregation (mean→max) is done in 04a_mmi_spatial_join.py
*                          Lags L1/L2/L3 defined relative to field_year (actual enumeration year)
*                          L1 = short-term (~1 yr), L2 = medium-term (~2 yr), L3 = long-term (~3 yr)
*                          Sample restricted to KRB Medium + High seismic hazard zones
* ==============================================================================

* Optional arg: req_baseline (b2003 / b2005 / b2008 / b2011 / nb2005 etc.)
* If supplied, restricts the main loop to that single baseline.
* "nb2005" maps to base_year 2005, "b2003" to 2003, etc.
* Omit for full run (all 4 baselines, backward-compatible).
args req_baseline
if "`req_baseline'" != "" {
    local _req_yr = subinstr(subinstr("`req_baseline'", "nb", "", 1), "b", "", 1)
    local _baselines "`_req_yr'"
    di as text "  [04_mmi_merge] Restricted to baseline `req_baseline' (year=`_req_yr')"
}
else {
    local _baselines "2003 2005 2008 2011"
}

di as text _newline(2) _dup(60) "="
di as text "04_mmi_merge.do  START  $S_DATE  $S_TIME"
di as text _dup(60) "="


* ==============================================================================
* PART A: Export crosswalk CSVs for QGIS dissolve (GIS_PIPELINE Section B1)
*
* QGIS needs: desa_id_2011 (= KODE_DESA in Peta Desa 2011) → id_b{year}
* For all baselines the village geometry anchor is id_parent_2003, so the
* crosswalk columns are identical across baselines — only the header differs.
*
* Source: 3. temp/chain_crosswalk_to_2003.csv  (output of build_chain_crosswalk.py)
*   Columns: year_podes | wave_id | id_parent_2003
*   → filter year_podes == 2011; wave_id = desa_id_2011
* ==============================================================================

di as text _newline "--- PART A: Exporting QGIS crosswalk CSVs ---"

local xwalk_src "3. temp/chain_crosswalk_to_2003.csv"
capture confirm file "`xwalk_src'"

if _rc != 0 {
    di as error "WARNING: `xwalk_src' not found."
    di as error "Run build_chain_crosswalk.py first to generate the chain crosswalk."
    di as error "Skipping Part A — QGIS crosswalk export."
}
else {
    import delimited "`xwalk_src'", clear varnames(1) stringcols(_all)

    * Keep only 2011-wave rows: wave_id = KODE_DESA in Peta Desa 2011
    keep if year_podes == "2011"
    rename wave_id      desa_id_2011
    rename id_parent_2003 anchor

    * Validate uniqueness: each desa_id_2011 must map to one parent
    duplicates report desa_id_2011
    duplicates drop desa_id_2011, force

    di as text "  Unique desa_id_2011 → id_parent_2003 mappings: " _N

    * Export one CSV per baseline — column header only differs (id_b{year})
    foreach base_year in 2003 2005 2008 2011 {
        preserve
            rename anchor id_b`base_year'
            keep desa_id_2011 id_b`base_year'
            export delimited using "3. temp/crosswalk_b`base_year'.csv", replace
            di as text "  Exported: 3. temp/crosswalk_b`base_year'.csv (" _N " rows)"
        restore
    }
}


* ==============================================================================
* PART B: Main loop — merge MMI, construct lags, merge KRB flag
*
* Note on lag construction:
*   Lags are calendar-year based (L1 = field_year-1, L2 = field_year-2, L3 = field_year-3).
*   DO NOT use Stata L.var / xtset — PODES waves are unequally spaced and L.var
*   assigns missing for any gap ≠ 1. Instead: use frlink against annual MMI frame.
*
* MMI CSV is imported ONCE here (outside loop) and reused for all baselines.
* This avoids re-parsing the same large CSV 4 times and makes the flow explicit.
* ==============================================================================

* ── Pre-loop: import MMI CSV once and load into a persistent frame ──────────

local mmi_file "4. cleandata/mmi_annual_raster_only.csv"
local mmi_ok = 0                           // flag: 1 if MMI data available

capture confirm file "`mmi_file'"
if _rc != 0 {
    di as error "WARNING: `mmi_file' not found."
    di as error "Run 04a_mmi_spatial_join.py first. All lag variables will be missing."
}
else {
    preserve
        import delimited "`mmi_file'", clear varnames(1) stringcols(_all)
        capture rename d_mmi5 D_mmi5   // import delimited lowercases mixed-case headers
        capture rename d_mmi6 D_mmi6
        capture rename d_mmi7 D_mmi7
        destring mmi_mean n_events_with_mmi year, replace force
        capture destring D_mmi5 D_mmi6 D_mmi7, replace force

        * Generate D_mmi5/D_mmi7 from mmi_mean if absent in CSV
        capture confirm variable D_mmi5
        if _rc != 0 gen byte D_mmi5 = (mmi_mean >= 5.0) if !missing(mmi_mean)
        capture confirm variable D_mmi7
        if _rc != 0 gen byte D_mmi7 = (mmi_mean >= 7.0) if !missing(mmi_mean)

        * id_parent_2003: ensure string, zero-padded to 10 chars
        gen str10 id_p2003 = string(real(id_parent_2003), "%010.0f")
        replace id_parent_2003 = id_p2003
        drop id_p2003

        keep id_parent_2003 year mmi_mean D_mmi5 D_mmi6 D_mmi7 n_events_with_mmi

        di as text "Annual MMI CSV: " _N " village-year obs (loaded once for all baselines)"
        duplicates report id_parent_2003 year
        duplicates drop id_parent_2003 year, force

        save "3. temp/_mmi_annual_temp.dta", replace
    restore

    capture frame drop _mmi_annual
    frame create _mmi_annual
    frame _mmi_annual {
        use "3. temp/_mmi_annual_temp.dta", clear
    }

    local mmi_ok = 1
    di as text "MMI frame '_mmi_annual' ready."
}

* ── Pre-loop: import PGA CSV once (same pattern as MMI) ──────────────────────

local pga_file "4. cleandata/pga_annual_raster_only.csv"
local pga_ok = 0

capture confirm file "`pga_file'"
if _rc != 0 {
    di as error "WARNING: `pga_file' not found."
    di as error "Run 04a_pga_spatial_join.py first. PGA lag variables will be missing."
}
else {
    preserve
        import delimited "`pga_file'", clear varnames(1) stringcols(_all)
        capture rename d_pga_mmi6 D_pga_mmi6
        destring pga_mean pga_mmi_wald D_pga_mmi6 n_events_with_pga year, replace force

        gen str10 id_p2003 = string(real(id_parent_2003), "%010.0f")
        replace id_parent_2003 = id_p2003
        drop id_p2003

        keep id_parent_2003 year pga_mean pga_mmi_wald D_pga_mmi6 n_events_with_pga

        di as text "Annual PGA CSV: " _N " village-year obs (loaded once for all baselines)"
        duplicates drop id_parent_2003 year, force

        save "3. temp/_pga_annual_temp.dta", replace
    restore

    capture frame drop _pga_annual
    frame create _pga_annual
    frame _pga_annual {
        use "3. temp/_pga_annual_temp.dta", clear
    }

    local pga_ok = 1
    di as text "PGA frame '_pga_annual' ready."
}

* ── Coverage bounds for lag validity check ───────────────────────────────────
local WINDOW_MIN = 2000
local WINDOW_MAX = 2024

di as text _dup(60) "="

foreach base_year in `_baselines' {

    di as text _newline(2) _dup(60) "="
    di as text "BASELINE `base_year'"
    di as text _dup(60) "="

    * ------------------------------------------------------------------
    * B1. Load PODES panel
    * ------------------------------------------------------------------

    if `base_year' == 2003 {
        local panel_file "4. cleandata/podes_panel_harmonized.dta"
    }
    else {
        local panel_file "4. cleandata/podes_panel_b`base_year'_harmonized.dta"
    }

    capture confirm file "`panel_file'"
    if _rc != 0 {
        di as error "  ERROR: `panel_file' not found — skipping baseline `base_year'"
        continue
    }

    use "`panel_file'", clear
    local N0 = _N
    di as text "  Loaded: `panel_file'  (`N0' obs)"

    * ------------------------------------------------------------------
    * B2. Import annual MMI panel + construct L1/L2/L3 lags
    *
    * Python output: mmi_annual_raster_only.csv (one row per village × calendar year)
    * CSV columns:
    *   id_parent_2003    village ID (10-digit string)
    *   year              calendar year (2000–2024)
    *   mmi_mean          MAX MMI across events in that calendar year
    *   D_mmi6            =1 if mmi_mean >= 6.0 (MMI VI "Strong")
    *   n_events_with_mmi number of events where ShakeMap intersected village
    *
    * field_year = actual enumeration year (NOT PODES label year):
    *   PODES 2003 → field_year 2002  (enumerated August 2002)
    *   PODES 2005 → field_year 2005  (enumerated April–May 2005)
    *   PODES 2008+ → field_year = year_podes (enumerated May each year)
    *
    * CONFLICT WINDOW per wave (PODES question: "konflik setahun terakhir"):
    *   PODES 2003: conflict window = Aug 2001 – Aug 2002 (12 months before enumeration)
    *   PODES 2005: conflict window = Apr 2004 – May 2005
    *   PODES 2008: conflict window = May 2007 – May 2008
    *   PODES 2011+: conflict window = May (T-1) – May T
    *
    * Lags relative to field_year (calendar-year based approximation):
    *   L1_mmi_mean = mmi_mean[field_year - 1]  → short-term  (~1 yr before)
    *   L2_mmi_mean = mmi_mean[field_year - 2]  → medium-term (~2 yr before)
    *   L3_mmi_mean = mmi_mean[field_year - 3]  → long-term   (~3 yr before)
    *
    * NOTE on PODES 2003 window alignment:
    *   field_year = 2002 → L1 = MMI in 2001, L2 = MMI in 2000, L3 = MMI in 1999 (MISSING)
    *   Conflict window (Aug 2001–Aug 2002) overlaps with L1 (2001) and field_year (2002).
    *   Earthquakes in Jan–Jul 2002 (within conflict window) are in field_year, NOT in L1.
    *   Calendar-year aggregation is an approximation — imprecision documented in paper.
    *   L3 missing for PODES 2003 wave (lookup 1999 < WINDOW_MIN=2000): expected.
    *
    * Example — PODES 2024 (field May 2024, field_year=2024):
    *   L1 = max MMI in 2023, L2 = max MMI in 2022, L3 = max MMI in 2021
    *
    * Villages absent from CSV in a given year → no earthquake → MMI = 0.
    * ------------------------------------------------------------------

    * --- field_year: actual enumeration year ---
    * year_podes = 2002 for the PODES 2003 wave (enumerated August 2002).
    * All waves: year_podes = field_year. Fallback: derive if missing.
    capture confirm variable field_year
    if _rc != 0 {
        gen int field_year = year_podes
        la var field_year "Actual enumeration year (= year_podes for all waves)"
    }

    if `mmi_ok' == 0 {
        * MMI file not found — create all lag variables as missing placeholders
        di as error "  WARNING: MMI data unavailable — lag variables set to missing."
        foreach lag in 1 2 3 {
            gen double L`lag'_mmi_mean = .
            gen byte   L`lag'_D_mmi5   = .
            gen byte   L`lag'_D_mmi6   = .
            gen byte   L`lag'_D_mmi7   = .
            gen int    L`lag'_n_events = .
        }
    }
    else {
        * --- Three lags via frlink against pre-loaded _mmi_annual frame ---
        * Master: (id_parent_2003, _lookup_L#)  ↔  Frame: (id_parent_2003, year)
        *
        * CRITICAL — two reasons for unmatched frlink:
        *   (a) Lookup year WITHIN coverage (2000–2024) + no earthquake → fill MMI = 0
        *   (b) Lookup year OUTSIDE coverage (< 2000)   + data unknown  → leave MMI = .
        *       Only case (b) affected: PODES 2003, L3 → lookup year 1999
        foreach lag in 1 2 3 {
            gen int year = field_year - `lag'

            * Merge annual MMI: village × (field_year-lag) → L{lag} variables
            merge m:1 id_parent_2003 year using "3. temp/_mmi_annual_temp.dta", ///
                keep(1 3) keepusing(mmi_mean D_mmi5 D_mmi6 D_mmi7 n_events_with_mmi) nogen

            rename mmi_mean          L`lag'_mmi_mean
            rename D_mmi5            L`lag'_D_mmi5
            rename D_mmi6            L`lag'_D_mmi6
            rename D_mmi7            L`lag'_D_mmi7
            rename n_events_with_mmi L`lag'_n_events

            * Case (a): in coverage window, unmatched → no earthquake → MMI = 0
            replace L`lag'_mmi_mean = 0 if missing(L`lag'_mmi_mean) ///
                & year >= `WINDOW_MIN' & year <= `WINDOW_MAX'
            replace L`lag'_D_mmi5   = 0 if missing(L`lag'_D_mmi5) ///
                & year >= `WINDOW_MIN' & year <= `WINDOW_MAX'
            replace L`lag'_D_mmi6   = 0 if missing(L`lag'_D_mmi6) ///
                & year >= `WINDOW_MIN' & year <= `WINDOW_MAX'
            replace L`lag'_D_mmi7   = 0 if missing(L`lag'_D_mmi7) ///
                & year >= `WINDOW_MIN' & year <= `WINDOW_MAX'
            replace L`lag'_n_events = 0 if missing(L`lag'_n_events) ///
                & year >= `WINDOW_MIN' & year <= `WINDOW_MAX'

            * Case (b): outside coverage → remains missing
            quietly count if missing(L`lag'_mmi_mean) & !missing(field_year)
            if r(N) > 0 {
                di as text "  NOTE: L`lag'_mmi_mean=. for " r(N) ///
                    " obs (lookup year < 2000; correctly left missing)"
            }

            drop year
        }

        * --- Labels ---
        la var L1_mmi_mean "MMI lag 1: max MMI in (field_year-1) — short-term"
        la var L1_D_mmi5   "Dummy lag 1: =1 if MMI>=V in (field_year-1)"
        la var L1_D_mmi6   "Dummy lag 1: =1 if MMI>=VI in (field_year-1)"
        la var L1_D_mmi7   "Dummy lag 1: =1 if MMI>=VII in (field_year-1)"
        la var L1_n_events "N events with ShakeMap in (field_year-1)"
        la var L2_mmi_mean "MMI lag 2: max MMI in (field_year-2) — medium-term"
        la var L2_D_mmi5   "Dummy lag 2: =1 if MMI>=V in (field_year-2)"
        la var L2_D_mmi6   "Dummy lag 2: =1 if MMI>=VI in (field_year-2)"
        la var L2_D_mmi7   "Dummy lag 2: =1 if MMI>=VII in (field_year-2)"
        la var L2_n_events "N events with ShakeMap in (field_year-2)"
        la var L3_mmi_mean "MMI lag 3: max MMI in (field_year-3) — long-term (. if year<2000)"
        la var L3_D_mmi5   "Dummy lag 3: =1 if MMI>=V in (field_year-3) (. if year<2000)"
        la var L3_D_mmi6   "Dummy lag 3: =1 if MMI>=VI in (field_year-3) (. if year<2000)"
        la var L3_D_mmi7   "Dummy lag 3: =1 if MMI>=VII in (field_year-3) (. if year<2000)"
        la var L3_n_events "N events with ShakeMap in (field_year-3) (. if year<2000)"

        * --- Diagnostic: treatment share by wave ---
        di as text _newline "  L1_D_mmi6 by wave (1 = treated, 0 = no earthquake in field_year-1):"
        tab year_podes L1_D_mmi6, missing
    }

    * ------------------------------------------------------------------
    * B3c. Interval Exposure — Definition 1
    *
    * D_exposure_interval  : =1 if ANY year in (prev_wave, field_year-1] had MMI>=6
    * D_exposure_interval7 : =1 if ANY year in (prev_wave, field_year-1] had MMI>=7
    * window_length        : calendar years in the earthquake window
    * n_exposed_years      : years in window with D_mmi6=1
    * D_exposure_rate      : n_exposed_years / window_length (intensity measure)
    *
    * Window rule (from PODES 2024/2021 example):
    *   Year Y is "in window" iff prev_field_year < Y <= field_year - 1
    *   PODES 2024 (May-24) / PODES 2021 (Jun-21): window = {2022, 2023}
    *   This EXCLUDES the conflict recall year (field_year-1 to field_year),
    *   so earthquake window and conflict window do NOT overlap by construction.
    *
    *   Maximum inter-wave gap: 2011-2018 = 7 years → earthquake window up to 6 yrs
    *   expand(7) generates candidates t-1 ... t-7; keep filter trims correctly.
    * ------------------------------------------------------------------

    bysort id_parent_2003 (year_podes): gen int _prev_fy = year_podes[_n-1]

    capture confirm file "3. temp/_mmi_annual_temp.dta"
    if _rc == 0 {
        preserve
            keep id_parent_2003 year_podes _prev_fy
            keep if !missing(_prev_fy)      // first wave per village has no previous
            rename year_podes _wave_year

            * Generate one row per candidate earthquake year per village-wave
            expand 7
            bysort id_parent_2003 _wave_year: gen int _offset = _n
            gen int _eq_year = _wave_year - _offset     // t-1, t-2, ..., t-7

            * Retain only years strictly inside the earthquake window
            keep if _eq_year > _prev_fy & _eq_year <= _wave_year - 1
            rename _eq_year year

            merge m:1 id_parent_2003 year using "3. temp/_mmi_annual_temp.dta", ///
                keep(1 3) keepusing(D_mmi6 D_mmi7) nogen
            replace D_mmi6 = 0 if missing(D_mmi6)   // in coverage, no event → 0
            replace D_mmi7 = 0 if missing(D_mmi7)

            rename _wave_year year_podes
            collapse (max)   D_exposure_interval  = D_mmi6 ///
                             D_exposure_interval7 = D_mmi7 ///
                     (sum)   n_exposed_years      = D_mmi6 ///
                     (count) window_length        = year,  ///
                by(id_parent_2003 year_podes)
            gen double D_exposure_rate = n_exposed_years / window_length

            tempfile _interval_exposure
            save `_interval_exposure'
        restore

        merge m:1 id_parent_2003 year_podes using `_interval_exposure', ///
            keep(1 3) nogen

        * First wave has no previous wave → window does not exist → fill 0
        foreach v of varlist D_exposure_interval D_exposure_interval7 ///
                             n_exposed_years window_length D_exposure_rate {
            replace `v' = 0 if missing(`v')
        }

        la var D_exposure_interval  "Def1: =1 if any MMI>=6 in inter-wave earthquake window"
        la var D_exposure_interval7 "Def1: =1 if any MMI>=7 in inter-wave earthquake window"
        la var n_exposed_years      "Def1: count of window years with MMI>=6"
        la var window_length        "Def1: total calendar years in earthquake window"
        la var D_exposure_rate      "Def1: share of window years with MMI>=6"

        quietly sum D_exposure_interval
        di as text "  D_exposure_interval (all obs): mean=" %5.3f r(mean) ///
                   "  N=" r(N) " (in_sample restricted stats shown in B5)"
    }
    else {
        di as text "  WARNING [B3c]: _mmi_annual_temp.dta not found" ///
                   " — Def1 interval vars set to missing."
        gen byte   D_exposure_interval  = .
        gen byte   D_exposure_interval7 = .
        gen int    n_exposed_years      = .
        gen int    window_length        = .
        gen double D_exposure_rate      = .
    }

    drop _prev_fy

    drop field_year

    * ------------------------------------------------------------------
    * B3b. PGA lags (robustness: PGA converted to MMI via Wald et al. 1999)
    *
    * Mirrors MMI lag construction exactly:
    *   L1_pga_mean     : max PGA (%g) in (field_year-1)
    *   L1_pga_mmi_wald : Wald et al. (1999) MMI from L1_pga_mean
    *   L1_D_pga_mmi6   : =1 if L1_pga_mmi_wald >= 6.0
    * Same fill rule: in-coverage unmatched → 0; pre-2000 → missing
    * ------------------------------------------------------------------

    capture confirm variable field_year
    if _rc != 0 gen int field_year = year_podes

    if `pga_ok' == 0 {
        di as error "  WARNING: PGA data unavailable — PGA lag variables set to missing."
        foreach lag in 1 2 3 {
            gen double L`lag'_pga_mean     = .
            gen double L`lag'_pga_mmi_wald = .
            gen byte   L`lag'_D_pga_mmi6   = .
        }
    }
    else {
        foreach lag in 1 2 3 {
            gen int year = field_year - `lag'

            merge m:1 id_parent_2003 year using "3. temp/_pga_annual_temp.dta", ///
                keep(1 3) keepusing(pga_mean pga_mmi_wald D_pga_mmi6) nogen

            rename pga_mean      L`lag'_pga_mean
            rename pga_mmi_wald  L`lag'_pga_mmi_wald
            rename D_pga_mmi6    L`lag'_D_pga_mmi6

            * In coverage but no earthquake → PGA = 0, Wald conversion = missing
            replace L`lag'_pga_mean     = 0 if missing(L`lag'_pga_mean) ///
                & year >= `WINDOW_MIN' & year <= `WINDOW_MAX'
            replace L`lag'_pga_mmi_wald = . if L`lag'_pga_mean == 0
            replace L`lag'_D_pga_mmi6   = 0 if missing(L`lag'_D_pga_mmi6) ///
                & year >= `WINDOW_MIN' & year <= `WINDOW_MAX'

            quietly count if missing(L`lag'_pga_mean) & !missing(field_year)
            if r(N) > 0 {
                di as text "  NOTE: L`lag'_pga_mean=. for " r(N) ///
                    " obs (lookup year < 2000; correctly left missing)"
            }

            drop year
        }

        la var L1_pga_mean     "PGA lag 1: max PGA (%g) in (field_year-1)"
        la var L1_pga_mmi_wald "PGA-MMI lag 1: Wald(1999) from L1_pga_mean"
        la var L1_D_pga_mmi6   "PGA dummy lag 1: =1 if pga_mmi_wald>=VI in (field_year-1)"
        la var L2_pga_mean     "PGA lag 2: max PGA (%g) in (field_year-2)"
        la var L2_pga_mmi_wald "PGA-MMI lag 2: Wald(1999) from L2_pga_mean"
        la var L2_D_pga_mmi6   "PGA dummy lag 2: =1 if pga_mmi_wald>=VI in (field_year-2)"
        la var L3_pga_mean     "PGA lag 3: max PGA (%g) in (field_year-3)"
        la var L3_pga_mmi_wald "PGA-MMI lag 3: Wald(1999) from L3_pga_mean (. if year<2000)"
        la var L3_D_pga_mmi6   "PGA dummy lag 3: =1 if pga_mmi_wald>=VI (. if year<2000)"
    }

    drop field_year

    * ------------------------------------------------------------------
    * B4. KRB seismic hazard flag (sample restriction, GIS_PIPELINE B3)
    *
    * Source: 4. cleandata/krb_flag_b{year}.csv  (QGIS attribute table export)
    * Expected columns:
    *   id_b{year} OR id_parent_2003   — village ID
    *   krb_medium_high                — =1 if KRB Medium or High (PVMBG)
    *   KRB_LEVEL                      — raw level string (optional, for audit)
    *
    * If file absent: in_sample = missing; proceed — analyst flags in log.
    * Sample restriction is applied at regression step (06_analysis_main.do),
    * not by dropping obs here. Preserving full dataset enables robustness checks.
    * ------------------------------------------------------------------

    local krb_file "4. cleandata/krb_flag_b`base_year'.csv"
    capture confirm file "`krb_file'"

    if _rc != 0 {
        di as text _newline "  NOTE: `krb_file' not found."
        di as text "  in_sample = missing. Run QGIS Part B3 before final analysis."
        gen byte in_sample = .
    }
    else {
        preserve
            import delimited "`krb_file'", clear varnames(1)

            * Normalise ID column name
            capture rename id_b`base_year' id_parent_2003
            * (if column is already id_parent_2003 the rename silently errors — fine)

            * Accept: (a) pre-computed krb_medium_high binary, OR
            *         (b) krb_kelas_num numeric (from 04b_krb_spatial_join.py), OR
            *         (c) krb_kelas / KRB_LEVEL string
            * Threshold: kelas_num >= 3 (Menengah + Tinggi) per CLAUDE.md
            capture confirm variable krb_medium_high
            if _rc != 0 {
                * Option (b): numeric kelas from 04b_krb_spatial_join.py
                capture confirm variable krb_kelas_num
                if _rc == 0 {
                    gen byte krb_medium_high = (krb_kelas_num >= 3) ///
                        if !missing(krb_kelas_num)
                }
                else {
                    * Option (c): string level (QGIS export or legacy)
                    local str_var ""
                    capture confirm variable krb_kelas
                    if _rc == 0 local str_var "krb_kelas"
                    capture confirm variable KRB_LEVEL
                    if _rc == 0 local str_var "KRB_LEVEL"
                    if "`str_var'" == "" {
                        di as error "  ERROR: KRB CSV must contain one of: krb_medium_high, krb_kelas_num, krb_kelas, or KRB_LEVEL"
                        exit 1
                    }
                    * Indonesian: Menengah/Sedang = medium; Tinggi = high
                    gen byte krb_medium_high = ///
                        inlist(upper(`str_var'), ///
                            "MENENGAH", "MEDIUM", "SEDANG", ///
                            "TINGGI",   "HIGH",   "TINGGI SEKALI")
                }
            }

            capture destring krb_medium_high, replace force

            * Zero-pad id_parent_2003 to str10 (handles both string and numeric CSV imports)
            capture confirm string variable id_parent_2003
            if _rc != 0 {
                * Numeric (e.g. from krb_desa_raw.csv) → convert to zero-padded string
                tostring id_parent_2003, gen(_id_tmp) format(%010.0f)
                drop id_parent_2003
                rename _id_tmp id_parent_2003
            }
            else {
                * Already string — ensure zero-padded
                replace id_parent_2003 = string(real(id_parent_2003), "%010.0f") ///
                    if !missing(real(id_parent_2003))
            }

            keep id_parent_2003 krb_medium_high
            duplicates drop id_parent_2003, force

            save "3. temp/_krb_b`base_year'_temp.dta", replace
            di as text "  KRB file: " _N " unique villages loaded"
        restore

        merge m:1 id_parent_2003 using "3. temp/_krb_b`base_year'_temp.dta", ///
            keepusing(krb_medium_high) gen(_m_krb)

        di as text _newline "  KRB merge (_m_krb):"
        tab _m_krb

        * _m_krb == 2: KRB record not in panel → likely dissolved boundary mismatch
        count if _m_krb == 2
        if r(N) > 0 {
            di as error "  WARNING: " r(N) " KRB records unmatched to PODES panel"
        }
        drop if _m_krb == 2
        drop _m_krb

        gen byte in_sample = (krb_medium_high == 1)
        replace  in_sample = . if missing(krb_medium_high)
    }

    la var in_sample "=1 if village in KRB Medium or High seismic hazard zone (PVMBG 2010)"

    * ------------------------------------------------------------------
    * B5. Treatment distribution check
    * ------------------------------------------------------------------

    di as text _newline "  Treatment distribution — L1 (short-term, in_sample==1):"
    tab year_podes L1_D_mmi6  if in_sample == 1, missing
    di as text _newline "  MMI summary by lag (in_sample==1):"
    foreach lag in 1 2 3 {
        quietly sum L`lag'_mmi_mean if in_sample == 1, detail
        di as text "  L`lag'_mmi_mean: mean=" %5.2f r(mean) "  p50=" %5.2f r(p50) ///
            "  max=" %5.2f r(max) "  N=" r(N)
    }

    * Confirm panel is set correctly (village_code is sequential int from clean step)
    xtset village_code year_podes

    * --- Canonical primary-lag aliases (used in 06_analysis_main.do) ---
    * L_mmi_mean = L1_mmi_mean: one calendar-year lag = primary treatment
    * L_D_mmi6   = L1_D_mmi6:  dummy version of primary treatment
    * Distributed-lag robustness specs use L1_/L2_/L3_ directly.
    gen double L_mmi_mean = L1_mmi_mean
    gen byte   L_D_mmi6   = L1_D_mmi6
    la var L_mmi_mean "Primary treatment: max MMI in (field_year-1) [= L1_mmi_mean]"
    la var L_D_mmi6   "Primary treatment dummy: =1 if MMI>=VI in (field_year-1) [= L1_D_mmi6]"

    * --- PGA primary-lag aliases (robustness, Wald et al. 1999) ---
    cap gen double L_pga_mean     = L1_pga_mean
    cap gen double L_pga_mmi_wald = L1_pga_mmi_wald
    cap gen byte   L_D_pga_mmi6   = L1_D_pga_mmi6
    cap la var L_pga_mean     "PGA primary lag: max PGA (%g) in (field_year-1) [= L1_pga_mean]"
    cap la var L_pga_mmi_wald "PGA-MMI primary lag: Wald(1999) MMI [= L1_pga_mmi_wald]"
    cap la var L_D_pga_mmi6   "PGA dummy primary lag: =1 if pga_mmi_wald>=VI [= L1_D_pga_mmi6]"

    * ------------------------------------------------------------------
    * B6. Save final output
    * ------------------------------------------------------------------

    compress
    save "4. cleandata/podes_mmi_b`base_year'.dta", replace
    di as text _newline "  SAVED: 4. cleandata/podes_mmi_b`base_year'.dta"
    di as text "  Obs: " _N "  |  Variables: " c(k)
    di as text _dup(60) "="
}

* Drop persistent frames after loop completes
capture frame drop _mmi_annual
capture frame drop _pga_annual


* ==============================================================================
* PART C: Quality check summary (GIS_PIPELINE F3)
* ==============================================================================

di as text _newline(2) _dup(60) "="
di as text "PART C: Quality Check Summary"
di as text _dup(60) "="

foreach base_year in `_baselines' {

    local fname "4. cleandata/podes_mmi_b`base_year'.dta"
    capture confirm file "`fname'"
    if _rc != 0 {
        di as text "  Baseline `base_year': FILE NOT FOUND"
        continue
    }

    use "`fname'", clear

    quietly xtset village_code year_podes
    local n_obs = _N

    * N unique villages
    quietly bysort village_code: gen _tmp_v = (_n == 1)
    quietly count if _tmp_v == 1
    local n_vill = r(N)
    drop _tmp_v

    * In-sample obs
    quietly count if in_sample == 1
    local n_insample = r(N)

    * Treatment share by lag (in-sample, non-missing only)
    quietly sum L1_D_mmi6 if in_sample == 1 & !missing(L1_D_mmi6)
    local share_L1 = `r(mean)' * 100
    local n_L1     = r(N)
    quietly sum L2_D_mmi6 if in_sample == 1 & !missing(L2_D_mmi6)
    local share_L2 = `r(mean)' * 100
    quietly sum L3_D_mmi6 if in_sample == 1 & !missing(L3_D_mmi6)
    local share_L3 = `r(mean)' * 100
    local n_L3     = r(N)

    quietly sum L1_mmi_mean if in_sample == 1 & !missing(L1_mmi_mean)
    local mean_L1 = r(mean)

    * Count expected missing: L3 for PODES 2003 (lookup 1999, before coverage)
    quietly count if missing(L3_mmi_mean) & in_sample == 1
    local n_L3_miss = r(N)

    * PGA diagnostics
    quietly sum L1_pga_mmi_wald if in_sample == 1 & !missing(L1_pga_mmi_wald)
    local mean_pga_mmi = r(mean)
    local n_pga_L1 = r(N)
    quietly sum L1_D_pga_mmi6 if in_sample == 1 & !missing(L1_D_pga_mmi6)
    local share_pga = `r(mean)' * 100

    di as text ""
    di as text "  --- Baseline `base_year' ---"
    di as text "  N obs             : `n_obs'"
    di as text "  N villages        : `n_vill'"
    di as text "  In-sample obs     : `n_insample'"
    di as text "  ── MMI (primary treatment) ──"
    di as text "  L1_D_mmi6=1 share : " %5.1f `share_L1' "% (N=`n_L1'; short-term)"
    di as text "  L2_D_mmi6=1 share : " %5.1f `share_L2' "% (medium-term)"
    di as text "  L3_D_mmi6=1 share : " %5.1f `share_L3' "% (long-term)"
    di as text "  L3_mmi_mean=.     : `n_L3_miss' obs (expected: PODES 2003 wave only, lookup 1999)"
    di as text "  L1_mmi_mean mean  : " %5.2f `mean_L1' "  (in-sample, non-missing)"
    di as text "  ── PGA-MMI (Wald 1999 robustness) ──"
    di as text "  L1_D_pga_mmi6=1   : " %5.1f `share_pga' "% (N=`n_pga_L1')"
    di as text "  L1_pga_mmi_wald   : mean=" %5.2f `mean_pga_mmi' "  (in-sample, non-missing)"
    di as text ""
    tab year_podes L1_D_mmi6 if in_sample == 1
}

di as text _newline(2) _dup(60) "="
di as text "04_mmi_merge.do  END  $S_DATE  $S_TIME"
di as text _dup(60) "="

log close
