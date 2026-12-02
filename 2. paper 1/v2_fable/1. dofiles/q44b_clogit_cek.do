********************************************************************************
* q44b_clogit_cek.do
* D168 diagnostic: why clogit (province x wave dummies) reports converged = 0 in q44_nonlinear.do.
* PU040, index 10, separation-free sample as q44. (a) wave FE only; (b) province x wave dummies with the iteration log
* and the dummies whose coefficients diverge; (c) re-estimate after dropping the cells of diverging dummies.
* Output: none (log only)
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1/v2_fable"
log using "2. log/q44b_clogit_cek.log", replace text

use "4. cleandata/q44_panel_v8.dta", clear
keep if pu == 1
local changed = 1
while `changed' {
    local nb = _N
    bysort unit: egen double v_u = sd(y01)
    drop if v_u == 0
    bysort provwave: egen double m_c = mean(y01)
    drop if m_c == 0 | m_c == 1
    drop v_u m_c
    local changed = (_N < `nb')
}
count
* (a) wave FE only
clogit y01 gs10 i.wave i.wave#c.lnpop, group(unit) vce(cluster kec_id)
di as res "(a) wave FE: b = " %9.5f _b[gs10] " se = " %8.5f _se[gs10] " converged = " e(converged)
* (b) province x wave dummies, iteration log shown
clogit y01 gs10 i.provwave i.wave#c.lnpop, group(unit) iterate(60)
di as res "(b) prov x wave: b = " %9.5f _b[gs10] " converged = " e(converged) " ll = " e(ll)
matrix B = e(b)
local bad ""
foreach c of local colnames {
}
local names : colnames B
local k = 0
foreach nm of local names {
    local k = `k' + 1
    if abs(B[1, `k']) > 8 & strpos("`nm'", "provwave") {
        di as txt "diverging: `nm' = " B[1, `k']
        local lv = substr("`nm'", 1, strpos("`nm'", ".") - 1)
        local lv = subinstr("`lv'", "b", "", .)
        local lv = subinstr("`lv'", "o", "", .)
        local bad "`bad' `lv'"
    }
}
di as res "diverging province x wave cells: `bad'"
* (c) drop those cells (and units left without variation), re-estimate with cluster SE
foreach c of local bad {
    drop if provwave == `c'
}
local changed = 1
while `changed' {
    local nb = _N
    bysort unit: egen double v_u = sd(y01)
    drop if v_u == 0
    bysort provwave: egen double m_c = mean(y01)
    drop if m_c == 0 | m_c == 1
    drop v_u m_c
    local changed = (_N < `nb')
}
count
clogit y01 gs10 i.provwave i.wave#c.lnpop, group(unit) vce(cluster kec_id) iterate(200)
di as res "(c) prov x wave, diverging cells dropped: b = " %9.5f _b[gs10] " se = " %8.5f _se[gs10] " converged = " e(converged)
log close
