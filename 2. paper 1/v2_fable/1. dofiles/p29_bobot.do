********************************************************************************
* p29_bobot.do
* D67/D73: de Chaisemartin-D'Haultfoeuille (2020) weights of the continuous TWFE with the promotor index (monthly
*      accumulation, hypocentral distance, 100 km radius, quakes since 2000; D80), panel B11; also checks the p29 Python TWFE in reghdfe
* Output: none (log only)
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1/v2_fable"
log using "2. log/p29_bobot.log", replace text
which twowayfeweights
use "4. cleandata/p29_promotor_tahunan_B11_bulan_hipo_r100_2000.dta", clear
di _n "=== B11: TWFE coefficient (unit + wave FE), compare with p29_twfe_bulan_hipo_r100_2000.csv ==="
reghdfe y g_sd, absorb(uid t) vce(cluster kabn)
di _n "=== B11: weights, type feTR ==="
twowayfeweights y uid t g_sd, type(feTR) summary_measures
log close
