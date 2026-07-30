version 19
unicode encoding set "utf-8"
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/06_krb_join_b2003.log", replace text

di _dup(70) "="
di "06_krb_join_b2003.do  START  $S_DATE  $S_TIME"
di "Spatial join: KRB seismic hazard zones x b2003 village polygons"
di _dup(70) "="

capture confirm file "3. temp/peta_desa_2003.gpkg"
if _rc != 0 {
    di as error "ERROR: peta_desa_2003.gpkg not found. Run 04_build_peta_b2003.do first."
    exit 1
}

capture confirm file "4. cleandata/krb_desa_raw.csv"
if _rc == 0 {
    di "  krb_desa_raw.csv already exists — skipping."
}
else {
    di "  Running 04b_krb_spatial_join.py (~5–15 min)..."
    shell bash -c "source '/Users/billytulungen/gis-env/bin/activate' && python3 '1. dofiles/gis/04b_krb_spatial_join.py'"
    confirm file "4. cleandata/krb_desa_raw.csv"
}

di ""
di "06_krb_join_b2003.do  DONE  $S_TIME"

log close
