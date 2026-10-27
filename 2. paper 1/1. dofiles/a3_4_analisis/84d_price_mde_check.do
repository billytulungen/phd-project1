********************************************************************************
* 84d_price_mde_check.do
* Checks the FWL estimator of 84c_price_mde_sim.py against reghdfe on placebo price replication 1 (re-ordered price
* paths, not the real timing): unit FE + province x wave FE, coefficient on the placebo shock.
* Output: none (log only); stops if the coefficients differ by more than 1e-7
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/84d_price_mde_check.log", replace text

import delimited using "4. cleandata/price_mde_draw1_a3.csv", clear stringcols(1 3 4)
egen u = group(unit)
egen pw = group(prov2 year_podes)
reghdfe conflict_gate s_sim, absorb(u pw) vce(cluster kab4)
local b = _b[s_sim]
import delimited using "4. cleandata/price_mde_sim_a3.csv", clear
keep if rep == 1
local d = abs(`b' - b_tree[1])
di as result "reghdfe " %12.9f `b' "  fwl " %12.9f b_tree[1] "  |diff| " %9.2e `d'
assert `d' < 1e-7
log close
