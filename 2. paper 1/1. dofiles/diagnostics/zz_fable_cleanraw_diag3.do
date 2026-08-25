********************************************************************************
* zz_fable_cleanraw_diag3.do
* FABLE AUDIT part 3: 2011-2024 raw conflict codings + duplicates + 2003 drops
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
log using "2. log/zz_fable_cleanraw_diag3.log", replace text
local PDS "00. rawdata/PODES"

di "===== 2011: r1301a gate + truncated subtype names (r1301b1k etc.) ====="
use r1301a r1301b1k r1301b2k r1301b3k r1301b6k using "`PDS'/PODES 2011/podes11.dta", clear
count
describe
cap destring r1301a, replace
tab r1301a, missing
summ r1301b1k r1301b2k r1301b3k r1301b6k
count if r1301a == 1
count if r1301a == 1 & !(r1301b1k > 0 & !mi(r1301b1k)) & !(r1301b2k > 0 & !mi(r1301b2k)) & !(r1301b6k > 0 & !mi(r1301b6k))

di "===== 2011 JORONG dbf (West Sumatra) ====="
import dbase "`PDS'/PODES 2011/PODES 2011 Jorong/DATA/podes_jorong_2011_d1.dbf", clear case(lower)
count
cap describe r1101a
import dbase "`PDS'/PODES 2011/PODES 2011 Jorong/DATA/podes_jorong_2011_d2.dbf", clear case(lower)
count
cap noi describe r1101a r1101bak2 r1101bbk2 r1101bfk2
cap noi destring r1101a, replace
cap noi tab r1101a, missing
cap noi summ r1101bak2 r1101bbk2 r1101bfk2

di "===== 2014: r1301a + r1301b1_ b2_ b6_ ====="
use r1301a r1301b1_ r1301b2_ r1301b6_ r1301b3_ using "`PDS'/PODES 2014/podes14.dta", clear
count
destring r1301a r1301b1_ r1301b2_ r1301b6_ r1301b3_, replace
tab r1301a, missing
summ r1301b1_ r1301b2_ r1301b3_ r1301b6_
count if r1301a == 1
count if r1301a == 1 & !(r1301b1_ > 0 & !mi(r1301b1_)) & !(r1301b2_ > 0 & !mi(r1301b2_)) & !(r1301b6_ > 0 & !mi(r1301b6_))

di "===== 2018: r1301a + subtypes ====="
use r1301a r1301b1k2 r1301b2k2 r1301b6k2 using "`PDS'/PODES 2018/podes18.dta", clear
count
destring r1301a r1301b1k2 r1301b2k2 r1301b6k2, replace
tab r1301a, missing
summ r1301b1k2 r1301b2k2 r1301b6k2

di "===== 2021: conflict vars in desa_4 ====="
use r101 r102 r103 r104 r1301a r1301b1k2 r1301b2k2 r1301b6k2 using "`PDS'/PODES 2021/podes21_desa_4.dta", clear
count
describe r1301a r1301b1k2 r1301b2k2 r1301b6k2
cap confirm string variable r1301a
if !_rc {
    di "r1301a IS STRING -- checking non-numeric values"
    count if !regexm(r1301a, "^[0-9 ]*$") & r1301a != ""
    count if r1301a == ""
}
destring r1301a r1301b1k2 r1301b2k2 r1301b6k2, replace force
tab r1301a, missing
summ r1301b1k2 r1301b2k2 r1301b6k2
count if r1301a == 1
count if r1301a == 1 & !(r1301b1k2 > 0 & !mi(r1301b1k2)) & !(r1301b2k2 > 0 & !mi(r1301b2k2)) & !(r1301b6k2 > 0 & !mi(r1301b6k2))

di "===== 2024: conflict vars in desa_03 ====="
use r101 r102 r103 r104 r1301a r1301b1k2 r1301b2k2 r1301b6k2 using "`PDS'/PODES 2024/podes2024_desa_03.dta", clear
count
describe r1301a r1301b1k2 r1301b2k2 r1301b6k2
cap confirm string variable r1301a
if !_rc {
    count if !regexm(r1301a, "^[0-9 ]*$") & r1301a != ""
    count if r1301a == ""
}
destring r1301a r1301b1k2 r1301b2k2 r1301b6k2, replace force
tab r1301a, missing
summ r1301b1k2 r1301b2k2 r1301b6k2
count if r1301a == 1
count if r1301a == 1 & !(r1301b1k2 > 0 & !mi(r1301b1k2)) & !(r1301b2k2 > 0 & !mi(r1301b2k2)) & !(r1301b6k2 > 0 & !mi(r1301b6k2))

di "===== DUPLICATES in preaggregate ====="
use id_raw_str id_parent_2003 year_podes pop conflict_intergroup using "3. temp/podes_full_preaggregate.dta", clear
duplicates tag id_raw_str year_podes, gen(dup)
tab year_podes if dup > 0
bysort id_raw_str year_podes (id_parent_2003): gen byte same_parent = (id_parent_2003[1] == id_parent_2003[_N]) if dup > 0
tab same_parent if dup > 0
gsort -dup id_raw_str year_podes
list id_raw_str year_podes id_parent_2003 pop conflict_intergroup dup in 1/24, noobs

di "--- duplicates: are they exact full-row copies of pop? -> double-count in (sum) ---"
keep if dup > 0
bysort id_raw_str year_podes: gen byte first = (_n == 1)
count if !first & !mi(pop)
di "  ^ non-first duplicate rows carrying non-missing pop (added twice by collapse sum)"
tab year_podes if !first & !mi(pop)

log close
