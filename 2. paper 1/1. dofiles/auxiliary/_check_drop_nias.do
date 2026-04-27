********************************************************************************
* _check_drop_nias.do
* Hitung ulang match rate setelah drop Nias (kode_kab 1201 + split kabupaten)
* Nias tidak disurvei PODES 2005 karena bencana gempa/tsunami 2004-2005
********************************************************************************
version 19
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/_check_drop_nias.log", replace text

di _dup(70) "="
di "DROP NIAS — MATCH RATE CHECK  $S_DATE  $S_TIME"
di _dup(70) "="

* ── Load 2003 base parents ────────────────────────────────────────────────────
import delimited "3. temp/chain_crosswalk_to_2003.csv", ///
    clear varnames(1) stringcols(_all)
destring year_podes, replace force
keep if year_podes == 2003
keep id_parent_2003
rename id_parent_2003 parent_id
duplicates drop parent_id, force

gen str4 kode_kab = substr(parent_id, 1, 4)
gen str2 kode_prov = substr(parent_id, 1, 2)

* Identifikasi semua kabupaten yang masuk wilayah Nias di 2003 baseline
* (semua kode kab dalam basis 2003 yang ada di Pulau Nias)
* Kode 12xx yang terkait Nias: 1201 (Nias induk), 1202 (Nias Selatan - pemekaran)
* Di 2003, Nias Selatan baru dimekarkan → kemungkinan sudah ada 1202
di "Kabupaten kode 12xx dalam 2003 base:"
preserve
    keep if kode_prov == "12"
    table kode_kab, stat(freq)
restore

* Flag Nias: kode 1201 dan 1202 (Nias dan Nias Selatan)
gen byte is_nias = inlist(kode_kab, "1201", "1202")
count if is_nias
di "Villages Nias di 2003 base: " r(N)
count if !is_nias
di "Villages non-Nias di 2003 base: " r(N)
count
di "Total 2003 base: " r(N)

tempfile base_2003
save `base_2003'

* ── Load panel balanced ───────────────────────────────────────────────────────
use "4. cleandata/podes_panel_harmonized.dta", clear
keep id_parent_2003
rename id_parent_2003 parent_id
duplicates drop parent_id, force
tempfile in_panel
save `in_panel'

* ── Merge dan hitung ──────────────────────────────────────────────────────────
use `base_2003', clear
merge 1:1 parent_id using `in_panel', gen(_in_panel)

di _newline(1) _dup(60) "-"
di "MATCH RATE — FULL SAMPLE vs DROP NIAS"
di _dup(60) "-"

* Full sample
quietly count if _in_panel == 3
local in_pan_full = r(N)
quietly count
local total_full = r(N)
di ""
di "FULL SAMPLE:"
di "  Total 2003 base:    `total_full'"
di "  Dalam panel:        `in_pan_full'"
di "  Hilang:             " `total_full' - `in_pan_full'
di "  Match rate:         " %5.2f `in_pan_full'/`total_full'*100 "%"

* Drop Nias (1201 + 1202)
di ""
di "SETELAH DROP NIAS (kab. 1201 + 1202):"
preserve
    drop if is_nias == 1
    quietly count if _in_panel == 3
    local in_pan_nonias = r(N)
    quietly count
    local total_nonias = r(N)
    quietly count if _in_panel == 1
    local miss_nonias = r(N)
    di "  Total 2003 base (non-Nias):  `total_nonias'"
    di "  Dalam panel:                 `in_pan_nonias'"
    di "  Hilang:                      `miss_nonias'"
    di "  Match rate:                  " %5.2f `in_pan_nonias'/`total_nonias'*100 "%"
restore

* Berapa yang hilang dari Nias itu sendiri
di ""
di "NIAS SAJA:"
preserve
    keep if is_nias == 1
    quietly count
    local nias_total = r(N)
    quietly count if _in_panel == 3
    local nias_in = r(N)
    quietly count if _in_panel == 1
    local nias_miss = r(N)
    di "  Nias 2003 base:   `nias_total'"
    di "  Dalam panel:      `nias_in'"
    di "  Hilang:           `nias_miss'"
    di "  Nias match rate:  " %5.2f `nias_in'/`nias_total'*100 "%"
restore

* ── Cek apakah Nias ada di PODES 2005 ───────────────────────────────────────
di _newline(1) _dup(60) "-"
di "CEK PODES 2005: apakah Nias (1201/1202) ada di crosswalk 2005?"
di _dup(60) "-"

import delimited "3. temp/chain_crosswalk_to_2003.csv", ///
    clear varnames(1) stringcols(_all)
destring year_podes, replace force
keep if year_podes == 2005
gen str4 kode_kab = substr(id_parent_2003, 1, 4)
count if inlist(kode_kab, "1201", "1202")
di "Entries dengan parent Nias (1201/1202) di wave 2005: " r(N)
di "(jika 0 = Nias benar-benar tidak ada di PODES 2005)"

di _newline(1) _dup(70) "="
di "SELESAI  $S_DATE  $S_TIME"
di _dup(70) "="
log close
