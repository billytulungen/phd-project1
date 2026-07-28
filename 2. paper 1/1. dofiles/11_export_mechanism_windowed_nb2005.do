* [2026-07-28] $ctrl_base diganti kontrol BASELINE (bad-control fix);
* sumber data -> analysis_panel_nb2005.dta. Lihat
* quality_reports/2026-07-28_primary_spec_RESOLUTION.md
********************************************************************************
* 11_export_mechanism_windowed_nb2005.do
* Publication LaTeX table for the mechanism-discrimination result (nb2005,
* windowed absorbing first exposure): communal conflict vs theft vs robbery vs
* assault side by side. CS(2021) ATT + Pre_avg (Panel A) and Sun-Abraham Tp0
* (Panel B). Crime outcomes from 3. temp/mech_fresh_nb2005.csv (5 waves:
* 2005/2008/2018/2021/2024); conflict from main panel (7 waves). No controls
* for crime (raw-PODES outcomes); conflict WITH standard controls to match the
* headline spec is reported in the main table — here conflict is run no-controls
* for apples-to-apples with crime outcomes.
* Output: 5. output/tables/tab_mechanism_crime_nb2005.tex (+ copy to 6. paper/tables/)
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/11_export_mechanism_windowed_nb2005.log", replace text

import delimited "3. temp/mech_fresh_nb2005.csv", clear stringcols(1)
tempfile mech
save `mech'

use "4. cleandata/analysis_panel_nb2005.dta", clear
keep if in_sample == 1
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
merge m:1 id_parent_2003 year_podes using `mech', ///
    keepusing(crime_theft crime_robbery crime_assault) keep(master match) nogenerate

* SA constructs
gen cohort = g_wave
replace cohort = . if g_wave == 0
gen byte never_treat = (g_wave == 0)
gen rel_time = wave_num - cohort
gen byte g_Tm3 = (rel_time <= -3) & !never_treat & !missing(rel_time)
gen byte g_Tm2 = (rel_time == -2) & !never_treat
gen byte g_Tp0 = (rel_time == 0)  & !never_treat
gen byte g_Tp1 = (rel_time == 1)  & !never_treat
gen byte g_Tp2 = (rel_time == 2)  & !never_treat
gen byte g_Tp3 = (rel_time >= 3)  & !never_treat & !missing(rel_time)

gen g_wave_cs = g_wave

* ---- estimates per outcome (csdid WITH standard controls = main spec) ----
* Controls (2026-07-17): pop/n_hh dropped -- absent from raw PODES 2014+ (BPS stopped
* disseminating them), so they were fabricated zeros and are now honestly missing.
* Puskesmas count -> binary pusk_avail: PODES 2008 has no count (r604d_3/e_3 do not
* exist), so L_n_puskesmas alone deletes wave 2011. See session log 2026-07-17.
global ctrl_base "b0_any_hh_elec b0_rd_asph b0_internet b0_police b0_pusk_avail b0_n_schl_prm b0_dist_district_cap"
foreach y in conflict_any crime_theft crime_robbery crime_assault {
    quietly summarize `y'
    local base_`y' = r(mean)
    set seed 42
    quietly csdid `y' $ctrl_base, ivar(village_code) time(wave_num) gvar(g_wave_cs) method(dripw) notyet
    local N_`y' = e(N)
    quietly csdid_estat simple
    matrix S = r(table)
    local cs_b_`y'  = S[1,1]
    local cs_se_`y' = S[2,1]
    local cs_p_`y'  = S[4,1]
    quietly csdid_estat event
    matrix E = r(table)
    local pre_b_`y'  = E[1,1]
    local pre_p_`y'  = E[4,1]
    local post_b_`y' = E[1,2]
    local post_p_`y' = E[4,2]
    di as text "  [`y'] base=" %6.4f `base_`y'' "  CS=" %7.4f `cs_b_`y'' " (se " %6.4f `cs_se_`y'' ", p " %5.3f `cs_p_`y'' ")"
    di as text "         Pre=" %7.4f `pre_b_`y'' " (p " %4.2f `pre_p_`y'' ")  Post=" %7.4f `post_b_`y'' " (p " %4.2f `post_p_`y'' ")  N=" %9.0fc `N_`y''
}

* Verified numbers echoed above; final LaTeX written from this log
* (see 5. output/tables/tab_mechanism_crime_nb2005.tex).
di as text "DONE $S_DATE $S_TIME"
log close
