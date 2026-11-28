********************************************************************************
* p23_validasi.do
* D61: cross-check of the Python non-binary dCdH (p23) against did_multiplegt_dyn, B11, felt threshold MMI V
* Output: none (log only)
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1/v2_fable"
log using "2. log/p23_validasi.log", replace text
which did_multiplegt_dyn
use "4. cleandata/p23_validasi_B11_c5.dta", clear
did_multiplegt_dyn y uid t C, effects(3) placebo(2) trends_nonparam(cell) graph_off
did_multiplegt_dyn y uid t C, effects(3) placebo(2) trends_nonparam(cell) normalized graph_off
log close
