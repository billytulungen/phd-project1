********************************************************************************
* 04_mmi_merge_native.do
* Build podes_mmi_native_b{2005,2008,2011}.dta — same structure as existing
* podes_mmi_b*.dta but with KRB (in_sample) reassigned at native year
* village boundaries instead of the shared id_parent_2003 boundaries.
*
* Method:
*   1. From chain_crosswalk_to_2003.csv (year=YYYY): wave_id → id_parent_2003
*      where wave_id = native YYYY village code (ID2005/IDPODES/IDPODES11)
*   2. From krb_flag_native_bYYYY.csv: id_parent_YYYY → in_sample (native)
*   3. Merge on wave_id = id_parent_YYYY → triplets (id_parent_2003, native_code, in_sample)
*   4. Aggregate to id_parent_2003 (majority: mean in_sample >= 0.5)
*   5. Load existing podes_mmi_bYYYY.dta, replace in_sample
*   6. Save podes_mmi_native_bYYYY.dta
*
* Limitation: PODES characteristics remain at id_parent_2003 resolution.
*   Only in_sample (KRB assignment) uses native boundaries. This is appropriate
*   for the balance test comparison but does not represent a full native panel.
*
* Prerequisites: build_peta_native.py + 04b_krb_spatial_join_native.py must
*   have been run to produce krb_flag_native_b{2005,2008,2011}.csv.
*
* Output: 4. cleandata/podes_mmi_native_b{2005,2008,2011}.dta
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/04_mmi_merge_native.log", replace text

di _dup(70) "="
di "04_mmi_merge_native.do  $S_DATE  $S_TIME"
di "Native KRB assignment for baselines b2005, b2008, b2011"
di _dup(70) "="

* ── Baseline specs ─────────────────────────────────────────────────────────────
local bases  "b2005 b2008 b2011"
local yrs    "2005  2008  2011"
local keys   "id_parent_2005 id_parent_2008 id_parent_2011"

* ── Verify inputs exist ────────────────────────────────────────────────────────
foreach bdta in b2005 b2008 b2011 {
    confirm file "4. cleandata/podes_mmi_`bdta'.dta"
    confirm file "4. cleandata/krb_flag_native_`bdta'.csv"
}
confirm file "3. temp/chain_crosswalk_to_2003.csv"
di "  All input files confirmed."

* ══════════════════════════════════════════════════════════════════════════════
* LOOP: one iteration per native baseline
* ══════════════════════════════════════════════════════════════════════════════

forvalues k = 1/3 {

    local bdta : word `k' of `bases'
    local yr   : word `k' of `yrs'
    local nkey : word `k' of `keys'

    di ""
    di _dup(70) "="
    di "BASELINE `yr'  (`bdta' — native `yr' boundaries)"
    di _dup(70) "="

    * ── Step 1: Import chain crosswalk year=yr ──────────────────────────────
    di ""
    di "  Step 1: Build native_code → id_parent_2003 mapping (year=`yr')"
    import delimited "3. temp/chain_crosswalk_to_2003.csv", clear ///
        stringcols(_all) varnames(1)
    keep if year_podes == "`yr'"
    keep wave_id id_parent_2003
    * wave_id = native YYYY code (ID2005 for 2005, IDPODES for 2008, IDPODES11 for 2011)
    rename wave_id `nkey'
    duplicates drop `nkey', force   // keep one id_parent_2003 per native code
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
    * Columns: id_parent_YYYY, krb_kelas_num, krb_kelas, krb_area_frac,
    *          no_krb_cover, prov_kode, kab_kode, in_sample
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

    * ── Step 3: Merge → (id_parent_2003, in_sample_native) ─────────────────
    di ""
    di "  Step 3: Merge chain → native KRB"
    merge 1:1 `nkey' using `chain_`yr'', keep(1 3) nogen
    qui count
    di "  Merged triplets (native_code, id_parent_2003, in_sample): " r(N)

    * ── Step 4: Aggregate to id_parent_2003 (majority rule) ────────────────
    di ""
    di "  Step 4: Aggregate to id_parent_2003"
    * Majority: in_sample_native=1 if mean in_sample across native children >= 0.5
    bysort id_parent_2003: egen in_sample_mean = mean(in_sample)
    * Any covered = has at least one native child with KRB assignment
    bysort id_parent_2003: egen min_no_krb = min(no_krb_cover)
    gen in_sample_native = .
    replace in_sample_native = (in_sample_mean >= 0.5) if !mi(in_sample_mean)

    * Collapse to id_parent_2003 level (one row per parent)
    bysort id_parent_2003: keep if _n == 1
    keep id_parent_2003 in_sample_native min_no_krb

    qui count
    di "  Unique id_parent_2003 with native assignment: " r(N)
    qui count if in_sample_native == 1
    di "  in_sample_native==1 (KRB High, majority rule): " r(N)
    qui count if in_sample_native == 0
    di "  in_sample_native==0 (KRB Low, majority rule): " r(N)
    qui count if mi(in_sample_native)
    di "  in_sample_native missing: " r(N)

    tempfile native_insample_`yr'
    save `native_insample_`yr''

    * ── Step 5: Load existing panel, replace in_sample ──────────────────────
    di ""
    di "  Step 5: Load podes_mmi_`bdta'.dta and update in_sample"
    use "4. cleandata/podes_mmi_`bdta'.dta", clear
    di "  Obs in existing panel: " _N

    * Check existing in_sample distribution
    qui count if in_sample == 1
    di "  Existing in_sample==1: " r(N)
    qui count if in_sample == 0
    di "  Existing in_sample==0: " r(N)
    qui count if mi(in_sample)
    di "  Existing in_sample missing: " r(N)

    * Drop existing KRB variables (will replace)
    drop in_sample
    capture drop krb_medium_high

    * Merge native in_sample
    merge m:1 id_parent_2003 using `native_insample_`yr'', ///
        keep(1 3) keepusing(in_sample_native min_no_krb) nogen
    qui count if _merge == 2 if 0  // suppress - no _merge retained
    rename in_sample_native in_sample

    * Label
    label var in_sample ///
        "=1 KRB Medium/High at native `yr' boundaries (PVMBG 2010; majority rule)"
    label var min_no_krb ///
        "=0 if at least one native `yr' child covered by KRB polygon"

    * Verify final distribution
    di ""
    di "  Final in_sample distribution (native `yr' boundaries):"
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

    * Match rate: pct with non-missing in_sample at baseline wave
    qui count if year_podes == `yr'
    local n_base = r(N)
    qui count if year_podes == `yr' & !mi(in_sample)
    local n_match = r(N)
    local pct_match = string(`n_match' / `n_base' * 100, "%5.1f")
    di "  Match rate at year=`yr': `n_match' / `n_base' (`pct_match'%)"

    * ── Step 6: Save ────────────────────────────────────────────────────────
    save "4. cleandata/podes_mmi_native_`bdta'.dta", replace
    di "  Saved: 4. cleandata/podes_mmi_native_`bdta'.dta"
}

di ""
di _dup(70) "="
di "SELESAI  $S_DATE  $S_TIME"
di "Output files:"
foreach bdta in b2005 b2008 b2011 {
    di "  4. cleandata/podes_mmi_native_`bdta'.dta"
}
di _dup(70) "="
log close
