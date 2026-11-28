********************************************************************************
* p43_d85b_bobot.do
* D85b: de Chaisemartin-D'Haultfoeuille (2020) weights of the TWFE regression of the D83 specification
*       (B11, 17,333 units, raw index per SD; with and without C x wave controls); also checks the Python TWFE
* Output: none (log only: 2. log/p43_d85b_bobot.log)
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1/v2_fable"
log using "2. log/p43_d85b_bobot.log", replace text
which twowayfeweights
which reghdfe
use "4. cleandata/p43_d85b_B11.dta", clear
count
di _n "=== (1) TWFE, unit + wave FE, no controls (compare b_mentah of the D83 sample) ==="
reghdfe y g_sd, absorb(uid t) vce(cluster kabn)
di _n "=== (2) TWFE, unit + wave FE, C x wave controls (D83 specification, raw index) ==="
reghdfe y g_sd c_*, absorb(uid t) vce(cluster kabn)
di _n "=== (3) weights, type feTR, no controls ==="
twowayfeweights y uid t g_sd, type(feTR) summary_measures
di _n "=== (4) weights, type feTR, C x wave controls ==="
twowayfeweights y uid t g_sd, type(feTR) controls(c_*) summary_measures
log close
