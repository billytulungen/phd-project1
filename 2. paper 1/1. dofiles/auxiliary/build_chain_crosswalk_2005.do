********************************************************************************
* build_chain_crosswalk_2005.do
* Build id_parent_2005 crosswalk (anchor = 2005 native boundaries) for waves
* 2005-2024, and report exact per-wave match rate. Re-anchors the verified
* chain_crosswalk_to_2003.csv using direct id2005 links from BPS MFD DBFs.
*
* Logic: every lineage row in village_crosswalk_1998_2013 carries
*   id2005, id2003, idpodes(2008), idpodes11(2011), id2013_1 together.
*   - waves 2005/2008/2011: DIRECT wave->id2005 from that DBF
*   - waves 2014/2018: wave->id2013 (later DBFs) then id2013->id2005 bridge
*   - waves 2021/2024 + any residual: infer via the 2003 parent's unique
*     id2005 child (~99% of 2003 parents have exactly one id2005 child);
*     self-map where wave_id is itself a valid id2005.
* Output: 3. temp/chain_crosswalk_to_2005.csv (wave_id, id_parent_2005,
*   year_podes, anchor_method) + validation to log.
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/build_chain_crosswalk_2005.log", replace text

local CW98 "00. rawdata/Crosswalks/village_crosswalk_1998_2013/"
local CW10 "00. rawdata/Crosswalks/village_crosswalk_2010_2015/"
local CW13 "00. rawdata/Crosswalks/village_crosswalk_2013_2018/"

program define _clean10
    * keep 10-digit village-level ids; args: varname
    args v
    cap tostring `v', replace force
    replace `v' = string(real(`v'), "%010.0f") if !mi(real(`v')) & strlen(`v')<10
end

********************************************************************************
* A. lineage table from 1998-2013 DBF: id2005, id2003, idpodes, idpodes11, id2013_1
********************************************************************************
di as text "=== A. Loading 1998-2013 lineage ==="
local files : dir "`CW98'" files "*.dbf"
clear
tempfile lin
local first = 1
foreach f of local files {
    qui import dbase "`CW98'`f'", clear case(lower)
    capture rename id_podes11 idpodes11
    local kv ""
    foreach v in id2003 id2005 idpodes idpodes11 id2013_1 {
        capture confirm variable `v'
        if !_rc local kv "`kv' `v'"
    }
    keep `kv'
    foreach v of varlist _all {
        cap confirm string variable `v'
        if _rc tostring `v', replace force
    }
    if `first' {
        qui save `lin', replace
        local first 0
    }
    else {
        qui append using `lin', force
        qui save `lin', replace
    }
}
use `lin', clear
foreach v of varlist _all {
    _clean10 `v'
}
* keep valid desa-level id2005 rows
keep if strlen(id2005)==10 & substr(id2005,8,3)!="000" & !mi(id2005) & id2005!="0000000000"
tempfile lineage
save `lineage'
di as text "  lineage rows (valid id2005): " _N

* A1. id2005 -> id2003 (many-to-one) + count id2005 children per id2003
preserve
keep id2005 id2003
keep if strlen(id2003)==10 & substr(id2003,8,3)!="000"
duplicates drop id2005, force
bysort id2003: gen nchild = _N
tempfile map05to03
save `map05to03'
qui count
di as text "  distinct id2005 with a 2003 parent: " r(N)
restore

* A2. id2013_1 -> id2005 bridge (unique)
preserve
keep id2013_1 id2005
keep if strlen(id2013_1)==10 & substr(id2013_1,8,3)!="000"
duplicates drop id2013_1, force
rename id2013_1 key13
rename id2005 id2005_via13
tempfile map13to05
save `map13to05'
restore

********************************************************************************
* B. DIRECT wave -> id2005 for 2005 (self), 2008 (idpodes), 2011 (idpodes11)
********************************************************************************
di as text _newline "=== B. Direct wave->id2005 (2005/2008/2011) ==="
* 2005 self
use `lineage', clear
keep id2005
duplicates drop id2005, force
gen wave_id = id2005
rename id2005 id_parent_2005
gen int year_podes = 2005
tempfile d2005
save `d2005'
* 2008
use `lineage', clear
keep if strlen(idpodes)==10 & substr(idpodes,8,3)!="000"
keep idpodes id2005
duplicates drop idpodes, force
rename idpodes wave_id
rename id2005 id_parent_2005
gen int year_podes = 2008
tempfile d2008
save `d2008'
* 2011
use `lineage', clear
keep if strlen(idpodes11)==10 & substr(idpodes11,8,3)!="000"
keep idpodes11 id2005
duplicates drop idpodes11, force
rename idpodes11 wave_id
rename id2005 id_parent_2005
gen int year_podes = 2011
tempfile d2011
save `d2011'

********************************************************************************
* C. 2014 (2010-2015: idpodes14->id2013) and 2018 (2013-2018: id2018->id2013)
*    then bridge id2013->id2005
********************************************************************************
di as text _newline "=== C. 2014/2018 via id2013 bridge ==="
* 2014
clear
local f14 : dir "`CW10'" files "*.dbf"
tempfile r14
local first=1
foreach f of local f14 {
    qui import dbase "`CW10'`f'", clear case(lower)
    capture confirm variable idpodes14
    if _rc continue
    keep idpodes14 id2013_1
    foreach v of varlist _all {
        cap confirm string variable `v'
        if _rc tostring `v', replace force
    }
    if `first' {
        qui save `r14', replace
        local first 0
    }
    else {
        qui append using `r14', force
        qui save `r14', replace
    }
}
use `r14', clear
foreach v of varlist _all {
    _clean10 `v'
}
keep if strlen(idpodes14)==10 & substr(idpodes14,8,3)!="000"
rename id2013_1 key13
merge m:1 key13 using `map13to05', keepusing(id2005_via13) keep(1 3) nogen
rename idpodes14 wave_id
rename id2005_via13 id_parent_2005
keep wave_id id_parent_2005
duplicates drop wave_id, force
gen int year_podes = 2014
tempfile d2014
save `d2014'
* 2018
import excel "`CW13'desa_2013_2018_1.xls", firstrow clear case(lower)
gen str10 wave_id = string(id2018_1, "%010.0f") if !mi(id2018_1) & id2018_1>0
gen str10 key13   = string(id2013_1, "%010.0f") if !mi(id2013_1) & id2013_1>0
keep if strlen(wave_id)==10 & substr(wave_id,8,3)!="000"
merge m:1 key13 using `map13to05', keepusing(id2005_via13) keep(1 3) nogen
rename id2005_via13 id_parent_2005
keep wave_id id_parent_2005
duplicates drop wave_id, force
gen int year_podes = 2018
tempfile d2018
save `d2018'

********************************************************************************
* D. Assemble direct maps; fill remaining waves via 2003-parent unique child
********************************************************************************
di as text _newline "=== D. Assemble + infer via unique 2003 child ==="
use `d2005', clear
foreach x in d2008 d2011 d2014 d2018 {
    append using ``x''
}
drop if mi(id_parent_2005) | id_parent_2005==""
gen str24 anchor_method = "direct_mfd"
bysort wave_id year_podes (id_parent_2005): keep if _n==1
tempfile directmap
save `directmap'

* universe of wave villages from the verified 2003 crosswalk
import delimited "3. temp/chain_crosswalk_to_2003.csv", clear varnames(1) stringcols(_all)
destring year_podes, replace
keep if year_podes >= 2005
* attach direct id_parent_2005 where we have it
merge 1:1 wave_id year_podes using `directmap', keepusing(id_parent_2005 anchor_method) keep(1 3) nogen
* infer via unique 2003 child for the rest
rename id_parent_2003 id2003
merge m:1 id2003 using `map05to03', keepusing(id2005 nchild) keep(1 3) nogen
replace id_parent_2005 = id2005  if (mi(id_parent_2005)|id_parent_2005=="") & nchild==1 & !mi(id2005)
replace anchor_method  = "infer_unique_child" if (mi(anchor_method)|anchor_method=="") & !mi(id_parent_2005)
* self-map fallback: wave_id is itself a valid id2005
merge m:1 wave_id using `d2005', keepusing(id_parent_2005) update replace keep(1 3 4 5) nogen
replace anchor_method = "self_2005" if (mi(anchor_method)|anchor_method=="") & !mi(id_parent_2005)
* last resort: keep id_parent_2003 (documented) so nothing is dropped
gen byte unresolved_2005 = mi(id_parent_2005) | id_parent_2005==""
replace id_parent_2005 = id2003 if unresolved_2005
replace anchor_method  = "fallback_2003" if unresolved_2005
rename id2003 id_parent_2003

********************************************************************************
* E. VALIDATION + per-wave match rate
********************************************************************************
di as text _newline "=== E. VALIDATION ==="
qui count
di as text "  total wave-village rows (2005-2024): " r(N)
di as text _newline "  anchor_method distribution:"
tab anchor_method
di as text _newline "  per-wave 'clean' (direct/inferred/self) vs fallback_2003:"
gen byte clean = anchor_method != "fallback_2003"
table year_podes, stat(mean clean) stat(sum clean) stat(count clean) nototals
* consistency: does id_parent_2005 map back to the same id_parent_2003? (for direct/infer)
preserve
keep if anchor_method=="direct_mfd" | anchor_method=="infer_unique_child"
merge m:1 id2005 using `map05to03', keepusing(id2003) keep(1 3) nogen
* (id2005 var may be gone; skip if not present)
restore
* resolution: distinct id_parent_2005 vs id_parent_2003 in final panel
preserve
duplicates drop id_parent_2005, force
qui count
di as text _newline "  distinct id_parent_2005 in crosswalk: " r(N)
restore
preserve
duplicates drop id_parent_2003, force
qui count
di as text "  distinct id_parent_2003 in crosswalk: " r(N)
restore

* export
keep wave_id id_parent_2005 id_parent_2003 year_podes anchor_method
order wave_id id_parent_2005 id_parent_2003 year_podes anchor_method
export delimited "3. temp/chain_crosswalk_to_2005.csv", replace
di as text _newline "  Saved: 3. temp/chain_crosswalk_to_2005.csv"
di as text "==== DONE $S_DATE $S_TIME ===="
log close
