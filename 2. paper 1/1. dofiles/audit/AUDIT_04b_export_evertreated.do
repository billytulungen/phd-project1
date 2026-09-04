version 19
clear all
set more off
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
capture log close
log using "2. log/AUDIT_04b_export_evertreated.log", replace text
use "4. cleandata/analysis_panel_nb2005.dta", clear
keep if in_sample == 1
bysort id_parent_2005: egen byte ever6 = max(L_D_mmi6)
keep id_parent_2005 ever6
duplicates drop
qui count if ever6 == 1
di as text "  AUDIT ever_treated = " r(N)
qui count
di as text "  AUDIT insample = " r(N)
export delimited id_parent_2005 ever6 using "3. temp/evertreated_p2005.csv", replace
log close
