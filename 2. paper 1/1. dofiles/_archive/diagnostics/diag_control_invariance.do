********************************************************************************
* diag_control_invariance.do
* Does the treatment effect change when we add vs drop the covariates?
* Compare TWFE (absorbing D_treat) on the SAME sample: (a) no covariates,
* (b) full covariate set, (c) only the 2 covariates NOT moved by treatment.
* (Brace-free.) Output: 2. log/diag_control_invariance.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/diag_control_invariance.log", replace text

di as text "==== CONTROL INVARIANCE — $S_DATE $S_TIME ===="

use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen wave_num = .
local yrs "2005 2008 2011 2014 2018 2021 2024"
forvalues i = 1/7 {
    local y : word `i' of `yrs'
    replace wave_num = `i'+1 if year_podes == `y'
}
drop if g_wave == 2
gen byte D_treat = (wave_num >= g_wave & g_wave > 0)

global ctrl_lag "L_any_hh_elec L_rd_asph L_internet L_police L_pusk_avail L_n_schl_prm L_dist_district_cap"
global ctrl_clean "L_rd_asph L_pusk_avail"

* common sample: keep only rows with all covariates non-missing
gen byte insamp = 1
foreach v in $ctrl_lag {
    replace insamp = 0 if missing(`v')
}

di as text " "
di as text "==== (a) NO covariates ===="
reghdfe conflict_any D_treat if insamp==1, absorb(village_code wave_num) vce(cluster village_code)
local ba = _b[D_treat]
local pa = 2*ttail(e(df_r), abs(_b[D_treat]/_se[D_treat]))

di as text " "
di as text "==== (b) FULL covariate set ===="
reghdfe conflict_any D_treat $ctrl_lag if insamp==1, absorb(village_code wave_num) vce(cluster village_code)
local bb = _b[D_treat]
local pb = 2*ttail(e(df_r), abs(_b[D_treat]/_se[D_treat]))

di as text " "
di as text "==== (c) CLEAN covariates only (not moved by treatment) ===="
reghdfe conflict_any D_treat $ctrl_clean if insamp==1, absorb(village_code wave_num) vce(cluster village_code)
local bc = _b[D_treat]
local pc = 2*ttail(e(df_r), abs(_b[D_treat]/_se[D_treat]))

di as text " "
di as text "════════ SUMMARY (same sample) ════════"
di as result "  (a) no covariates    : D_treat b=" %8.4f `ba' "  p=" %6.4f `pa'
di as result "  (b) full covariates  : D_treat b=" %8.4f `bb' "  p=" %6.4f `pb'
di as result "  (c) clean covariates : D_treat b=" %8.4f `bc' "  p=" %6.4f `pc'

di as text " "
di as text "==== DONE $S_DATE $S_TIME ===="
log close
