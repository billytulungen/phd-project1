********************************************************************************
* 08_dcdh_absorbing_nb2005.do
* dCdH (did_multiplegt_dyn) on the ABSORBING window-aligned FIRST-EXPOSURE design
* — same treatment as csdid/Sun-Abraham — to complete the estimator battery.
* (Separate from 08_robustness_dcdh_dinterval_nb2005.do, which uses the
*  non-absorbing D_interval switching treatment.)
* Both outcomes. Output: 2. log/08_dcdh_absorbing_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/08_dcdh_absorbing_nb2005.log", replace text

di as text "========================================================"
di as text " dCdH on ABSORBING first exposure (windowed) — nb2005"
di as text " Date: $S_DATE $S_TIME"
di as text "========================================================"

capture confirm file "3. temp/firstexp_windowed_nb2005.dta"
if _rc {
    di as error "Run 08_build_firstexp_windowed_nb2005.do first."
    exit 601
}

use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
xtset village_code year_podes
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024

* absorbing treatment from first-exposure wave; drop always-treated (g_wave==2)
drop if g_wave == 2
gen byte D_treat = (wave_num >= g_wave & g_wave > 0)
label var D_treat "=1 for all waves >= first-exposure wave (absorbing)"

foreach y in conflict_warga conflict_any {
    di as text ""
    di as text "════════════════════════════════════════════════════════"
    di as text " dCdH (absorbing) — outcome = `y'"
    di as text "════════════════════════════════════════════════════════"
    capture noisily did_multiplegt_dyn `y' village_code wave_num D_treat, ///
        effects(3) placebo(2) cluster(village_code) graph_off
    if _rc {
        di as error "  dCdH absorbing `y' FAILED rc=" _rc
        continue
    }
    mat b = e(b)
    mat V = e(V)
    di as text ""
    di as text "  Effect_1 = " %8.4f b[1,1] "  SE = " %7.4f sqrt(V[1,1])
    di as text "  Effect_2 = " %8.4f b[1,2] "  SE = " %7.4f sqrt(V[2,2])
    di as text "  Effect_3 = " %8.4f b[1,3] "  SE = " %7.4f sqrt(V[3,3])
    di as text "  Placebo_1 = " %8.4f b[1,4] "  SE = " %7.4f sqrt(V[4,4])
    di as text "  Placebo_2 = " %8.4f b[1,5] "  SE = " %7.4f sqrt(V[5,5])
    capture di as text "  Effects joint p = " %6.4f e(p_jointeffects)
    capture di as text "  Placebo joint p = " %6.4f e(p_jointplacebo)
    capture di as text "  N switchers (Effect_1) = " e(N_switchers_effect_1)
}

di as text ""
di as text "========================================================"
di as text " DONE: $S_DATE $S_TIME"
di as text "========================================================"
log close
