********************************************************************************
* q54_oster.do  (v2_fable; deviation D193, logged before this code)
* Oster (2019) coefficient stability for the v8 main cell (psacalc 2.1), pattern of p50_oster.do.
* Sample: PU040 units of the SP2010 frame (7,240 x 5 censuses). Treatment: stock per SD (index 10 gs10; index 9 gs9).
* Unit effects absorbed (areg); wave dummies in both short and long regressions (mcontrol). R2 = areg R2.
* Short: unit + wave effects. Long: (A) + province x wave + ln pop 2010 x wave (= main specification);
* (B) A + eleven PODES 2003 characteristics x wave; (C) B + district fractionalization and polarization x wave.
* Short and long on the same units within each set. Rmax = min(1.3 R~, 1) and Rmax = 1.
* Province x wave entered as explicit dummies for all provinces but one and waves 2014-2024 (full rank with unit and
* wave effects). Gate: long A, index 10 = q40 (-1.52267745).
* Input : 3. temp/q54_oster_input.dta (from q54_oster.py; moved to Trash by the caller after the run). Output: 5. output/tables/q54/q54_oster.csv
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1/v2_fable"
log using "2. log/q54_oster.log", replace text
which psacalc
use "3. temp/q54_oster_input.dta", clear
count
tab wave, gen(w_)
local wd w_2 w_3 w_4 w_5
* province x wave dummies, reference province = the first in sort order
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
local m03 adat03 multietnis03 bpd03 kota03 tani03 pasar03 pusk03 sd03 konflik03 kejahatan03 gempa03
local mfp F_bazzi P_bazzi
foreach v of local m03 {
    forvalues j = 2/5 {
        gen double c_`v'_`j' = `v' * w_`j'
    }
}
foreach v of local mfp {
    forvalues j = 2/5 {
        gen double c_`v'_`j' = `v' * w_`j'
    }
}
* sample flags (unit-level completeness)
egen byte miss03 = rowmiss(`m03')
egen byte missfp = rowmiss(`m03' `mfp')
bysort uid: egen byte any03 = max(miss03 > 0)
bysort uid: egen byte anyfp = max(missfp > 0)
gen byte sA = 1
gen byte sB = (any03 == 0)
gen byte sC = (anyfp == 0)
foreach s in A B C {
    quietly count if s`s'
    di "set `s': " r(N) " unit-waves"
}
local LA `pw' c_lnpop_*
local LB `LA' c_adat03_* c_multietnis03_* c_bpd03_* c_kota03_* c_tani03_* c_pasar03_* c_pusk03_* c_sd03_* c_konflik03_* c_kejahatan03_* c_gempa03_*
local LC `LB' c_F_bazzi_* c_P_bazzi_*
capture mkdir "5. output/tables/q54"
tempname H
postfile `H' str6 idx str2 set str6 rmaxrule double(n_obs b_short r_short b_long r_long rmax delta_b0 beta_d1) using "3. temp/q54_hasil.dta", replace
foreach x in gs10 gs9 {
    foreach s in A B C {
        quietly areg y `x' `wd' if s`s', absorb(uid)
        local bs = _b[`x']
        local rs = e(r2)
        areg y `x' `wd' `L`s'' if s`s', absorb(uid)
        local bl = _b[`x']
        local rl = e(r2)
        local nn = e(N)
        if "`x'" == "gs10" & "`s'" == "A" {
            di "GATE long A index 10 = q40: " %12.8f `bl' " vs -1.52267745"
            assert abs(`bl' - (-1.52267745)) < 1e-6
        }
        foreach rule in oster one {
            if "`rule'" == "oster" local rm = min(1.3 * `rl', 1)
            else local rm = 1
            psacalc delta `x', mcontrol(`wd') rmax(`rm') beta(0)
            local d = r(delta)
            psacalc beta `x', mcontrol(`wd') rmax(`rm') delta(1)
            local bb = r(beta)
            post `H' ("`x'") ("`s'") ("`rule'") (`nn') (`bs') (`rs') (`bl') (`rl') (`rm') (`d') (`bb')
        }
    }
}
postclose `H'
use "3. temp/q54_hasil.dta", clear
format b_* beta_d1 delta_b0 %9.4f
format r_* rmax %9.5f
list, noobs abbreviate(12) sep(2)
export delimited using "5. output/tables/q54/q54_oster.csv", replace
log close
