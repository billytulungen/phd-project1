********************************************************************************
* q54b_oster_grid.do  (v2_fable; deviation D193b, logged before this code)
* Bias-adjusted beta over a grid of delta for set A, index 10 (as q54_oster.do), Rmax = 1.3 R~.
* Input : 3. temp/q54_oster_input.dta. Output: 5. output/tables/q54/q54b_grid.csv
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1/v2_fable"
log using "2. log/q54b_oster_grid.log", replace text
use "3. temp/q54_oster_input.dta", clear
tab wave, gen(w_)
local wd w_2 w_3 w_4 w_5
levelsof prov, local(provs)
local ref : word 1 of `provs'
local pw
foreach p of local provs {
    if `p' != `ref' {
        forvalues j = 2/5 {
            gen byte pw_`p'_`j' = (prov == `p') * w_`j'
            local pw `pw' pw_`p'_`j'
        }
    }
}
forvalues j = 2/5 {
    gen double c_lnpop_`j' = lnpop * w_`j'
}
areg y gs10 `wd' `pw' c_lnpop_*, absorb(uid)
local rm = min(1.3 * e(r2), 1)
tempname H
postfile `H' double(delta beta) using "3. temp/q54b.dta", replace
foreach d in -1 -0.5 0 0.25 0.5 0.6 0.7 0.74 0.8 0.9 1 1.5 2 {
    psacalc beta gs10, mcontrol(`wd') rmax(`rm') delta(`d')
    post `H' (`d') (r(beta))
}
postclose `H'
use "3. temp/q54b.dta", clear
list, noobs
export delimited using "5. output/tables/q54/q54b_grid.csv", replace
log close
