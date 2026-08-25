********************************************************************************
* build_chain_crosswalk_native.do
* Year-generic native-anchor village crosswalk. Builds id_parent_<ANCHOR> for
* every PODES wave from <ANCHOR> onward, and reports per-wave anchor method.
*
* Usage:  do "1. dofiles/auxiliary/build_chain_crosswalk_native.do" 2008
*         (valid ANCHOR: 2003, 2005, 2008, 2011)
*
* Generalizes build_chain_crosswalk_2005.do. Same five-tier logic; what varies
* by anchor year is (a) the BPS MFD column that carries the anchor identity and
* (b) which lineage file that column lives in:
*
*   ANCHOR  anchor column   lineage source
*   2003    id2003          village_crosswalk_1998_2013   (84.1% reach 2013 polys)
*   2005    id2005          village_crosswalk_1998_2013   (91.0%)
*   2008    idpodes         village_crosswalk_1998_2013   (97.8%)
*   2011    id2011_1        village_crosswalk_2010_2015   (97.8%)
*
* CORRECTION 2026-08-11. An earlier version of this header claimed idpodes11 in
* the 1998-2013 file reaches only 79.6%, which was the measurement WITHOUT the
* `id_podes11 -> idpodes11` rename that line 121 performs (7 of 34 province DBFs
* use the underscore name, so eight provinces were silently absent). Measured
* correctly, idpodes11 reaches 97.4%, essentially the same as id2011_1's 97.8%.
* The CW10 anchor column is retained because it is marginally wider, but the
* choice is a near-tie, not the four-fifths-versus-all gap once claimed. Note the
* separate point that WAVE-2011 rows are keyed on idpodes11, not id2011_1: PODES
* wave ids live in the idpodes11 code space.
*
* Routing per wave (waves < ANCHOR are not built):
*   wave == ANCHOR : self-map, then the PODES-roster self-anchor fix
*   2005/2008/2011 : direct MFD column -> anchor column, same lineage row
*   2014           : idpodes14 -> id2013_1 -> anchor
*   2018           : id2018_1  -> id2013_1 -> anchor
*   2021           : 7-step histori chain -> idpodes14 -> anchor
*   2024           : MFD name-bridge id2024 -> id2021 -> anchor
*   residual       : unique-child inference via the 2003 parent, then
*                    fallback to id_parent_2003 so no wave village is dropped
*
* Output: 3. temp/chain_crosswalk_to_<ANCHOR>.csv
*         (wave_id, id_parent_<ANCHOR>, id_parent_2003, year_podes, anchor_method)
*
* NOTE ON WAVE LABELS. chain_crosswalk_to_2003.csv labels the first wave 2003
* (the BPS release label). The analysis panel labels it 2002 (the August 2002
* field year). This file uses the BPS label throughout, matching its input.
********************************************************************************
version 19
clear all                        // must precede `unicode encoding set`: with data
unicode encoding set "utf-8"     // still in memory that command fails with r(4),
set more off                     // which is how a second call in one session dies
capture log close
* Akar proyek: hormati variabel lingkungan PROJECT_ROOT bila diset, jika tidak
* pakai jalur penulis. Ditambahkan 2026-08-25 supaya replikator tidak perlu
* menyunting ratusan berkas. CATATAN: Stata membaca env lewat sintaks
* `: environment NAMA`; "$PROJECT_ROOT" adalah makro global Stata, bukan env.
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
args ANCHOR
if "`ANCHOR'" == "" {
    di as error "build_chain_crosswalk_native.do requires an anchor year (2003/2005/2008/2011)"
    exit 198
}
if !inlist("`ANCHOR'", "2003", "2005", "2008", "2011") {
    di as error "Unsupported anchor year '`ANCHOR''. Valid: 2003 2005 2008 2011"
    exit 198
}

log using "2. log/build_chain_crosswalk_native_`ANCHOR'.log", replace text

local CW98 "00. rawdata/Crosswalks/village_crosswalk_1998_2013/"
local CW10 "00. rawdata/Crosswalks/village_crosswalk_2010_2015/"
local CW13 "00. rawdata/Crosswalks/village_crosswalk_2013_2018/"
local CW14 "00. rawdata/Crosswalks/village_crosswalk_2014_2021/"
local HIST `"00. rawdata/Crosswalks/village_crosswalk_2014_2021/Histori desa 2014 2021/"'
local CW20 "00. rawdata/Crosswalks/village_crosswalk_2020_2024/"

* anchor column and its home lineage file
if "`ANCHOR'" == "2003" {
    local ACOL   "id2003"
    local ASRC   "CW98"
}
else if "`ANCHOR'" == "2005" {
    local ACOL   "id2005"
    local ASRC   "CW98"
}
else if "`ANCHOR'" == "2008" {
    local ACOL   "idpodes"
    local ASRC   "CW98"
}
else {
    local ACOL   "id2011_1"
    local ASRC   "CW10"
}

* waves to build = BPS wave labels from ANCHOR onward
local ALLWAVES "2003 2005 2008 2011 2014 2018 2021 2024"
local WAVES ""
local DIRECTFILES ""
foreach w of local ALLWAVES {
    if `w' >= `ANCHOR' local WAVES "`WAVES' `w'"
}

di as text "================================================================"
di as text "  build_chain_crosswalk_native   ANCHOR = `ANCHOR'"
di as text "  anchor column = `ACOL'   (lineage: `ASRC')"
di as text "  waves built   =`WAVES'"
di as text "================================================================"

program define _clean10
    * keep 10-digit village-level ids; args: varname
    args v
    cap tostring `v', replace force
    replace `v' = string(real(`v'), "%010.0f") if !mi(real(`v')) & strlen(`v')<10
end

program define _isdesa
    * drop rows whose id is not a 10-digit village-level code; args: varname
    args v
    keep if strlen(`v')==10 & substr(`v',8,3)!="000" & !mi(`v') & `v'!="0000000000"
end

********************************************************************************
* A. Lineage tables
********************************************************************************
di as text _newline "=== A. Loading BPS MFD lineage ==="

* A0. 1998-2013 lineage: id2003 id2005 idpodes idpodes11 id2011_1 id2013_1
local files : dir "`CW98'" files "*.dbf"
clear
tempfile lin98
local first = 1
foreach f of local files {
    qui import dbase "`CW98'`f'", clear case(lower)
    capture rename id_podes11 idpodes11
    local kv ""
    foreach v in id2003 id2005 idpodes idpodes11 id2011_1 id2013_1 {
        capture confirm variable `v'
        if !_rc local kv "`kv' `v'"
    }
    if "`kv'" == "" continue
    keep `kv'
    foreach v of varlist _all {
        cap confirm string variable `v'
        if _rc tostring `v', replace force
    }
    if `first' {
        qui save `lin98', replace
        local first 0
    }
    else {
        qui append using `lin98', force
        qui save `lin98', replace
    }
}
use `lin98', clear
foreach v of varlist _all {
    _clean10 `v'
}
* guarantee every expected column exists even if some province DBF lacked it
foreach v in id2003 id2005 idpodes idpodes11 id2011_1 id2013_1 {
    capture confirm variable `v'
    if _rc gen str10 `v' = ""
}
qui count
di as text "  1998-2013 lineage rows: " r(N)
tempfile lineage98
save `lineage98'

* A1. 2010-2015 lineage: id2011_1 id2012_1 id2013_1 idpodes14 id2014_1
local f10 : dir "`CW10'" files "*.dbf"
clear
tempfile lin10
local first = 1
foreach f of local f10 {
    qui import dbase "`CW10'`f'", clear case(lower)
    local kv ""
    foreach v in id2011_1 id2012_1 id2013_1 idpodes14 id2014_1 {
        capture confirm variable `v'
        if !_rc local kv "`kv' `v'"
    }
    if "`kv'" == "" continue
    keep `kv'
    foreach v of varlist _all {
        cap confirm string variable `v'
        if _rc tostring `v', replace force
    }
    if `first' {
        qui save `lin10', replace
        local first 0
    }
    else {
        qui append using `lin10', force
        qui save `lin10', replace
    }
}
use `lin10', clear
foreach v of varlist _all {
    _clean10 `v'
}
foreach v in id2011_1 id2012_1 id2013_1 idpodes14 id2014_1 {
    capture confirm variable `v'
    if _rc gen str10 `v' = ""
}
qui count
di as text "  2010-2015 lineage rows: " r(N)
tempfile lineage10
save `lineage10'

********************************************************************************
* A2. Anchor roster + the two bridges every later wave needs
*     anchor roster : the set of valid anchor-year village ids
*     map13toA      : id2013_1 -> anchor id
*     mapP14toA     : idpodes14 -> anchor id   (via id2013_1)
********************************************************************************
di as text _newline "=== A2. Anchor roster and bridges ==="

if "`ASRC'" == "CW98"  use `lineage98', clear
else                   use `lineage10', clear
_isdesa `ACOL'
tempfile anchorlin
save `anchorlin'
qui count
di as text "  lineage rows with a valid `ACOL': " r(N)

* anchor roster (self-map source for the anchor wave)
use `anchorlin', clear
keep `ACOL'
duplicates drop `ACOL', force
rename `ACOL' id_parent_`ANCHOR'
gen str10 wave_id = id_parent_`ANCHOR'
gen int year_podes = `ANCHOR'
tempfile dANCHOR
save `dANCHOR'
qui count
di as text "  distinct anchor ids (`ACOL'): " r(N)

* map13toA : id2013_1 -> anchor. Built from the anchor's own lineage first;
* for anchor 2011 the 1998-2013 file is a poor supplement, so it is appended
* only where the primary bridge has no row for that id2013_1.
use `anchorlin', clear
keep id2013_1 `ACOL'
_isdesa id2013_1
sort id2013_1 `ACOL'
duplicates drop id2013_1, force
rename id2013_1 key13
rename `ACOL' anchor_via13
tempfile map13toA_primary
save `map13toA_primary'
qui count
local n13p = r(N)

if "`ASRC'" == "CW10" {
    * supplement from the 1998-2013 file (idpodes11 or id2011_1, whichever exists)
    use `lineage98', clear
    gen str10 _alt = id2011_1
    replace _alt = idpodes11 if mi(_alt) | _alt=="" | strlen(_alt)!=10
    keep id2013_1 _alt
    _isdesa id2013_1
    _isdesa _alt
    sort id2013_1 `ACOL'
duplicates drop id2013_1, force
    rename id2013_1 key13
    rename _alt anchor_via13
    merge 1:1 key13 using `map13toA_primary', keep(1) nogen
    append using `map13toA_primary'
}
duplicates drop key13, force
tempfile map13toA
save `map13toA'
qui count
di as text "  id2013_1 -> `ACOL' bridge rows: " r(N) " (primary `n13p')"

* mapP14toA : idpodes14 -> anchor, routed through id2013_1
use `lineage10', clear
keep idpodes14 id2013_1
_isdesa idpodes14
_isdesa id2013_1
sort idpodes14 id2013_1
duplicates drop idpodes14, force
rename id2013_1 key13
merge m:1 key13 using `map13toA', keepusing(anchor_via13) keep(1 3) nogen
drop if mi(anchor_via13) | anchor_via13==""
rename idpodes14 key
rename anchor_via13 vA
keep key vA
duplicates drop key, force
tempfile mapP14toA
save `mapP14toA'
qui count
di as text "  idpodes14 -> `ACOL' bridge rows: " r(N)

* A3. id2003 <-> anchor helper maps for the residual inference tier
use `lineage98', clear
if "`ASRC'" == "CW10" {
    * bring the anchor column in from the 2010-2015 file via id2013_1
    keep id2003 id2013_1
    _isdesa id2013_1
    rename id2013_1 key13
    merge m:1 key13 using `map13toA', keepusing(anchor_via13) keep(1 3) nogen
    rename anchor_via13 `ACOL'
}
keep id2003 `ACOL'
_isdesa `ACOL'
keep if strlen(id2003)==10 & substr(id2003,8,3)!="000"
duplicates drop `ACOL', force
bysort id2003: gen nchild = _N
keep if nchild==1
keep id2003 `ACOL'
rename `ACOL' anchor_uniq
duplicates drop id2003, force
tempfile map03toAu
save `map03toAu'
qui count
di as text "  single-child 2003 parents (id2003 -> one `ACOL'): " r(N)

********************************************************************************
* B. Direct wave -> anchor for the MFD-native waves (2005 / 2008 / 2011)
********************************************************************************
di as text _newline "=== B. Direct MFD wave -> anchor ==="

local DIRECTFILES ""
foreach w in 2005 2008 2011 {
    if `w' < `ANCHOR'  continue
    if `w' == `ANCHOR' continue          // handled by the anchor roster
    if `w' == 2005 local WCOL "id2005"
    if `w' == 2008 local WCOL "idpodes"
    if `w' == 2011 local WCOL "idpodes11"

    use `lineage98', clear
    if "`ASRC'" == "CW10" {
        * anchor column is not in this file: bridge through id2013_1
        keep `WCOL' id2013_1
        _isdesa id2013_1
        rename id2013_1 key13
        merge m:1 key13 using `map13toA', keepusing(anchor_via13) keep(1 3) nogen
        rename anchor_via13 `ACOL'
    }
    if `w' == 2011 {
        * PODES-2011 wave ids are idpodes11 codes, so that is the primary key.
        * id2011_1 (the MFD 2011 master-file code) is only a fallback: the two
        * differ on 554 lineage rows, and keying on id2011_1 first sent 157 of
        * them to a row belonging to a different village.
        * NOTE: 7 of 34 province DBFs name the column id_podes11; the rename at
        * the top of this file is what lifts idpodes11 reach from 80.9% to 97.4%.
        replace `WCOL' = id2011_1 if mi(`WCOL') | `WCOL'=="" | strlen(`WCOL')!=10
    }
    keep `WCOL' `ACOL'
    _isdesa `WCOL'
    _isdesa `ACOL'
    sort `WCOL' `ACOL'
    duplicates drop `WCOL', force
    rename `WCOL' wave_id
    rename `ACOL' id_parent_`ANCHOR'
    gen int year_podes = `w'
    tempfile d`w'
    save `d`w''
    qui count
    di as text "  wave `w' direct rows: " r(N)
}

********************************************************************************
* C. 2014 and 2018 via the id2013 bridge
********************************************************************************
di as text _newline "=== C. 2014 / 2018 via id2013 bridge ==="

* 2014 : idpodes14 -> anchor (mapP14toA is already exactly that)
use `mapP14toA', clear
rename key wave_id
rename vA id_parent_`ANCHOR'
gen int year_podes = 2014
tempfile d2014
save `d2014'
qui count
di as text "  wave 2014 rows: " r(N)

* 2018 : id2018_1 -> id2013_1 -> anchor
import excel "`CW13'desa_2013_2018_1.xls", firstrow clear case(lower)
gen str10 wave_id = string(id2018_1, "%010.0f") if !mi(id2018_1) & id2018_1>0
gen str10 key13   = string(id2013_1, "%010.0f") if !mi(id2013_1) & id2013_1>0
_isdesa wave_id
merge m:1 key13 using `map13toA', keepusing(anchor_via13) keep(1 3) nogen
rename anchor_via13 id_parent_`ANCHOR'
keep wave_id id_parent_`ANCHOR'
drop if mi(id_parent_`ANCHOR') | id_parent_`ANCHOR'==""
duplicates drop wave_id, force
gen int year_podes = 2018
tempfile d2018
save `d2018'
qui count
di as text "  wave 2018 rows: " r(N)

********************************************************************************
* C2. 2021 via the 7-step histori chain -> idpodes14 -> anchor
********************************************************************************
di as text _newline "=== C2. 2021 via histori chain ==="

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
* fallback: if the chain broke, assume the 2021 id is already a 2018_1 id
replace s2014_2 = "" if mi(s2014_2)
gen str10 key = wave_id
merge m:1 key using `m_18_14', keepusing(val) keep(1 3) nogen
replace s2014_2 = val if (mi(s2014_2)|s2014_2=="") & !mi(val)
drop key val
* bridge idpodes14 -> anchor
gen str10 key = s2014_2
merge m:1 key using `mapP14toA', keepusing(vA) keep(1 3) nogen
rename vA id_parent_`ANCHOR'
drop key s2014_2
keep wave_id id_parent_`ANCHOR'
drop if mi(id_parent_`ANCHOR') | id_parent_`ANCHOR'==""
duplicates drop wave_id, force
gen int year_podes = 2021
tempfile d2021
save `d2021'
qui count
di as text "  wave 2021 rows: " r(N)

* map wave2021 -> anchor, for the 2024 name-bridge
rename wave_id key
rename id_parent_`ANCHOR' vA
keep key vA
duplicates drop key, force
tempfile map_2021_A
save `map_2021_A'

********************************************************************************
* C3. 2024 via the MFD name-bridge -> id2021 -> anchor
********************************************************************************
di as text _newline "=== C3. 2024 via name-bridge ==="
import delimited "`CW20'mfd_namexw_2024_to_stable_v2.csv", clear varnames(1) stringcols(_all)
keep id2024 id2021
foreach v in id2024 id2021 {
    replace `v' = string(real(`v'), "%010.0f") if !mi(real(`v')) & strlen(`v')<10
}
_isdesa id2024
rename id2024 wave_id
rename id2021 key
duplicates drop wave_id, force
* if the bridge has no 2021 id, the 2024 code is itself a stable 2021 code
replace key = wave_id if mi(key) | key=="" | strlen(key)!=10
merge m:1 key using `map_2021_A', keepusing(vA) keep(1 3) nogen
rename vA id_parent_`ANCHOR'
keep wave_id id_parent_`ANCHOR'
drop if mi(id_parent_`ANCHOR') | id_parent_`ANCHOR'==""
duplicates drop wave_id, force
gen int year_podes = 2024
tempfile d2024
save `d2024'
qui count
di as text "  wave 2024 rows: " r(N)

********************************************************************************
* D. Assemble, then fill the residual with unique-child inference and self-map
********************************************************************************
di as text _newline "=== D. Assemble + residual inference ==="

use `dANCHOR', clear
foreach w of local WAVES {
    if `w' == `ANCHOR' continue
    capture confirm file "`d`w''"
    if _rc {
        di as text "  (no direct map for wave `w')"
        continue
    }
    append using `d`w''
}
drop if mi(id_parent_`ANCHOR') | id_parent_`ANCHOR'==""
gen str24 anchor_method = "direct_mfd"
bysort wave_id year_podes (id_parent_`ANCHOR'): keep if _n==1
tempfile directmap
save `directmap'
qui count
di as text "  assembled direct rows: " r(N)

* universe of wave villages, from the verified 2003 crosswalk
import delimited "3. temp/chain_crosswalk_to_2003.csv", clear varnames(1) stringcols(_all)
destring year_podes, replace
keep if year_podes >= `ANCHOR'
qui count
di as text "  wave-village universe (waves >= `ANCHOR'): " r(N)

* rename before the merge: when ANCHOR==2003 the two names would otherwise collide
rename id_parent_2003 id2003
merge 1:1 wave_id year_podes using `directmap', keepusing(id_parent_`ANCHOR' anchor_method) keep(1 3) nogen

* infer via the 2003 parent's unique anchor child
merge m:1 id2003 using `map03toAu', keepusing(anchor_uniq) keep(1 3) nogen
replace id_parent_`ANCHOR' = anchor_uniq if (mi(id_parent_`ANCHOR')|id_parent_`ANCHOR'=="") & !mi(anchor_uniq)
replace anchor_method      = "infer_unique_child" if (mi(anchor_method)|anchor_method=="") & !mi(id_parent_`ANCHOR')
drop anchor_uniq

* self-map: the wave_id is itself a valid anchor-year id
merge m:1 wave_id using `dANCHOR', keepusing(id_parent_`ANCHOR') update replace keep(1 3 4 5) nogen
replace anchor_method = "self_`ANCHOR'" if (mi(anchor_method)|anchor_method=="") & !mi(id_parent_`ANCHOR')

********************************************************************************
* D2. PODES-ROSTER SELF-ANCHOR (generalized from the 2026-07-31 fix)
*
* The self-map above draws its roster from the BPS MFD lineage. A village that
* exists in the actual PODES <ANCHOR> file but is absent from those DBFs never
* gets self-mapped, and whatever ancestor the MFD asserts wins instead. On the
* 2005 anchor that defect swallowed 1,071 villages, fusing 390 of them into a
* different village's cell and inflating that cell's conflict rate through the
* (max) collapse.
*
* Rule: a wave_id that appears in the PODES <ANCHOR> roster IS an anchor-year
* village and must anchor to itself. Observed PODES identity outranks inferred
* MFD ancestry.
*
* GUARD: BPS also RECYCLES ids, so the same code can denote different villages
* in different years. Self-anchoring those would be as wrong as the defect being
* fixed. The rule is therefore conditioned on village-name agreement between the
* wave and the anchor year; names are upper-cased and stripped of separators
* before comparison. A wave row carrying no name cannot be refuted and passes.
********************************************************************************
di as text _newline "=== D2. PODES-roster self-anchor ==="

* podes_full_preaggregate labels the first wave 2003 (BPS release label), NOT
* 2002. Mapping the 2003 anchor to 2002 here made the roster empty and silently
* turned the PODES-roster self-anchor fix into a no-op. Verified 2026-08-11.
local ROSTER_YR = `ANCHOR'

preserve
    use "3. temp/podes_full_preaggregate.dta", clear
    keep if year_podes == `ROSTER_YR'
    keep id_raw_str desa
    capture confirm string variable id_raw_str
    if _rc tostring id_raw_str, replace format("%010.0f") force
    replace id_raw_str = string(real(id_raw_str), "%010.0f") if !mi(real(id_raw_str))
    rename id_raw_str wave_id
    gen str60 _nmA = upper(subinstr(subinstr(subinstr(desa, " ", "", .), ".", "", .), "-", "", .))
    keep wave_id _nmA
    duplicates drop wave_id, force
    gen byte _in_podesA = 1
    tempfile podesAroster
    save `podesAroster'
restore

preserve
    use "3. temp/podes_full_preaggregate.dta", clear
    keep if year_podes >= `ROSTER_YR'
    keep id_raw_str year_podes desa
    capture confirm string variable id_raw_str
    if _rc tostring id_raw_str, replace format("%010.0f") force
    replace id_raw_str = string(real(id_raw_str), "%010.0f") if !mi(real(id_raw_str))
    rename id_raw_str wave_id
    gen str60 _nmw = upper(subinstr(subinstr(subinstr(desa, " ", "", .), ".", "", .), "-", "", .))
    * re-label the field-year wave back to the BPS wave label used here
    keep wave_id year_podes _nmw
    duplicates drop wave_id year_podes, force
    tempfile wavenames
    save `wavenames'
restore

merge m:1 wave_id using `podesAroster', keepusing(_in_podesA _nmA) keep(1 3) nogen
merge m:1 wave_id year_podes using `wavenames', keepusing(_nmw) keep(1 3) nogen
replace _in_podesA = 0 if mi(_in_podesA)
gen byte _name_ok = (_in_podesA == 1) & (_nmA == _nmw) & !mi(_nmA) & !mi(_nmw)
replace _name_ok = 1 if _in_podesA == 1 & (mi(_nmw) | _nmw == "")

qui count if _in_podesA == 1 & id_parent_`ANCHOR' != wave_id & !mi(id_parent_`ANCHOR')
di as text "  in PODES-`ANCHOR' roster but anchored elsewhere : " r(N)
qui count if _in_podesA == 1 & id_parent_`ANCHOR' != wave_id & !mi(id_parent_`ANCHOR') & _name_ok == 1
di as text "    name AGREES  -> self-anchored (the defect)    : " r(N)
qui count if _in_podesA == 1 & id_parent_`ANCHOR' != wave_id & !mi(id_parent_`ANCHOR') & _name_ok == 0
di as text "    name DIFFERS -> left alone (recycled BPS id)  : " r(N)
qui count if _name_ok == 1 & id_parent_`ANCHOR' != wave_id & year_podes > `ANCHOR'
di as text "    of the corrected, at a later wave             : " r(N)

replace anchor_method       = "self_`ANCHOR'_podes" if _name_ok == 1 & id_parent_`ANCHOR' != wave_id
replace id_parent_`ANCHOR'  = wave_id                if _name_ok == 1
drop _in_podesA _nmA _nmw _name_ok

* BASE YEAR: every anchor-wave village IS its own anchor parent by definition
replace id_parent_`ANCHOR' = wave_id      if year_podes == `ANCHOR'
replace anchor_method      = "self_`ANCHOR'" if year_podes == `ANCHOR'

* last resort: keep the 2003 parent (documented) so nothing is dropped
gen byte unresolved = mi(id_parent_`ANCHOR') | id_parent_`ANCHOR'==""
replace id_parent_`ANCHOR' = id2003          if unresolved
replace anchor_method      = "fallback_2003" if unresolved
* For ANCHOR==2003 the anchor variable is already called id_parent_2003, so the
* rename-back would collide (r(110)). Guard it.
if `ANCHOR' != 2003 rename id2003 id_parent_2003
if `ANCHOR' == 2003 drop id2003

********************************************************************************
* E. Validation and per-wave anchor rate
********************************************************************************
di as text _newline "=== E. VALIDATION ==="
qui count
di as text "  total wave-village rows (waves >= `ANCHOR'): " r(N)
di as text _newline "  anchor_method distribution:"
tab anchor_method
di as text _newline "  per-wave clean (direct/inferred/self) vs fallback_2003:"
gen byte clean = anchor_method != "fallback_2003"
table year_podes, stat(mean clean) stat(sum clean) stat(count clean) nototals

preserve
    duplicates drop id_parent_`ANCHOR', force
    qui count
    di as text _newline "  distinct id_parent_`ANCHOR' in crosswalk: " r(N)
restore
preserve
    duplicates drop id_parent_2003, force
    qui count
    di as text "  distinct id_parent_2003 in crosswalk: " r(N)
restore

qui summ clean
if r(mean) < 0.90 {
    di as error "  WARNING: only " %4.1f 100*r(mean) "% of wave-village rows have a native anchor."
    di as error "  Investigate before building the boundary map for `ANCHOR'."
}

keep wave_id id_parent_`ANCHOR' id_parent_2003 year_podes anchor_method
order wave_id id_parent_`ANCHOR' id_parent_2003 year_podes anchor_method
export delimited "3. temp/chain_crosswalk_to_`ANCHOR'.csv", replace
di as text _newline "  Saved: 3. temp/chain_crosswalk_to_`ANCHOR'.csv"
di as text "==== DONE $S_DATE $S_TIME ===="
log close
