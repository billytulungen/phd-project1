version 19
clear all
set more off
cap log close _all
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/zz_snpk_scale.log", replace text

import delimited "3. temp/snpk_panel_kab_2005_2014.csv", clear
gen byte g_valid = !missing(g_year) & g_year >= 2005 & g_year <= 2014
gen g_use = g_year if g_valid
replace g_use = 0 if !g_valid
drop if !missing(g_year) & g_year < 2005
gen byte D_treat = (year >= g_use & g_use > 0)
gen byte ever = (g_use > 0)

di _n "===== [A] RATIO TEST: is the 'effect' a scale artefact? ====="
di as text "  rasio 2014/2005 per kelompok (d_identitas):"
forvalues e = 0/1 {
    quietly summarize d_identitas if ever==`e' & year==2005
    local a = r(mean)
    quietly summarize d_identitas if ever==`e' & year==2014
    di as text "    ever=`e' : 2005 = " %6.4f `a' "  2014 = " %6.4f r(mean) "  rasio = " %5.2f (r(mean)/`a')
}

di _n "===== [B] LINEAR (baseline) ====="
reghdfe d_identitas D_treat, absorb(kab2003 year) vce(cluster kab2003)
di as text "  RESULT lin_b = " %9.6f _b[D_treat] " (" %8.6f _se[D_treat] ")  p = " %6.4f (2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat])))

di _n "===== [C] PROPORTIONAL: Poisson on the incidence indicator ====="
capture noisily ppmlhdfe d_identitas D_treat, absorb(kab2003 year) cluster(kab2003)
if _rc == 0 {
    di as text "  RESULT pois_d_b = " %9.6f _b[D_treat] " (" %8.6f _se[D_treat] ")  setara " %6.1f 100*(exp(_b[D_treat])-1) " persen  p = " %6.4f (2*normal(-abs(_b[D_treat]/_se[D_treat])))
}

di _n "===== [D] PROPORTIONAL: Poisson on the COUNT ====="
capture noisily ppmlhdfe n_identitas D_treat, absorb(kab2003 year) cluster(kab2003)
if _rc == 0 {
    di as text "  RESULT pois_n_b = " %9.6f _b[D_treat] " (" %8.6f _se[D_treat] ")  setara " %6.1f 100*(exp(_b[D_treat])-1) " persen  p = " %6.4f (2*normal(-abs(_b[D_treat]/_se[D_treat])))
}

di _n "===== [E] DROP the 2010 level shift: restrict to 2005-2009 ====="
capture noisily reghdfe d_identitas D_treat if year <= 2009, absorb(kab2003 year) vce(cluster kab2003)
if _rc == 0 di as text "  RESULT pre2010_b = " %9.6f _b[D_treat] " (" %8.6f _se[D_treat] ")  p = " %6.4f (2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat])))

di _n "===== [F] AND 2010-2014 only ====="
capture noisily reghdfe d_identitas D_treat if year >= 2010, absorb(kab2003 year) vce(cluster kab2003)
if _rc == 0 di as text "  RESULT post2010_b = " %9.6f _b[D_treat] " (" %8.6f _se[D_treat] ")  p = " %6.4f (2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat])))

di _n "===== [G] never-treated mean by year (is the control rise real?) ====="
table year ever, statistic(mean n_identitas) statistic(mean n_incidents) nformat(%7.3f)

log close
