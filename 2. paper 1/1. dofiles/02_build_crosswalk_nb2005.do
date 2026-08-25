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
log using "2. log/02_build_crosswalk_nb2005.log", replace text

di _dup(70) "="
di "02_build_crosswalk_nb2005.do  START  $S_DATE  $S_TIME"
di "Chain crosswalk — baseline nb2005 (7 waves: 2005–2024)"
di _dup(70) "="

* Ensure the full shared crosswalk exists
capture confirm file "3. temp/chain_crosswalk_to_2003.csv"
if _rc != 0 {
    di "  Building full chain crosswalk from scratch..."
    do "1. dofiles/auxiliary/build_chain_crosswalk.do"
}

capture confirm file "3. temp/chain_crosswalk_nb2005.csv"
if _rc == 0 {
    di "  chain_crosswalk_nb2005.csv already exists — skipping."
}
else {
    import delimited "3. temp/chain_crosswalk_to_2003.csv", clear ///
        varnames(1) stringcols(_all)
    keep if real(year_podes) >= 2005
    sort year_podes wave_id
    export delimited "3. temp/chain_crosswalk_nb2005.csv", replace
    qui count
    di "  chain_crosswalk_nb2005.csv saved: " r(N) " entries (waves 2005–2024)"
}

confirm file "3. temp/chain_crosswalk_nb2005.csv"
di ""
di "02_build_crosswalk_nb2005.do  DONE  $S_TIME"

log close
