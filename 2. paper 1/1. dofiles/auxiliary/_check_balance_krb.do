********************************************************************************
* _check_balance_krb.do
* Cek balance rate panel terpisah untuk KRB (in_sample==1) vs non-KRB
* Pertanyaan: dari 7,588 desa yang hilang, berapa yang masuk zona seismik KRB?
* Output: match rate khusus KRB — angka relevan untuk analisis paper
********************************************************************************
version 19
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/_check_balance_krb.log", replace text

di _dup(70) "="
di "KRB BALANCE RATE CHECK  $S_DATE  $S_TIME"
di _dup(70) "="

* ── A. Load 2003 base parents ─────────────────────────────────────────────────
import delimited "3. temp/chain_crosswalk_to_2003.csv", ///
    clear varnames(1) stringcols(_all)
destring year_podes, replace force
keep if year_podes == 2003
keep id_parent_2003
duplicates drop id_parent_2003, force
di "Total 2003 base parents: " _N   // should be 68,816
tempfile base_2003
save `base_2003'

* ── B. Merge KRB flag (krb_medium_high: 1=KRB medium/high, 0=low/none) ───────
import delimited "4. cleandata/krb_flag_b2003.csv", ///
    clear varnames(1) stringcols(_all)
destring krb_medium_high krb_kelas_num, replace force
di "KRB flag rows: " _N
tempfile krb_flag
save `krb_flag'

use `base_2003', clear
merge 1:1 id_parent_2003 using `krb_flag', gen(_krb_merge) keep(1 3)
count if _krb_merge == 1
di "2003 base parents WITHOUT KRB flag (ID mismatch): " r(N)
drop _krb_merge
* Replace missing krb_medium_high with 0 (assume non-hazard if absent)
replace krb_medium_high = 0 if mi(krb_medium_high)

di ""
di "KRB distribution across 2003 base:"
tab krb_medium_high

tempfile base_krb
save `base_krb'

* ── C. Load panel balanced — unique parents ───────────────────────────────────
use "4. cleandata/podes_panel_harmonized.dta", clear
keep id_parent_2003
duplicates drop id_parent_2003, force
di "Unique parents dalam panel: " _N   // should be 61,228
tempfile in_panel
save `in_panel'

* ── D. Merge: 2003 base + KRB + panel status ──────────────────────────────────
use `base_krb', clear
merge 1:1 id_parent_2003 using `in_panel', gen(_in_panel)
* _in_panel==1: in 2003 base, NOT in panel (MISSING)
* _in_panel==3: in 2003 base AND in panel (OK)

gen byte in_panel = (_in_panel == 3)
gen byte missing  = (_in_panel == 1)

* ── E. Laporan utama ──────────────────────────────────────────────────────────
di _newline(1) _dup(60) "-"
di "E. BALANCE RATE: FULL vs KRB vs NON-KRB"
di _dup(60) "-"

* Full sample
quietly count
local total = r(N)
quietly count if in_panel
local in_pan = r(N)
quietly count if missing
local miss = r(N)
di ""
di "FULL SAMPLE:"
di "  Total 2003 base:  `total'"
di "  Dalam panel:      `in_pan'"
di "  Hilang:           `miss'"
di "  Balance rate:     " %5.2f `in_pan'/`total'*100 "%"

* KRB sample (in_sample == 1)
di ""
di "KRB MEDIUM/HIGH (in_sample == 1):"
quietly count if krb_medium_high == 1
local total_krb = r(N)
quietly count if krb_medium_high == 1 & in_panel == 1
local in_pan_krb = r(N)
quietly count if krb_medium_high == 1 & missing == 1
local miss_krb = r(N)
di "  Total KRB 2003 base:  `total_krb'"
di "  Dalam panel:          `in_pan_krb'"
di "  Hilang:               `miss_krb'"
di "  KRB balance rate:     " %5.2f `in_pan_krb'/`total_krb'*100 "%"

* Non-KRB sample
di ""
di "NON-KRB (in_sample == 0):"
quietly count if krb_medium_high == 0
local total_nonkrb = r(N)
quietly count if krb_medium_high == 0 & in_panel == 1
local in_pan_nonkrb = r(N)
quietly count if krb_medium_high == 0 & missing == 1
local miss_nonkrb = r(N)
di "  Total non-KRB 2003 base:  `total_nonkrb'"
di "  Dalam panel:              `in_pan_nonkrb'"
di "  Hilang:                   `miss_nonkrb'"
di "  Non-KRB balance rate:     " %5.2f `in_pan_nonkrb'/`total_nonkrb'*100 "%"

* ── F. Distribusi missing per KRB kelas ──────────────────────────────────────
di _newline(1) _dup(60) "-"
di "F. MISSING VILLAGES BY KRB KELAS"
di _dup(60) "-"

di ""
di "Semua 2003 base (total vs missing per kelas):"
table krb_kelas_num, stat(freq)

di ""
preserve
    keep if missing == 1
    di "Missing villages per KRB kelas:"
    table krb_kelas_num, stat(freq)
restore

* ── G. Nias check dalam KRB context ──────────────────────────────────────────
di _newline(1) _dup(60) "-"
di "G. NIAS (1201+1202) — STATUS KRB"
di _dup(60) "-"

gen str4 kode_kab = substr(id_parent_2003, 1, 4)
gen byte is_nias = inlist(kode_kab, "1201", "1202")

di ""
di "Nias villages (1201+1202):"
count if is_nias
di "  Total Nias 2003 base:  " r(N)
count if is_nias & krb_medium_high == 1
di "  Nias in KRB:           " r(N)
count if is_nias & missing == 1 & krb_medium_high == 1
di "  Nias KRB yang hilang:  " r(N)

* ── H. Papua check ───────────────────────────────────────────────────────────
di _newline(1) _dup(60) "-"
di "H. PAPUA (prov 91+94) — STATUS KRB"
di _dup(60) "-"

gen str2 kode_prov = substr(id_parent_2003, 1, 2)
gen byte is_papua = inlist(kode_prov, "91", "94", "95", "96")

di ""
di "Papua provinces villages:"
count if is_papua
di "  Total Papua 2003 base:   " r(N)
count if is_papua & krb_medium_high == 1
di "  Papua in KRB:            " r(N)
count if is_papua & missing == 1
di "  Papua total hilang:      " r(N)
count if is_papua & missing == 1 & krb_medium_high == 1
di "  Papua KRB yang hilang:   " r(N)

di _newline(1) _dup(70) "="
di "SELESAI  $S_DATE  $S_TIME"
di _dup(70) "="
log close
