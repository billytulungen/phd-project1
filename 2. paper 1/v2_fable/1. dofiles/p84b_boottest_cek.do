********************************************************************************
* p84b_boottest_cek.do
* D116/D116a cross-check: reghdfe + boottest (WCR, Webb) on the stacked model, group H (first post wave not 2021), spec 1
* Output: aggregate csv in the scratchpad (path given as argument); read and deleted by p84_d116.py
* Args  : datafile outcsv reps smoke nep   (called by p84_d116.py; temporary unit file in the scratchpad)
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
args dta outcsv reps smoke nep
cd "/Users/billytulungen/PhD Project/2. paper 1/v2_fable"
local sfx = cond("`smoke'" == "1", "_smoke", "")
log using "2. log/p84b_boottest_cek`sfx'.log", replace text
which reghdfe
which boottest

use "`dta'", clear
count
* episode-specific slopes: D x 1{wave = w} for w != k0, Ntil_other, D x L_c x post
local rhs ""
local poscols ""
forvalues e = 1/`nep' {
    quietly summarize k0 if ep == `e', meanonly
    local k0 = r(mean)
    quietly summarize pos1 if ep == `e', meanonly
    local p1 = r(mean)
    foreach w in 2011 2014 2018 2021 2024 {
        if `w' != `k0' {
            quietly gen double x_`e'_`w' = d * (ep == `e') * (wave == `w')
            local rhs "`rhs' x_`e'_`w'"
        }
    }
    quietly gen double n_`e' = nl * (ep == `e')
    quietly gen double l_`e' = dlp * (ep == `e')
    local rhs "`rhs' n_`e' l_`e'"
    local poscols "`poscols' x_`e'_`p1'"
}
egen long we = group(ep wave)
reghdfe y `rhs' i.we, absorb(ue) vce(cluster kab)    // boottest takes one absorbed FE only; wave x episode FE as dummies
local N = e(N)
local G = e(N_clust)
tempname pf
tempfile res
postfile `pf' str16 var double(b se p_boot) long(nobs nclus) using `res'
foreach v of local rhs {
    post `pf' ("`v'") (_b[`v']) (_se[`v']) (.) (`N') (`G')
}
* headline: equal-weight mean of b_pos1 over the episodes
local comb ""
foreach v of local poscols {
    local comb = cond("`comb'" == "", "`v'", "`comb' + `v'")
}
lincom (`comb') / `nep'
local bk = r(estimate)
local sk = r(se)
boottest (`comb' = 0), weight(webb) reps(`reps') seed(20261400) noci nograph
post `pf' ("kepala") (`bk') (`sk') (r(p)) (`N') (`G')
local s = 0
foreach v of local poscols {
    local ++s
    local bb = _b[`v']
    local ss = _se[`v']
    boottest `v', weight(webb) reps(`reps') seed(`=20261400 + `s'') noci nograph
    post `pf' ("`v'_b") (`bb') (`ss') (r(p)) (`N') (`G')
}
postclose `pf'
use `res', clear
list, clean
export delimited using "`outcsv'", replace
log close
