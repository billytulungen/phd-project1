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
* Output: 4. cleandata/chain_crosswalk_to_2005.csv (wave_id, id_parent_2005,
*   year_podes, anchor_method) + validation to log.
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
* unique-child map: id2003 -> id2005 for single-child 2003 parents (id2003 unique)
keep if nchild==1
keep id2003 id2005
rename id2005 id2005_uniq
duplicates drop id2003, force
tempfile map03to05u
save `map03to05u'
qui count
di as text "  single-child 2003 parents (id2003->one id2005): " r(N)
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
* B. Direct wave -> id2005 for 2005 (self), 2008 (idpodes), 2011 (idpodes11)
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
* C2. 2021 via histori 7-step chain -> IDPODES14 -> id2005  (mirrors STEP 3)
********************************************************************************
di as text _newline "=== C2. 2021 via histori chain -> id2005 ==="
local HIST `"00. rawdata/Crosswalks/village_crosswalk_2014_2021/Histori desa 2014 2021/"'
local CW14 "00. rawdata/Crosswalks/village_crosswalk_2014_2021/"
local CW20 "00. rawdata/Crosswalks/village_crosswalk_2020_2024/"

* map_p14_to_2005: IDPODES14 -> id2005 (reuse d2014)
use `d2014', clear
keep wave_id id_parent_2005
rename wave_id key
rename id_parent_2005 v05
duplicates drop key, force
drop if mi(v05) | v05==""
tempfile map_p14_05
save `map_p14_05'

* histori xlsx maps
import excel `"`HIST'data_histori_2014_2_hingga_2019_2.xlsx"', firstrow case(upper) clear
foreach v in DESA2014_2 DESA2018_1 DESA2018_2 DESA2019_2 {
    capture confirm variable `v'
    if !_rc {
        cap tostring `v', replace force
        replace `v' = string(real(`v'), "%010.0f") if !mi(real(`v')) & strlen(`v')<10
        replace `v' = "" if `v'=="." | `v'=="nan" | `v'=="0000000000"
    }
    else gen str10 `v' = ""
}
keep if strlen(DESA2014_2)==10 & substr(DESA2014_2,8,3)!="000" & DESA2014_2!=""
keep DESA2014_2 DESA2018_1 DESA2018_2 DESA2019_2
tempfile hist
save `hist'

* helper to build a key->val map from two vars
* m1: DESA2018_1 -> DESA2014_2
use `hist', clear
keep DESA2018_1 DESA2014_2
keep if strlen(DESA2018_1)==10 & substr(DESA2018_1,8,3)!="000" & DESA2018_1!=""
rename DESA2018_1 key
rename DESA2014_2 val
bysort key (val): keep if _n==1
tempfile m_18_14
save `m_18_14'
* m2: DESA2018_2 -> DESA2018_1
use `hist', clear
keep DESA2018_2 DESA2018_1
keep if strlen(DESA2018_2)==10 & substr(DESA2018_2,8,3)!="000" & DESA2018_2!=""
rename DESA2018_2 key
rename DESA2018_1 val
bysort key (val): keep if _n==1
tempfile m_182_181
save `m_182_181'
* m3: DESA2019_2 -> DESA2018_2
use `hist', clear
keep DESA2019_2 DESA2018_2
keep if strlen(DESA2019_2)==10 & substr(DESA2019_2,8,3)!="000" & DESA2019_2!=""
rename DESA2019_2 key
rename DESA2018_2 val
bysort key (val): keep if _n==1
tempfile m_192_182
save `m_192_182'
* m4: desa2020_1 -> desa2019_2
import dbase "`CW14'hirarki_desa_2019_2020.dbf", clear case(lower)
keep desa2020_1 desa2019_2
keep if strlen(desa2020_1)==10 & substr(desa2020_1,8,3)!="000" & desa2020_1!=""
rename desa2020_1 key
rename desa2019_2 val
bysort key (val): keep if _n==1
tempfile m_201_192
save `m_201_192'
* m5: desa2020_2 -> desa2020_1
import dbase "`CW14'hirarki_desa_2020.dbf", clear case(lower)
keep desa2020_2 desa2020_1
keep if strlen(desa2020_2)==10 & substr(desa2020_2,8,3)!="000" & desa2020_2!=""
rename desa2020_2 key
rename desa2020_1 val
bysort key (val): keep if _n==1
tempfile m_202_201
save `m_202_201'
* m6: desa2021_1 -> desa2020_2
import dbase "`CW14'hirarki_desa_2021.dbf", clear case(lower)
keep desa2021_1 desa2020_2
keep if strlen(desa2021_1)==10 & substr(desa2021_1,8,3)!="000" & desa2021_1!=""
rename desa2021_1 key
rename desa2020_2 val
bysort key (val): keep if _n==1
tempfile m_211_202
save `m_211_202'

* 7-step chain for 2021 -> s_2014_2 (IDPODES14)
import dbase "`CW14'hirarki_desa_2021.dbf", clear case(lower)
keep desa2021_1
keep if strlen(desa2021_1)==10 & substr(desa2021_1,8,3)!="000" & desa2021_1!=""
rename desa2021_1 wave_id
bysort wave_id: keep if _n==1
gen str10 key = wave_id
merge m:1 key using `m_211_202', keepusing(val) keep(1 3) nogen
rename val s2020_2
drop key
gen str10 key = s2020_2
merge m:1 key using `m_202_201', keepusing(val) keep(1 3) nogen
rename val s2020_1
drop key
gen str10 key = s2020_1
merge m:1 key using `m_201_192', keepusing(val) keep(1 3) nogen
rename val s2019_2
drop key
gen str10 key = s2019_2
merge m:1 key using `m_192_182', keepusing(val) keep(1 3) nogen
rename val s2018_2
drop key
gen str10 key = s2018_2
merge m:1 key using `m_182_181', keepusing(val) keep(1 3) nogen
rename val s2018_1
drop key
gen str10 key = s2018_1
merge m:1 key using `m_18_14', keepusing(val) keep(1 3) nogen
rename val s2014_2
drop key
* fallback: if chain broke, assume 2021 id == 2018_1 -> 2014_2
replace s2014_2 = "" if mi(s2014_2)
gen str10 key = wave_id
merge m:1 key using `m_18_14', keepusing(val) keep(1 3) nogen
replace s2014_2 = val if (mi(s2014_2)|s2014_2=="") & !mi(val)
drop key val
* bridge IDPODES14 -> id2005
gen str10 key = s2014_2
merge m:1 key using `map_p14_05', keepusing(v05) keep(1 3) nogen
rename v05 id_parent_2005
drop key s2014_2
keep wave_id id_parent_2005
drop if mi(id_parent_2005) | id_parent_2005==""
duplicates drop wave_id, force
gen int year_podes = 2021
tempfile d2021
save `d2021'
qui count
di as text "  2021 -> id2005 resolved: " r(N)
* map wave2021 -> id2005 for use by 2024
rename wave_id key
rename id_parent_2005 v05
keep key v05
duplicates drop key, force
tempfile map_2021_05
save `map_2021_05'

********************************************************************************
* C3. 2024 via MFD name-bridge -> id_stable(2021) -> id2005  (mirrors STEP 4)
********************************************************************************
di as text _newline "=== C3. 2024 via name-bridge (id2024->id2021) -> id2005 ==="
* name-bridge has id2024 and id2021 directly: id2024 -> id2021 -> id2005
import delimited "`CW20'mfd_namexw_2024_to_stable_v2.csv", clear varnames(1) stringcols(_all)
keep id2024 id2021
foreach v in id2024 id2021 {
    replace `v' = string(real(`v'), "%010.0f") if !mi(real(`v')) & strlen(`v')<10
}
keep if strlen(id2024)==10 & substr(id2024,8,3)!="000" & id2024!=""
rename id2024 wave_id
rename id2021 key
duplicates drop wave_id, force
* fallback: if id2021 missing, use wave_id itself as a 2021 id (stable)
replace key = wave_id if mi(key) | key=="" | strlen(key)!=10
merge m:1 key using `map_2021_05', keepusing(v05) keep(1 3) nogen
rename v05 id_parent_2005
keep wave_id id_parent_2005
drop if mi(id_parent_2005) | id_parent_2005==""
duplicates drop wave_id, force
gen int year_podes = 2024
tempfile d2024
save `d2024'
qui count
di as text "  2024 -> id2005 resolved: " r(N)

********************************************************************************
* D. Assemble direct maps; fill remaining waves via 2003-parent unique child
********************************************************************************
di as text _newline "=== D. Assemble + infer via unique 2003 child ==="
use `d2005', clear
foreach x in d2008 d2011 d2014 d2018 d2021 d2024 {
    append using ``x''
}
drop if mi(id_parent_2005) | id_parent_2005==""
gen str24 anchor_method = "direct_mfd"
bysort wave_id year_podes (id_parent_2005): keep if _n==1
tempfile directmap
save `directmap'

* Universe of wave villages: every PODES village 2005-2024, not only those with a valid 2003 parent.
* Since build_chain_crosswalk.do drops 2003 parents that are not PODES 2003 villages (Step 5d), taking the
* universe from the 2003 crosswalk would also drop villages that have a direct MFD map to 2005 or are
* themselves PODES 2005 villages. The 2003 parent is attached where it exists and left empty otherwise.
import delimited "3. temp/chain_crosswalk_to_2003.csv", clear varnames(1) stringcols(_all)
destring year_podes, replace
keep if year_podes >= 2005
keep wave_id year_podes id_parent_2003
duplicates drop wave_id year_podes, force
tempfile cw03
save `cw03'
use "4. cleandata/podes_full_preaggregate.dta", clear
keep if year_podes >= 2005
keep id_raw_str year_podes
capture confirm string variable id_raw_str
if _rc tostring id_raw_str, replace format("%010.0f") force
replace id_raw_str = string(real(id_raw_str), "%010.0f") if !mi(real(id_raw_str))
rename id_raw_str wave_id
recast int year_podes, force
drop if strlen(wave_id) != 10
duplicates drop wave_id year_podes, force
merge 1:1 wave_id year_podes using `cw03', keepusing(id_parent_2003)
qui count if _merge == 1
di as text "  PODES villages 2005-2024 without a PODES 2003 parent (kept in universe): " r(N)
qui count if _merge == 2
di as text "  2003-crosswalk rows not in PODES 2005-2024 (kept): " r(N)
drop _merge
replace id_parent_2003 = "" if mi(id_parent_2003)
* attach direct id_parent_2005 where we have it
merge 1:1 wave_id year_podes using `directmap', keepusing(id_parent_2005 anchor_method) keep(1 3) nogen
* infer via unique 2003 child for the rest
rename id_parent_2003 id2003
merge m:1 id2003 using `map03to05u', keepusing(id2005_uniq) keep(1 3) nogen
replace id_parent_2005 = id2005_uniq if (mi(id_parent_2005)|id_parent_2005=="") & !mi(id2005_uniq)
replace anchor_method  = "infer_unique_child" if (mi(anchor_method)|anchor_method=="") & !mi(id_parent_2005)
* self-map fallback: wave_id is itself a valid id2005
merge m:1 wave_id using `d2005', keepusing(id_parent_2005) update replace keep(1 3 4 5) nogen
replace anchor_method = "self_2005" if (mi(anchor_method)|anchor_method=="") & !mi(id_parent_2005)

********************************************************************************
* [2026-07-31 fix] PODES-roster self-anchor.
*
* The self-map above draws its roster from `d2005', which is built from the BPS
* MFD lineage DBFs. A village that exists in the actual PODES 2005 file but is
* absent from those DBFs therefore never gets self-mapped, and whatever ancestor
* the MFD asserts wins instead. The audit of 2026-07-31 found 1,071 such villages
* (a floor; 1,385 without the same-name filter): they have their own PODES 2005
* row, 87.4% appear in all seven waves under their own id with the same name, and
* 0.0% survive as their own unit. 390 are fused into a different 2005 village's
* cell, raising that cell's conflict rate to 5.61% against 2.49% elsewhere via the
* (max) collapse, and 688 are orphaned onto a parent with no 2005 anchor row.
*
* Rule: a wave_id that appears in the PODES 2005 roster is a 2005 village and must
* anchor to itself. Observed PODES identity outranks an inferred MFD ancestry.
* Applied after the MFD self-map and before the fallback, so it overrides
* direct_mfd and infer_unique_child but never manufactures an anchor.
********************************************************************************
* Guard: BPS also recycles ids. The same 10-digit code can denote one village in
* 2005 and a different one in 2018, and the audit found that 22.9% of flipped ids
* carry a different village name, which is exactly that case. Self-anchoring those
* would be as wrong as the defect being fixed. So the rule is conditioned on name
* agreement: anchor to self only when the wave's own village name still matches
* the name that id carried in PODES 2005. Names are normalised (upper-cased,
* non-alphanumerics stripped) before comparison.
preserve
    use "4. cleandata/podes_full_preaggregate.dta", clear
    keep if year_podes == 2005
    keep id_raw_str desa
    capture confirm string variable id_raw_str
    if _rc tostring id_raw_str, replace format("%010.0f") force
    replace id_raw_str = string(real(id_raw_str), "%010.0f") if !mi(real(id_raw_str))
    rename id_raw_str wave_id
    gen str60 _nm05 = upper(subinstr(subinstr(subinstr(desa, " ", "", .), ".", "", .), "-", "", .))
    keep wave_id _nm05
    duplicates drop wave_id, force
    gen byte _in_podes05 = 1
    tempfile podes05roster
    save `podes05roster'
restore

* the wave's own name, to compare against the 2005 name for the same id
preserve
    use "4. cleandata/podes_full_preaggregate.dta", clear
    keep if year_podes >= 2005
    keep id_raw_str year_podes desa
    capture confirm string variable id_raw_str
    if _rc tostring id_raw_str, replace format("%010.0f") force
    replace id_raw_str = string(real(id_raw_str), "%010.0f") if !mi(real(id_raw_str))
    rename id_raw_str wave_id
    gen str60 _nmw = upper(subinstr(subinstr(subinstr(desa, " ", "", .), ".", "", .), "-", "", .))
    keep wave_id year_podes _nmw
    duplicates drop wave_id year_podes, force
    tempfile wavenames
    save `wavenames'
restore

merge m:1 wave_id using `podes05roster', keepusing(_in_podes05 _nm05) keep(1 3) nogen
merge m:1 wave_id year_podes using `wavenames', keepusing(_nmw) keep(1 3) nogen
replace _in_podes05 = 0 if mi(_in_podes05)
gen byte _name_ok = (_in_podes05 == 1) & (_nm05 == _nmw) & !mi(_nm05) & !mi(_nmw)
* a wave row with no recorded name cannot be refuted, so allow it through
replace _name_ok = 1 if _in_podes05 == 1 & (mi(_nmw) | _nmw == "")

qui count if _in_podes05 == 1 & id_parent_2005 != wave_id & !mi(id_parent_2005)
local n_all = r(N)
qui count if _in_podes05 == 1 & id_parent_2005 != wave_id & !mi(id_parent_2005) & _name_ok == 1
local n_ok = r(N)
qui count if _in_podes05 == 1 & id_parent_2005 != wave_id & !mi(id_parent_2005) & _name_ok == 0
di as text "  [FIX] in PODES-2005 roster but anchored elsewhere: `n_all'"
di as text "         name AGREES -> self-anchored (the defect)      : `n_ok'"
di as text "         name DIFFERS -> left alone (recycled BPS id)   : " r(N)
qui count if _name_ok == 1 & id_parent_2005 != wave_id & year_podes > 2005
di as text "         of the corrected, at a later wave              : " r(N)

replace anchor_method  = "self_2005_podes" if _name_ok == 1 & id_parent_2005 != wave_id
replace id_parent_2005 = wave_id            if _name_ok == 1
drop _in_podes05 _nm05 _nmw _name_ok
* Base year: every 2005 wave village is its own 2005 parent by definition -> self-map
replace id_parent_2005 = wave_id if year_podes==2005
replace anchor_method  = "self_2005" if year_podes==2005
* last resort: keep id_parent_2003 (documented) so nothing is dropped
gen byte unresolved_2005 = mi(id_parent_2005) | id_parent_2005==""
replace id_parent_2005 = id2003 if unresolved_2005
replace anchor_method  = "fallback_2003" if unresolved_2005
* no 2005 anchor and no valid 2003 parent: unmatched, not exported
qui count if id_parent_2005 == "" | mi(id_parent_2005)
di as text "  Dropping " r(N) " wave villages with neither a 2005 anchor nor a PODES 2003 parent"
drop if id_parent_2005 == "" | mi(id_parent_2005)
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
export delimited "4. cleandata/chain_crosswalk_to_2005.csv", replace
di as text _newline "  Saved: 4. cleandata/chain_crosswalk_to_2005.csv"
di as text "==== DONE $S_DATE $S_TIME ===="
log close
