********************************************************************************
* zz_fable_cleanraw_diag5.do
* FABLE AUDIT part 5 (short): provenance of duplicate id_raw_str x wave rows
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
log using "2. log/zz_fable_cleanraw_diag5.log", replace text

use id_raw_str year_podes pop n_schl_prm using "3. temp/podes_full_preaggregate.dta", clear
duplicates tag id_raw_str year_podes, gen(dup)
keep if dup > 0
gen str2 pref = substr(id_raw_str, 1, 2)
tab year_podes pref
di "--- non-first duplicate rows with non-missing n_schl_prm (double-count in sum) ---"
bysort id_raw_str year_podes: gen byte first = (_n == 1)
count if !first & !mi(n_schl_prm)
tab year_podes if !first & !mi(n_schl_prm)

log close
