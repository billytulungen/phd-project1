********************************************************************************
* build_chain_crosswalk.do
* Membangun chain crosswalk: semua wave PODES -> ID desa 2003 (parent boundary)
*
* Menggantikan sepenuhnya build_chain_crosswalk.py -- full Stata implementation.
*
* Sumber crosswalk BPS MFD:
*   Step 1:  village_crosswalk_1998_2013/ (dbf)  -> 2005, 2008, 2011, map_2013_to_2003
*   Step 2:  village_crosswalk_2010_2015/ (dbf)  -> 2011 suplemen, 2014
*   Step 2b: village_crosswalk_2013_2018/ (xls)  -> 2018 (direct ID2018->ID2013->2003)
*   Step 3:  histori 2014-2021 + hirarki_desa   -> 2018 suplemen, 2021 (chain 7 langkah)
*   Step 4:  MFD name-bridge (2024->pre-2022) + 2021 chain -> 2024
*   Step 5:  2003 self-mapping + direct-stable fallback
*
* Output: 3. temp/chain_crosswalk_to_2003.csv
*   Kolom: wave_id (10-digit str), id_parent_2003 (10-digit str),
*           year_podes (int), match_method (str)
*
* CATATAN KRITIS -- nama desa yang kosong:
*   - PODES 2005 CSV: nm_desa, nm_kec, nm_kab, nm_prov SEMUA KOSONG
*     -> reclink2 (Tier 3-5) tidak akan bekerja untuk 2005 unmatched
*     -> Kita derive nama/konteks dari kode ID (digit parsing)
*   - PODES 2008/2011 beberapa provinsi juga punya nama parsial kosong
*     -> Gunakan digit parsing sebagai fallback untuk nm_kec/nm_kab
*   - Tier 6 export: selalu isi nm_prov/nm_kab/nm_kec dari kode kalau kosong
********************************************************************************

version 19
set more off
* Log ditangani oleh batch mode (-b) -- tidak perlu log using internal
* Output akan masuk ke run_crosswalk.log (atau log yang ditentukan caller)

cd "/Users/billytulungen/PhD Project/2. paper 1/"

* -- Folder shortcuts ----------------------------------------------------------
local CW98  "00. rawdata/Crosswalks/village_crosswalk_1998_2013/"
local CW10  "00. rawdata/Crosswalks/village_crosswalk_2010_2015/"
local CW14  "00. rawdata/Crosswalks/village_crosswalk_2014_2021/"
local HIST  `"00. rawdata/Crosswalks/village_crosswalk_2014_2021/Histori desa 2014 2021/"'
local CW20  "00. rawdata/Crosswalks/village_crosswalk_2020_2024/"
local PDS   "00. rawdata/PODES"

di ""
di "================================================================"
di "BUILD CHAIN CROSSWALK (full Stata) -- dimulai: $S_TIME"
di "================================================================"


********************************************************************************
**# STEP 1: village_crosswalk_1998_2013 -- semua 35 province DBFs
* Kolom yang dibutuhkan: ID2003, ID2005, IDPODES (2008), IDPODES11/ID_PODES11 (2011),
*                         ID2013_1 (untuk map ke langkah berikutnya)
*
* CATATAN kolom PODES 2011:
*   - 27 province files: pakai IDPODES11 (tanpa underscore)
*   - 8 province files (12,14,15,16,19,21,31 + lainnya): pakai ID_PODES11
*   - 1 file (13_2005_2013_1.dbf = Sumbar): tidak ada kolom podes11 sama sekali
*   - Setelah append dengan force, normalize: gabungkan kedua kolom ke idpodes11
********************************************************************************

di ""
di "STEP 1: Loading village_crosswalk_1998_2013..."

local files_98_13 : dir "`CW98'" files "*.dbf"
di "  Ditemukan `: word count `files_98_13'' DBF files"

local isfirst = 1
foreach f of local files_98_13 {
    qui import dbase "`CW98'`f'", clear case(lower)

    * Normalize PODES-2011 column: rename id_podes11 -> idpodes11 jika ada underscore
    capture rename id_podes11 idpodes11

    if `isfirst' {
        tempfile raw_98_13
        qui save `raw_98_13'
        local isfirst = 0
    }
    else {
        * force: kolom yang tidak ada di salah satu file -> diisi missing
        qui append using `raw_98_13', force
        qui save `raw_98_13', replace
    }
}

use `raw_98_13', clear
di "  Total record setelah append: " _N

* Setelah append dengan force: bisa ada kolom id_podes11 SEKALIGUS idpodes11
* (tergantung urutan file yang di-append). Gabungkan ke satu kolom idpodes11.
capture confirm variable id_podes11
if !_rc {
    capture confirm variable idpodes11
    if !_rc {
        * Kedua kolom ada -- isi idpodes11 dari id_podes11 jika masih kosong
        replace idpodes11 = id_podes11 ///
            if (mi(idpodes11) | idpodes11 == "" | idpodes11 == "0000000000") ///
            & !mi(id_podes11) & id_podes11 != "" & id_podes11 != "0000000000"
    }
    else {
        * Hanya id_podes11 yang ada (tidak ada idpodes11) -- rename
        rename id_podes11 idpodes11
    }
    capture drop id_podes11
}

* Jika kolom idpodes11 belum ada sama sekali (edge case), buat kosong
capture confirm variable idpodes11
if _rc gen idpodes11 = ""

* Filter ke desa-level berdasarkan ID2003
* is_village: panjang 10 karakter, posisi 8-10 bukan "000" (bukan kecamatan)
*             posisi 5-10 bukan "000000" (bukan provinsi-level)
keep if strlen(id2003) == 10
keep if substr(id2003, 8, 3) != "000"
keep if substr(id2003, 5, 6) != "000000"
di "  Record desa-level: " _N

* Simpan hanya kolom yang dibutuhkan (id2002 dibutuhkan oleh Step 1b rescue map)
keep id2002 id2003 id2005 idpodes idpodes11 id2013_1
tempfile master_98_13
save `master_98_13'

* -- xw_2005: ID2005 -> ID2003 -------------------------------------------------
preserve
    keep id2003 id2005
    rename id2005 wave_id
    rename id2003 id_parent_2003
    * Filter: wave_id harus valid desa-level
    keep if strlen(wave_id) == 10
    keep if substr(wave_id, 8, 3) != "000"
    keep if !mi(wave_id) & wave_id != "" & wave_id != "0000000000"
    gen int year_podes = 2005
    gen str20 match_method = "chain_bps"
    * Deduplicate: satu wave_id -> satu parent (keep first = paling awal di DBF)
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
    di "  2008 mappings (dari 1998-2013 IDPODES): " _N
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
* Digunakan sebagai jembatan di Step 2 (2011-suplemen & 2014)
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
    di "  map_2013_to_2003: " _N " entri"
restore


********************************************************************************
**# STEP 1b: Build rescue map — remap ID2003 ghost parents → ID2002 orphan parents
* Problem: PODES 2003 surveyed Aug 2002; iddesa_gab uses ID2002 codes.
*   build_chain_crosswalk uses ID2003 as id_parent_2003 for 2005+ chains.
*   Villages where ID2002 ≠ ID2003: orphan (id=ID2002, year=2003 only) +
*   ghost (id=ID2003, year=2005-2024 only) → neither balanced.
* Fix: remap all ghost entries back to orphan parent after final assembly.
********************************************************************************

di ""
di "STEP 1b: Building ID2002-rescue map..."

* Load PODES 2003 raw IDs — these are the canonical id_parent_2003 values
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

* Build rescue map: id2003 (ghost) → id2002 (orphan/PODES-2003-raw)
use `master_98_13', clear
keep id2002 id2003
keep if strlen(id2002)==10 & substr(id2002,8,3)!="000"
keep if strlen(id2003)==10 & substr(id2003,8,3)!="000"
keep if id2002 != id2003              // only rows where code changed 2002→2003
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
di "  Rescue map entries (ghost → orphan): " r(N)
tempfile rescue_map
save `rescue_map'


********************************************************************************
**# STEP 2: village_crosswalk_2010_2015 -- 35 province DBFs
* Build:
*   xw_2011_b  : ID2011_1 -> ID2013_1 -> ID2003 (suplemen untuk 2011)
*   xw_2014    : IDPODES14 -> ID2013_1 -> ID2003
*   map_p14_to_2003 : lookup PODES14 -> 2003 (dipakai di Step 3)
********************************************************************************

di ""
di "STEP 2: Loading village_crosswalk_2010_2015..."

local files_10_15 : dir "`CW10'" files "*.dbf"
di "  Ditemukan `: word count `files_10_15'' DBF files"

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

* Filter ke desa-level pada ID2013_1
keep if strlen(id2013_1) == 10
keep if substr(id2013_1, 8, 3) != "000"
keep if !mi(id2013_1) & id2013_1 != "" & id2013_1 != "0000000000"
di "  Record desa-level: " _N

keep id2011_1 id2013_1 idpodes14
tempfile master_10_15
save `master_10_15'

* -- xw_2011_b: ID2011_1 -> ID2013_1 -> ID2003 ---------------------------------
preserve
    keep id2011_1 id2013_1
    keep if strlen(id2011_1) == 10 & substr(id2011_1, 8, 3) != "000"
    keep if !mi(id2011_1) & id2011_1 != "" & id2011_1 != "0000000000"
    * Merge ke map_2013_to_2003 untuk dapat ID2003
    rename id2013_1 key
    merge m:1 key using `map_2013_to_2003', keepusing(val) keep(1 3) nogen
    * Fallback: jika id2013_1 tidak ada di map -> pakai id2013_1 sendiri sebagai parent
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
    di "  2011 suplemen (2010-2015 via 2013->2003): " _N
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

* -- Gabungkan xw_2011: prioritaskan xw_2011_a, suplemen dengan xw_2011_b ----
use `xw_2011_a', clear
append using `xw_2011_b'
* Prioritas: chain_bps dari file 1998-2013 (xw_2011_a) didahulukan
bysort wave_id (year_podes): keep if _n == 1
tempfile xw_2011
save `xw_2011'
di "  2011 GABUNGAN: " _N


********************************************************************************
**# STEP 2b: village_crosswalk_2013_2018 -- ID2018 → ID2013 → ID2003 (DIRECT)
* Source: 00. rawdata/Crosswalks/village_crosswalk_2013_2018/desa_2013_2018_1.xls
* 65,535 rows; ID columns numeric — convert to 10-digit zero-padded string.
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

* Filter to desa-level (not prov/kab/kec aggregates)
keep if strlen(id2018_str) == 10 & substr(id2018_str, 8, 3) != "000"
keep if !mi(id2013_str) & id2013_str != "" & id2013_str != "0000000000"
di "  Desa-level records: " _N

* Bridge: id2013_1 -> id_parent_2003 via map_2013_to_2003
rename id2013_str key
merge m:1 key using `map_2013_to_2003', keepusing(val) keep(1 3) nogen
* Fallback: id2013_1 itself is already a 2003-boundary ID -> use directly
replace val = key if mi(val) | val == ""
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
* Bangun lookup maps individual (masing-masing disimpan sebagai tempfile):
*   map_2018_to_2014 : DESA2018_1 -> DESA2014_2     (dari histori)
*   map_18_2_to_18_1 : DESA2018_2 -> DESA2018_1     (dari histori)
*   map_19_2_to_18_2 : DESA2019_2 -> DESA2018_2     (dari histori)
*   map_20_1_to_19_2 : DESA2020_1 -> DESA2019_2     (dari hirarki_2019_2020)
*   map_20_2_to_20_1 : DESA2020_2 -> DESA2020_1     (dari hirarki_2020)
*   map_21_1_to_20_2 : DESA2021_1 -> DESA2020_2     (dari hirarki_2021)
*
* Kemudian build xw_2018 dan xw_2021 menggunakan sequential merge.
*
* CATATAN: histori Excel memiliki semua nama desa (NMDS*) -- tidak ada masalah
* nama kosong di file ini. Yang kosong hanya di PODES CSV.
********************************************************************************

di ""
di "STEP 3: Loading histori + hirarki files..."

* -- Load histori Excel: DESA2014_2, DESA2018_1, DESA2018_2, DESA2019_2 ------
import excel `"`HIST'data_histori_2014_2_hingga_2019_2.xlsx"', ///
    firstrow case(upper) clear

* Pastikan semua kolom ID adalah string 10-digit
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

* Filter: DESA2014_2 harus valid desa-level
keep if strlen(DESA2014_2) == 10
keep if substr(DESA2014_2, 8, 3) != "000"
keep if DESA2014_2 != "" & !mi(DESA2014_2)
di "  Histori record (desa-level): " _N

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
di "  map_2018->2014: " _N " entri"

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
di "  map_18_2->18_1: " _N " entri"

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
di "  map_19_2->18_2: " _N " entri"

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
di "  map_20_1->19_2: " _N " entri"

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
di "  map_20_2->20_1: " _N " entri"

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
di "  map_21_1->20_2: " _N " entri"

* -- xw_2018: DESA2018_1 -> 2014_2 -> IDPODES14 -> ID2003 ----------------------
use `map_2018_to_2014', clear     // key=DESA2018_1, val=DESA2014_2
rename key wave_id
rename val key                     // key = DESA2014_2 = IDPODES14 untuk merge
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
* Mulai dari semua DESA2021_1 dalam hirarki_desa_2021.dbf

import dbase "`CW14'hirarki_desa_2021.dbf", clear case(lower)
keep desa2021_1
keep if strlen(desa2021_1) == 10 & substr(desa2021_1, 8, 3) != "000"
keep if !mi(desa2021_1) & desa2021_1 != ""
rename desa2021_1 wave_id
bysort wave_id: keep if _n == 1
di "  Total 2021 IDs (dari hirarki): " _N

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

* Simpan full-chain results dulu
drop if mi(id_parent_2003) | id_parent_2003 == ""
gen int year_podes = 2021
gen str20 match_method = "chain_bps"
bysort wave_id (id_parent_2003): keep if _n == 1
tempfile xw_2021_full
save `xw_2021_full'
di "  2021 full-chain: " _N

* -- Fallback 2021: asumsikan DESA2021_1 = DESA2018_1 untuk yang belum resolve -
* Banyak desa yang kode 2021 = kode 2018 (stable, tidak mekar).
* Rantai lengkap seringkali putus di hirarki karena ketidaklengkapan file BPS,
* padahal desanya sebenarnya sama. Strategi: coba 2021 -> 2018 langsung.

import dbase "`CW14'hirarki_desa_2021.dbf", clear case(lower)
keep desa2021_1
keep if strlen(desa2021_1) == 10 & substr(desa2021_1, 8, 3) != "000"
keep if !mi(desa2021_1) & desa2021_1 != ""
rename desa2021_1 wave_id
bysort wave_id: keep if _n == 1

* Exclude yang sudah di-resolve oleh full-chain
merge m:1 wave_id using `xw_2021_full', keepusing(id_parent_2003) keep(1 3) nogen
keep if mi(id_parent_2003)   // hanya yang belum resolved
drop id_parent_2003

* Coba: wave_id (2021) = DESA2018_1 -> DESA2014_2 -> ID2003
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
di "  2021 fallback (asumsikan = 2018): +" _N " desa"

* Gabungkan: full-chain didahulukan
append using `xw_2021_full'
bysort wave_id (match_method): keep if _n == 1   // chain_bps < chain_bps_fallback (alpha)
* Balik: prioritaskan chain_bps (full) atas chain_bps_fallback
gen _pri = (match_method == "chain_bps")
bysort wave_id (_pri): keep if _n == _N
drop _pri
tempfile xw_2021
save `xw_2021'
di "  2021 FINAL: " _N

* Buat map_2021_to_2003 untuk dipakai di Step 4
use `xw_2021', clear
rename wave_id key
rename id_parent_2003 val
keep key val
bysort key (val): keep if _n == 1
tempfile map_2021_to_2003
save `map_2021_to_2003'


********************************************************************************
**# STEP 4: Build 2024 crosswalk
* Metode: MFD name-bridge (2024 -> pre-2022 stable ID) -> 2021 chain -> ID2003
*
* MASALAH kab-level recode lama (Papua 9xxx -> 9xxx):
*   Recode hanya ganti 4 digit pertama (prov+kab) tapi kec/desa suffix
*   di provinsi baru BERBEDA total dari kab induk -> mismatch 100%.
*   Contoh: 9201010001 -> recode -> 9108010001, tapi kec "010" tidak ada di kab 9108.
*
* SOLUSI: gunakan MFD name-based bridge
*   1. Stable IDs (ada di MFD2022 langsung) -> langsung ke map_2021_to_2003
*   2. Changed IDs (Papua baru, pemekaran lain) -> lookup MFD2024 names
*      -> match names ke MFD2022 -> dapat old ID -> ke map_2021_to_2003
*   3. Kalimantan Utara (6501-6571): bridge returns same 65xx ID (stable sejak 2012)
*      -> tidak perlu recode terpisah
*
* File pre-generated oleh Python (00. rawdata/Crosswalks/village_crosswalk_2020_2024/):
*   mfd_namexw_2024_to_stable_v2.csv -> id2024 (10dig) | id_stable (10dig)
*   v2: year-by-year chain 2024->2023->2022->2021->stable
*       handles pemekaran desa/kec/kab/prov di semua provinsi
*
* Coverage v2: 99.47% (83,650/84,099) vs v1 96.1%
* Sisa 0.53% (~449 desa) = genuinely new post-2021 (NTT, Sumbar, Riau, Jambi)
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
di "  2024 IDs dari iddesa_gab: " _N

* -- 4b: MFD name-bridge (Papua baru & semua provinsi changed ID) --------------
* File pre-generated: id2024 -> id_stable (pre-2022 stable code via name match)
* Hanya untuk ID yang NOT sudah dalam MFD 2022 stable stock.
preserve
    import delimited "`CW20'mfd_namexw_2024_to_stable_v2.csv", ///
        clear varnames(1) stringcols(_all)
    * Pastikan 10-digit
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
* Gunakan: val_stable jika tersedia, else key (sudah stable langsung)
gen str10 id_for_chain = val_stable
replace  id_for_chain = key if mi(id_for_chain) | id_for_chain == ""
rename key wave_id
drop val_stable

* -- 4d: Chain ke map_2021_to_2003 -------------------------------------------
rename id_for_chain key
merge m:1 key using `map_2021_to_2003', keepusing(val) keep(1 3) nogen
rename val id_parent_2003
drop key

count if mi(id_parent_2003)
di "  2024 unmatched setelah MFD-bridge+chain: " r(N)

drop if mi(id_parent_2003) | id_parent_2003 == ""
gen int year_podes = 2024
gen str20 match_method = "chain_bps"
bysort wave_id (id_parent_2003): keep if _n == 1
tempfile xw_2024
save `xw_2024'
di "  2024 FINAL (dari MFD-bridge+chain 2021->2003): " _N

* -- 4e: Suplemen sisa unmatched via MFD2021 extended map ---------------------
* Desa yang benar-benar baru (post-2022, ~773 desa) -- coba via MFD2021 sebagai
* safety net terakhir.
capture {
    local mfd21 : dir "`CW20'" files "mfd_2021*.csv"
    if "`mfd21'" != "" {
        local f21 : word 1 of `mfd21'

        * Load MFD 2021 -> extended map ke 2003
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

        * Ambil desa yang masih unmatched dari xw_2024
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

        * Untuk desa baru: coba MFD2021 langsung (kalau ID sama persis)
        gen str10 key_mfd21 = wave_id
        merge m:1 key_mfd21 using `map_mfd21_ext', keepusing(val_mfd21) keep(1 3) nogen
        rename val_mfd21 id_parent_2003
        drop key_mfd21
        drop if mi(id_parent_2003) | id_parent_2003 == ""
        gen int year_podes = 2024
        gen str20 match_method = "chain_bps_mfd21"
        bysort wave_id (id_parent_2003): keep if _n == 1
        local n_supp = _N
        di "  MFD2021 suplemen: +" `n_supp' " desa tambahan"
        if `n_supp' > 0 {
            append using `xw_2024'
            bysort wave_id (match_method): keep if _n == 1
            save `xw_2024', replace
            di "  2024 FINAL (setelah MFD2021 suplemen): " _N
        }
    }
}


********************************************************************************
**# STEP 5: 2003 self-mapping + direct-stable fallback
* 5a: Semua ID di PODES 2003 -> map ke diri sendiri
* 5b: Wave ID yang sama dengan ID 2003 (desa stable, tidak mekar) tapi
*     belum masuk chain -> tambahkan sebagai "direct_stable"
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

* Simpan universe ID 2003
keep wave_id
bysort wave_id: keep if _n == 1
tempfile universe_2003
save `universe_2003'

* -- Combine awal sebelum Step 5b ---------------------------------------------
use `xw_2003', clear
foreach yr in 2005 2008 2011 2014 2018 2021 2024 {
    append using `xw_`yr''
}
duplicates drop wave_id year_podes, force
tempfile all_xw_pre5b
save `all_xw_pre5b'

* -- 5b: Direct-stable fallback -----------------------------------------------
* Untuk setiap wave: cari ID yang (1) sama dengan ID di universe 2003
* dan (2) belum masuk crosswalk untuk wave itu -> tambahkan sebagai stable

foreach yr in 2005 2008 2011 2014 2018 2021 2024 {

    * Load semua IDs dari iddesa_gab CSV wave ini
    import delimited "`PDS'/PODES `yr'/podes`yr'_iddesa_gab.csv", ///
        clear varnames(1) stringcols(_all)

    * Cari kolom iddesa_gab (nama kolom bisa sedikit beda antar wave)
    cap rename iddesa_gab wave_id
    capture confirm variable wave_id
    if _rc {
        * Fallback: kolom pertama yang mengandung "iddesa" atau "id_desa"
        ds
        foreach v of varlist * {
            local vl = lower("`v'")
            if strpos("`vl'", "iddesa") | strpos("`vl'", "id_desa") {
                rename `v' wave_id
                continue, break
            }
        }
    }

    * Pastikan string 10-digit
    cap tostring wave_id, replace force
    replace wave_id = string(real(wave_id), "%010.0f") ///
        if !mi(real(wave_id)) & strlen(wave_id) < 10

    keep if strlen(wave_id) == 10 & substr(wave_id, 8, 3) != "000"
    keep if !mi(wave_id) & wave_id != ""
    keep wave_id
    bysort wave_id: keep if _n == 1

    * Cek apakah wave_id ada di universe 2003 (stable village)
    merge m:1 wave_id using `universe_2003', keep(3) nogen
    * ini adalah desa yang ID-nya sama dengan ID 2003

    * Exclude yang sudah ada di crosswalk untuk wave ini
    gen int year_podes = `yr'
    merge m:1 wave_id year_podes using `all_xw_pre5b', ///
        keepusing(id_parent_2003) keep(1 3) nogen
    keep if mi(id_parent_2003)  // hanya yang belum ada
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
        di "  `yr': 0 stable villages baru (semua sudah covered chain)"
    }
}

use `all_xw_pre5b', clear
duplicates drop wave_id year_podes, force

* ── PRE-RESCUE BALANCE DIAGNOSTIC ────────────────────────────────────────────
di ""
di "=== PRE-RESCUE BALANCE CHECK (before Step 5c) ==="
use `xw_2003', clear
count
local base_pre = r(N)
di "  2003 base: " `base_pre'
use `all_xw_pre5b', clear
duplicates drop wave_id year_podes, force
bysort id_parent_2003: gen int _npre = _N
bysort id_parent_2003 (year_podes): gen _fst = (_n==1)
count if _npre==8 & _fst
di "  Pre-rescue n_waves==8: " r(N) " (" ///
   string(r(N)/`base_pre'*100, "%5.1f") "% of 2003 base)"
count if _npre==1 & _fst
di "  Pre-rescue n_waves==1 (orphans): " r(N)
bysort id_parent_2003 (year_podes): gen int _yr1pre = year_podes[1]
count if _yr1pre > 2003 & _fst
di "  Pre-rescue ghosts (no 2003 entry): " r(N)
drop _npre _fst _yr1pre
di "=== END PRE-RESCUE DIAGNOSTIC ==="
di ""
* ─────────────────────────────────────────────────────────────────────────────

********************************************************************************
**# STEP 5c: Targeted rescue — confirmed orphan 2003 entries only
* Both forward (remap all ghost 2005+) and reverse (remap all 2003 orphans)
* approaches disrupted already-balanced parents. The fix: derive true orphans
* and true ghosts DIRECTLY from the assembled crosswalk, then only rescue
* confirmed pairs where: (a) the 2003 parent is TRULY 2003-only (n_waves==1),
* and (b) the linked ghost parent is TRULY absent from 2003.
* Only the 2003 entry gets remapped → 2005+ entries stay untouched.
********************************************************************************

di ""
di "STEP 5c: Computing targeted rescue from assembled crosswalk..."

* A: True orphans = id_parent_2003 with ONLY year_podes==2003 (n_waves==1)
bysort id_parent_2003 (year_podes): gen int _nw  = _N
bysort id_parent_2003 (year_podes): gen int _yr1 = year_podes[1]

preserve
    keep if _yr1 == 2003 & _nw == 1
    keep id_parent_2003
    duplicates drop id_parent_2003, force
    rename id_parent_2003 rescue_parent      // orphan ID (ID2002)
    tempfile true_orphans
    save `true_orphans'
    qui count
    di "  True orphans (2003-only parents): " r(N)
restore

* B: True ghosts = id_parent_2003 with NO year_podes==2003 entry at all
preserve
    keep if _yr1 > 2003
    keep id_parent_2003
    duplicates drop id_parent_2003, force
    rename id_parent_2003 ghost_check       // ghost ID (ID2003)
    tempfile true_ghosts
    save `true_ghosts'
    qui count
    di "  True ghosts (no 2003 entry): " r(N)
restore

drop _nw _yr1

* C: Filter DBF rescue_map to confirmed orphan→ghost pairs
preserve
    use `rescue_map', clear               // rescue_parent=ID2002, id_parent_2003=ID2003
    merge m:1 rescue_parent using `true_orphans', keep(3) nogen   // orphan must be true orphan
    rename id_parent_2003 ghost_check
    merge m:1 ghost_check using `true_ghosts', keep(3) nogen      // ghost must be true ghost
    rename ghost_check    id2003_target   // confirmed ghost = new unified parent
    rename rescue_parent  id_parent_2003  // orphan ID = current id in 2003 crosswalk entries
    bysort id_parent_2003: keep if _n==1
    tempfile targeted_rescue
    save `targeted_rescue'
    qui count
    di "  Targeted rescue pairs (confirmed orphan→ghost): " r(N)
restore

* D: Remap ONLY year_podes==2003 entries that are true orphans
merge m:1 id_parent_2003 using `targeted_rescue', ///
    keepusing(id2003_target) keep(1 3) nogen
qui count if !mi(id2003_target) & year_podes == 2003
di "  2003 orphan entries remapped to ghost parent: " r(N)
replace id_parent_2003 = id2003_target if !mi(id2003_target) & year_podes == 2003
drop id2003_target
* Re-deduplicate: ghost now gains a 2003 wave entry (from remapped orphan)
bysort wave_id year_podes (id_parent_2003): keep if _n==1
di "  Total crosswalk rows after rescue: " _N

* Save post-rescue data so Step 6 exports the correct (rescued) crosswalk
tempfile post_rescue
save `post_rescue'


********************************************************************************
**# STEP 6: Diagnostics + Save CSV
********************************************************************************

di ""
di "STEP 6: Diagnostics dan save output..."
di "  Total rows crosswalk: " _N

* -- Distribusi per wave -------------------------------------------------------
tab year_podes

* -- Match method distribution -------------------------------------------------
tab match_method

* -- Balanced panel check -----------------------------------------------------
* Berapa id_parent_2003 yang muncul di semua 8 wave?

* Get base 2003 size from self-mapping tempfile
use `xw_2003', clear
count
local base_2003 = r(N)
di "  Base 2003 (podes2003_iddesa_gab): `base_2003' desa"

* Use post-rescue data (NOT all_xw_pre5b) for diagnostics and export
use `post_rescue', clear
bysort id_parent_2003: gen n_waves = _N
bysort id_parent_2003 (year_podes): gen _first = (_n == 1)
count if n_waves == 8 & _first
local n_balanced = r(N)
di ""
di "=== BALANCED PANEL DIAGNOSTICS ==="
di "  Parents n_waves==8: `n_balanced' (" ///
    string(`n_balanced'/`base_2003'*100, "%5.1f") "% of 2003 base)"
count if n_waves < 8 & _first
di "  Parents n_waves<8 : " r(N)
count if n_waves == 1 & _first
di "  Parents n_waves==1 : " r(N)
drop n_waves _first

* -- Save crosswalk CSV --------------------------------------------------------
sort year_podes wave_id
order wave_id id_parent_2003 year_podes match_method

export delimited "3. temp/chain_crosswalk_to_2003.csv", replace
di ""
di "Crosswalk saved: 3. temp/chain_crosswalk_to_2003.csv"
di "Baris total: " _N

di ""
di "================================================================"
di "BUILD CHAIN CROSSWALK SELESAI: $S_TIME"
di "================================================================"


********************************************************************************
**# LAMPIRAN: Catatan nama desa kosong per wave
* PODES 2005: nm_desa, nm_kec, nm_kab, nm_prov SEMUA KOSONG di CSV
*   Implikasi: reclink2 Tier 3-5 di Stage 1 tidak bisa memakai nama 2005
*   Solusi di Stage 1: derive konteks dari ID (digit parsing)
*
* PODES 2008: nm_kec dan nm_kab umumnya terisi, nm_desa kadang ada
*
* Untuk Tier 6 manual export (di clean_podes_0024.do Stage 1):
*   Nama yang kosong -> isi dengan kode numerik sebagai proxy:
*     nm_prov_proxy = substr(id_raw_str, 1, 2)
*     nm_kab_proxy  = substr(id_raw_str, 1, 4)
*     nm_kec_proxy  = substr(id_raw_str, 1, 7)
*   Ini memungkinkan grouping geografis meskipun nama teks tidak tersedia.
********************************************************************************
