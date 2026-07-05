********************************************************************************
* 08_acled_mobviolence_nb2005.do
* DECISIVE ACLED test on the scripted event-level rebuild (08_acled_event_join.py):
* exact May-window outcomes, precision-1 events, direct id_parent_2003 join.
* Key outcome: MOB VIOLENCE (ACLED sub-event = communal analogue) vs VIOLENT
* DEMONSTRATION (protest-type). If mob violence is flat/down while any rise
* comes from demonstrations -> tension resolved, consistent with mechanism.
* (Brace-free.) Output: 2. log/08_acled_mobviolence_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/08_acled_mobviolence_nb2005.log", replace text

di as text "==== ACLED mob-violence test (scripted May-window rebuild) ===="
di as text " Date: $S_DATE $S_TIME"

import delimited "3. temp/acled_event_wave_nb2005.csv", clear stringcols(1)
tempfile acl
save `acl'

use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
keep if inlist(year_podes, 2018, 2021, 2024)
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen wave_num = .
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024
drop if g_wave == 2
gen byte D_treat = (wave_num >= g_wave & g_wave > 0)
merge m:1 id_parent_2003 year_podes using `acl', keep(master match) nogenerate
foreach v of varlist d_any d_riots d_mobviol d_vdemo d_vac d_battles {
    replace `v' = 0 if missing(`v')
}
di as text "  N: " _N
quietly summarize d_any
di as text "  base any=" %6.4f r(mean)
quietly summarize d_mobviol
di as text "  base mobviol=" %6.4f r(mean)

di as text " "
di as text "==== TWFE (village+wave FE, cluster village) — May-window outcomes ===="
reghdfe d_any D_treat, absorb(village_code wave_num) vce(cluster village_code)
di as text "  [any]          b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat] "  N=" e(N)
reghdfe d_riots D_treat, absorb(village_code wave_num) vce(cluster village_code)
di as text "  [riots]        b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat]
reghdfe d_mobviol D_treat, absorb(village_code wave_num) vce(cluster village_code)
di as text "  [MOB VIOLENCE] b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat]
reghdfe d_vdemo D_treat, absorb(village_code wave_num) vce(cluster village_code)
di as text "  [violent demo] b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat]
reghdfe d_vac D_treat, absorb(village_code wave_num) vce(cluster village_code)
di as text "  [VAC]          b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat]
reghdfe d_battles D_treat, absorb(village_code wave_num) vce(cluster village_code)
di as text "  [battles]      b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat]
reghdfe conflict_any D_treat, absorb(village_code wave_num) vce(cluster village_code)
di as text "  [PODES any]    b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat]

di as text " "
di as text "==== DONE $S_DATE $S_TIME ===="
log close
