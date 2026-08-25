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
log using "2. log/05c_mmi_join_nb2005.log", replace text

di _dup(70) "="
di "05c_mmi_join_nb2005.do  START  $S_DATE  $S_TIME"
di "Spatial join: ShakeMap MMI rasters x nb2005 native village polygons"
di _dup(70) "="

foreach dep in "3. temp/peta_desa_2005.gpkg" ///
               "00. rawdata/Earthquake/usgs_earthquakes_indonesia.csv" {
    capture confirm file "`dep'"
    if _rc != 0 {
        di as error "ERROR: required input not found — `dep'"
        exit 1
    }
}

capture confirm file "3. temp/mmi_annual_raster_native_b2005.csv"
if _rc == 0 {
    di "  mmi_annual_raster_native_b2005.csv already exists — skipping."
}
else {
    di "  Running 04a_mmi_spatial_join_native.py 2005 (~8 min)..."
    shell bash -c "source '/Users/billytulungen/gis-env/bin/activate' && python3 '1. dofiles/gis/04a_mmi_spatial_join_native.py' '2005'"
    confirm file "3. temp/mmi_annual_raster_native_b2005.csv"
}

di ""
di "05c_mmi_join_nb2005.do  DONE  $S_TIME"

log close
