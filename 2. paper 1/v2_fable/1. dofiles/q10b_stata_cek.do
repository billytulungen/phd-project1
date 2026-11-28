********************************************************************************
* q10b_stata_cek.do
* D126: Stata cross-check of the Borusyak-Hull recentred IV (q06, Python) with
*       standard commands: reghdfe (reduced form, mu control) and ivreghdfe (IV).
* Output: none (log only); district-clustered SE are a comparison, the report uses RI
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1/v2_fable"
log using "2. log/q10b_stata_cek.log", replace text

use "4. cleandata/q10_panel_stata.dta", clear
xtset uid wave
count
which reghdfe
which ivreghdfe

foreach s in 3 5 {
    di as text _n "================ index `s' ================"
    * spec 1: unit + wave FE; spec 2: unit + province x wave FE
    reghdfe y z`s', absorb(uid wave) vce(cluster kab_id)
    reghdfe y z`s', absorb(uid prov_id#wave) vce(cluster kab_id)
    ivreghdfe y (x`s' = z`s'), absorb(uid wave) cluster(kab_id) first
    ivreghdfe y (x`s' = z`s'), absorb(uid prov_id#wave) cluster(kab_id) first
    * mu as a control (BH 2023, Sec. 3.2), spec 2
    reghdfe y x`s' mu`s', absorb(uid prov_id#wave) vce(cluster kab_id)
    * plain TWFE without recentring, spec 2
    reghdfe y x`s', absorb(uid prov_id#wave) vce(cluster kab_id)
}
log close
