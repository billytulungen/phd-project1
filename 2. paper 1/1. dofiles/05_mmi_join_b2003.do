version 19
unicode encoding set "utf-8"
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/05_mmi_join_b2003.log", replace text

di _dup(70) "="
di "05_mmi_join_b2003.do  START  $S_DATE  $S_TIME"
di "Spatial join: ShakeMap MMI rasters x b2003 village polygons"
di _dup(70) "="

foreach dep in "3. temp/peta_desa_2003.gpkg" ///
               "00. rawdata/Earthquake/usgs_earthquakes_indonesia.csv" {
    capture confirm file "`dep'"
    if _rc != 0 {
        di as error "ERROR: required input not found — `dep'"
        exit 1
    }
}

capture confirm file "4. cleandata/mmi_annual_raster_only.csv"
if _rc == 0 {
    di "  mmi_annual_raster_only.csv already exists — skipping."
}
else {
    di "  Running 04a_mmi_spatial_join.py (~20–60 min)..."
    shell bash -c "source '/Users/billytulungen/gis-env/bin/activate' && python3 '1. dofiles/gis/04a_mmi_spatial_join.py'"
    confirm file "4. cleandata/mmi_annual_raster_only.csv"
}

di ""
di "05_mmi_join_b2003.do  DONE  $S_TIME"

log close
