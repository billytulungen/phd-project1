version 19
unicode encoding set "utf-8"
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/06c_krb_join_nb2008.log", replace text

di _dup(70) "="
di "06c_krb_join_nb2008.do  START  $S_DATE  $S_TIME"
di "Spatial join: KRB raster x nb2008 native village polygons"
di _dup(70) "="

foreach dep in "3. temp/peta_desa_2008.gpkg" {
    capture confirm file "`dep'"
    if _rc != 0 {
        di as error "ERROR: required input not found — `dep'"
        exit 1
    }
}

capture confirm file "3. temp/krb_flag_native_b2008.csv"
if _rc == 0 {
    di "  krb_flag_native_b2008.csv already exists — skipping."
}
else {
    di "  Running 04b_krb_spatial_join_native.py 2008 (~3 min)..."
    shell bash -c "source '/Users/billytulungen/gis-env/bin/activate' && python3 '1. dofiles/gis/04b_krb_spatial_join_native.py' '2008'"
    confirm file "3. temp/krb_flag_native_b2008.csv"
}

di ""
di "06c_krb_join_nb2008.do  DONE  $S_TIME"

log close
