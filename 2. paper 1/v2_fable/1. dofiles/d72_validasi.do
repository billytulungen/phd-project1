********************************************************************************
* d72_validasi.do
* D42 validation: Python CS-DR (dripw) and BJS imputation of d72 against Stata drdid and did_imputation
* Output: none (log only); input files written by d72_ekspor_validasi.py to a session scratch folder (arg 1)
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1/v2_fable"
log using "2. log/d72_validasi.log", replace text
args dir
which drdid
which did_imputation
* (i) 2x2 DR, 2021 cohort, l = 0, not-yet comparison units of the same provinces
use "`dir'/v_drdid.dta", clear
drdid y x1-x13 p*, ivar(id) time(t) treatment(treat) dripw
drdid y x1-x13 p*, ivar(id) time(t) treatment(treat) reg
* (ii) BJS imputation with unit and province x wave effects, with and without X x wave
use "`dir'/v_bjs.dta", clear
did_imputation y id t Ei, fe(id provt) horizons(0 1) controls(z*) nose
did_imputation y id t Ei, fe(id provt) horizons(0 1) nose
import delimited "`dir'/v_python.csv", clear
list
log close
