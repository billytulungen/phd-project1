********************************************************************************
* _check_balance_postclean.do
* Cek apakah balance panel di podes_panel_harmonized.dta lebih tinggi
* dari 94.1% yang dihasilkan build_chain_crosswalk.do saja.
********************************************************************************
version 19
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/_check_balance_postclean.log", replace text

di _dup(70) "="
di "PANEL BALANCE CHECK POST-CLEAN  $S_DATE  $S_TIME"
di _dup(70) "="

* ── A. Berapa wave yang ada di podes_panel_harmonized.dta ────────────────────
use "4. cleandata/podes_panel_harmonized.dta", clear
di "Total obs: " _N
di "Waves tersedia:"
levelsof year_podes, local(waves)
di "  `waves'"
di ""

* Jumlah wave unik
quietly levelsof year_podes
local n_waves = r(r)
di "Jumlah wave: `n_waves'"

* ── B. Balance per id_parent_2003 ────────────────────────────────────────────
di _newline(1) _dup(60) "-"
di "B. Balance: berapa parent yang hadir di semua `n_waves' wave?"
di _dup(60) "-"

bysort id_parent_2003: gen n_waves_present = _N
* karena satu obs per parent-wave (sudah collapsed), _N = jumlah wave

* Distribusi n_waves_present per parent
di "Distribusi n_waves per id_parent_2003:"
bysort id_parent_2003: keep if _n == 1
table n_waves_present, stat(freq)

di ""
quietly count if n_waves_present == `n_waves'
local balanced = r(N)
quietly count
local total_parents = r(N)
di "Balanced (semua `n_waves' wave): `balanced'"
di "Total unique parents:            `total_parents'"
di "Panel balance rate:              " %5.1f `balanced'/`total_parents'*100 "%"

* ── C. Bandingkan dengan crosswalk (chain_crosswalk_to_2003.csv) ─────────────
di _newline(1) _dup(60) "-"
di "C. Unique id_parent_2003 di chain_crosswalk_to_2003.csv"
di _dup(60) "-"

import delimited "3. temp/chain_crosswalk_to_2003.csv", ///
    clear varnames(1) stringcols(_all)
destring year_podes, replace force

bysort id_parent_2003: gen n_waves_xw = _N
bysort id_parent_2003: keep if _n == 1
quietly count
di "Unique parents di chain_crosswalk: " r(N)

quietly levelsof year_podes
local n_waves_xw = r(r)
quietly count if n_waves_xw == `n_waves_xw'
local bal_xw = r(N)
di "Balanced di crosswalk (semua `n_waves_xw' wave): `bal_xw'"
di "Balance rate crosswalk: " %5.1f `bal_xw'/r(N)*100 "%"

* ── D. Kontribusi exact_match dari clean_podes_0024.do ──────────────────────
di _newline(1) _dup(60) "-"
di "D. Kontribusi exact_match (9,751 rows dari clean_podes_0024.do)"
di _dup(60) "-"

use "3. temp/crosswalk_all_waves_to_2003.dta", clear
keep if match_method == "exact_match"
di "exact_match rows: " _N
di "Per wave:"
table year_podes, stat(freq)

di ""
di "Apakah exact_match parents juga ada di chain_crosswalk?"
preserve
    keep id_raw_str id_parent_2003 year_podes
    rename id_raw_str wave_id
    tempfile exact_m
    save `exact_m'
restore

import delimited "3. temp/chain_crosswalk_to_2003.csv", ///
    clear varnames(1) stringcols(_all)
destring year_podes, replace force
merge 1:1 wave_id year_podes using `exact_m', keep(2) nogen
di "exact_match rows NOT in chain_crosswalk: " _N
di "(ini yang benar-benar baru ditambahkan clean_podes_0024.do)"

di _newline(1) _dup(70) "="
di "SELESAI  $S_DATE  $S_TIME"
di _dup(70) "="
log close
