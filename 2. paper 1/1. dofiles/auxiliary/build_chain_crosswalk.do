********************************************************************************
* build_chain_crosswalk.do
* Builds the chain crosswalk: every PODES wave -> 2003 village ID (parent boundary)
*
* Fully replaces build_chain_crosswalk.py (full Stata implementation).
*
* BPS MFD crosswalk sources:
*   Step 1:  village_crosswalk_1998_2013/ (dbf)  -> 2005, 2008, 2011, map_2013_to_2003
*   Step 2:  village_crosswalk_2010_2015/ (dbf)  -> 2011 supplement, 2014
*   Step 2b: village_crosswalk_2013_2018/ (xls)  -> 2018 (direct ID2018->ID2013->2003)
*   Step 3:  histori 2014-2021 + hirarki_desa   -> 2018 supplement, 2021 (7-step chain)
*   Step 4:  MFD name-bridge (2024->pre-2022) + 2021 chain -> 2024
*   Step 5:  2003 self-mapping + direct-stable fallback
*
* Output: 3. temp/chain_crosswalk_to_2003.csv
*   Columns: wave_id (10-digit str), id_parent_2003 (10-digit str),
*           year_podes (int), match_method (str)
*
* NB: empty village names:
*   - PODES 2005 CSV: nm_desa, nm_kec, nm_kab, nm_prov are all empty
*     -> reclink2 (Tier 3-5) cannot work for unmatched 2005 villages
*     -> names/context are derived from the ID code (digit parsing)
*   - PODES 2008/2011: some provinces also have partly empty names
*     -> digit parsing is the fallback for nm_kec/nm_kab
*   - Tier 6 export: always fill nm_prov/nm_kab/nm_kec from the code when empty
********************************************************************************

version 19
set more off
* Optional arg: baseline_tag (b2003 / nb2005 / nb2008 / nb2011)
* If supplied, saves an additional filtered CSV: chain_crosswalk_{tag}.csv
* b2003 = all 8 waves; nb2005 = waves 2005+; nb2008 = 2008+; nb2011 = 2011+
args baseline_tag
* Writes its own named log (bcc), so it can run under the master or nested in 02_*.do.
* Output goes to run_crosswalk.log (or whichever log the caller sets).

* Project root: use the PROJECT_ROOT environment variable if set, otherwise the
* author's path. Added 2026-08-25 so replicators need not edit hundreds of
* files. NB: Stata reads environment variables with `: environment NAME`;
* "$PROJECT_ROOT" would be a Stata global macro, not the environment variable.
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
* -- Folder shortcuts ----------------------------------------------------------
local CW98  "00. rawdata/Crosswalks/village_crosswalk_1998_2013/"
local CW10  "00. rawdata/Crosswalks/village_crosswalk_2010_2015/"
local CW14  "00. rawdata/Crosswalks/village_crosswalk_2014_2021/"
local HIST  `"00. rawdata/Crosswalks/village_crosswalk_2014_2021/Histori desa 2014 2021/"'
local CW20  "00. rawdata/Crosswalks/village_crosswalk_2020_2024/"
local PDS   "00. rawdata/PODES"
capture log close bcc
log using "2. log/build_chain_crosswalk.log", replace text name(bcc)

di ""
di "================================================================"
di "BUILD CHAIN CROSSWALK (full Stata), started: $S_TIME"
di "================================================================"


********************************************************************************
**# STEP 1: village_crosswalk_1998_2013, all 35 province DBFs
* Columns needed: ID2003, ID2005, IDPODES (2008), IDPODES11/ID_PODES11 (2011),
*                 ID2013_1 (to map to the next step)
*
* NB on the PODES 2011 column:
*   - 27 province files use IDPODES11 (no underscore)
*   - 8 province files (12,14,15,16,19,21,31 + others) use ID_PODES11
*   - 1 file (13_2005_2013_1.dbf = Sumbar) has no podes11 column at all
*   - After append with force, normalize: merge both columns into idpodes11
********************************************************************************

di ""
di "STEP 1: Loading village_crosswalk_1998_2013..."

local files_98_13 : dir "`CW98'" files "*.dbf"
di "  Found `: word count `files_98_13'' DBF files"

local isfirst = 1
foreach f of local files_98_13 {
    qui import dbase "`CW98'`f'", clear case(lower)

    * Normalize PODES-2011 column: rename id_podes11 -> idpodes11 if underscored
    capture rename id_podes11 idpodes11

    if `isfirst' {
        tempfile raw_98_13
        qui save `raw_98_13'
        local isfirst = 0
    }
    else {
        * force: columns absent from one of the files -> filled with missing
        qui append using `raw_98_13', force
        qui save `raw_98_13', replace
    }
}

use `raw_98_13', clear
di "  Total records after append: " _N

* After append with force, both id_podes11 and idpodes11 may exist
* (depending on append order). Combine them into one idpodes11 column.
capture confirm variable id_podes11
if !_rc {
    capture confirm variable idpodes11
    if !_rc {
        * Both columns exist: fill idpodes11 from id_podes11 where still empty
        replace idpodes11 = id_podes11 ///
            if (mi(idpodes11) | idpodes11 == "" | idpodes11 == "0000000000") ///
            & !mi(id_podes11) & id_podes11 != "" & id_podes11 != "0000000000"
    }
    else {
        * Only id_podes11 exists (no idpodes11): rename
        rename id_podes11 idpodes11
    }
    capture drop id_podes11
}

* If idpodes11 does not exist at all (edge case), create it empty
capture confirm variable idpodes11
if _rc gen idpodes11 = ""

* Keep village-level rows by ID2003
* is_village: length 10, positions 8-10 not "000" (not a subdistrict),
*             positions 5-10 not "000000" (not province-level)
keep if strlen(id2003) == 10
keep if substr(id2003, 8, 3) != "000"
keep if substr(id2003, 5, 6) != "000000"
di "  Village-level records: " _N

* Keep only the needed columns (id2002 is needed by the Step 1b rescue map)
keep id2002 id2003 id2005 idpodes idpodes11 id2013_1
tempfile master_98_13
save `master_98_13'

* -- xw_2005: ID2005 -> ID2003 -------------------------------------------------
preserve
    keep id2003 id2005
    rename id2005 wave_id
    rename id2003 id_parent_2003
    * Filter: wave_id must be a valid village-level code
    keep if strlen(wave_id) == 10
    keep if substr(wave_id, 8, 3) != "000"
    keep if !mi(wave_id) & wave_id != "" & wave_id != "0000000000"
    gen int year_podes = 2005
    gen str20 match_method = "chain_bps"
    * Deduplicate: one wave_id -> one parent (keep first = earliest in the DBF)
    bysort wave_id (id_parent_2003): keep if _n == 1
    tempfile xw_2005
    save `xw_2005'
    di "  2005 mappings: " _N
restore

* -- xw_2008: IDPODES -> ID2003 ------------------------------------------------
preserve
    keep id2003 idpodes
    rename idpodes wave_id
    rename id2003 id_parent_2003
    keep if strlen(wave_id) == 10
    keep if substr(wave_id, 8, 3) != "000"
    keep if !mi(wave_id) & wave_id != "" & wave_id != "0000000000"
    gen int year_podes = 2008
    gen str20 match_method = "chain_bps"
    bysort wave_id (id_parent_2003): keep if _n == 1
    tempfile xw_2008
    save `xw_2008'
    di "  2008 mappings (from 1998-2013 IDPODES): " _N
restore

* -- xw_2011_a: IDPODES11 -> ID2003 -------------------------------------------
preserve
    keep id2003 idpodes11
    rename idpodes11 wave_id
    rename id2003 id_parent_2003
    keep if strlen(wave_id) == 10
    keep if substr(wave_id, 8, 3) != "000"
    keep if !mi(wave_id) & wave_id != "" & wave_id != "0000000000"
    gen int year_podes = 2011
    gen str20 match_method = "chain_bps"
    bysort wave_id (id_parent_2003): keep if _n == 1
    tempfile xw_2011_a
    save `xw_2011_a'
    di "  2011 mappings (IDPODES11/ID_PODES11): " _N
restore

* -- map_2013_to_2003: lookup table ID2013_1 -> ID2003 ------------------------
* Used as the bridge in Step 2 (2011 supplement and 2014)
preserve
    keep id2003 id2013_1
    keep if strlen(id2013_1) == 10
    keep if substr(id2013_1, 8, 3) != "000"
    keep if !mi(id2013_1) & id2013_1 != "" & id2013_1 != "0000000000"
    rename id2013_1 key
    rename id2003   val
    bysort key (val): keep if _n == 1
    tempfile map_2013_to_2003
    save `map_2013_to_2003'
    di "  map_2013_to_2003: " _N " entries"
restore


********************************************************************************
**# STEP 1b: Build rescue map: remap ID2003 ghost parents -> ID2002 orphan parents
* Problem: PODES 2003 surveyed Aug 2002; iddesa_gab uses ID2002 codes.
*   build_chain_crosswalk uses ID2003 as id_parent_2003 for 2005+ chains.
*   Villages where ID2002 != ID2003: orphan (id=ID2002, year=2003 only) +
*   ghost (id=ID2003, year=2005-2024 only) -> neither balanced.
* Fix: remap all ghost entries back to orphan parent after final assembly.
********************************************************************************

di ""
di "STEP 1b: Building ID2002-rescue map..."

* Load PODES 2003 raw IDs: these are the canonical id_parent_2003 values
import delimited "`PDS'/PODES 2003/podes2003_iddesa_gab.csv", ///
    clear varnames(1) stringcols(_all)
cap rename iddesa_gab wave_id
replace wave_id = string(real(wave_id), "%010.0f") ///
    if !mi(real(wave_id)) & strlen(wave_id) < 10
keep if strlen(wave_id)==10 & substr(wave_id,8,3)!="000"
keep if !mi(wave_id) & wave_id!=""
bysort wave_id: keep if _n==1
rename wave_id podes2003_raw_id
tempfile podes2003_raw
save `podes2003_raw'
di "  PODES 2003 raw IDs: " _N

* Build rescue map: id2003 (ghost) -> id2002 (orphan/PODES-2003-raw)
use `master_98_13', clear
keep id2002 id2003
keep if strlen(id2002)==10 & substr(id2002,8,3)!="000"
keep if strlen(id2003)==10 & substr(id2003,8,3)!="000"
keep if id2002 != id2003              // only rows where code changed 2002->2003
drop if mi(id2002) | id2002 == "" | id2002 == "0000000000"
drop if mi(id2003) | id2003 == "" | id2003 == "0000000000"
rename id2002 podes2003_raw_id
* Keep only where id2002 is an actual PODES 2003 survey ID (confirmed orphan parent)
merge m:1 podes2003_raw_id using `podes2003_raw', keep(3) nogen
rename podes2003_raw_id rescue_parent  // correct id_parent_2003 (ID2002)
rename id2003 id_parent_2003           // ghost to replace
bysort id_parent_2003: keep if _n==1  // one rescue target per ghost
keep id_parent_2003 rescue_parent
qui count
di "  Rescue map entries (ghost -> orphan): " r(N)
tempfile rescue_map
save `rescue_map'


********************************************************************************
**# STEP 2: village_crosswalk_2010_2015 -- 35 province DBFs
* Build:
*   xw_2011_b  : ID2011_1 -> ID2013_1 -> ID2003 (supplement for 2011)
*   xw_2014    : IDPODES14 -> ID2013_1 -> ID2003
*   map_p14_to_2003 : lookup PODES14 -> 2003 (used in Step 3)
********************************************************************************

di ""
di "STEP 2: Loading village_crosswalk_2010_2015..."

local files_10_15 : dir "`CW10'" files "*.dbf"
di "  Found `: word count `files_10_15'' DBF files"

local isfirst = 1
foreach f of local files_10_15 {
    qui import dbase "`CW10'`f'", clear case(lower)
    if `isfirst' {
        tempfile raw_10_15
        qui save `raw_10_15'
        local isfirst = 0
    }
    else {
        qui append using `raw_10_15', force
        qui save `raw_10_15', replace
    }
}

use `raw_10_15', clear
di "  Total record: " _N

* Keep village-level rows by ID2013_1
keep if strlen(id2013_1) == 10
keep if substr(id2013_1, 8, 3) != "000"
keep if !mi(id2013_1) & id2013_1 != "" & id2013_1 != "0000000000"
di "  Village-level records: " _N

keep id2011_1 id2013_1 idpodes14
tempfile master_10_15
save `master_10_15'

* -- xw_2011_b: ID2011_1 -> ID2013_1 -> ID2003 ---------------------------------
preserve
    keep id2011_1 id2013_1
    keep if strlen(id2011_1) == 10 & substr(id2011_1, 8, 3) != "000"
    keep if !mi(id2011_1) & id2011_1 != "" & id2011_1 != "0000000000"
    * Merge to map_2013_to_2003 to get ID2003
    rename id2013_1 key
    merge m:1 key using `map_2013_to_2003', keepusing(val) keep(1 3) nogen
    * Fallback: if id2013_1 is not in the map -> use id2013_1 itself as parent
    replace val = key if mi(val) | val == ""
    rename id2011_1 wave_id
    rename val      id_parent_2003
    drop key
    keep wave_id id_parent_2003
    drop if mi(id_parent_2003) | id_parent_2003 == ""
    gen int year_podes = 2011
    gen str20 match_method = "chain_bps"
    bysort wave_id (id_parent_2003): keep if _n == 1
    tempfile xw_2011_b
    save `xw_2011_b'
    di "  2011 supplement (2010-2015 via 2013->2003): " _N
restore

* -- xw_2014: IDPODES14 -> ID2013_1 -> ID2003 ---------------------------------
use `master_10_15', clear
keep idpodes14 id2013_1
keep if strlen(idpodes14) == 10 & substr(idpodes14, 8, 3) != "000"
keep if !mi(idpodes14) & idpodes14 != "" & idpodes14 != "0000000000"
rename id2013_1 key
merge m:1 key using `map_2013_to_2003', keepusing(val) keep(1 3) nogen
replace val = key if mi(val) | val == ""
rename idpodes14 wave_id
rename val       id_parent_2003
drop key
keep wave_id id_parent_2003
drop if mi(id_parent_2003) | id_parent_2003 == ""
gen int year_podes = 2014
gen str20 match_method = "chain_bps"
bysort wave_id (id_parent_2003): keep if _n == 1
tempfile xw_2014
save `xw_2014'
di "  2014 mappings (PODES14->2013->2003): " _N

* -- map_p14_to_2003: lookup IDPODES14 -> ID2003 ------------------------------
use `xw_2014', clear
rename wave_id key
rename id_parent_2003 val
keep key val
bysort key (val): keep if _n == 1
tempfile map_p14_to_2003
save `map_p14_to_2003'

* -- Combine xw_2011: xw_2011_a first, supplemented by xw_2011_b -----------
use `xw_2011_a', clear
append using `xw_2011_b'
* Priority: chain_bps from the 1998-2013 files (xw_2011_a) comes first
bysort wave_id (year_podes): keep if _n == 1
tempfile xw_2011
save `xw_2011'
di "  2011 COMBINED: " _N


********************************************************************************
**# STEP 2b: village_crosswalk_2013_2018, ID2018 -> ID2013 -> ID2003 (direct)
* Source: 00. rawdata/Crosswalks/village_crosswalk_2013_2018/desa_2013_2018_1.xls
* 65,535 rows; ID columns are numeric, converted to 10-digit zero-padded strings.
* Chain: id2018_1 -> id2013_1 -> map_2013_to_2003 -> id_parent_2003
* Supplements Step 3 histori chain: broader 2018 coverage.
********************************************************************************

local CW13  "00. rawdata/Crosswalks/village_crosswalk_2013_2018/"

di ""
di "STEP 2b: Loading village_crosswalk_2013_2018..."

import excel "`CW13'desa_2013_2018_1.xls", firstrow clear case(lower)
di "  Loaded: " _N " rows"

* Convert numeric IDs to 10-digit zero-padded string
gen str10 id2018_str = string(id2018_1, "%010.0f") if !mi(id2018_1) & id2018_1 > 0
gen str10 id2013_str = string(id2013_1, "%010.0f") if !mi(id2013_1) & id2013_1 > 0

* Keep village-level rows (not prov/kab/kec aggregates)
keep if strlen(id2018_str) == 10 & substr(id2018_str, 8, 3) != "000"
keep if !mi(id2013_str) & id2013_str != "" & id2013_str != "0000000000"
di "  Village-level records: " _N

* Bridge: id2013_1 -> id_parent_2003 via map_2013_to_2003
rename id2013_str key
merge m:1 key using `map_2013_to_2003', keepusing(val) keep(1 3) nogen
* Fallback: an unmapped id2013_1 is its own 2003 parent only if it is a PODES 2003 village. Until 2026-10-03
* this fallback was unconditional, so new codes (e.g. 65xx Kaltara in 2018) became their own "2003" parent and,
* given the priority below, displaced the correct histori-chain mapping.
gen podes2003_raw_id = key
merge m:1 podes2003_raw_id using `podes2003_raw', keep(1 3) gen(_in2003)
replace val = key if (mi(val) | val == "") & _in2003 == 3
drop podes2003_raw_id _in2003
rename id2018_str wave_id
rename val        id_parent_2003
drop key

keep wave_id id_parent_2003
drop if mi(id_parent_2003) | id_parent_2003 == "" | id_parent_2003 == "0000000000"
gen int   year_podes   = 2018
gen str20 match_method = "chain_bps_2013_2018"
bysort wave_id (id_parent_2003): keep if _n == 1
tempfile xw_2018_direct
save `xw_2018_direct'
di "  2018 direct (via 2013-2018 XLS): " _N


********************************************************************************
**# STEP 3: histori 2014-2021 + hirarki_desa files
* Build individual lookup maps (each saved as a tempfile):
*   map_2018_to_2014 : DESA2018_1 -> DESA2014_2     (from histori)
*   map_18_2_to_18_1 : DESA2018_2 -> DESA2018_1     (from histori)
*   map_19_2_to_18_2 : DESA2019_2 -> DESA2018_2     (from histori)
*   map_20_1_to_19_2 : DESA2020_1 -> DESA2019_2     (from hirarki_2019_2020)
*   map_20_2_to_20_1 : DESA2020_2 -> DESA2020_1     (from hirarki_2020)
*   map_21_1_to_20_2 : DESA2021_1 -> DESA2020_2     (from hirarki_2021)
*
* Then build xw_2018 and xw_2021 by sequential merges.
*
* NB: the histori Excel has all village names (NMDS*), so empty names are not
* a problem here. Names are empty only in the PODES CSV.
********************************************************************************

di ""
di "STEP 3: Loading histori + hirarki files..."

* -- Load histori Excel: DESA2014_2, DESA2018_1, DESA2018_2, DESA2019_2 ------
import excel `"`HIST'data_histori_2014_2_hingga_2019_2.xlsx"', ///
    firstrow case(upper) clear

* Make every ID column a 10-digit string
foreach v in DESA2014_2 DESA2018_1 DESA2018_2 DESA2019_2 {
    capture confirm variable `v'
    if !_rc {
        capture tostring `v', replace force
        replace `v' = string(real(`v'), "%010.0f") ///
            if !mi(real(`v')) & strlen(`v') < 10
        replace `v' = "" if `v' == "." | `v' == "nan" | `v' == "0000000000"
    }
    else {
        gen str10 `v' = ""
    }
}

* Filter: DESA2014_2 must be a valid village-level code
keep if strlen(DESA2014_2) == 10
keep if substr(DESA2014_2, 8, 3) != "000"
keep if DESA2014_2 != "" & !mi(DESA2014_2)
di "  Histori records (village-level): " _N

keep DESA2014_2 DESA2018_1 DESA2018_2 DESA2019_2
tempfile histori_full
save `histori_full'

* -- Map 1: DESA2018_1 -> DESA2014_2 ------------------------------------------
use `histori_full', clear
keep DESA2014_2 DESA2018_1
keep if strlen(DESA2018_1) == 10 & substr(DESA2018_1, 8, 3) != "000"
keep if !mi(DESA2018_1) & DESA2018_1 != ""
rename DESA2018_1 key
rename DESA2014_2 val
bysort key (val): keep if _n == 1
tempfile map_2018_to_2014
save `map_2018_to_2014'
di "  map_2018->2014: " _N " entries"

* -- Map 2: DESA2018_2 -> DESA2018_1 ------------------------------------------
use `histori_full', clear
keep DESA2018_1 DESA2018_2
keep if strlen(DESA2018_2) == 10 & substr(DESA2018_2, 8, 3) != "000"
keep if !mi(DESA2018_2) & DESA2018_2 != ""
rename DESA2018_2 key
rename DESA2018_1 val
bysort key (val): keep if _n == 1
tempfile map_18_2_to_18_1
save `map_18_2_to_18_1'
di "  map_18_2->18_1: " _N " entries"

* -- Map 3: DESA2019_2 -> DESA2018_2 ------------------------------------------
use `histori_full', clear
keep DESA2018_2 DESA2019_2
keep if strlen(DESA2019_2) == 10 & substr(DESA2019_2, 8, 3) != "000"
keep if !mi(DESA2019_2) & DESA2019_2 != ""
rename DESA2019_2 key
rename DESA2018_2 val
bysort key (val): keep if _n == 1
tempfile map_19_2_to_18_2
save `map_19_2_to_18_2'
di "  map_19_2->18_2: " _N " entries"

* -- Map 4: DESA2020_1 -> DESA2019_2 (hirarki_2019_2020) ----------------------
import dbase "`CW14'hirarki_desa_2019_2020.dbf", clear case(lower)
keep desa2020_1 desa2019_2
keep if strlen(desa2020_1) == 10 & substr(desa2020_1, 8, 3) != "000"
keep if !mi(desa2020_1) & desa2020_1 != ""
rename desa2020_1 key
rename desa2019_2 val
bysort key (val): keep if _n == 1
tempfile map_20_1_to_19_2
save `map_20_1_to_19_2'
di "  map_20_1->19_2: " _N " entries"

* -- Map 5: DESA2020_2 -> DESA2020_1 (hirarki_2020) ---------------------------
import dbase "`CW14'hirarki_desa_2020.dbf", clear case(lower)
keep desa2020_2 desa2020_1
keep if strlen(desa2020_2) == 10 & substr(desa2020_2, 8, 3) != "000"
keep if !mi(desa2020_2) & desa2020_2 != ""
rename desa2020_2 key
rename desa2020_1 val
bysort key (val): keep if _n == 1
tempfile map_20_2_to_20_1
save `map_20_2_to_20_1'
di "  map_20_2->20_1: " _N " entries"

* -- Map 6: DESA2021_1 -> DESA2020_2 (hirarki_2021) ---------------------------
import dbase "`CW14'hirarki_desa_2021.dbf", clear case(lower)
keep desa2021_1 desa2020_2
keep if strlen(desa2021_1) == 10 & substr(desa2021_1, 8, 3) != "000"
keep if !mi(desa2021_1) & desa2021_1 != ""
rename desa2021_1 key
rename desa2020_2 val
bysort key (val): keep if _n == 1
tempfile map_21_1_to_20_2
save `map_21_1_to_20_2'
di "  map_21_1->20_2: " _N " entries"

* -- xw_2018: DESA2018_1 -> 2014_2 -> IDPODES14 -> ID2003 ----------------------
use `map_2018_to_2014', clear     // key=DESA2018_1, val=DESA2014_2
rename key wave_id
rename val key                     // key = DESA2014_2 = IDPODES14 for the merge
merge m:1 key using `map_p14_to_2003', keepusing(val) keep(1 3) nogen
rename val id_parent_2003
drop key
drop if mi(id_parent_2003) | id_parent_2003 == ""
gen int year_podes = 2018
gen str20 match_method = "chain_bps"
bysort wave_id (id_parent_2003): keep if _n == 1
tempfile xw_2018
save `xw_2018'
di "  2018 mappings via histori (2018->2014->2013->2003): " _N

* -- Supplement xw_2018 with direct 2013-2018 crosswalk -----------------------
* Priority: chain_bps_2013_2018 (direct XLS, Step 2b) over histori chain
use `xw_2018_direct', clear
append using `xw_2018'
* xw_2018_direct loaded first: for duplicates, keep direct XLS (higher _pri)
gen _pri = (match_method == "chain_bps_2013_2018")
bysort wave_id (_pri): keep if _n == _N
drop _pri
tempfile xw_2018
save `xw_2018', replace
di "  2018 FINAL (direct XLS + histori chain): " _N

* -- xw_2021: Full 7-step chain DESA2021_1 -> ... -> ID2003 --------------------
* Start from every DESA2021_1 in hirarki_desa_2021.dbf

import dbase "`CW14'hirarki_desa_2021.dbf", clear case(lower)
keep desa2021_1
keep if strlen(desa2021_1) == 10 & substr(desa2021_1, 8, 3) != "000"
keep if !mi(desa2021_1) & desa2021_1 != ""
rename desa2021_1 wave_id
bysort wave_id: keep if _n == 1
di "  Total 2021 IDs (from hirarki): " _N

* -- Chain Step 1: wave_id (=DESA2021_1) -> DESA2020_2 --
gen str10 key = wave_id
merge m:1 key using `map_21_1_to_20_2', keepusing(val) keep(1 3) nogen
rename val s_2020_2
drop key

* -- Chain Step 2: s_2020_2 -> DESA2020_1 --
gen str10 key = s_2020_2
merge m:1 key using `map_20_2_to_20_1', keepusing(val) keep(1 3) nogen
rename val s_2020_1
drop key

* -- Chain Step 3: s_2020_1 -> DESA2019_2 --
gen str10 key = s_2020_1
merge m:1 key using `map_20_1_to_19_2', keepusing(val) keep(1 3) nogen
rename val s_2019_2
drop key

* -- Chain Step 4: s_2019_2 -> DESA2018_2 --
gen str10 key = s_2019_2
merge m:1 key using `map_19_2_to_18_2', keepusing(val) keep(1 3) nogen
rename val s_2018_2
drop key

* -- Chain Step 5: s_2018_2 -> DESA2018_1 --
gen str10 key = s_2018_2
merge m:1 key using `map_18_2_to_18_1', keepusing(val) keep(1 3) nogen
rename val s_2018_1
drop key

* -- Chain Step 6: s_2018_1 -> DESA2014_2 --
gen str10 key = s_2018_1
merge m:1 key using `map_2018_to_2014', keepusing(val) keep(1 3) nogen
rename val s_2014_2
drop key

* -- Chain Step 7: s_2014_2 -> ID2003 (via map_p14_to_2003) --
gen str10 key = s_2014_2
merge m:1 key using `map_p14_to_2003', keepusing(val) keep(1 3) nogen
rename val id_parent_2003
drop key s_2020_2 s_2020_1 s_2019_2 s_2018_2 s_2018_1 s_2014_2

* Save the full-chain results first
drop if mi(id_parent_2003) | id_parent_2003 == ""
gen int year_podes = 2021
gen str20 match_method = "chain_bps"
bysort wave_id (id_parent_2003): keep if _n == 1
tempfile xw_2021_full
save `xw_2021_full'
di "  2021 full-chain: " _N

* -- Fallback 2021: assume DESA2021_1 = DESA2018_1 for unresolved IDs ---------
* Many villages have 2021 code = 2018 code (stable, no split).
* The full chain often breaks in hirarki because the BPS files are incomplete,
* although the village is the same. Strategy: try 2021 -> 2018 directly.

import dbase "`CW14'hirarki_desa_2021.dbf", clear case(lower)
keep desa2021_1
keep if strlen(desa2021_1) == 10 & substr(desa2021_1, 8, 3) != "000"
keep if !mi(desa2021_1) & desa2021_1 != ""
rename desa2021_1 wave_id
bysort wave_id: keep if _n == 1

* Exclude IDs already resolved by the full chain
merge m:1 wave_id using `xw_2021_full', keepusing(id_parent_2003) keep(1 3) nogen
keep if mi(id_parent_2003)   // unresolved only
drop id_parent_2003

* Try: wave_id (2021) = DESA2018_1 -> DESA2014_2 -> ID2003
gen str10 key = wave_id
merge m:1 key using `map_2018_to_2014', keepusing(val) keep(1 3) nogen
rename val key2
drop key
rename key2 key
merge m:1 key using `map_p14_to_2003', keepusing(val) keep(1 3) nogen
rename val id_parent_2003
drop key

drop if mi(id_parent_2003) | id_parent_2003 == ""
gen int year_podes = 2021
gen str20 match_method = "chain_bps_fallback"
bysort wave_id (id_parent_2003): keep if _n == 1
di "  2021 fallback (assume = 2018): +" _N " villages"

* Combine: full chain takes priority
append using `xw_2021_full'
bysort wave_id (match_method): keep if _n == 1   // chain_bps < chain_bps_fallback (alpha)
* Reverse: prefer chain_bps (full) over chain_bps_fallback
gen _pri = (match_method == "chain_bps")
bysort wave_id (_pri): keep if _n == _N
drop _pri
tempfile xw_2021
save `xw_2021'
di "  2021 FINAL: " _N

* Build map_2021_to_2003 for Step 4
use `xw_2021', clear
rename wave_id key
rename id_parent_2003 val
keep key val
bysort key (val): keep if _n == 1
tempfile map_2021_to_2003
save `map_2021_to_2003'


********************************************************************************
**# STEP 4: Build 2024 crosswalk
* Method: MFD name-bridge (2024 -> pre-2022 stable ID) -> 2021 chain -> ID2003
*
* Problem with the old district-level recode (Papua 9xxx -> 9xxx):
*   the recode replaced only the first 4 digits (prov+kab), but the kec/desa
*   suffixes in the new provinces differ entirely from the parent district
*   -> 100% mismatch.
*   Example: 9201010001 -> recode -> 9108010001, but kec "010" does not exist in kab 9108.
*
* Solution: MFD name-based bridge
*   1. Stable IDs (present in MFD2022 as is) -> straight to map_2021_to_2003
*   2. Changed IDs (new Papua provinces, other splits) -> look up MFD2024 names
*      -> match names to MFD2022 -> old ID -> map_2021_to_2003
*   3. Kalimantan Utara (6501-6571): bridge returns the same 65xx ID (stable since 2012)
*      -> no separate recode needed
*
* File pre-generated in Python (00. rawdata/Crosswalks/village_crosswalk_2020_2024/):
*   mfd_namexw_2024_to_stable_v2.csv -> id2024 (10dig) | id_stable (10dig)
*   v2: year-by-year chain 2024->2023->2022->2021->stable
*       handles village/subdistrict/district/province splits in all provinces
*
* Coverage v2: 99.47% (83,650/84,099) vs v1 96.1%
* Remaining 0.53% (~449 villages) = genuinely new post-2021 (NTT, Sumbar, Riau, Jambi)
********************************************************************************

di ""
di "STEP 4: Building 2024 crosswalk..."

* -- 4a: Load PODES 2024 iddesa_gab ------------------------------------------
import delimited "`PDS'/PODES 2024/podes2024_iddesa_gab.csv", ///
    clear varnames(1) stringcols(_all)
cap rename iddesa_gab wave_id
replace wave_id = string(real(wave_id), "%010.0f") ///
    if !mi(real(wave_id)) & strlen(wave_id) < 10
keep if strlen(wave_id) == 10
keep if substr(wave_id, 8, 3) != "000"
keep if !mi(wave_id) & wave_id != ""
keep wave_id
bysort wave_id: keep if _n == 1
di "  2024 IDs from iddesa_gab: " _N

* -- 4b: MFD name-bridge (new Papua provinces and changed IDs everywhere) -----
* Pre-generated file: id2024 -> id_stable (pre-2022 stable code via name match)
* Only for IDs not already in the MFD 2022 stable stock.
preserve
    import delimited "`CW20'mfd_namexw_2024_to_stable_v2.csv", ///
        clear varnames(1) stringcols(_all)
    * Force 10 digits
    foreach v of varlist id2024 id_stable {
        replace `v' = string(real(`v'), "%010.0f") ///
            if !mi(real(`v')) & strlen(`v') < 10
    }
    keep if !mi(id2024) & !mi(id_stable)
    keep if strlen(id2024) == 10 & strlen(id_stable) == 10
    bysort id2024: keep if _n == 1
    rename id2024    key
    rename id_stable val_stable
    tempfile mfd_name_bridge
    save `mfd_name_bridge'
restore

* Merge name-bridge: wave_id -> val_stable (old stable ID)
rename wave_id key
merge m:1 key using `mfd_name_bridge', keepusing(val_stable) keep(1 3) nogen
* Use val_stable if available, else key (already stable)
gen str10 id_for_chain = val_stable
replace  id_for_chain = key if mi(id_for_chain) | id_for_chain == ""
rename key wave_id
drop val_stable

* -- 4d: Chain to map_2021_to_2003 -------------------------------------------
rename id_for_chain key
merge m:1 key using `map_2021_to_2003', keepusing(val) keep(1 3) nogen
rename val id_parent_2003
drop key

count if mi(id_parent_2003)
di "  2024 unmatched after MFD-bridge+chain: " r(N)

drop if mi(id_parent_2003) | id_parent_2003 == ""
gen int year_podes = 2024
gen str20 match_method = "chain_bps"
bysort wave_id (id_parent_2003): keep if _n == 1
tempfile xw_2024
save `xw_2024'
di "  2024 FINAL (from MFD-bridge+chain 2021->2003): " _N

* -- 4e: Supplement remaining unmatched via MFD2021 extended map -------------
* Truly new villages (post-2022, ~773 villages): try MFD2021 as the last
* safety net.
capture {
    local mfd21 : dir "`CW20'" files "mfd_2021*.csv"
    if "`mfd21'" != "" {
        local f21 : word 1 of `mfd21'

        * Load MFD 2021 -> extended map to 2003
        import delimited "`CW20'`f21'", clear varnames(1) stringcols(_all)
        capture confirm variable iddesa
        if _rc { gen iddesa = kdprov + kdkab + kdkec + kddesa }
        replace iddesa = string(real(iddesa), "%010.0f") ///
            if !mi(real(iddesa)) & strlen(iddesa) < 10
        keep if strlen(iddesa) == 10 & substr(iddesa, 8, 3) != "000"
        rename iddesa key
        keep key
        bysort key: keep if _n == 1
        merge m:1 key using `map_2021_to_2003', keepusing(val) keep(1 3) nogen
        drop if mi(val)
        rename key key_mfd21
        rename val  val_mfd21
        tempfile map_mfd21_ext
        save `map_mfd21_ext'

        * Take villages still unmatched in xw_2024
        import delimited "`PDS'/PODES 2024/podes2024_iddesa_gab.csv", ///
            clear varnames(1) stringcols(_all)
        cap rename iddesa_gab wave_id
        replace wave_id = string(real(wave_id), "%010.0f") ///
            if !mi(real(wave_id)) & strlen(wave_id) < 10
        keep if strlen(wave_id) == 10 & substr(wave_id, 8, 3) != "000"
        keep if !mi(wave_id) & wave_id != ""
        keep wave_id
        bysort wave_id: keep if _n == 1
        merge m:1 wave_id using `xw_2024', keepusing(id_parent_2003) keep(1 3) nogen
        keep if mi(id_parent_2003)
        drop id_parent_2003

        * For new villages: try MFD2021 directly (if the ID is identical)
        gen str10 key_mfd21 = wave_id
        merge m:1 key_mfd21 using `map_mfd21_ext', keepusing(val_mfd21) keep(1 3) nogen
        rename val_mfd21 id_parent_2003
        drop key_mfd21
        drop if mi(id_parent_2003) | id_parent_2003 == ""
        gen int year_podes = 2024
        gen str20 match_method = "chain_bps_mfd21"
        bysort wave_id (id_parent_2003): keep if _n == 1
        local n_supp = _N
        di "  MFD2021 supplement: +" `n_supp' " additional villages"
        if `n_supp' > 0 {
            append using `xw_2024'
            bysort wave_id (match_method): keep if _n == 1
            save `xw_2024', replace
            di "  2024 FINAL (after MFD2021 supplement): " _N
        }
    }
}


********************************************************************************
**# STEP 5: 2003 self-mapping + direct-stable fallback
* 5a: Every ID in PODES 2003 -> maps to itself
* 5b: Wave IDs equal to a 2003 ID (stable village, no split) but not yet
*     in the chain -> added as "direct_stable"
********************************************************************************

di ""
di "STEP 5: 2003 self-mapping + direct-stable fallback..."

* -- 5a: PODES 2003 self-mapping ----------------------------------------------
import delimited "`PDS'/PODES 2003/podes2003_iddesa_gab.csv", ///
    clear varnames(1) stringcols(_all)
cap rename iddesa_gab wave_id
replace wave_id = string(real(wave_id), "%010.0f") ///
    if !mi(real(wave_id)) & strlen(wave_id) < 10
keep if strlen(wave_id) == 10 & substr(wave_id, 8, 3) != "000"
keep if !mi(wave_id) & wave_id != ""
keep wave_id
bysort wave_id: keep if _n == 1
gen str10 id_parent_2003 = wave_id
gen int year_podes = 2003
gen str20 match_method = "self_2003"
tempfile xw_2003
save `xw_2003'
di "  2003 self-mapping: " _N

* Save the 2003 ID universe
keep wave_id
bysort wave_id: keep if _n == 1
tempfile universe_2003
save `universe_2003'

* -- Initial combine before Step 5b ---------------------------------------------
use `xw_2003', clear
foreach yr in 2005 2008 2011 2014 2018 2021 2024 {
    append using `xw_`yr''
}
duplicates drop wave_id year_podes, force
tempfile all_xw_pre5b
save `all_xw_pre5b'

* -- 5b: Direct-stable fallback -----------------------------------------------
* For each wave: find IDs that (1) equal an ID in the 2003 universe
* and (2) are not yet in the crosswalk for that wave -> add as stable

foreach yr in 2005 2008 2011 2014 2018 2021 2024 {

    * Load all IDs from this wave's iddesa_gab CSV
    import delimited "`PDS'/PODES `yr'/podes`yr'_iddesa_gab.csv", ///
        clear varnames(1) stringcols(_all)

    * Find the iddesa_gab column (its name can differ slightly across waves)
    cap rename iddesa_gab wave_id
    capture confirm variable wave_id
    if _rc {
        * Fallback: first column whose name contains "iddesa" or "id_desa"
        ds
        foreach v of varlist * {
            local vl = lower("`v'")
            if strpos("`vl'", "iddesa") | strpos("`vl'", "id_desa") {
                rename `v' wave_id
                continue, break
            }
        }
    }

    * Force a 10-digit string
    cap tostring wave_id, replace force
    replace wave_id = string(real(wave_id), "%010.0f") ///
        if !mi(real(wave_id)) & strlen(wave_id) < 10

    keep if strlen(wave_id) == 10 & substr(wave_id, 8, 3) != "000"
    keep if !mi(wave_id) & wave_id != ""
    keep wave_id
    bysort wave_id: keep if _n == 1

    * Check whether wave_id is in the 2003 universe (stable village)
    merge m:1 wave_id using `universe_2003', keep(3) nogen
    * these are villages whose ID equals their 2003 ID

    * Exclude IDs already in the crosswalk for this wave
    gen int year_podes = `yr'
    merge m:1 wave_id year_podes using `all_xw_pre5b', ///
        keepusing(id_parent_2003) keep(1 3) nogen
    keep if mi(id_parent_2003)  // not yet present only
    drop id_parent_2003

    if _N > 0 {
        gen str10 id_parent_2003 = wave_id  // stable: parent = self
        gen str20 match_method = "direct_stable"
        di "  `yr': +" _N " stable villages added (ID = ID 2003)"
        append using `all_xw_pre5b'
        bysort wave_id year_podes: keep if _n == 1
        save `all_xw_pre5b', replace
    }
    else {
        di "  `yr': 0 new stable villages (all already covered by the chain)"
    }
}

use `all_xw_pre5b', clear
duplicates drop wave_id year_podes, force


********************************************************************************
**# STEP 5c: Apply ID2002-rescue remap (ghost -> orphan id_parent_2003)
* Ghost parents (ID2003 code, present 2005-2024 only) are remapped to their
* corresponding orphan parents (ID2002 code, present 2003 only).
* Result: orphan gains all years from ghost -> becomes balanced.
* NB: the diagnostic in Step 6 uses collapse/max (not n_waves==8) to
*   handle village splits (multiple wave_ids per wave for the same parent).
********************************************************************************

di ""
di "STEP 5c: Applying rescue remap across all years..."
merge m:1 id_parent_2003 using `rescue_map', keepusing(rescue_parent) keep(1 3) nogen
* Guard: never remap year_podes==2003 entries (self_2003 / direct_stable anchors)
replace rescue_parent = "" if year_podes == 2003
qui count if !mi(rescue_parent)
di "  Crosswalk entries remapped to correct parent: " r(N)
replace id_parent_2003 = rescue_parent if !mi(rescue_parent)
drop rescue_parent
* Re-deduplicate: ghost and orphan entries may now share wave_id x year after remap
bysort wave_id year_podes (id_parent_2003): keep if _n==1
di "  Total crosswalk rows after rescue: " _N

* Save post-rescue data so Step 6 exports the correct (rescued) crosswalk
tempfile post_rescue
save `post_rescue'


********************************************************************************
**# STEP 5d: every parent must be a PODES 2003 village (added 2026-10-03)
* Chains can end at MFD 2003 codes that PODES 2003 never used (Kepri 20xx/21xx, Irian Jaya Barat 91xx, new
* Papua 94xx). Such rows used to count as matched although they can never join a 2003 parent. They are dropped
* here, so clean_podes_0024.do tries its name tiers on them or leaves them unmatched.
********************************************************************************

gen podes2003_raw_id = id_parent_2003
merge m:1 podes2003_raw_id using `podes2003_raw', keep(1 3) gen(_in2003)
qui count if _in2003 == 1 & year_podes != 2003
di "  STEP 5d: rows whose parent is not a PODES 2003 village (dropped): " r(N)
tab match_method year_podes if _in2003 == 1 & year_podes != 2003
drop if _in2003 == 1 & year_podes != 2003
drop podes2003_raw_id _in2003
save `post_rescue', replace


********************************************************************************
**# STEP 6: Diagnostics + Save CSV
********************************************************************************

di ""
di "STEP 6: Diagnostics and save output..."
di "  Total rows crosswalk: " _N

* -- Distribution per wave --------------------------------------------------------
tab year_podes

* -- Match method distribution -------------------------------------------------
tab match_method

* -- Balanced panel check (collapse/max, correct for village splits) ----------
* Use collapse to count wave presence per parent (not total entries).
* n_waves==8 on _N would miss parents with >1 wave_id in any single wave.

* Get base 2003 size from self-mapping tempfile
use `xw_2003', clear
count
local base_2003 = r(N)
di "  Base 2003 (podes2003_iddesa_gab): `base_2003' villages"

* Use post-rescue data for diagnostics
use `post_rescue', clear
* Build wave-presence flags, collapse to one row per parent
foreach yr in 2003 2005 2008 2011 2014 2018 2021 2024 {
    gen byte has_`yr' = (year_podes == `yr')
}
collapse (max) has_2003 has_2005 has_2008 has_2011 has_2014 has_2018 has_2021 has_2024, ///
    by(id_parent_2003)
gen byte n_waves_present = has_2003 + has_2005 + has_2008 + has_2011 ///
                         + has_2014 + has_2018 + has_2021 + has_2024

qui count if has_2003 == 1
local n_with2003 = r(N)
qui count if n_waves_present == 8
local n_balanced = r(N)
qui count if n_waves_present < 8 & has_2003 == 1
local n_partial = r(N)
qui count if has_2003 == 0
local n_ghost = r(N)
qui count if n_waves_present == 1 & has_2003 == 1
local n_orphan = r(N)

di ""
di "=== BALANCED PANEL DIAGNOSTICS ==="
di "  Parents in 2003 base:   `n_with2003'"
di "  Balanced (all 8 waves): `n_balanced' (" ///
    string(`n_balanced'/`base_2003'*100, "%5.1f") "% of 2003 base)"
di "  Partial (<8 waves, has 2003): `n_partial'"
di "  Orphans (2003-only):    `n_orphan'"
di "  Ghosts (no 2003 entry): `n_ghost'"

* -- Save crosswalk CSV --------------------------------------------------------
* Restore full post-rescue data (collapsed in diagnostic above)
use `post_rescue', clear
sort year_podes wave_id
order wave_id id_parent_2003 year_podes match_method

export delimited "3. temp/chain_crosswalk_to_2003.csv", replace
di ""
di "Crosswalk saved: 3. temp/chain_crosswalk_to_2003.csv"
di "Total rows: " _N

* ── Per-baseline filtered export (when called with a baseline_tag arg) ────────
if "`baseline_tag'" != "" {
    if "`baseline_tag'" == "b2003" {
        * b2003 = full crosswalk; just copy with per-baseline name
        export delimited "3. temp/chain_crosswalk_b2003.csv", replace
        qui count
        di "  chain_crosswalk_b2003.csv: " r(N) " entries (all waves)"
    }
    else {
        local min_wave = cond("`baseline_tag'" == "nb2005", 2005, ///
                         cond("`baseline_tag'" == "nb2008", 2008, 2011))
        keep if year_podes >= `min_wave'
        sort year_podes wave_id
        export delimited "3. temp/chain_crosswalk_`baseline_tag'.csv", replace
        qui count
        di "  chain_crosswalk_`baseline_tag'.csv: " r(N) " entries (waves >= `min_wave')"
    }
}

di ""
di "================================================================"
di "BUILD CHAIN CROSSWALK DONE: $S_TIME"
di "================================================================"
log close bcc


********************************************************************************
**# APPENDIX: empty village names by wave
* PODES 2005: nm_desa, nm_kec, nm_kab, nm_prov are all empty in the CSV
*   Implication: reclink2 Tier 3-5 in Stage 1 cannot use 2005 names
*   Stage 1 solution: derive context from the ID (digit parsing)
*
* PODES 2008: nm_kec and nm_kab are mostly filled, nm_desa sometimes
*
* For the Tier 6 manual export (in clean_podes_0024.do Stage 1):
*   Empty names -> filled with the numeric code as a proxy:
*     nm_prov_proxy = substr(id_raw_str, 1, 2)
*     nm_kab_proxy  = substr(id_raw_str, 1, 4)
*     nm_kec_proxy  = substr(id_raw_str, 1, 7)
*   This allows geographic grouping even without text names.
********************************************************************************
