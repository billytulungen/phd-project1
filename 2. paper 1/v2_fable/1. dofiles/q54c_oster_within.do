********************************************************************************
* q54c_oster_within.do  (v2_fable; deviation D193c, logged before this code)
* Oster (2019) with unit fixed effects in BOTH short and long regressions, as designed in D193: every variable is
* demeaned by unit (exact for the balanced panel), then regress + psacalc with the demeaned wave dummies as mcontrol.
* R2 is therefore the within-unit R2. Sets A/B/C and indices as q54_oster.do; delta grid for set A, index 10.
* Input : 3. temp/q54_oster_input.dta. Output: 5. output/tables/q54/q54c_{oster,grid}.csv
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1/v2_fable"
log using "2. log/q54c_oster_within.log", replace text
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
tempname H
postfile `H' str6 idx str2 set str6 rmaxrule double(n_obs b_short r_short b_long r_long rmax delta_b0 beta_d1) using "3. temp/q54c.dta", replace
foreach x in gs10 gs9 {
    foreach s in A B C {
        quietly regress d_y d_`x' `dwd' if s`s'
        local bs = _b[d_`x']
        local rs = e(r2)
        regress d_y d_`x' `dwd' `dL`s'' if s`s'
        local bl = _b[d_`x']
        local rl = e(r2)
        local nn = e(N)
        if "`x'" == "gs10" & "`s'" == "A" {
            di "GATE long A index 10 = q40: " %12.8f `bl' " vs -1.52267745"
            assert abs(`bl' - (-1.52267745)) < 1e-6
        }
        foreach rule in oster one {
            if "`rule'" == "oster" local rm = min(1.3 * `rl', 1)
            else local rm = 1
            psacalc delta d_`x', mcontrol(`dwd') rmax(`rm') beta(0)
            local d = r(delta)
            psacalc beta d_`x', mcontrol(`dwd') rmax(`rm') delta(1)
            local bb = r(beta)
            post `H' ("`x'") ("`s'") ("`rule'") (`nn') (`bs') (`rs') (`bl') (`rl') (`rm') (`d') (`bb')
        }
    }
}
postclose `H'
* delta grid, set A, index 10, Rmax = 1.3 R~
regress d_y d_gs10 `dwd' `dLA'
local rm = min(1.3 * e(r2), 1)
tempname G
postfile `G' double(delta beta) using "3. temp/q54c_grid.dta", replace
foreach d in -1 -0.5 0 0.25 0.5 1 1.5 2 3 5 10 {
    psacalc beta d_gs10, mcontrol(`dwd') rmax(`rm') delta(`d')
    post `G' (`d') (r(beta))
}
postclose `G'
use "3. temp/q54c.dta", clear
list, noobs abbreviate(12) sep(2)
export delimited using "5. output/tables/q54/q54c_oster.csv", replace
use "3. temp/q54c_grid.dta", clear
list, noobs
export delimited using "5. output/tables/q54/q54c_grid.csv", replace
log close
