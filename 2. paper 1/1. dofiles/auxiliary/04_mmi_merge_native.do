********************************************************************************
* WARNING: stale merge path (flagged in the 2026-07-25 full-reproduction run).
* This file produces N=436,198 via an older method that aggregates native
* children back up to id_parent_2003. It is not the live clean-data path.
* The live canonical clean data (podes_mmi_native_b2005.dta, N=432,782) is built
* by the p2005 chain:
*     12a_collapse_podes_p2005 -> 12b_merge_mmi_p2005 -> M1_dropin_2005_inputs.do
* This file is called only by 07b_merge_nb2005.do, which is skip-guarded (runs
* this only when the output is absent). Verified 2026-07-25 by a fresh from-raw
* re-run: the 12a->12b->M1 chain reproduces N=432,782 byte-identical, while this
* path reproduces the stale N=436,198. Do not rely on this path's output.
********************************************************************************
* 04_mmi_merge_native.do
* Build podes_mmi_native_b{2005,2008,2011}.dta, same structure as existing
* podes_mmi_b*.dta but with:
*   (a) in_sample reassigned using native YYYY village boundaries
*   (b) L1/L2/L3 MMI lags recomputed at native YYYY village boundaries,
*       then aggregated back to id_parent_2003 (mean across native children)
*
* Method:
*   1. From chain_crosswalk_to_2003.csv (year=YYYY): wave_id -> id_parent_2003
*      where wave_id = native YYYY village code (ID2005/IDPODES/IDPODES11)
*   2. From krb_flag_native_bYYYY.csv: id_parent_YYYY -> in_sample (native)
*   3. Merge on wave_id = id_parent_YYYY -> triplets (id_parent_2003, in_sample)
*   4. Aggregate KRB to id_parent_2003 (majority: mean in_sample >= 0.5)
*   4b. From mmi_annual_raster_native_bYYYY.csv: aggregate native MMI to
*       id_parent_2003 level (mean mmi_mean, max D_mmi6 across native children)
*   5. Load existing podes_mmi_bYYYY.dta:
*       - Replace in_sample with native version
*       - Replace L1/L2/L3 MMI lags with native-boundary version
*       - Recreate L_mmi_mean, L_D_mmi6 primary aliases
*   6. Save podes_mmi_native_bYYYY.dta
*
* Native MMI aggregation rule:
*   mmi_mean (annual) per native id_parent_YYYY = max across events that year
*   mmi_mean at id_parent_2003 = mean across native children's annual max MMI
*   D_mmi6 at id_parent_2003 = max across native children (=1 if any child had MMI>=6)
*   This is consistent with the mean-then-max rule but uses native polygons for the
*   within-event mean (centroid sampling in 04a_mmi_spatial_join_native.py).
*
* Limitation: PODES characteristics (pop, n_hh, etc.) remain at id_parent_2003
*   resolution. Only in_sample and MMI lags use native boundaries.
*
* Prerequisites:
*   build_peta_native.py + 04b_krb_spatial_join_native.py +
*   04a_mmi_spatial_join_native.py must have been run.
*
* Output: 4. cleandata/podes_mmi_native_b{2005,2008,2011}.dta
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
* Project root: use the PROJECT_ROOT environment variable if set, otherwise the
* author's path. Added 2026-08-25 so replicators need not edit hundreds of
* files. NB: Stata reads environment variables with `: environment NAME`;
* "$PROJECT_ROOT" would be a Stata global macro, not the environment variable.
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
* Optional arg: req_baseline (nb2005 / nb2008 / nb2011)
* If supplied, process only that single baseline.
* Omit for full run (all 3 native baselines, backward-compatible).
args req_baseline

* Fable audit fix (2026-07-21): this file used to log to one shared filename
* regardless of which baseline was requested. Because it is invoked once per
* baseline by separate wrapper do-files (e.g. 07b_merge_nb2005.do passes
* req_baseline="nb2005"), each single-baseline invocation silently overwrote
* the previous baseline's log, so only the last-run baseline ever kept an
* audit trail. Suffix the log filename by the requested baseline (or "_all"
* when run without an argument) so every vintage keeps its own log.
local _logsuffix = cond("`req_baseline'" != "", "_`req_baseline'", "_all")
log using "2. log/04_mmi_merge_native`_logsuffix'.log", replace text

di _dup(70) "="
di "04_mmi_merge_native.do  $S_DATE  $S_TIME"
di "Native KRB + MMI for baselines b2005, b2008, b2011"
di _dup(70) "="

* ── Baseline specs ─────────────────────────────────────────────────────────────
if "`req_baseline'" != "" {
    local _req_yr = subinstr("`req_baseline'", "nb", "", 1)
    local bases  "b`_req_yr'"
    local yrs    "`_req_yr'"
    local keys   "id_parent_`_req_yr'"
    di "  Restricted to: `req_baseline' (year=`_req_yr')"
}
else {
    local bases  "b2005 b2008 b2011"
    local yrs    "2005  2008  2011"
    local keys   "id_parent_2005 id_parent_2008 id_parent_2011"
}

* ── Verify inputs exist (only for requested baseline(s)) ──────────────────────
foreach bdta of local bases {
    confirm file "4. cleandata/podes_mmi_`bdta'.dta"
    confirm file "4. cleandata/krb_flag_native_`bdta'.csv"
    confirm file "4. cleandata/mmi_annual_raster_native_`bdta'.csv"
}
confirm file "3. temp/chain_crosswalk_to_2003.csv"
di "  All input files confirmed."

local WINDOW_MIN = 2000
local WINDOW_MAX = 2024

* ══════════════════════════════════════════════════════════════════════════════
* LOOP: one iteration per native baseline
* ══════════════════════════════════════════════════════════════════════════════

local n_bases : word count `bases'
forvalues k = 1/`n_bases' {

    local bdta : word `k' of `bases'
    local yr   : word `k' of `yrs'
    local nkey : word `k' of `keys'

    di ""
    di _dup(70) "="
    di "BASELINE `yr'  (`bdta', native `yr' boundaries)"
    di _dup(70) "="

    * ── Step 1: Import chain crosswalk year=yr ──────────────────────────────
    di ""
    di "  Step 1: Build native_code -> id_parent_2003 mapping (year=`yr')"
    import delimited "3. temp/chain_crosswalk_to_2003.csv", clear ///
        stringcols(_all) varnames(1)
    keep if year_podes == "`yr'"
    keep wave_id id_parent_2003
    rename wave_id `nkey'
    duplicates drop `nkey', force
    qui count
    di "  Chain entries year=`yr': " r(N)
    qui duplicates report id_parent_2003
    di "  Unique id_parent_2003: " r(unique_value)
    tempfile chain_`yr'
    save `chain_`yr''

    * ── Step 2: Import native KRB flags ─────────────────────────────────────
    di ""
    di "  Step 2: Import krb_flag_native_`bdta'.csv"
    import delimited "4. cleandata/krb_flag_native_`bdta'.csv", clear ///
        stringcols(1 2 3) varnames(1)
    destring krb_kelas_num krb_area_frac no_krb_cover in_sample, replace force
    keep `nkey' in_sample no_krb_cover
    duplicates drop `nkey', force
    qui count
    di "  Native KRB entries: " r(N)
    qui count if in_sample == 1
    di "  in_sample==1 (native): " r(N)
    qui count if in_sample == 0
    di "  in_sample==0 (native): " r(N)
    qui count if mi(in_sample)
    di "  in_sample missing: " r(N)

    * ── Step 3: Merge -> (id_parent_2003, in_sample_native) ─────────────────
    di ""
    di "  Step 3: Merge chain -> native KRB"
    merge 1:1 `nkey' using `chain_`yr'', keep(1 3) nogen
    qui count
    di "  Merged triplets (native_code, id_parent_2003, in_sample): " r(N)

    * ── Step 4: Aggregate KRB to id_parent_2003 (majority rule) ────────────
    di ""
    di "  Step 4: Aggregate KRB to id_parent_2003"
    bysort id_parent_2003: egen in_sample_mean = mean(in_sample)
    bysort id_parent_2003: egen min_no_krb = min(no_krb_cover)
    gen in_sample_native = .
    replace in_sample_native = (in_sample_mean >= 0.5) if !mi(in_sample_mean)
    bysort id_parent_2003: keep if _n == 1
    keep id_parent_2003 in_sample_native min_no_krb

    qui count
    di "  Unique id_parent_2003 with native KRB: " r(N)
    qui count if in_sample_native == 1
    di "  in_sample_native==1: " r(N)
    qui count if in_sample_native == 0
    di "  in_sample_native==0: " r(N)
    qui count if mi(in_sample_native)
    di "  in_sample_native missing: " r(N)

    tempfile native_insample_`yr'
    save `native_insample_`yr''

    * ── Step 4b: Build native MMI -> id_parent_2003 annual panel ────────────
    di ""
    di "  Step 4b: Import mmi_annual_raster_native_`bdta'.csv -> aggregate to id_parent_2003"
    import delimited "4. cleandata/mmi_annual_raster_native_`bdta'.csv", clear ///
        stringcols(1) varnames(1)
    capture rename d_mmi5 D_mmi5
    capture rename d_mmi6 D_mmi6
    capture rename d_mmi7 D_mmi7
    destring year mmi_mean D_mmi5 D_mmi6 D_mmi7 n_events_with_mmi, replace force

    * Zero-pad the key string
    gen str10 `nkey'_pad = string(real(`nkey'), "%010.0f")
    replace `nkey' = `nkey'_pad if !mi(real(`nkey'))
    drop `nkey'_pad

    qui count
    di "  Native MMI rows loaded: " r(N)
    qui duplicates report `nkey' year
    duplicates drop `nkey' year, force

    * Merge with chain crosswalk to get id_parent_2003
    merge m:1 `nkey' using `chain_`yr'', keep(1 3) nogen
    qui count if !mi(id_parent_2003)
    di "  Matched to id_parent_2003: " r(N)

    * Aggregate to id_parent_2003 x year
    * mmi_mean: mean across native children (unweighted; ShakeMap is smooth)
    * D_mmi6  : max  across native children (treated if any child had MMI>=6)
    * n_events: max  across native children
    collapse (mean) mmi_mean_native = mmi_mean ///
             (max)  D_mmi5_native   = D_mmi5 ///
             (max)  D_mmi6_native   = D_mmi6 ///
             (max)  D_mmi7_native   = D_mmi7 ///
             (max)  n_events_native  = n_events_with_mmi, ///
        by(id_parent_2003 year)

    qui count
    di "  id_parent_2003-year rows (native MMI panel): " r(N)
    qui count if D_mmi6_native == 1
    di "  Rows with D_mmi6_native==1: " r(N)

    tempfile native_mmi_`yr'
    save `native_mmi_`yr''

    * ── Step 5: Load existing panel, replace in_sample + MMI lags ───────────
    di ""
    di "  Step 5: Load podes_mmi_`bdta'.dta and replace in_sample + MMI lags"
    use "4. cleandata/podes_mmi_`bdta'.dta", clear
    di "  Obs in existing panel: " _N

    * Check existing in_sample distribution
    qui count if in_sample == 1
    di "  Existing in_sample==1: " r(N)
    qui count if in_sample == 0
    di "  Existing in_sample==0: " r(N)

    * Drop KRB variables (will replace)
    drop in_sample
    capture drop krb_medium_high
    capture drop min_no_krb

    * Drop existing MMI lag variables (will reconstruct from native boundaries)
    capture drop L1_mmi_mean
    capture drop L2_mmi_mean
    capture drop L3_mmi_mean
    capture drop L1_D_mmi5
    capture drop L2_D_mmi5
    capture drop L3_D_mmi5
    capture drop L1_D_mmi6
    capture drop L2_D_mmi6
    capture drop L3_D_mmi6
    capture drop L1_D_mmi7
    capture drop L2_D_mmi7
    capture drop L3_D_mmi7
    capture drop L1_n_events
    capture drop L2_n_events
    capture drop L3_n_events
    capture drop L_mmi_mean
    capture drop L_D_mmi6

    * ── Merge native in_sample ──────────────────────────────────────────────
    merge m:1 id_parent_2003 using `native_insample_`yr'', ///
        keep(1 3) keepusing(in_sample_native min_no_krb) nogen
    rename in_sample_native in_sample

    label var in_sample ///
        "=1 KRB Medium/High at native `yr' boundaries (PVMBG 2010; majority rule)"
    label var min_no_krb ///
        "=0 if at least one native `yr' child covered by KRB polygon"

    * ── Reconstruct native MMI lags ─────────────────────────────────────────
    di ""
    di "  Reconstructing native MMI lags (L1/L2/L3) from native `yr' boundaries"

    capture confirm variable field_year
    if _rc != 0 {
        gen int field_year = year_podes
        label var field_year "Actual enumeration year (= year_podes for all waves)"
    }

    foreach lag in 1 2 3 {
        gen int _lyr = field_year - `lag'
        rename _lyr year

        merge m:1 id_parent_2003 year using `native_mmi_`yr'', ///
            keep(1 3) keepusing(mmi_mean_native D_mmi5_native D_mmi6_native D_mmi7_native n_events_native) nogen

        rename mmi_mean_native  L`lag'_mmi_mean
        rename D_mmi5_native    L`lag'_D_mmi5
        rename D_mmi6_native    L`lag'_D_mmi6
        rename D_mmi7_native    L`lag'_D_mmi7
        rename n_events_native  L`lag'_n_events

        * In coverage but no earthquake -> MMI = 0 (no shaking)
        replace L`lag'_mmi_mean = 0 if mi(L`lag'_mmi_mean) ///
            & year >= `WINDOW_MIN' & year <= `WINDOW_MAX'
        replace L`lag'_D_mmi5   = 0 if mi(L`lag'_D_mmi5) ///
            & year >= `WINDOW_MIN' & year <= `WINDOW_MAX'
        replace L`lag'_D_mmi6   = 0 if mi(L`lag'_D_mmi6) ///
            & year >= `WINDOW_MIN' & year <= `WINDOW_MAX'
        replace L`lag'_D_mmi7   = 0 if mi(L`lag'_D_mmi7) ///
            & year >= `WINDOW_MIN' & year <= `WINDOW_MAX'
        replace L`lag'_n_events = 0 if mi(L`lag'_n_events) ///
            & year >= `WINDOW_MIN' & year <= `WINDOW_MAX'

        * Pre-2000: correctly left missing (coverage starts 2000)
        qui count if mi(L`lag'_mmi_mean) & !mi(field_year)
        if r(N) > 0 {
            di "  NOTE: L`lag'_mmi_mean=. for " r(N) ///
                " obs (lookup year < `WINDOW_MIN'; correctly left missing)"
        }

        drop year
    }

    * ── B3c: Interval exposure, Definition 1 (native boundaries) ─────────────
    * Window rule: year Y in window iff prev_field_year < Y <= field_year - 1
    * Maximum gap 2011-2018 = 7 yrs; expand(7) + keep filter trims correctly.
    * Uses native_mmi_`yr' tempfile (id_parent_2003 x year with D_mmi6_native).

    bysort id_parent_2003 (year_podes): gen int _prev_fy = year_podes[_n-1]

    preserve
        keep id_parent_2003 year_podes _prev_fy
        keep if !missing(_prev_fy)
        rename year_podes _wave_year

        expand 7
        bysort id_parent_2003 _wave_year: gen int _offset = _n
        gen int _eq_year = _wave_year - _offset

        keep if _eq_year > _prev_fy & _eq_year <= _wave_year - 1
        rename _eq_year year

        merge m:1 id_parent_2003 year using `native_mmi_`yr'', ///
            keep(1 3) keepusing(D_mmi6_native D_mmi7_native) nogen
        replace D_mmi6_native = 0 if missing(D_mmi6_native)
        replace D_mmi7_native = 0 if missing(D_mmi7_native)

        rename _wave_year year_podes
        collapse (max)   D_exposure_interval  = D_mmi6_native ///
                         D_exposure_interval7 = D_mmi7_native ///
                 (sum)   n_exposed_years      = D_mmi6_native ///
                 (count) window_length        = year,         ///
            by(id_parent_2003 year_podes)
        gen double D_exposure_rate = n_exposed_years / window_length

        tempfile _interval_exposure_native
        save `_interval_exposure_native'
    restore

    merge m:1 id_parent_2003 year_podes using `_interval_exposure_native', ///
        keep(1 3) nogen

    foreach v of varlist D_exposure_interval D_exposure_interval7 ///
                         n_exposed_years window_length D_exposure_rate {
        replace `v' = 0 if missing(`v')
    }

    label var D_exposure_interval  "Def1: =1 if any MMI>=6 in inter-wave window (native `yr' bdry)"
    label var D_exposure_interval7 "Def1: =1 if any MMI>=7 in inter-wave window (native `yr' bdry)"
    label var n_exposed_years      "Def1: count of window years with MMI>=6 (native `yr' bdry)"
    label var window_length        "Def1: total calendar years in earthquake window"
    label var D_exposure_rate      "Def1: share of window years with MMI>=6 (native `yr' bdry)"

    drop _prev_fy

    drop field_year

    * Primary aliases (used in 06_analysis_main.do)
    gen double L_mmi_mean = L1_mmi_mean
    gen byte   L_D_mmi6   = L1_D_mmi6

    label var L1_mmi_mean "MMI lag 1 (native `yr' bdry): max in (field_year-1)"
    label var L1_D_mmi5   "Dummy lag 1 (native `yr' bdry): =1 if MMI>=V in (field_year-1)"
    label var L1_D_mmi6   "Dummy lag 1 (native `yr' bdry): =1 if MMI>=VI in (field_year-1)"
    label var L1_D_mmi7   "Dummy lag 1 (native `yr' bdry): =1 if MMI>=VII in (field_year-1)"
    label var L1_n_events "N events with ShakeMap in (field_year-1)"
    label var L2_mmi_mean "MMI lag 2 (native `yr' bdry): max in (field_year-2)"
    label var L2_D_mmi5   "Dummy lag 2 (native `yr' bdry): =1 if MMI>=V in (field_year-2)"
    label var L2_D_mmi6   "Dummy lag 2 (native `yr' bdry): =1 if MMI>=VI in (field_year-2)"
    label var L2_D_mmi7   "Dummy lag 2 (native `yr' bdry): =1 if MMI>=VII in (field_year-2)"
    label var L2_n_events "N events with ShakeMap in (field_year-2)"
    label var L3_mmi_mean "MMI lag 3 (native `yr' bdry): max in (field_year-3) (. if pre-2000)"
    label var L3_D_mmi5   "Dummy lag 3 (native `yr' bdry): =1 if MMI>=V (. if pre-2000)"
    label var L3_D_mmi6   "Dummy lag 3 (native `yr' bdry): =1 if MMI>=VI (. if pre-2000)"
    label var L3_D_mmi7   "Dummy lag 3 (native `yr' bdry): =1 if MMI>=VII (. if pre-2000)"
    label var L3_n_events "N events with ShakeMap in (field_year-3) (. if pre-2000)"
    label var L_mmi_mean  "Primary: max MMI in (field_year-1) at native `yr' bdry [=L1]"
    label var L_D_mmi6    "Primary dummy: =1 if MMI>=VI in (field_year-1) at native `yr' bdry [=L1]"

    * ── Verify final distribution ─────────────────────────────────────────────
    di ""
    di "  Final in_sample (native `yr' boundaries):"
    qui count if in_sample == 1
    local n_krb = r(N)
    qui count if in_sample == 0
    local n_nonkrb = r(N)
    qui count if mi(in_sample)
    local n_miss = r(N)
    di "  in_sample==1: `n_krb'"
    di "  in_sample==0: `n_nonkrb'"
    di "  missing     : `n_miss'"
    di "  Total obs   : " _N

    di ""
    di "  L1_mmi_mean distribution (in_sample==1):"
    qui sum L1_mmi_mean if in_sample == 1, detail
    di "  mean=" %5.2f r(mean) "  p50=" %5.2f r(p50) "  max=" %5.2f r(max) "  N=" r(N)

    qui count if L1_D_mmi6 == 1 & in_sample == 1
    local n_treated = r(N)
    qui count if in_sample == 1 & !mi(L1_D_mmi6)
    local n_insamp = r(N)
    di "  L1_D_mmi6==1 share: " %5.1f (`n_treated'/`n_insamp'*100) "% (N treated=`n_treated')"

    di ""
    di "  Match rate for native `yr' in_sample at baseline wave:"
    qui count if year_podes == `yr'
    local n_base = r(N)
    qui count if year_podes == `yr' & !mi(in_sample)
    local n_match = r(N)
    local pct_match = string(`n_match' / `n_base' * 100, "%5.1f")
    di "  `n_match' / `n_base' (`pct_match'%)"

    * ── Step 6: Save ────────────────────────────────────────────────────────
    compress
    save "4. cleandata/podes_mmi_native_`bdta'.dta", replace
    di "  Saved: 4. cleandata/podes_mmi_native_`bdta'.dta  (N=" _N "  k=" c(k) ")"
}

di ""
di _dup(70) "="
di "DONE  $S_DATE  $S_TIME"
di "Output files:"
foreach bdta of local bases {
    di "  4. cleandata/podes_mmi_native_`bdta'.dta"
}
di _dup(70) "="
log close
