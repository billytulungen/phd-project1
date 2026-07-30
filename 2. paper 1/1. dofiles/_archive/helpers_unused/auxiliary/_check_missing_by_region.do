********************************************************************************
* _check_missing_by_region.do
* Cek desa yang hilang dari panel (tidak balanced 8 wave)
* berdasarkan provinsi dan kabupaten/kota
********************************************************************************
version 19
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/_check_missing_by_region.log", replace text

di _dup(70) "="
di "MISSING VILLAGES BY REGION  $S_DATE  $S_TIME"
di _dup(70) "="

* ── Load crosswalk: semua 2003 parents ───────────────────────────────────────
* Basis 2003: semua id_parent_2003 yang ada di wave 2003 (self_2003)
import delimited "3. temp/chain_crosswalk_to_2003.csv", ///
    clear varnames(1) stringcols(_all)
destring year_podes, replace force
keep if year_podes == 2003
keep id_parent_2003
rename id_parent_2003 parent_id
duplicates drop parent_id, force
di "Total 2003 base parents: " _N
tempfile base_2003
save `base_2003'

* ── Load panel: parents yang berhasil masuk panel balanced ───────────────────
use "4. cleandata/podes_panel_harmonized.dta", clear
keep id_parent_2003
rename id_parent_2003 parent_id
duplicates drop parent_id, force
di "Parents dalam panel balanced: " _N
tempfile in_panel
save `in_panel'

* ── Identifikasi yang hilang ──────────────────────────────────────────────────
use `base_2003', clear
merge 1:1 parent_id using `in_panel', gen(_in_panel)
* _in_panel==1: ada di 2003 base tapi tidak di panel (MISSING)
* _in_panel==3: ada di keduanya (OK)

di ""
di "Status:"
count if _in_panel == 3
di "  Dalam panel (matched): " r(N)
count if _in_panel == 1
di "  Hilang dari panel:     " r(N)
count
di "  Total 2003 base:       " r(N)
di "  Panel balance rate:    " %5.1f (r(N)-1)/r(N)*100 "% (approx)"

quietly count if _in_panel == 3
local in_pan = r(N)
quietly count if _in_panel == 1
local missing = r(N)
quietly count
local total = r(N)
di "  Panel balance rate:    " %5.2f `in_pan'/`total'*100 "%"

* ── Ekstrak kode provinsi dan kabupaten dari ID ──────────────────────────────
* BPS 10-digit: PPKKKDDDVVV
*   PP  = kode provinsi (2 digit)
*   KKK = kode kabupaten (2 digit setelah PP → total 4 digit)
gen str2 kode_prov = substr(parent_id, 1, 2)
gen str4 kode_kab  = substr(parent_id, 1, 4)
destring kode_prov kode_kab, replace force

* ── Top 15 provinsi dengan desa terbanyak yang hilang ────────────────────────
di _newline(1) _dup(60) "-"
di "TOP PROVINSI — desa hilang dari panel (tidak balanced 8 wave)"
di _dup(60) "-"

preserve
    keep if _in_panel == 1
    gen missing = 1
    collapse (count) n_missing=missing, by(kode_prov)
    gsort -n_missing
    di ""
    di "Kode_prov | N missing"
    di "----------+----------"
    list kode_prov n_missing in 1/20, noobs sep(0)
restore

* ── Top 20 kabupaten dengan desa terbanyak yang hilang ───────────────────────
di _newline(1) _dup(60) "-"
di "TOP 20 KABUPATEN — desa hilang dari panel"
di _dup(60) "-"

preserve
    keep if _in_panel == 1
    gen missing = 1
    collapse (count) n_missing=missing, by(kode_kab)
    gsort -n_missing
    list kode_kab n_missing in 1/20, noobs sep(0)
restore

* ── Distribusi missing per provinsi (semua) ───────────────────────────────────
di _newline(1) _dup(60) "-"
di "SEMUA PROVINSI — total vs missing vs % missing"
di _dup(60) "-"

gen in_pan  = (_in_panel == 3)
gen missing_flag = (_in_panel == 1)
collapse (count) total=parent_id (sum) n_in_panel=in_pan n_missing=missing_flag, ///
    by(kode_prov)
gen pct_missing = n_missing / total * 100
gsort -n_missing
di ""
di "kode_prov | total | in_panel | missing | pct_miss"
list kode_prov total n_in_panel n_missing pct_missing, noobs sep(0)

di _newline(1) _dup(70) "="
di "SELESAI  $S_DATE  $S_TIME"
di _dup(70) "="
log close
