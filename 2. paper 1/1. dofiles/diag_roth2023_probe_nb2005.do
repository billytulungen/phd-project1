********************************************************************************
* diag_roth2023_probe_nb2005.do
* Probe for implementing Roth-Sant'Anna-Bilinski-Poe (2023) DiD checklist:
*   - package availability (did_imputation/BJS, boottest, honestdid, csdid)
*   - event/earthquake identifier for design-based (earthquake-level) inference
*   - cohort (g_wave) structure for BJS imputation
* (Brace-free.) Output: 2. log/diag_roth2023_probe_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/diag_roth2023_probe_nb2005.log", replace text

di as text "==== ROTH ET AL 2023 PROBE ===="
di as text " Date: $S_DATE $S_TIME"

di as text " "
di as text "---- package availability ----"
foreach p in did_imputation boottest honestdid csdid csdid_estat eventstudyinteract did_multiplegt reghdfe {
    capture which `p'
    if _rc==0 di as result "  FOUND: `p'"
    else     di as error  "  MISSING: `p'"
}

di as text " "
di as text "---- main analysis dataset structure ----"
use "4. cleandata/podes_mmi_native_b2005.dta", clear
di as text "  N total = " _N
keep if in_sample == 1
di as text "  N in_sample = " _N
di as text " "
di as text "  variables matching event/quake/eq/mmi/g_wave/first:"
foreach pat in event quake eq_ mmi g_wave first onset cohort {
    ds *`pat'*, has(type numeric string)
}

di as text " "
di as text "---- firstexp_windowed g_wave cohort structure ----"
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024
di as text "  g_wave distribution (cohorts):"
tab g_wave

di as text " "
di as text "  columns in firstexp_windowed file:"
describe using "3. temp/firstexp_windowed_nb2005.dta"

di as text " "
di as text "==== DONE $S_DATE $S_TIME ===="
log close
