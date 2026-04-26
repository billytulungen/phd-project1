********************************************************************************
* check_orphan_presence.do
* Untuk 8,979 "orphaned" 2003 parents: apakah sebenarnya ada di data PODES?
********************************************************************************
version 19
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/check_orphan_presence.log", replace text

local PDS "00. rawdata/PODES"

* ---- Build orphan list ----
import delimited "3. temp/chain_crosswalk_to_2003.csv", clear varnames(1) ///
    stringcols(1 2 4)
destring year_podes, replace force
foreach yr in 2003 2005 2008 2011 2014 2018 2021 2024 {
    gen byte has_`yr' = (year_podes == `yr')
}
collapse (max) has_2003 has_2005 has_2008 has_2011 has_2014 ///
               has_2018 has_2021 has_2024, by(id_parent_2003)
gen byte n_waves_present = has_2003+has_2005+has_2008+has_2011 ///
                          +has_2014+has_2018+has_2021+has_2024
keep if has_2003==1 & n_waves_present==1
qui count
local n_orphan = r(N)
di "Orphaned 2003 parents (only wave 2003): " `n_orphan'
gen kec_code = substr(id_parent_2003, 1, 7)
keep id_parent_2003 kec_code
tempfile orphans
save `orphans'

* ---- Helper: standardize iddesa_gab ----
cap program drop stdid
program stdid
    cap rename iddesa_gab wave_id
    cap tostring wave_id, replace force
    replace wave_id = string(real(wave_id), "%010.0f") ///
        if !mi(real(wave_id)) & strlen(wave_id) < 10
    keep if strlen(wave_id)==10 & substr(wave_id,8,3)!="000"
    keep if !mi(wave_id) & wave_id!=""
    bysort wave_id: keep if _n==1
end


* ===========================================================================
* SCENARIO A: ID muncul langsung di iddesa_gab wave lain
* ===========================================================================
di _newline _dup(70) "-"
di "SCENARIO A: Exact ID match di raw iddesa_gab (desa stabil, terlewat crosswalk)"
di _dup(70) "-"

foreach yr in 2005 2008 2011 2014 2018 2021 2024 {
    import delimited "`PDS'/PODES `yr'/podes`yr'_iddesa_gab.csv", ///
        clear varnames(1) stringcols(_all)
    stdid
    rename wave_id id_parent_2003
    merge m:1 id_parent_2003 using `orphans', keep(3) nogen
    qui count
    local nd = r(N)
    di "  Wave `yr': " `nd' " orphans found exact (" %5.1f `nd'/`n_orphan'*100 "%)"
}


* ===========================================================================
* SCENARIO B: Unmatched 2005 desa di kecamatan yang sama (pemekaran children)
* ===========================================================================
di _newline _dup(70) "-"
di "SCENARIO B: Unmatched 2005 desa punya kecamatan sama dengan orphan 2003"
di "(→ kemungkinan anak pemekaran yang link-nya hilang di crosswalk)"
di _dup(70) "-"

* List of 2005 wave_ids already in crosswalk
import delimited "3. temp/chain_crosswalk_to_2003.csv", clear varnames(1) ///
    stringcols(1 2 4)
destring year_podes, replace force
keep if year_podes==2005
rename wave_id matched_2005
keep matched_2005
tempfile cw2005
save `cw2005'

* Load 2005 raw, find unmatched
import delimited "`PDS'/PODES 2005/podes2005_iddesa_gab.csv", ///
    clear varnames(1) stringcols(_all)
stdid
rename wave_id matched_2005
merge m:1 matched_2005 using `cw2005', keep(1) nogen
qui count
local n_unm05 = r(N)
di "  Unmatched PODES 2005 villages: " `n_unm05'
rename matched_2005 wave_id
gen kec_code = substr(wave_id, 1, 7)
keep kec_code wave_id
tempfile unm2005
save `unm2005'

* Count unmatched 2005 desa in orphan kecamatans
* Step 1: which kec_codes are in the orphan list?
use `orphans', clear
bysort kec_code: keep if _n==1
keep kec_code
tempfile orphan_kecs
save `orphan_kecs'

* Step 2: how many unmatched 2005 desa fall in orphan kec_codes?
use `unm2005', clear
merge m:1 kec_code using `orphan_kecs', keep(3) nogen
qui count
local n_unm_in_kec = r(N)

* Step 3: how many orphan parents have ≥1 unmatched 2005 child in same kec?
bysort kec_code: keep if _n==1
keep kec_code
tempfile kecs_with_unm2005
save `kecs_with_unm2005'

use `orphans', clear
merge m:1 kec_code using `kecs_with_unm2005', keep(3) nogen
qui count
local n_with_child = r(N)
di "  Orphans with ≥1 unmatched 2005 desa in same kec: " ///
    `n_with_child' " (" %5.1f `n_with_child'/`n_orphan'*100 "%)"
di "  Total unmatched 2005 desa in orphan kecamatans: " `n_unm_in_kec'
di "  → ini kemungkinan anak pemekaran yang crosswalk tidak bisa trace"


* ===========================================================================
* SCENARIO C: Kecamatan muncul lagi di wave 2008-2024
* ===========================================================================
di _newline _dup(70) "-"
di "SCENARIO C: Kecamatan orphan muncul di wave 2008-2024 (reappear as split)"
di _dup(70) "-"

foreach yr in 2008 2011 2014 2018 2021 2024 {
    import delimited "`PDS'/PODES `yr'/podes`yr'_iddesa_gab.csv", ///
        clear varnames(1) stringcols(_all)
    stdid
    gen kec_code = substr(wave_id, 1, 7)
    keep kec_code
    bysort kec_code: keep if _n==1
    tempfile kec`yr'
    save `kec`yr''

    use `orphans', clear
    merge m:1 kec_code using `kec`yr'', keep(3) nogen
    qui count
    local nh = r(N)
    di "  Wave `yr': " `nh' " orphan kecs reappear (" %5.1f `nh'/`n_orphan'*100 "%)"
}


* ===========================================================================
* SUMMARY
* ===========================================================================
di _newline _dup(70) "="
di "INTERPRETASI:"
di "  Jika Scenario A tinggi → direct_stable gap (fixable — tambah ke crosswalk)"
di "  Jika Scenario B tinggi → anak pemekaran ADA tapi link crosswalk hilang"
di "     → improve: name-based fuzzy match atau kec-level assignment"
di "  Jika Scenario C tinggi → desa muncul lagi di wave berikut (bukan hilang)"
di "  Jika semua rendah → genuinely merged/removed dari PODES survey"
di _dup(70) "="

log close
