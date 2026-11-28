********************************************************************************
* c04_boottest.do  (v2_fable, Stage C)
* Wild cluster bootstrap for PAP v2 section 6.3 on the stacked first-difference regression (eq. 3):
*   dY_ie = alpha_e + tau D_ie + e_ie, weights 1/(2 n_Te) for T and 1/(2 n_Ce) for C so that the pooled
*   coefficient equals the equal-weight mean of the episode contrasts; clusters = episodes (7-8).
*   WCR-C: boottest, weighttype(webb) reps(9999)          (restricted, with CI)
*   WCR-S: boottest, weighttype(webb) reps(9999) jk noci   (jackknife-adjusted, p-value only)
* Input : 5. output/tables/c02_tumpukan`suf'.csv (e, D, dY, w); no unit identifiers.
* Argument: suffix ("" for actual, "_PLASEBO" for the code test on placebo outputs).
* Output: 5. output/tables/c04_boottest`suf'.csv
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
args suf
cd "/Users/billytulungen/PhD Project/2. paper 1/v2_fable"
log using "2. log/c04_boottest`suf'.log", replace text
which boottest

import delimited using "5. output/tables/c02_tumpukan`suf'.csv", clear varnames(1)
count
tab e
regress dy d i.e [pw=w], vce(cluster e)
local b = _b[d]
local se_cr1 = _se[d]
boottest d, weighttype(webb) reps(9999) seed(20261111) cluster(e) level(95)
local p_wcrc = r(p)
mat ci = r(CI)
local lo_wcrc = ci[1,1]
local hi_wcrc = ci[1,2]
boottest d, weighttype(webb) reps(9999) seed(20261111) cluster(e) jk noci
local p_wcrs = r(p)
* CV3 (delete-one-cluster jackknife) standard error, computed by hand because vce(jackknife) drops the
* episode dummy of the deleted cluster; cross-check of the python jackknife over episode contrasts
levelsof e, local(eps)
local E = r(r)
matrix J = J(`E', 1, .)
local i = 1
foreach g of local eps {
    quietly regress dy d i.e [pw=w] if e != `g'
    matrix J[`i', 1] = _b[d]
    local ++i
}
mata: J = st_matrix("J"); E = rows(J); st_numscalar("se_cv3", sqrt((E - 1) / E * sum((J :- mean(J)):^2)))
local se_cv3 = scalar(se_cv3)
di "CV3 jackknife SE over `E' episodes: `se_cv3'"
clear
set obs 1
gen tau_pp = 100 * `b'
gen se_cr1_pp = 100 * `se_cr1'
gen se_cv3_pp = 100 * `se_cv3'
gen p_wcr_c = `p_wcrc'
gen ci_wcr_c_lo_pp = 100 * `lo_wcrc'
gen ci_wcr_c_hi_pp = 100 * `hi_wcrc'
gen p_wcr_s = `p_wcrs'
export delimited using "5. output/tables/c04_boottest`suf'.csv", replace
list
log close
