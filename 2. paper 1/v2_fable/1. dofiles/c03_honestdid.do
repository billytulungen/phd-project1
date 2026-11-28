********************************************************************************
* c03_honestdid.do  (v2_fable, Stage C)
* HonestDiD (Rambachan and Roth 2023) for PAP v2 section 7: sensitivity of tau (episodes with leads)
* to post-earthquake violations of parallel trends.
*   relative magnitudes  Mbar in {0, 0.5, 1, 1.5, 2} plus a fine grid for the breakdown values;
*   smoothness          M    in {0, 0.005, 0.01, 0.02} (appendix).
* b and V from c02 (c02_honestdid_bV`suf'.csv): rows lead_m4, lead_m3, lead_m2, tau_lead7;
*   V_ri_* = covariance of the RI placebo distribution (main), V_jk_* = episode jackknife (R12).
* Argument: suffix ("" for actual, "_PLASEBO" for the code test on placebo outputs).
* Output: 5. output/tables/c03_honestdid`suf'.csv, c03_honestdid_titik_patah`suf'.csv
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
args suf
cd "/Users/billytulungen/PhD Project/2. paper 1/v2_fable"
log using "2. log/c03_honestdid`suf'.log", replace text

import delimited using "5. output/tables/c02_honestdid_bV`suf'.csv", clear varnames(1)
count
assert r(N) == 4
* use the RI-centred coefficients (placebo mean removed), as the RI p-value and Fisher interval do
mkmat b_terpusat_ri, matrix(bt)
matrix b = bt'
tempfile src
save `src'
local out ""
foreach cov in ri jk {
    use `src', clear
    mkmat v_`cov'_lead_m4 v_`cov'_lead_m3 v_`cov'_lead_m2 v_`cov'_tau_lead7, matrix(V)
    matrix list V
    local ok = 1
    forvalues i = 1/4 {
        if missing(V[`i',`i']) local ok = 0
    }
    if `ok' == 0 {
        di as txt "covariance `cov' has missing entries: skipped"
        continue
    }
    * relative magnitudes, reporting grid and fine grid for the breakdown
    honestdid, pre(1/3) post(4/4) b(b) vcov(V) delta(rm) mvec(0 0.5 1 1.5 2) gridPoints(2000)
    mata: st_matrix("CI", `s(HonestEventStudy)'.CI)
    clear
    svmat CI
    rename (CI1 CI2 CI3) (mbar lb ub)
    gen delta = "rm"
    gen kovarians = "`cov'"
    tempfile r1
    save `r1'
    use `src', clear
    honestdid, pre(1/3) post(4/4) b(b) vcov(V) delta(rm) mvec(0(0.1)4) gridPoints(2000)
    mata: st_matrix("CI", `s(HonestEventStudy)'.CI)
    clear
    svmat CI
    rename (CI1 CI2 CI3) (mbar lb ub)
    gen delta = "rm_halus"
    gen kovarians = "`cov'"
    tempfile r2
    save `r2'
    use `src', clear
    honestdid, pre(1/3) post(4/4) b(b) vcov(V) delta(sd) mvec(0 0.005 0.01 0.02) gridPoints(2000)
    mata: st_matrix("CI", `s(HonestEventStudy)'.CI)
    clear
    svmat CI
    rename (CI1 CI2 CI3) (mbar lb ub)
    gen delta = "sd"
    gen kovarians = "`cov'"
    tempfile r3
    save `r3'
    use `r1', clear
    append using `r2'
    append using `r3'
    if "`out'" != "" append using `out'
    tempfile out
    save `out'
}
use `out', clear
sort kovarians delta mbar
export delimited using "5. output/tables/c03_honestdid`suf'.csv", replace
list, sepby(kovarians delta)

* breakdown values on the fine RM grid: smallest Mbar whose interval contains 0, and contains +100% of the base
keep if delta == "rm_halus"
gen memuat_nol = (lb <= 0 & ub >= 0)
bysort kovarians (mbar): gen first0 = sum(memuat_nol)
collapse (min) mbar_patah_nol = mbar if memuat_nol == 1, by(kovarians)
export delimited using "5. output/tables/c03_honestdid_titik_patah`suf'.csv", replace
list
log close
