********************************************************************************
* q54d_oster_kisi.do  (v2_fable; deviation D224, logged before this code)
* Fine delta grid of the bias-adjusted coefficient (psacalc beta, exact Oster formula) for set A, index 10, with the
* data preparation of q54c_oster_within.do copied verbatim (within-unit transformation, wave dummies as mcontrol).
* Rmax = min(1.3 R~_within, 1). Gate: delta = 0 returns the controlled coefficient; delta = 1 returns q54c beta_d1.
* Input : 3. temp/q54_oster_input.dta (q54_oster.py). Output: 5. output/tables/q54/q54d_kisi.csv
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1/v2_fable"
log using "2. log/q54d_oster_kisi.log", replace text
use "3. temp/q54_oster_input.dta", clear
tab wave, gen(w_)
levelsof prov, local(provs)
local ref : word 1 of `provs'
local pw
foreach p of local provs {
    if `p' != `ref' {
        forvalues j = 2/5 {
            gen double pw_`p'_`j' = (prov == `p') * w_`j'
            local pw `pw' pw_`p'_`j'
        }
    }
}
forvalues j = 2/5 {
    gen double c_lnpop_`j' = lnpop * w_`j'
}
local m03 adat03 multietnis03 bpd03 kota03 tani03 pasar03 pusk03 sd03 konflik03 kejahatan03 gempa03
local mfp F_bazzi P_bazzi
foreach v in `m03' `mfp' {
    forvalues j = 2/5 {
        gen double c_`v'_`j' = `v' * w_`j'
    }
}
egen byte miss03 = rowmiss(`m03')
egen byte missfp = rowmiss(`m03' `mfp')
bysort uid: egen byte any03 = max(miss03 > 0)
bysort uid: egen byte anyfp = max(missfp > 0)
gen byte sA = 1
gen byte sB = (any03 == 0)
gen byte sC = (anyfp == 0)
local wd w_2 w_3 w_4 w_5
local LA `pw' c_lnpop_*
local LB `LA' c_adat03_* c_multietnis03_* c_bpd03_* c_kota03_* c_tani03_* c_pasar03_* c_pusk03_* c_sd03_* c_konflik03_* c_kejahatan03_* c_gempa03_*
local LC `LB' c_F_bazzi_* c_P_bazzi_*
* within-unit transformation (balanced panel: all units observed in all five censuses in every set)
foreach v of varlist y gs10 gs9 `wd' `LC' {
    bysort uid: egen double _m = mean(`v')
    gen double d_`v' = `v' - _m
    drop _m
}
local dwd d_w_2 d_w_3 d_w_4 d_w_5
foreach s in A B C {
    local dL`s'
    foreach v of varlist `L`s'' {
        local dL`s' `dL`s'' d_`v'
    }
}
regress d_y d_gs10 `dwd' `dLA'
local b_long = _b[d_gs10]
local rm = min(1.3 * e(r2), 1)
display "Rmax = " %9.6f `rm' "  b_long = " %12.8f `b_long'
tempname G
postfile `G' double(delta beta) using "3. temp/q54d_kisi.dta", replace
forvalues i = 0/50 {
    local d = `i' * 0.05
    quietly psacalc beta d_gs10, mcontrol(`dwd') rmax(`rm') delta(`d')
    post `G' (`d') (r(beta))
}
postclose `G'
use "3. temp/q54d_kisi.dta", clear
quietly summarize beta if abs(delta) < 1e-9
assert abs(r(mean) - `b_long') < 1e-6
quietly summarize beta if abs(delta - 1) < 1e-9
display "GATE delta=1: " %12.8f r(mean) " (q54c: -1.64979969)"
assert abs(r(mean) - (-1.649799694175367)) < 1e-6
list, noobs sep(10)
export delimited using "5. output/tables/q54/q54d_kisi.csv", replace
log close
