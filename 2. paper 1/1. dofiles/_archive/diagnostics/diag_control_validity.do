********************************************************************************
* diag_control_validity.do
* FACTUAL audit of the control set. In this design the treatment (MMI>=VI
* shaking) is physically exogenous, so the binding criteria for a covariate are:
*   (1) OUTCOME-RELEVANCE: does the lagged covariate predict conflict?
*   (2) BAD-CONTROL RISK: does the treatment MOVE the current covariate?
* (Brace-free.) Output: 2. log/diag_control_validity.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/diag_control_validity.log", replace text

di as text "==== CONTROL VALIDITY AUDIT — $S_DATE $S_TIME ===="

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
global ctrl_now "any_hh_elec rd_asph internet police pusk_avail n_schl_prm dist_district_cap"

di as text " "
di as text "==== which control variables exist? ===="
foreach v in $ctrl_lag $ctrl_now {
    capture confirm variable `v'
    if _rc di as error "  MISSING: `v'"
}

di as text " "
di as text "════════ (1) OUTCOME-RELEVANCE: do lagged controls predict conflict? ════════"
di as text " reghdfe conflict_any [all lagged controls], absorb(village wave), cluster village"
reghdfe conflict_any $ctrl_lag, absorb(village_code wave_num) vce(cluster village_code)

di as text " "
di as text "════════ (2) BAD-CONTROL TEST: does treatment MOVE each current covariate? ════════"
di as text " reghdfe [covariate] D_treat, absorb(village wave), cluster village"
foreach v in $ctrl_now {
    capture confirm variable `v'
    if _rc {
        di as error "  `v': variable missing, skipped"
        continue
    }
    quietly reghdfe `v' D_treat, absorb(village_code wave_num) vce(cluster village_code)
    local b = _b[D_treat]
    local se = _se[D_treat]
    local p = 2*ttail(e(df_r), abs(`b'/`se'))
    local flag = cond(`p'<0.05, "  <-- MOVED BY TREATMENT (bad-control risk)", "")
    di as result "  " %-18s "`v'" ": D_treat b=" %9.4f `b' "  p=" %6.4f `p' "`flag'"
}

di as text " "
di as text "==== DONE $S_DATE $S_TIME ===="
log close
