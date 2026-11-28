********************************************************************************
* p21_bobot_twfe_promotor.do
* D59: de Chaisemartin-D'Haultfoeuille (2020) weights of the continuous TWFE with the promotor exposure (since 1990)
* Output: none (log only)
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1/v2_fable"
log using "2. log/p21_bobot_twfe_promotor.log", replace text
which twowayfeweights
foreach s in B11 B08 B05 {
    use "4. cleandata/p18_twfe_promotor_`s'.dta", clear
    keep if !missing(y)
    di _n "=== set `s': TWFE coefficient (unit + wave FE) ==="
    reghdfe y g90_sd, absorb(uid t) vce(cluster kabn)
    di _n "=== set `s': weights, type feTR ==="
    twowayfeweights y uid t g90_sd, type(feTR) summary_measures
}
log close
