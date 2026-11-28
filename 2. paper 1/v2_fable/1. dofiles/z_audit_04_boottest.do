********************************************************************************
* z_audit_04_boottest.do  (v2_fable, independent estimator audit, 13 Nov 2026)
* Task 6: checks of c04 on the stacked first-difference file.
*   (1) pooled weighted coefficient = equal-weight mean of episode contrasts (computed here by collapse);
*   (2) WCR-C with Webb (as c04), with Rademacher (7 clusters: 128 sign vectors, enumerated), Webb 99,999 reps;
*   (3) WCR-S (jk); unrestricted WCU for contrast; (4) CV3 by hand and CV1 from regress;
*   (5) size of each procedure on the placebo cells is NOT run here (python: z_audit_02_ri.py, CV3 column).
* Argument: suffix of the pipeline file ("_CAS26" or "").
* Output: 5. output/tables/z_audit_04_boottest`suf'.csv
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
args suf
cd "/Users/billytulungen/PhD Project/2. paper 1/v2_fable"
log using "2. log/z_audit_04_boottest`suf'.log", replace text
which boottest

import delimited using "5. output/tables/c02_tumpukan`suf'.csv", clear varnames(1)
count
tab e d
* (1) equal-weight mean of episode contrasts by hand
preserve
collapse (mean) dy (sum) sw = w (count) n = dy, by(e d)
list, sepby(e)
reshape wide dy sw n, i(e) j(d)
gen tau_e = dy1 - dy0
summarize tau_e
scalar tau_hand = r(mean)
scalar E = r(N)
* CV3 on the episode contrasts
quietly summarize tau_e
gen loo = (r(sum) - tau_e) / (r(N) - 1)
quietly summarize loo
scalar se_cv3_hand = sqrt((E - 1) / E * r(Var) * (r(N) - 1))
* conventional SE of the mean of E contrasts, for reference
quietly summarize tau_e
scalar se_mean = r(sd) / sqrt(r(N))
restore
regress dy d i.e [pw=w], vce(cluster e)
scalar b_pool = _b[d]
scalar se_cr1 = _se[d]
di "pooled " %12.9f b_pool "  hand " %12.9f tau_hand "  diff " %12.3e (b_pool - tau_hand)
assert abs(b_pool - tau_hand) < 1e-8   // weights are read from a csv with 9 significant digits
di "CV3 hand " %9.6f se_cv3_hand "  SE of mean of contrasts " %9.6f se_mean "  CR1 " %9.6f se_cr1
* t(E-1) interval with CV3
scalar t6 = invttail(E - 1, 0.025)
di "CV3 t(" E - 1 ") interval: " %9.5f (b_pool - t6 * se_cv3_hand) " ; " %9.5f (b_pool + t6 * se_cv3_hand)

* (2) WCR-C variants
boottest d, weighttype(webb) reps(9999) seed(20261111) cluster(e) level(95) nograph
scalar p_webb = r(p)
matrix c1 = r(CI)
boottest d, weighttype(rademacher) reps(9999) seed(20261111) cluster(e) level(95) nograph
scalar p_rad = r(p)
matrix c2 = r(CI)
di "Rademacher reps actually used: " r(reps)
boottest d, weighttype(webb) reps(99999) seed(20261111) cluster(e) level(95) nograph
scalar p_webb99 = r(p)
matrix c3 = r(CI)
* (3) WCR-S (jackknife-adjusted) and WCU
boottest d, weighttype(webb) reps(9999) seed(20261111) cluster(e) jk nograph
scalar p_wcrs = r(p)
matrix c4 = r(CI)
boottest d, weighttype(webb) reps(9999) seed(20261111) cluster(e) nonull nograph
scalar p_wcu = r(p)
matrix c5 = r(CI)

clear
set obs 1
gen tau_pp = 100 * b_pool
gen se_cr1_pp = 100 * se_cr1
gen se_cv3_pp = 100 * se_cv3_hand
gen se_rata_kontras_pp = 100 * se_mean
gen p_wcrc_webb = p_webb
gen ci_wcrc_webb_lo = 100 * c1[1,1]
gen ci_wcrc_webb_hi = 100 * c1[1,2]
gen p_wcrc_rademacher = p_rad
gen ci_wcrc_rad_lo = 100 * c2[1,1]
gen ci_wcrc_rad_hi = 100 * c2[1,2]
gen p_wcrc_webb_99999 = p_webb99
gen ci_wcrc_webb99_lo = 100 * c3[1,1]
gen ci_wcrc_webb99_hi = 100 * c3[1,2]
gen p_wcrs = p_wcrs
gen ci_wcrs_lo = 100 * c4[1,1]
gen ci_wcrs_hi = 100 * c4[1,2]
gen p_wcu = p_wcu
gen ci_wcu_lo = 100 * c5[1,1]
gen ci_wcu_hi = 100 * c5[1,2]
export delimited using "5. output/tables/z_audit_04_boottest`suf'.csv", replace
list
log close
