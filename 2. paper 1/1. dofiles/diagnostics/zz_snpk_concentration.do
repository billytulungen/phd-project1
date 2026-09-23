*===============================================================================
* zz_snpk_concentration.do  -- DIAGNOSTIC, read-only, writes no table
*
* Question: the PODES result died because 3 of 19 earthquakes supplied 88.7% of
* it and their pre-event convergence was larger than their post-event move.
* Does the SNPK identity-conflict result survive the SAME test?
*===============================================================================
version 19
clear all
set more off
cap log close _all
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/zz_snpk_concentration.log", replace text

import delimited "3. temp/snpk_panel_kab_2005_2014.csv", clear
gen byte d_konflik = (n_konflik_total > 0)
gen byte g_valid = !missing(g_year) & g_year >= 2005 & g_year <= 2014
gen g_use = g_year if g_valid
replace g_use = 0 if !g_valid
drop if !missing(g_year) & g_year < 2005
gen byte D_treat = (year >= g_use & g_use > 0)

di _n "===== [1] HEADLINE REPRODUCTION ====="
reghdfe d_identitas D_treat, absorb(kab2003 year) vce(cluster kab2003)
di as text "  RESULT twfe_identitas = " %9.6f _b[D_treat] " (" %8.6f _se[D_treat] ")"

di _n "===== [2] PER-COHORT ATT (csdid group) ====="
csdid d_identitas, ivar(kab2003) time(year) gvar(g_use) method(dripw) notyet
csdid_estat group

di _n "===== [3] EVENT-TIME LEADS AND LAGS ====="
csdid_estat event, window(-5 5)

di _n "===== [4] LEAVE-ONE-COHORT-OUT (TWFE) ====="
levelsof g_use if g_use > 0, local(GS)
foreach g of local GS {
    quietly reghdfe d_identitas D_treat if g_use != `g', absorb(kab2003 year) vce(cluster kab2003)
    quietly count if g_use == `g' & year == 2005
    di as text "  drop cohort `g' (n_kab = " r(N) "):  b = " %9.6f _b[D_treat] "  se = " %8.6f _se[D_treat] "  p = " %6.4f (2*ttail(e(df_r), abs(_b[D_treat]/_se[D_treat])))
}

di _n "===== [5] RAW identity-conflict rate, treated vs never-treated, by year ====="
gen byte ever = (g_use > 0)
table year ever, statistic(mean d_identitas) nformat(%6.4f)

di _n "===== [6] RAW rate by cohort, event time ====="
gen rel = year - g_use if g_use > 0
table rel if inrange(rel,-5,5), statistic(mean d_identitas) statistic(freq) nformat(%6.4f)

log close
