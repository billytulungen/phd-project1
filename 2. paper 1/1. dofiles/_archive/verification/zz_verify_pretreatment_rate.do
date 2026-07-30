********************************************************************************
* zz_verify_pretreatment_rate.do
* Verify abstract denominators: 4.8% pre-treatment ever-treated conflict rate,
* 2.0% raw pre-treatment rate, 2.6% pooled rate. (Diagnostic — not a paper producer.)
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/zz_verify_pretreatment_rate.log", replace text

use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1

* windowed first-exposure cohort
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)

gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024
drop if g_wave == 2

gen byte ever_treated = (g_wave > 0)
gen byte D_treat = (wave_num >= g_wave & g_wave > 0)

di as text "==== Pooled baseline (all in-sample) ===="
summarize conflict_any
di as text "  pooled conflict_any = " %6.4f r(mean)

di as text "==== Pre-treatment, ever-treated villages (D_treat==0 & ever_treated) ===="
summarize conflict_any if ever_treated==1 & D_treat==0
di as text "  ever-treated PRE rate conflict_any = " %6.4f r(mean)
summarize conflict_warga if ever_treated==1 & D_treat==0
di as text "  ever-treated PRE rate conflict_warga = " %6.4f r(mean)

di as text "==== Never-treated / not-yet raw rate ===="
summarize conflict_any if D_treat==0
di as text "  all untreated-observation rate conflict_any = " %6.4f r(mean)

log close
