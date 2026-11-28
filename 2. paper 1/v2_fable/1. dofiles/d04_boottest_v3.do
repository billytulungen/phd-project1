********************************************************************************
* d04_boottest_v3.do  (v2_fable, PAP v3)
* Wild cluster bootstrap reported beside the primary CV3 inference (PAP v3 section 6.1), on the stacked
* first-difference regression (eq. 3):
*   dY_ie = alpha_e + tau D_ie + e_ie, weights 1/(2 n_Te) for T and 1/(2 n_Ce) for C, so that the pooled
*   coefficient equals the equal-weight mean of the episode contrasts; clusters = episodes.
*   WCR-C Webb:        boottest, weighttype(webb) reps(9999)
*   WCR-C Rademacher:  boottest, weighttype(rademacher) reps(9999)  (enumerated in full when 2^G <= 9999;
*                      with 7 episodes: 128 sign vectors)
*   CV3 by hand (delete-one-episode) with the t(E-1) interval and p-value, as a cross-check of d02.
* WCR-S is not reported: with episode fixed effects only it is numerically the same as WCR-C here (audit).
* Estimands: tau and the three mechanism tests (M-A, M-B, M-C).
* Input : 5. output/tables/d02_tumpukan`suf'.csv (estimand, e, D, dY, w); no unit identifiers.
* Argument: suffix ("_v3" for actual, "_v3_PLASEBO" for the code test on placebo outputs).
* Output: 5. output/tables/d04_boottest`suf'.csv
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
args suf
cd "/Users/billytulungen/PhD Project/2. paper 1/v2_fable"
log using "2. log/d04_boottest`suf'.log", replace text
which boottest

import delimited using "5. output/tables/d02_tumpukan`suf'.csv", clear varnames(1) asdouble
count
tab estimand
tempfile semua
save `semua'
tempname ph
tempfile res
postfile `ph' str40 estimand double(n_obs n_episode tau_pp se_cr1_pp se_cv3_pp p_cv3_t ci_cv3_lo_pp ci_cv3_hi_pp ///
    p_wcrc_webb ci_wcrc_webb_lo_pp ci_wcrc_webb_hi_pp p_wcrc_rademacher ci_wcrc_rad_lo_pp ci_wcrc_rad_hi_pp ///
    reps_rademacher) using `res', replace
levelsof estimand, local(daftar)
foreach nm of local daftar {
    use `semua', clear
    keep if estimand == "`nm'"   // one estimand per pass
    quietly levelsof e, local(eps)
    local E = r(r)
    if `E' < 3 {
        di as txt "`nm': fewer than 3 episodes - skipped"
        continue
    }
    regress dy d i.e [pw=w], vce(cluster e)
    local b = _b[d]
    local se_cr1 = _se[d]
    local N = e(N)
    boottest d, weighttype(webb) reps(9999) seed(20261111) cluster(e) level(95) nograph
    local p_webb = r(p)
    matrix c1 = r(CI)
    boottest d, weighttype(rademacher) reps(9999) seed(20261111) cluster(e) level(95) nograph
    local p_rad = r(p)
    matrix c2 = r(CI)
    local reps_rad = r(reps)
    * CV3: delete-one-episode jackknife of the pooled coefficient
    matrix J = J(`E', 1, .)
    local i = 1
    foreach g of local eps {
        quietly regress dy d i.e [pw=w] if e != `g'
        matrix J[`i', 1] = _b[d]
        local ++i
    }
    mata: J = st_matrix("J"); E = rows(J); st_numscalar("se_cv3", sqrt((E - 1) / E * sum((J :- mean(J)):^2)))
    local se_cv3 = scalar(se_cv3)
    local t = invttail(`E' - 1, 0.025)
    local p_t = 2 * ttail(`E' - 1, abs(`b' / `se_cv3'))
    post `ph' ("`nm'") (`N') (`E') (100 * `b') (100 * `se_cr1') (100 * `se_cv3') (`p_t') ///
        (100 * (`b' - `t' * `se_cv3')) (100 * (`b' + `t' * `se_cv3')) ///
        (`p_webb') (100 * c1[1,1]) (100 * c1[1,2]) (`p_rad') (100 * c2[1,1]) (100 * c2[1,2]) (`reps_rad')
}
postclose `ph'
use `res', clear
export delimited using "5. output/tables/d04_boottest`suf'.csv", replace
list, noobs
log close
