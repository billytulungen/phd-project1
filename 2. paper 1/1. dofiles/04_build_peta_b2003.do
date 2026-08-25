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
log using "2. log/04_build_peta_b2003.log", replace text

di _dup(70) "="
di "04_build_peta_b2003.do  START  $S_DATE  $S_TIME"
di "Build 2003 village boundary file — dissolve BPS 2014 → 2003 definitions"
di _dup(70) "="

capture confirm file "3. temp/chain_crosswalk_to_2003.csv"
if _rc != 0 {
    di as error "ERROR: chain_crosswalk_to_2003.csv not found. Run 02_build_crosswalk_b2003.do first."
    exit 1
}

capture confirm file "3. temp/peta_desa_2003.gpkg"
if _rc == 0 {
    di "  peta_desa_2003.gpkg already exists — skipping."
}
else {
    di "  Running build_peta_2003.py..."
    shell bash -c "source '/Users/billytulungen/gis-env/bin/activate' && python3 '1. dofiles/auxiliary/build_peta_2003.py'"
    confirm file "3. temp/peta_desa_2003.gpkg"
}

di ""
di "04_build_peta_b2003.do  DONE  $S_TIME"

log close
