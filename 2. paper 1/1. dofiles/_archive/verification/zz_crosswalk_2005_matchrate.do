********************************************************************************
* zz_crosswalk_2005_matchrate.do  (DIAGNOSTIC)
* User question: analysis starts 2005 but the crosswalk anchors to id_parent_2003.
* Try anchoring to 2005 and see (a) the resolution gain and (b) the match rate.
* Uses the BPS MFD village_crosswalk_1998_2013 DBFs (have ID2003, ID2005,
* IDPODES=2008, IDPODES11=2011). Log only; builds nothing permanent.
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/zz_crosswalk_2005_matchrate.log", replace text

local CW98 "00. rawdata/Crosswalks/village_crosswalk_1998_2013/"
local files : dir "`CW98'" files "*.dbf"
di as text "N province DBF files: `: word count `files''"

* ---- inspect columns of first file ----
local f1 : word 1 of `files'
import dbase "`CW98'`f1'", clear case(lower)
di as text "=== columns of `f1' ==="
ds

* ---- append all province DBFs, keep the id columns we need ----
clear
tempfile acc
local isfirst = 1
foreach f of local files {
    qui import dbase "`CW98'`f'", clear case(lower)
    capture rename id_podes11 idpodes11
    * keep only id columns that exist
    local keepv ""
    foreach v in id2003 id2005 idpodes idpodes11 {
        capture confirm variable `v'
        if !_rc local keepv "`keepv' `v'"
    }
    keep `keepv'
    * force all to string for consistent append
    foreach v of varlist _all {
        capture confirm string variable `v'
        if _rc tostring `v', replace force
    }
    if `isfirst' {
        qui save `acc', replace
        local isfirst = 0
    }
    else {
        qui append using `acc', force
        qui save `acc', replace
    }
}
use `acc', clear
di as text _newline "=== appended DBF universe ==="
count
foreach v in id2003 id2005 idpodes idpodes11 {
    capture confirm variable `v'
    if !_rc {
        qui count if !missing(`v') & `v'!="" & `v'!="."
        di as text "  `v' nonmissing = " r(N)
    }
}

* ---- RESOLUTION: distinct 2003 parents vs distinct 2005 units ----
di as text _newline "=== RESOLUTION (distinct units) ==="
preserve
keep if !missing(id2003) & id2003!=""
duplicates drop id2003, force
qui count
di as text "  distinct id2003 = " r(N)
restore
preserve
keep if !missing(id2005) & id2005!=""
duplicates drop id2005, force
qui count
di as text "  distinct id2005 = " r(N)
restore

* ---- how many 2005 units collapse into each 2003 parent? ----
preserve
keep if !missing(id2003) & id2003!="" & !missing(id2005) & id2005!=""
duplicates drop id2005 id2003, force
bysort id2003: gen n2005_per2003 = _N
qui summarize n2005_per2003, detail
di as text "  2005-units per 2003-parent: mean=" %5.3f r(mean) "  p50=" r(p50) "  p99=" r(p99) "  max=" r(max)
qui count if n2005_per2003 > 1
di as text "  2005-units sitting under a MULTI-child 2003 parent: " r(N) " (these lose resolution under 2003 anchor)"
restore

* ---- MATCH RATE: can 2008 / 2011 villages map back to a 2005 parent? ----
di as text _newline "=== MATCH to 2005 anchor (within DBF universe) ==="
foreach pair in "idpodes 2008" "idpodes11 2011" {
    local v  : word 1 of `pair'
    local yr : word 2 of `pair'
    capture confirm variable `v'
    if !_rc {
        preserve
        keep if !missing(`v') & `v'!=""
        qui count
        local tot = r(N)
        qui count if !missing(id2005) & id2005!=""
        local mat = r(N)
        di as text "  PODES `yr' (`v'): " `mat' " / " `tot' " have a 2005 id  (" %5.2f 100*`mat'/`tot' "%)"
        restore
    }
}

di as text _newline "==== DONE $S_DATE $S_TIME ===="
log close
