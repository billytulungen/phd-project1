********************************************************************************
* p07_diagnostik_b11.do
* Deviation D45a: B11 (baseline 2011), unit + wave FE. Joint pre-trend test of leads k = -3, -2 (ref -1) and
* HonestDiD relative-magnitudes bounds for k = 0, 1, 2, for TWFE ES and Sun-Abraham (same RD set as p05).
* Args  : tr (ide3 | mmi; D46)
* Output: 5. output/tables/p07_honestdid_b11[_mmi].csv ; log 2. log/p07_diagnostik_b11[_mmi].log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1/v2_fable"
args tr
if "`tr'" == "" local tr ide3
local tag = cond("`tr'" == "ide3", "", "_`tr'")
log using "2. log/p07_diagnostik_b11`tag'.log", replace text
which honestdid
use "4. cleandata/p04_`tr'_krb_B11.dta", clear
drop if drop_bin == 1          // as p05 Part B: units treated at baseline excluded
xtset uid t
gen rel = t - G if G > 0
foreach k in 4 3 2 {
    gen byte F`k' = (rel == -`k')
}
foreach k in 0 1 2 3 {
    gen byte L`k' = (rel == `k')
}
gen Gc = G if G > 0
gen byte never = (G == 0)
tempname H
postfile `H' str12 est str4 target double(mbar lb ub) using "5. output/tables/p07_honestdid_b11`tag'.dta", replace

* ---- TWFE ES ----
reghdfe y F4 F3 F2 L0 L1 L2 L3, absorb(uid t) vce(cluster kabn)
test F3 F2
di "TWFE ES joint test k=-3,-2: F = " r(F) ", p = " r(p)
test F4 F3 F2
di "TWFE ES joint test k=-4..-2: F = " r(F) ", p = " r(p)
matrix B0 = e(b)
matrix V0 = e(V)
foreach h in 0 1 2 {
    matrix b = (B0[1, "F3"], B0[1, "F2"], B0[1, "L`h'"])
    matrix V = J(3, 3, 0)
    local nm F3 F2 L`h'
    forvalues i = 1/3 {
        forvalues j = 1/3 {
            local a : word `i' of `nm'
            local c : word `j' of `nm'
            matrix V[`i', `j'] = V0["`a'", "`c'"]
        }
    }
    honestdid, pre(1/2) post(3/3) b(b) vcov(V) delta(rm) mvec(0 0.5 1 1.5 2) gridPoints(2000)
    mata: st_matrix("CI", `s(HonestEventStudy)'.CI)
    forvalues r = 1/`=rowsof(CI)' {
        post `H' ("TWFE ES") ("L`h'") (CI[`r', 1]) (CI[`r', 2]) (CI[`r', 3])
    }
}

* ---- Sun-Abraham ----
eventstudyinteract y F4 F3 F2 L0 L1 L2 L3, cohort(Gc) control_cohort(never) absorb(uid t) vce(cluster kabn)
matrix B0 = e(b_iw)
matrix V0 = e(V_iw)
matrix list B0
* joint test of F3 F2 by hand (Wald)
matrix bp = (B0[1, "F3"], B0[1, "F2"])
matrix Vp = (V0["F3", "F3"], V0["F3", "F2"] \ V0["F2", "F3"], V0["F2", "F2"])
matrix W = bp * invsym(Vp) * bp'
di "Sun-Abraham joint Wald k=-3,-2: chi2(2) = " W[1, 1] ", p = " chi2tail(2, W[1, 1])
foreach h in 0 1 2 {
    matrix b = (B0[1, "F3"], B0[1, "F2"], B0[1, "L`h'"])
    matrix V = J(3, 3, 0)
    local nm F3 F2 L`h'
    forvalues i = 1/3 {
        forvalues j = 1/3 {
            local a : word `i' of `nm'
            local c : word `j' of `nm'
            matrix V[`i', `j'] = V0["`a'", "`c'"]
        }
    }
    honestdid, pre(1/2) post(3/3) b(b) vcov(V) delta(rm) mvec(0 0.5 1 1.5 2) gridPoints(2000)
    mata: st_matrix("CI", `s(HonestEventStudy)'.CI)
    forvalues r = 1/`=rowsof(CI)' {
        post `H' ("Sun-Abraham") ("L`h'") (CI[`r', 1]) (CI[`r', 2]) (CI[`r', 3])
    }
}
postclose `H'
use "5. output/tables/p07_honestdid_b11`tag'.dta", clear
list, sep(0) noobs
export delimited using "5. output/tables/p07_honestdid_b11`tag'.csv", replace
log close
