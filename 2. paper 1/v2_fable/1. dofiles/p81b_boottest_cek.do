********************************************************************************
* p81b_boottest_cek.do
* D112/D112a cross-check: reghdfe + boottest (WCR, Webb) on E2 and E3 spec 1 of p81a_d112.py
* Output: aggregate csv in the scratchpad (path given as argument); read and deleted by p81a
* Args  : datafile outcsv reps smoke   (called by p81a_d112.py; temporary unit file in the scratchpad)
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
args dta outcsv reps smoke
cd "/Users/billytulungen/PhD Project/2. paper 1/v2_fable"
local sfx = cond("`smoke'" == "1", "_smoke", "")
log using "2. log/p81b_boottest_cek`sfx'.log", replace text
which reghdfe
which boottest

use "`dta'", clear
tempname pf
tempfile res
postfile `pf' byte ep str8 var double(b se p_boot) long(nobs nclus) using `res'
foreach e in 2 3 {
    preserve
    keep if ep == `e'    // one episode at a time
    local k0 = cond(`e' == 2, 2008, 2014)
    local rhs ""
    foreach w in 2005 2008 2011 2014 2018 2021 2024 {
        if `w' != `k0' local rhs "`rhs' d`w'"
    }
    count
    reghdfe y `rhs' nl i.wave, absorb(u) vce(cluster kab)    // boottest takes one absorbed FE only; wave FE as dummies
    local N = e(N)
    local G = e(N_clust)
    local s = 0
    foreach v in `rhs' nl {
        local ++s
        local bb = _b[`v']
        local ss = _se[`v']
        boottest `v', weight(webb) reps(`reps') seed(`=20261300 + 10 * `e' + `s'') noci nograph
        post `pf' (`e') ("`v'") (`bb') (`ss') (r(p)) (`N') (`G')
    }
    restore
}
postclose `pf'
use `res', clear
list, clean
export delimited using "`outcsv'", replace
log close
