version 19
clear all
set more off
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
capture log close
log using "2. log/AUDIT_15_contam_overlap.log", replace text
use "4. cleandata/analysis_panel_nb2005.dta", clear
keep if in_sample == 1
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen byte always = (g_wave == 2)
keep village_code always b0_contaminated
duplicates drop
qui count if b0_contaminated == 1
di as text "  AUDIT contam_villages = " r(N)
qui count if b0_contaminated == 1 & always == 1
di as text "  AUDIT contam_and_alwaystreated = " r(N)
qui count if b0_contaminated == 1 & always == 0
di as text "  AUDIT contam_in_estimation_frame = " r(N)
log close
