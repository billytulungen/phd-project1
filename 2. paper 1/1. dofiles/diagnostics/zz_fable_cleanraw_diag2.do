********************************************************************************
* zz_fable_cleanraw_diag2.do
* FABLE AUDIT: raw wave files — conflict codings, coverage counts, fabrication tests
* Output: none (diagnostics only)
********************************************************************************
version 19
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
log using "2. log/zz_fable_cleanraw_diag2.log", replace text
local PDS "00. rawdata/PODES"

di "===== RAW FILE ROW COUNTS ====="
foreach f in "PODES 2003/podes03.dta" "PODES 2005/podes05.dta" ///
    "PODES 2008/podes08.dta" "PODES 2011/podes11.dta" ///
    "PODES 2014/podes14.dta" "PODES 2018/podes18.dta" ///
    "PODES 2021/podes21_desa_1.dta" "PODES 2021/podes21_desa_4.dta" ///
    "PODES 2024/podes2024_desa_01.dta" "PODES 2024/podes2024_desa_03.dta" {
    qui describe using "`PDS'/`f'", short
    di "`f' : N = " r(N) "  k = " r(k)
}

di "===== 2003: v1703 gate + v1704a subtype ====="
use v1703 v1704a using "`PDS'/PODES 2003/podes03.dta", clear
destring v1703 v1704a, replace
count
tab v1703, missing
tab v1704a, missing
tab v1703 v1704a, missing

di "===== 2005: r1202a gate + r1203a subtype + r911 mblphn + r902bk21 dist ====="
use r1202a r1203a r911 r902bk21 r902ck21 using "`PDS'/PODES 2005/podes05.dta", clear
destring r1202a r1203a r911 r902bk21 r902ck21, replace
count
tab r1202a, missing
tab r1203a, missing
tab r1202a r1203a, missing
di "--- r911 (mblphn source) missing check: gen mblphn=inlist(r911,1,2) has NO mi guard ---"
tab r911, missing
count if mi(r911)
di "--- r902bk21 dist_district_cap 2005 ---"
summ r902bk21, detail
count if mi(r902bk21)
count if r902bk21 >= 998 & !mi(r902bk21)
count if inlist(r902bk21,98,99)

di "===== 2008: r1201a gate + subtype counts ====="
use r1201a r1201ba_ r1201bb_ r1201bf_ r1201bc_ r1201bd_ using "`PDS'/PODES 2008/podes08.dta", clear
destring r1201a r1201ba_ r1201bb_ r1201bf_ r1201bc_ r1201bd_, replace ignore(" ")
count
tab r1201a, missing
summ r1201ba_ r1201bb_ r1201bf_ r1201bc_ r1201bd_
di "--- gate==1 but all communal subtypes 0/missing (non-communal only) ---"
count if r1201a == 1
count if r1201a == 1 & !(r1201ba_ > 0 & !mi(r1201ba_)) & !(r1201bb_ > 0 & !mi(r1201bb_)) & !(r1201bf_ > 0 & !mi(r1201bf_))

di "===== 2011: r1301a gate + subtype counts ====="
use r1301a r1301b1k2 r1301b2k2 r1301b6k2 r1301b3k2 using "`PDS'/PODES 2011/podes11.dta", clear
destring r1301a r1301b1k2 r1301b2k2 r1301b6k2 r1301b3k2, replace
count
tab r1301a, missing
summ r1301b1k2 r1301b2k2 r1301b6k2 r1301b3k2
count if r1301a == 1
count if r1301a == 1 & !(r1301b1k2 > 0 & !mi(r1301b1k2)) & !(r1301b2k2 > 0 & !mi(r1301b2k2)) & !(r1301b6k2 > 0 & !mi(r1301b6k2))

di "===== 2014: r1301a + r1301b1_ b2_ b6_ ====="
use r1301a r1301b1_ r1301b2_ r1301b6_ using "`PDS'/PODES 2014/podes14.dta", clear
destring r1301a r1301b1_ r1301b2_ r1301b6_, replace
count
tab r1301a, missing
summ r1301b1_ r1301b2_ r1301b6_

di "===== 2018: r1301a + subtypes ====="
use r1301a r1301b1k2 r1301b2k2 r1301b6k2 using "`PDS'/PODES 2018/podes18.dta", clear
destring r1301a r1301b1k2 r1301b2k2 r1301b6k2, replace
count
tab r1301a, missing
summ r1301b1k2 r1301b2k2 r1301b6k2

di "===== 2021: conflict vars in desa_4 (raw form) ====="
use r101 r102 r103 r104 r1301a r1301b1k2 r1301b2k2 r1301b6k2 using "`PDS'/PODES 2021/podes21_desa_4.dta", clear
count
di "--- raw type of r1301a before destring ---"
describe r1301a r1301b1k2 r1301b2k2 r1301b6k2
cap confirm string variable r1301a
if !_rc {
    di "--- string values that will NOT destring cleanly ---"
    count if !regexm(r1301a, "^[0-9 ]*$") & !mi(r1301a)
    tab r1301a, missing
}
else tab r1301a, missing
destring r1301a r1301b1k2 r1301b2k2 r1301b6k2, replace force
tab r1301a, missing
summ r1301b1k2 r1301b2k2 r1301b6k2

di "===== 2024: conflict vars in desa_03 (raw form) ====="
use r101 r102 r103 r104 r1301a r1301b1k2 r1301b2k2 r1301b6k2 using "`PDS'/PODES 2024/podes2024_desa_03.dta", clear
count
describe r1301a r1301b1k2 r1301b2k2 r1301b6k2
cap confirm string variable r1301a
if !_rc {
    count if !regexm(r1301a, "^[0-9 ]*$") & !mi(r1301a)
}
destring r1301a r1301b1k2 r1301b2k2 r1301b6k2, replace force
tab r1301a, missing
summ r1301b1k2 r1301b2k2 r1301b6k2

di "===== DUPLICATES in preaggregate: which wave, which ids ====="
use id_raw_str id_parent_2003 year_podes pop conflict_intergroup using "3. temp/podes_full_preaggregate.dta", clear
duplicates tag id_raw_str year_podes, gen(dup)
tab year_podes if dup > 0
di "--- do duplicate rows share the same parent? (double-count risk in collapse sum) ---"
bysort id_raw_str year_podes (id_parent_2003): gen byte same_parent = (id_parent_2003[1] == id_parent_2003[_N]) if dup > 0
tab same_parent if dup > 0
di "--- sample of duplicate ids ---"
gsort -dup id_raw_str year_podes
list id_raw_str year_podes id_parent_2003 pop conflict_intergroup in 1/20, noobs

log close
