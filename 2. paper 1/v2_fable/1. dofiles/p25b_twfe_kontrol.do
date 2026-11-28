********************************************************************************
* p25b_twfe_kontrol.do
* D62a: TWFE with the promotor index (since 1990), B11, adding 2005 characteristics x wave fixed effects
* Output: none (log only)
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1/v2_fable"
log using "2. log/p25b_twfe_kontrol.log", replace text
use "4. cleandata/p25b_twfe_kontrol_B11.dta", clear
egen long pt = group(prov t)
local X multi_ethnic coastal agri_main st_kel urban fac_pusk fac_market fac_sd_n log_pop n_vil conf_any crime_theft crime_assault k05 k08
egen byte lengkap = rownonmiss(`X')
keep if lengkap == 15
local XT
foreach v of local X {
    local XT `XT' c.`v'#i.t
}
di "=== N: unit + wave FE, same sample, without and with X x wave ==="
reghdfe y g90_sd, absorb(uid t) vce(cluster kabn)
reghdfe y g90_sd `XT', absorb(uid t) vce(cluster kabn)
di "=== P: unit + province x wave FE ==="
reghdfe y g90_sd, absorb(uid pt) vce(cluster kabn)
reghdfe y g90_sd `XT', absorb(uid pt) vce(cluster kabn)
di "=== distributed lag with X x wave (N) ==="
reghdfe y b90_F1_sd b90_sd b90_L1_sd b90_L2_sd `XT', absorb(uid t) vce(cluster kabn)
log close
