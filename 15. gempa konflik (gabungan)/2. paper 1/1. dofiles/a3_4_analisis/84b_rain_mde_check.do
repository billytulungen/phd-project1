********************************************************************************
* 84b_rain_mde_check.do
* Checks the FWL estimator of 84a_rain_mde_sim.py against reghdfe on placebo-rain replication 1 (base-year rainfall,
* not the real rainfall of the panel waves): unit FE + district x wave FE, z and z x rainfed_sh05.
* Output: none (log only); stops if a coefficient differs by more than 1e-7
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/84b_rain_mde_check.log", replace text

import delimited using "4. cleandata/rain_mde_draw1_a3.csv", clear stringcols(1 3 4)
egen u = group(unit)
egen kw = group(kab4 year_podes)
gen double z_x_rf = z_sim * rainfed_sh05
reghdfe conflict_gate z_sim z_x_rf, absorb(u kw) vce(cluster kab4)
local b_main = _b[z_sim]
local b_int = _b[z_x_rf]

import delimited using "4. cleandata/rain_mde_sim_a3.csv", clear
keep if rep == 1
local d1 = abs(`b_main' - b_main[1])
local d2 = abs(`b_int' - b_int[1])
di as result "z: reghdfe " %12.9f `b_main' "  fwl " %12.9f b_main[1] "  |diff| " %9.2e `d1'
di as result "z x rainfed: reghdfe " %12.9f `b_int' "  fwl " %12.9f b_int[1] "  |diff| " %9.2e `d2'
assert `d1' < 1e-7 & `d2' < 1e-7
log close
