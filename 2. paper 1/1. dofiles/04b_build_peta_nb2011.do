version 19
unicode encoding set "utf-8"
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/04b_build_peta_nb2011.log", replace text

di _dup(70) "="
di "04b_build_peta_nb2011.do  START  $S_DATE  $S_TIME"
di "Build native village boundary file for nb2011 (peta_desa_2011.gpkg)"
di _dup(70) "="

capture confirm file "3. temp/peta_desa_2003.gpkg"
if _rc != 0 {
    di as error "ERROR: peta_desa_2003.gpkg not found. Run 04_build_peta_b2003.do first."
    exit 1
}

capture confirm file "3. temp/peta_desa_2011.gpkg"
if _rc == 0 {
    di "  peta_desa_2011.gpkg already exists — skipping."
}
else {
    di "  Running build_peta_native.py (builds 2005/2008/2011 boundaries)..."
    shell bash -c "source '/Users/billytulungen/gis-env/bin/activate' && python3 '1. dofiles/gis/build_peta_native.py'"
    confirm file "3. temp/peta_desa_2011.gpkg"
}

di ""
di "04b_build_peta_nb2011.do  DONE  $S_TIME"

log close
