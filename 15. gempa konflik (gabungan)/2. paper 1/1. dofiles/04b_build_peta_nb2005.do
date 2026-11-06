********************************************************************************
* 04b_build_peta_nb2005.do
* Build native 2005 village boundary map (peta_desa_2005.gpkg) for baseline nb2005.
* Method: dissolve accurate BPS 2014 shapefile + maximal layered fill
*         (L0 native id2005 / L1 MFD alt-vintage / L2 peta-2011 / L3 parent-2003),
*         every fill province-validated. Coverage ~95.9%, GPS province-match ~98.2%.
* Output: 4. cleandata/peta_desa_2005.gpkg  (key=id_parent_2005, + `source` column)
********************************************************************************
version 19
unicode encoding set "utf-8"
set more off
capture log close
* Project root: use the PROJECT_ROOT environment variable if set, otherwise the
* author's path. Added 2026-08-25 so replicators need not edit hundreds of
* files. NB: Stata reads environment variables with `: environment NAME`;
* "$PROJECT_ROOT" would be a Stata global macro, not the environment variable.
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/04b_build_peta_nb2005.log", replace text

di _dup(70) "="
di "04b_build_peta_nb2005.do  START  $S_DATE  $S_TIME"
di "Build native 2005 boundary map from BPS 2014 shapefile (layered fill)"
di _dup(70) "="

* -- Prerequisites -------------------------------------------------------------
* peta_desa_2003.gpkg (L3 borrow source) + chain crosswalk (L3 mapping)
capture confirm file "4. cleandata/peta_desa_2003.gpkg"
if _rc != 0 {
    di as error "ERROR: peta_desa_2003.gpkg not found. Run 04_build_peta_b2003.do first."
    exit 1
}
capture confirm file "3. temp/chain_crosswalk_to_2003.csv"
if _rc != 0 {
    di as error "ERROR: chain_crosswalk_to_2003.csv not found. Run 02_build_crosswalk_b2003.do first."
    exit 1
}

* -- Build (skip if already present; delete .gpkg to force rebuild) -------------
capture confirm file "4. cleandata/peta_desa_2005.gpkg"
if _rc == 0 {
    di "  peta_desa_2005.gpkg already exists, skipping."
    di "  (delete 4. cleandata/peta_desa_2005.gpkg to force a rebuild)"
}
else {
    di "  Running build_peta_2005_from2014.py..."
    shell bash -c "source '/Users/billytulungen/gis-env/bin/activate' && python3 '1. dofiles/gis/build_peta_2005_from2014.py'"
    confirm file "4. cleandata/peta_desa_2005.gpkg"
}

* -- Verify: echo coverage summary lines from the Python log --------------------
di ""
di "Coverage summary (from build_peta_2005_from2014.log):"
capture confirm file "2. log/build_peta_2005_from2014.log"
if _rc == 0 {
    shell grep -E "PODES-2005 covered|GPS province-match|Hard floor|L[0-9]_" "2. log/build_peta_2005_from2014.log"
}

di ""
di "04b_build_peta_nb2005.do  DONE  $S_TIME"
log close
