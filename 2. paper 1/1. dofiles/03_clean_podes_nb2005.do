version 19
unicode encoding set "utf-8"
set more off
capture log close
* Akar proyek: hormati variabel lingkungan PROJECT_ROOT bila diset, jika tidak
* pakai jalur penulis. Ditambahkan 2026-08-25 supaya replikator tidak perlu
* menyunting ratusan berkas. CATATAN: Stata membaca env lewat sintaks
* `: environment NAMA`; "$PROJECT_ROOT" adalah makro global Stata, bukan env.
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/03_clean_podes_nb2005.log", replace text

di _dup(70) "="
di "03_clean_podes_nb2005.do  START  $S_DATE  $S_TIME"
di "Clean & harmonize PODES — baseline nb2005 (7 waves: 2005–2024)"
di _dup(70) "="

capture confirm file "3. temp/chain_crosswalk_to_2003.csv"
if _rc != 0 {
    di as error "ERROR: chain_crosswalk_to_2003.csv not found. Run 02_build_crosswalk_nb2005.do first."
    exit 1
}

capture confirm file "4. cleandata/podes_panel_b2005_harmonized.dta"
if _rc == 0 {
    di "  podes_panel_b2005_harmonized.dta already exists — skipping."
}
else {
    di "  Running clean_podes_0024.do (~45 min)..."
    do "1. dofiles/clean_raw/clean_podes_0024.do"
}

confirm file "4. cleandata/podes_panel_b2005_harmonized.dta"
di ""
di "03_clean_podes_nb2005.do  DONE  $S_TIME"

log close
