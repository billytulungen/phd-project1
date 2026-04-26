********************************************************************************
* check_orphan_presence.do
* Untuk 8,979 "orphaned" 2003 parents (hadir di 2003, tidak terdeteksi di
* wave mana pun sesudahnya): apakah mereka sebenarnya ADA di data PODES?
*
* Tiga skenario:
*   A. ID 2003-nya muncul langsung di iddesa_gab wave lain (stable, missed)
*   B. Ada desa di wave lain dengan kecamatan yang sama (child pemekaran)
*   C. Genuinely absent — tidak ada jejak sama sekali
********************************************************************************
version 19
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/check_orphan_presence.log", replace text

local PDS "00. rawdata/PODES"

di _dup(70) "="
di "ORPHAN 2003 PARENT PRESENCE CHECK"
di _dup(70) "="

* ---- Load crosswalk, build flag per parent ----
import delimited "3. temp/chain_crosswalk_to_2003.csv", clear varnames(1) ///
    stringcols(1 2 4)
destring year_podes, replace force

foreach yr in 2003 2005 2008 2011 2014 2018 2021 2024 {
    gen byte has_`yr' = (year_podes == `yr')
}
collapse (max) has_2003 has_2005 has_2008 has_2011 has_2014 has_2018 has_2021 has_2024, ///
    by(id_parent_2003)

gen byte n_waves_present = has_2003 + has_2005 + has_2008 + has_2011 ///
                         + has_2014 + has_2018 + has_2021 + has_2024

* Restrict: orphaned parents — ada di 2003, tidak ada di wave lain mana pun
keep if has_2003 == 1 & n_waves_present == 1
qui count
local n_orphan = r(N)
di "Orphaned 2003 parents (only wave 2003): " `n_orphan'

* Extract kec-level code (first 7 digits) for geographic matching
gen kec_code = substr(id_parent_2003, 1, 7)
gen kab_code = substr(id_parent_2003, 1, 4)

keep id_parent_2003 kec_code kab_code
tempfile orphans
save `orphans'

di _newline _dup(70) "-"
di "SCENARIO A: ID muncul langsung di raw iddesa_gab wave lain"
di "(direct stable match yang terlewat)"
di _dup(70) "-"

foreach yr in 2005 2008 2011 2014 2018 2021 2024 {

    local pds_file "`PDS'/PODES `yr'/podes`yr'_iddesa_gab.csv"
    capture confirm file "`pds_file'"
    if _rc { di "  Wave `yr': file not found — skip"; continue }

    import delimited "`pds_file'", clear varnames(1) stringcols(_all)
    cap rename iddesa_gab wave_id
    capture confirm variable wave_id
    if _rc {
        foreach v of varlist * {
            local vl = lower("`v'")
            if strpos("`vl'", "iddesa") | strpos("`vl'", "id_desa") {
                rename `v' wave_id
                continue, break
            }
        }
    }
    cap tostring wave_id, replace force
    replace wave_id = string(real(wave_id), "%010.0f") ///
        if !mi(real(wave_id)) & strlen(wave_id) < 10
    keep if strlen(wave_id) == 10 & substr(wave_id, 8, 3) != "000"
    keep if !mi(wave_id) & wave_id != ""
    bysort wave_id: keep if _n == 1

    * Check: orphan ID appears directly in this wave
    rename wave_id id_parent_2003
    merge m:1 id_parent_2003 using `orphans', keep(3) nogen
    qui count
    local n_direct = r(N)
    local pct = `n_direct' / `n_orphan' * 100
    di "  Wave `yr': " `n_direct' " orphans found by exact ID (" %5.1f `pct' "%)"
}

di _newline _dup(70) "-"
di "SCENARIO B: Desa di wave lain punya kecamatan yang sama"
di "(kemungkinan anak pemekaran — kec_code 7-digit match)"
di _dup(70) "-"
di "  (di antara 4,234 PODES 2005 yang tidak ter-match crosswalk)"

* Get unmatched 2005 villages (not in crosswalk)
import delimited "3. temp/chain_crosswalk_to_2003.csv", clear varnames(1) ///
    stringcols(1 2 4)
destring year_podes, replace force
keep if year_podes == 2005
keep wave_id
rename wave_id id_raw_str
tempfile cw_2005_matched
save `cw_2005_matched'

local pds_file "`PDS'/PODES 2005/podes2005_iddesa_gab.csv"
import delimited "`pds_file'", clear varnames(1) stringcols(_all)
cap rename iddesa_gab wave_id
cap tostring wave_id, replace force
replace wave_id = string(real(wave_id), "%010.0f") ///
    if !mi(real(wave_id)) & strlen(wave_id) < 10
keep if strlen(wave_id) == 10 & substr(wave_id, 8, 3) != "000"
keep if !mi(wave_id) & wave_id != ""
bysort wave_id: keep if _n == 1
rename wave_id id_raw_str
merge m:1 id_raw_str using `cw_2005_matched', keep(1) nogen  // keep UNmatched only
qui count
local n_unm2005 = r(N)
di "  Unmatched PODES 2005 villages: " `n_unm2005'

gen kec_code = substr(id_raw_str, 1, 7)
keep kec_code id_raw_str
tempfile unmatched_2005
save `unmatched_2005'

* For each orphan kec_code: how many unmatched 2005 desa are in same kecamatan?
use `orphans', clear
merge m:m kec_code using `unmatched_2005', keep(3) nogen
qui count if !mi(id_parent_2003)
local n_kec_match = r(N)   // unmatched 2005 desa in orphan kecamatans

* How many orphan kecamatans have at least one unmatched 2005 desa?
bysort kec_code: gen _first = (_n == 1)
qui count if _first
local n_kec_with = r(N)
drop _first

di "  Orphan kec_codes that have ≥1 unmatched 2005 desa: " `n_kec_with' ///
   " (of " `n_orphan' " orphan kec-areas)"
di "  Unmatched 2005 desa in orphan kecamatans: " `n_kec_match'

* Estimate: orphan parents with a plausible 2005 child
use `orphans', clear
merge m:1 kec_code using `unmatched_2005', keep(3) nogen
bysort id_parent_2003: gen _first = (_n == 1)
qui count if _first
local n_orphan_with_child = r(N)
local pct_with = `n_orphan_with_child' / `n_orphan' * 100
di "  Orphan 2003 parents with a plausible 2005 child (same kec): " ///
   `n_orphan_with_child' " (" %5.1f `pct_with' "% of orphans)"

di _newline _dup(70) "-"
di "SCENARIO C: Orphans that reappear in later waves via kec match"
di "(present in 2008/2011/... iddesa_gab at same kecamatan — pemekaran delayed)"
di _dup(70) "-"

foreach yr in 2008 2011 2014 2018 2021 2024 {

    local pds_file "`PDS'/PODES `yr'/podes`yr'_iddesa_gab.csv"
    capture confirm file "`pds_file'"
    if _rc { di "  Wave `yr': file not found — skip"; continue }

    import delimited "`pds_file'", clear varnames(1) stringcols(_all)
    cap rename iddesa_gab wave_id
    capture confirm variable wave_id
    if _rc {
        foreach v of varlist * {
            local vl = lower("`v'")
            if strpos("`vl'", "iddesa") | strpos("`vl'", "id_desa") {
                rename `v' wave_id
                continue, break
            }
        }
    }
    cap tostring wave_id, replace force
    replace wave_id = string(real(wave_id), "%010.0f") ///
        if !mi(real(wave_id)) & strlen(wave_id) < 10
    keep if strlen(wave_id) == 10 & substr(wave_id, 8, 3) != "000"
    keep if !mi(wave_id) & wave_id != ""
    gen kec_code = substr(wave_id, 1, 7)
    bysort kec_code: keep if _n == 1   // one per kec, just for kec presence check
    keep kec_code
    tempfile kec_`yr'
    save `kec_`yr''

    use `orphans', clear
    merge m:1 kec_code using `kec_`yr'', keep(3) nogen
    qui count
    local n_kec_hit = r(N)
    local pct = `n_kec_hit' / `n_orphan' * 100
    di "  Wave `yr': " `n_kec_hit' " orphan parents have ≥1 desa in same kecamatan (" %5.1f `pct' "%)"
}

di _newline _dup(70) "="
di "SUMMARY"
di _dup(70) "="
di "Total orphaned 2003 parents: " `n_orphan'
di ""
di "These villages are very likely present in later PODES waves — just under"
di "different IDs (pemekaran) that the current crosswalk cannot trace back."
di "The kecamatan-level presence check above shows how many have geographic"
di "neighbors in later waves that are plausibly their split children."
di _dup(70) "="

log close
