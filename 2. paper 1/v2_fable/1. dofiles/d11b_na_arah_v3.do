********************************************************************************
* d11b_na_arah_v3.do
* Deviation D3 amendment: non-absorbing exposure (NA) by direction of switch --
* switchers(in) = new damaging shaking since the previous enumeration; switchers(out) =
* status turning off in the next interval (mostly Aceh 2004 / Nias 2005 units in 2008).
* Output: 5. output/tables/d11b_na_arah_v3.csv
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1/v2_fable"
log using "2. log/d11b_na_arah_v3.log", replace text

tempname H
postfile `H' str12 desain str60 spek str20 koef double(b se) long(N) using "5. output/tables/d11b_na_arah_v3.dta", replace
use "4. cleandata/d10_panel_paparan_v3.dta", clear
xtset uid t
foreach arah in in out {
    foreach tr in prov nasional {
        local opt = cond("`tr'" == "prov", "trends_nonparam(prov)", "")
        ereturn clear
        capture noisily did_multiplegt_dyn y_na uid t d_na, effects(3) placebo(2) cluster(kabn) switchers(`arah') `opt' graph_off
        if _rc == 0 & "`e(cmd)'" != "" {
            tempname bb VV
            matrix `bb' = e(b)
            matrix `VV' = e(V)
            local nm : colnames `bb'
            local k = 0
            foreach c of local nm {
                local ++k
                post `H' ("na_`arah'") ("dCdH `tr'") ("`c'") (`bb'[1, `k']) (sqrt(`VV'[`k', `k'])) (.)
            }
        }
        else di "NO ESTIMATE: na `arah' `tr'"
    }
}
postclose `H'
use "5. output/tables/d11b_na_arah_v3.dta", clear
export delimited using "5. output/tables/d11b_na_arah_v3.csv", replace
list, sep(0) abbreviate(20)
log close
