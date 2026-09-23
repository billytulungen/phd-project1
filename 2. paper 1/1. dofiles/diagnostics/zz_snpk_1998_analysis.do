version 19
clear all
set more off
cap log close _all
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/zz_snpk_1998_analysis.log", replace text

import delimited "3. temp/snpk_panel_parent98_1998_2014.csv", clear
di as text "  sel total = " _N

* Constant-coverage sample: the 9 provinces SNPK codes in every year 1998-2014
keep if always_covered == 1
di as text "  sel cakupan-konstan = " _N
quietly levelsof parent98
di as text "  kabupaten (induk 1998) = " r(r)

gen byte g_valid = !missing(g_year) & g_year >= 1999 & g_year <= 2013
gen g_use = g_year if g_valid
replace g_use = 0 if !g_valid
drop if !missing(g_year) & g_year < 1999      // always-treated
gen byte D_treat = (year >= g_use & g_use > 0)
quietly levelsof parent98 if g_use > 0
di as text "  TERPAPAR dalam jendela = " r(r)
quietly levelsof parent98
di as text "  kabupaten sesudah buang always-treated = " r(r)
tab g_use if year == 1998

quietly summarize d_identitas
di as text "  basis d_identitas = " %6.4f r(mean)

di _n "===== [1] TWFE linear ====="
reghdfe d_identitas D_treat, absorb(parent98 year) vce(cluster parent98)
di as text "  RESULT lin_b = " %9.6f _b[D_treat] " (" %8.6f _se[D_treat] ")  p = " %6.4f (2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat])))

di _n "===== [2] PROPORTIONAL: Poisson (the test that killed 2005-2014) ====="
capture noisily ppmlhdfe n_identitas D_treat, absorb(parent98 year) cluster(parent98)
if _rc==0 di as text "  RESULT pois_b = " %9.6f _b[D_treat] " setara " %6.1f 100*(exp(_b[D_treat])-1) " persen  (" %8.6f _se[D_treat] ")  p = " %6.4f (2*normal(-abs(_b[D_treat]/_se[D_treat])))

di _n "===== [3] csdid with a REAL pre-period ====="
capture noisily csdid d_identitas, ivar(parent98) time(year) gvar(g_use) method(dripw) notyet
capture noisily csdid_estat simple
capture noisily csdid_estat event, window(-6 6)

di _n "===== [4] LEAVE-ONE-COHORT-OUT ====="
levelsof g_use if g_use > 0, local(GS)
foreach g of local GS {
    quietly reghdfe d_identitas D_treat if g_use != `g', absorb(parent98 year) vce(cluster parent98)
    quietly levelsof parent98 if g_use == `g'
    di as text "  buang kohort `g' (n=" r(r) "): b = " %9.6f _b[D_treat] "  p = " %6.4f (2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat])))
}

di _n "===== [5] RAW rate by event time ====="
gen rel = year - g_use if g_use > 0
table rel if inrange(rel,-6,6), statistic(mean d_identitas) statistic(mean n_identitas) statistic(freq) nformat(%7.4f)

log close
