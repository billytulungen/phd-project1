********************************************************************************
* check_crosswalk_matchrate.do
* Diagnose per-wave match rate of chain_crosswalk_to_2003.csv
* Output: none (log only)
********************************************************************************
version 19
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/check_crosswalk_matchrate.log", replace text

local PDS "00. rawdata/PODES"

di _dup(70) "="
di "CROSSWALK MATCH RATE — chain_crosswalk_to_2003.csv"
di _dup(70) "="

* Load crosswalk
import delimited "3. temp/chain_crosswalk_to_2003.csv", clear varnames(1) ///
    stringcols(1 2 4)
rename wave_id id_raw_str
destring year_podes, replace force
di "Total crosswalk entries: " _N
tab year_podes

di _newline "Match method distribution:"
tab match_method

* Save as tempfile for wave-level merge
tempfile cw_all
save `cw_all'

di _newline _dup(70) "-"
di "PER-WAVE MATCH RATE"
di _dup(70) "-"
di ""

* PODES 2003 uses year_podes = 2003 in crosswalk (BPS label; corrected to 2002 post-collapse)
* But iddesa_gab CSV maps to year_podes = 2003 in the crosswalk
local yr_xw_list  "2003 2005 2008 2011 2014 2018 2021 2024"
local yr_pds_list "2003 2005 2008 2011 2014 2018 2021 2024"

local total_raw  = 0
local total_xw   = 0

foreach yr of local yr_xw_list {

    * Load iddesa_gab for this wave
    local pds_file "`PDS'/PODES `yr'/podes`yr'_iddesa_gab.csv"
    capture confirm file "`pds_file'"
    if _rc {
        di "  Wave `yr': iddesa_gab CSV not found — skipping"
        continue
    }

    import delimited "`pds_file'", clear varnames(1) stringcols(_all)

    * Standardize ID column name
    cap rename iddesa_gab wave_id
    capture confirm variable wave_id
    if _rc {
        ds
        foreach v of varlist * {
            local vl = lower("`v'")
            if strpos("`vl'", "iddesa") | strpos("`vl'", "id_desa") {
                rename `v' wave_id
                continue, break
            }
        }
    }

    * Pad to 10-digit string
    cap tostring wave_id, replace force
    replace wave_id = string(real(wave_id), "%010.0f") ///
        if !mi(real(wave_id)) & strlen(wave_id) < 10
    keep if strlen(wave_id) == 10 & substr(wave_id, 8, 3) != "000"
    keep if !mi(wave_id) & wave_id != ""
    bysort wave_id: keep if _n == 1

    qui count
    local n_raw = r(N)
    local total_raw = `total_raw' + `n_raw'

    * Merge with crosswalk
    gen int year_podes = `yr'
    rename wave_id id_raw_str
    merge m:1 id_raw_str year_podes using `cw_all', ///
        keepusing(id_parent_2003 match_method) keep(1 3) nogen

    qui count if !mi(id_parent_2003)
    local n_matched = r(N)
    qui count if mi(id_parent_2003)
    local n_unmatched = r(N)
    local pct_match  = `n_matched'  / `n_raw' * 100
    local pct_unmatch = `n_unmatched' / `n_raw' * 100
    local total_xw = `total_xw' + `n_matched'

    di "Wave `yr':"
    di "  Total villages  : " `n_raw'
    di "  Matched         : " `n_matched' " (" %5.1f `pct_match' "%)"
    di "  Unmatched       : " `n_unmatched' " (" %5.1f `pct_unmatch' "%)"

    * Match method breakdown for this wave
    preserve
        keep if !mi(id_parent_2003)
        tab match_method
    restore
    di ""
}

di _dup(70) "="
local total_pct = `total_xw' / `total_raw' * 100
di "OVERALL: " `total_xw' " matched / " `total_raw' " total = " %5.1f `total_pct' "% match rate"
di _dup(70) "="

log close
