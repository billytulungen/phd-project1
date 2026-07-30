********************************************************************************
* check_coverage_by_base.do
* Match rate per wave dan balanced panel rate dengan berbagai baseline tahun
* Baseline 2003, 2005, 2008, 2011 — menggunakan chain_crosswalk_to_2003.csv
********************************************************************************
version 19
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/check_coverage_by_base.log", replace text

di _dup(70) "="
di "COVERAGE BY BASELINE YEAR"
di _dup(70) "="

* ---------------------------------------------------------------------------
* 1. Load crosswalk & build balanced-parent flag
* ---------------------------------------------------------------------------
import delimited "3. temp/chain_crosswalk_to_2003.csv", clear varnames(1) ///
    stringcols(1 2 4)
destring year_podes, replace force
di "Total crosswalk rows: " _N

* Mark which id_parent_2003 are balanced (present in all 8 waves)
foreach yr in 2003 2005 2008 2011 2014 2018 2021 2024 {
    gen byte has_`yr' = (year_podes == `yr')
}
collapse (max) has_2003 has_2005 has_2008 has_2011 ///
               has_2014 has_2018 has_2021 has_2024, by(id_parent_2003)
gen byte balanced = (has_2003 + has_2005 + has_2008 + has_2011 + ///
                     has_2014 + has_2018 + has_2021 + has_2024) == 8
tempfile parent_balanced
save `parent_balanced'

di "Unique id_parent_2003: " _N
qui count if balanced == 1
di "Balanced parents (all 8 waves): " r(N)

* ---------------------------------------------------------------------------
* 2. Load crosswalk rows again — merge with balanced flag
* ---------------------------------------------------------------------------
import delimited "3. temp/chain_crosswalk_to_2003.csv", clear varnames(1) ///
    stringcols(1 2 4)
destring year_podes, replace force
merge m:1 id_parent_2003 using `parent_balanced', ///
    keepusing(balanced has_2003 has_2005 has_2008 has_2011 ///
              has_2014 has_2018 has_2021 has_2024) keep(1 3) nogen

* ---------------------------------------------------------------------------
* 3. Per-wave: how many wave_ids in crosswalk, and how many in balanced parent?
* ---------------------------------------------------------------------------
di _newline _dup(70) "-"
di "=== WAVE-LEVEL MATCH & BALANCE COVERAGE ==="
di _dup(70) "-"
di "Wave  | N_crosswalk | N_balanced_parent | % in balanced parent"

foreach yr in 2003 2005 2008 2011 2014 2018 2021 2024 {
    qui count if year_podes == `yr'
    local n_cw = r(N)
    qui count if year_podes == `yr' & balanced == 1
    local n_bal = r(N)
    local pct = `n_bal' / `n_cw' * 100
    di "  `yr' | " `n_cw' " | " `n_bal' " | " %5.1f `pct' "%"
}

* ---------------------------------------------------------------------------
* 4. Raw PODES universe vs crosswalk coverage — for each base year
* ---------------------------------------------------------------------------
di _newline _dup(70) "-"
di "=== RAW PODES UNIVERSE vs CROSSWALK COVERAGE ==="
di _dup(70) "-"

local PDS "00. rawdata/PODES"

foreach yr in 2003 2005 2008 2011 {
    * Load raw PODES IDs
    if `yr' == 2003 {
        import delimited "`PDS'/PODES 2003/podes2003_iddesa_gab.csv", ///
            clear varnames(1) stringcols(_all)
        cap rename iddesa_gab wave_id
    }
    else {
        import delimited "`PDS'/PODES `yr'/podes`yr'_iddesa_gab.csv", ///
            clear varnames(1) stringcols(_all)
        cap rename iddesa_gab wave_id
    }
    cap tostring wave_id, replace force
    replace wave_id = string(real(wave_id), "%010.0f") ///
        if !mi(real(wave_id)) & strlen(wave_id) < 10
    keep if strlen(wave_id)==10 & substr(wave_id,8,3)!="000"
    keep if !mi(wave_id) & wave_id!=""
    bysort wave_id: keep if _n==1
    local n_raw = _N
    gen int year_podes = `yr'
    tempfile raw_`yr'
    save `raw_`yr''

    * Match to crosswalk
    import delimited "3. temp/chain_crosswalk_to_2003.csv", clear varnames(1) ///
        stringcols(1 2 4)
    destring year_podes, replace force
    keep if year_podes == `yr'
    merge m:1 id_parent_2003 using `parent_balanced', ///
        keepusing(balanced) keep(1 3) nogen
    * Merge raw to crosswalk
    rename wave_id xw_wave_id
    gen str10 wave_id = xw_wave_id
    * Check how many raw_yr IDs are in crosswalk for that year
    merge 1:1 wave_id using `raw_`yr'', gen(_m)
    qui count if _m == 3
    local n_matched = r(N)        // in crosswalk
    qui count if _m == 3 & balanced == 1
    local n_bal_matched = r(N)    // in crosswalk AND balanced parent
    local pct_match = `n_matched' / `n_raw' * 100
    local pct_bal   = `n_bal_matched' / `n_raw' * 100
    di _newline "Baseline PODES `yr':"
    di "  N raw villages (podes`yr'_iddesa_gab): " `n_raw'
    di "  N matched in crosswalk (year=`yr'):    " `n_matched' ///
        " (" %5.1f `pct_match' "% of raw)"
    di "  N in balanced parent (all 8 waves):   " `n_bal_matched' ///
        " (" %5.1f `pct_bal' "% of raw)"
}

di _newline _dup(70) "="
di "SELESAI"
di _dup(70) "="
log close
