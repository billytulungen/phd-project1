********************************************************************************
* zz_fable2c_diag1.do
* Fable-2c audit: settle Part A open items 1-4 from 2026-07-31 clean-raw audit
*   (1) PODES 2003 v1704a category-5 meaning (raw distribution)
*   (2) PODES 2005 dist 98/99 heap: top-code vs genuine (raw + cross-wave tests)
*   (3) PODES 2008 n_schl_prm 6,531 missing root cause (raw r601b_2 pattern)
*   (4) PODES 2024 non-communal conflict subtype columns (raw desa_03)
* Output: none (read-only diagnostics; log only)
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
* Akar proyek: hormati variabel lingkungan PROJECT_ROOT bila diset, jika tidak
* pakai jalur penulis. Ditambahkan 2026-08-25 supaya replikator tidak perlu
* menyunting ratusan berkas. CATATAN: Stata membaca env lewat sintaks
* `: environment NAMA`; "$PROJECT_ROOT" adalah makro global Stata, bukan env.
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/zz_fable2c_diag1.log", replace text

local PDS "00. rawdata/PODES"

*=======================================================================
di as res _n "===== ITEM 1: PODES 2003 v1704a categories (raw) ====="
*=======================================================================
use v1703 v1704a using "`PDS'/PODES 2003/podes03.dta", clear
destring v1703 v1704a, replace
di "--- gate v1703 ---"
tab v1703, m
di "--- v1704a among gate-positive (v1703==1) ---"
tab v1704a if v1703 == 1, m
count if v1703 == 1
local gate03 = r(N)
count if v1703 == 1 & v1704a == 5
di "cat5 share of gate-positive: " %5.2f 100*r(N)/`gate03' "%"

*=======================================================================
di as res _n "===== ITEM 2: PODES 2005 distance 98/99 heap (raw) ====="
*=======================================================================
use r902bk21 r902bk22 r902bk3 r902bk4 r902ck21 id r101b using ///
    "`PDS'/PODES 2005/podes05.dta", clear
destring r902bk21 r902bk22 r902bk3 r902bk4 r902ck21, replace

di "--- 2a. frequency ladder 90..110 (heap shape test) ---"
forvalues k = 90/110 {
    quietly count if r902bk21 == `k'
    di "  dist == `k' : " r(N)
}
count if inlist(r902bk21,98,99)
di "  total at 98/99: " r(N)
count
di "  total obs: " r(N)
summ r902bk21, detail

di "--- 2b. decimal companion r902bk22 at the heap vs elsewhere ---"
di "  heap rows (98/99):"
tab r902bk22 if inlist(r902bk21,98,99), m
di "  genuine-range rows (90-97, 100-110):"
tab r902bk22 if inrange(r902bk21,90,97) | inrange(r902bk21,100,110), m

di "--- 2c. travel time (min) r902bk3: heap vs same-distance band ---"
di "  travel time if dist in {98,99}:"
summ r902bk3 if inlist(r902bk21,98,99), detail
di "  travel time if dist in [90,97] or [100,110]:"
summ r902bk3 if inrange(r902bk21,90,97) | inrange(r902bk21,100,110), detail
di "  travel time if dist in [1,20]:"
summ r902bk3 if inrange(r902bk21,1,20), detail

di "--- 2d. heap share by province ---"
gen byte heap = inlist(r902bk21,98,99)
capture confirm string variable r101b
if !_rc destring r101b, gen(prov2n) force
else gen prov2n = r101b
tab prov2n heap, row m

di "--- 2e. transport cost r902bk4 heap vs bands ---"
summ r902bk4 if heap, detail
summ r902bk4 if inrange(r902bk21,90,110) & !heap, detail
summ r902bk4 if inrange(r902bk21,1,20), detail

di "--- 2f. nearest-other-district r902ck21 heap too? ---"
count if inlist(r902ck21,98,99)
count if !mi(r902ck21)

*=======================================================================
di as res _n "===== ITEM 2 cont: cross-wave test via pre-aggregate ====="
*=======================================================================
* 2005 heap villages were set missing in production; if 98/99 were genuine km,
* the same parent's 2008 distance should center near 98; if codes, it should
* look like the full distribution.
use id_raw_str id_parent_2003 year_podes dist_district_cap ///
    using "3. temp/podes_full_preaggregate.dta", clear
keep if inlist(year_podes, 2005, 2008)
keep if !mi(id_parent_2003) & id_parent_2003 != ""
collapse (mean) dist_district_cap, by(id_parent_2003 year_podes)
reshape wide dist_district_cap, i(id_parent_2003) j(year_podes)
rename dist_district_cap2005 d05
rename dist_district_cap2008 d08

di "--- parents with 2005 dist MISSING (heap + >=998): their 2008 dist ---"
summ d08 if mi(d05), detail
count if mi(d05) & !mi(d08)
count if mi(d05) & inrange(d08, 88, 110)
di "--- parents with 2005 dist in [90,97]U[100,110]: their 2008 dist ---"
summ d08 if (inrange(d05,90,97) | inrange(d05,100,110)), detail
di "--- parents with 2005 dist in [1,20]: their 2008 dist ---"
summ d08 if inrange(d05,1,20), detail
di "--- all parents: 2008 dist ---"
summ d08, detail

*=======================================================================
di as res _n "===== ITEM 3: PODES 2008 n_schl_prm missing root cause (raw) ====="
*=======================================================================
use "`PDS'/PODES 2008/podes08.dta", clear
di "--- which r601 vars exist ---"
describe r601*
capture describe r105 r104 r103 r102
capture destring r601b_2 r601b_3 r601a_2 r601c_2 r601d_2 r601a_3, replace

di "--- missing counts, public columns ---"
count
count if mi(r601b_2)
count if mi(r601a_2)
count if mi(r601c_2)
count if mi(r601d_2)
di "--- joint pattern: whole public block blank? ---"
count if mi(r601b_2) & mi(r601a_2) & mi(r601c_2) & mi(r601d_2)
count if mi(r601b_2) & !mi(r601a_2)
di "--- private cols among public-missing ---"
count if mi(r601b_2) & mi(r601b_3)
count if mi(r601b_2) & !mi(r601b_3)
di "--- do these villages answer neighbouring blocks? (health r604d_2) ---"
capture destring r604d_2, replace
count if mi(r601b_2) & mi(r604d_2)
count if mi(r601b_2) & !mi(r604d_2)
di "--- distance-to-school col r601b_4 (asked when count==0) ---"
capture destring r601b_4, replace
capture noisily count if mi(r601b_2) & !mi(r601b_4)
capture noisily summ r601b_4 if mi(r601b_2)
capture noisily count if !mi(r601b_2) & r601b_2 == 0
di "--- urban/rural + province of the missing group ---"
capture noisily tab r105 if mi(r601b_2), m
capture confirm variable prop
if !_rc {
    capture destring prop, replace
    tab prop if mi(r601b_2), m
}
else {
    capture noisily tab kode_prop if mi(r601b_2), m
    capture noisily tab r101 if mi(r601b_2), m
}

*=======================================================================
di as res _n "===== ITEM 4: PODES 2024 non-communal subtype columns (raw) ====="
*=======================================================================
use "`PDS'/PODES 2024/podes2024_desa_03.dta", clear
di "--- which r1301 vars exist ---"
describe r1301*
destring r1301a r1301b1k2 r1301b2k2 r1301b3k2 r1301b4k2 r1301b5k2 ///
         r1301b6k2 r1301b7k2, replace force

count if r1301a == 1
local gate24 = r(N)
di "gate-positive 2024: `gate24'"

gen byte communal = (r1301b1k2 > 0 & !mi(r1301b1k2)) | ///
                    (r1301b2k2 > 0 & !mi(r1301b2k2)) | ///
                    (r1301b6k2 > 0 & !mi(r1301b6k2))
count if r1301a == 1 & !communal
local nocomm = r(N)
di "gate-positive, NO communal subtype: `nocomm' (" %5.2f 100*`nocomm'/`gate24' "%)"

di "--- among gate-positive & no communal: which non-communal subtype? ---"
gen byte has_b3 = (r1301b3k2 > 0 & !mi(r1301b3k2))   // vs security forces
gen byte has_b4 = (r1301b4k2 > 0 & !mi(r1301b4k2))   // vs government
gen byte has_b5 = (r1301b5k2 > 0 & !mi(r1301b5k2))   // students
gen byte has_b7 = (r1301b7k2 > 0 & !mi(r1301b7k2))   // other
foreach v in b3 b4 b5 b7 {
    count if r1301a == 1 & !communal & has_`v'
    di "  has_`v' : " r(N)
}
count if r1301a == 1 & !communal & (has_b3 | has_b4 | has_b5 | has_b7)
di "  any non-communal subtype recorded: " r(N)
count if r1301a == 1 & !communal & !(has_b3 | has_b4 | has_b5 | has_b7)
di "  gate-positive but NO subtype at all: " r(N)

log close
