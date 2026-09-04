version 19
clear all
set more off
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
capture log close
log using "2. log/AUDIT_04_export_insample.log", replace text
use "4. cleandata/analysis_panel_nb2005.dta", clear
keep if in_sample == 1
keep id_parent_2005
duplicates drop
di as text "  AUDIT insample_villages = " _N
export delimited using "3. temp/insample_ids_p2005.csv", replace novarnames
* juga: desa yang PERNAH diperlakukan, untuk mengukur seberapa dekat gempa hilang
use "4. cleandata/analysis_panel_nb2005.dta", clear
keep if in_sample == 1
bysort id_parent_2005: egen byte _ever6 = max(L_D_mmi6)
keep id_parent_2005 _ever6
duplicates drop
qui count if _ever6 == 1
di as text "  AUDIT insample_ever_treated = " r(N)
log close
