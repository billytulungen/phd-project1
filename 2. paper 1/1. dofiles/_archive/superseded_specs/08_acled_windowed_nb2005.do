********************************************************************************
* 08_acled_windowed_nb2005.do
* ACLED cross-validation REFRESH on the windowed absorbing first-exposure design.
* Outcome: ACLED communal-event indicator mapped to PODES waves 2018/2021/2024.
*   ACLED joined data are calendar-year (village-parent x year, sparse: only
*   event rows). PODES conflict window is May[t-1]..May[t], so wave outcome =
*   max(conflict_acled in calendar years t-1 and t) — 16-month superset of the
*   12-month window (disclosed; event dates not retained in the joined file).
* Treatment: windowed absorbing D_treat. Identification within the 3-wave
* subsample comes from cohorts first exposed 2021/2024 (earlier cohorts constant).
* PODES conflict_any estimated on the IDENTICAL subsample for comparability.
* (Brace-free.) Output: 2. log/08_acled_windowed_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/08_acled_windowed_nb2005.log", replace text

di as text "==== ACLED refresh (windowed exposure), waves 2018/2021/2024 ===="
di as text " Date: $S_DATE $S_TIME"

* ---- ACLED: village x year -> village x wave (max over {t-1, t}) ----
use "3. temp/_acled_crosswalked.dta", clear
gen str10 idp = ""
capture replace idp = string(id_parent_2003, "%010.0f")
capture replace idp = id_parent_2003
assert idp != ""
gen year_podes = .
replace year_podes = 2018 if inlist(year, 2017, 2018)
replace year_podes = 2021 if inlist(year, 2020, 2021)
replace year_podes = 2024 if inlist(year, 2023, 2024)
drop if missing(year_podes)
collapse (max) acled_any = conflict_acled acled_riots = conflict_riots ///
         acled_viol = conflict_violence ///
         (sum) acled_nev = n_events acled_nbat = n_battles, by(idp year_podes)
rename idp id_parent_2003
di as text "  ACLED village-wave rows (with events): " _N
tempfile acl
save `acl'

* ---- Panel + windowed treatment, 3 waves ----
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
replace acled_any   = 0 if missing(acled_any)
replace acled_riots = 0 if missing(acled_riots)
replace acled_viol  = 0 if missing(acled_viol)
replace acled_nbat  = 0 if missing(acled_nbat)
gen byte acled_bat = (acled_nbat > 0)
replace acled_nev   = 0 if missing(acled_nev)
gen double ihs_acled = asinh(acled_nev)

di as text "  N (3 waves): " _N
quietly summarize acled_any
di as text "  ACLED any base = " %6.4f r(mean)
quietly count if D_treat == 1
di as text "  D_treat==1 obs: " r(N)
quietly count if inlist(g_wave,7,8) & wave_num == 6
di as text "  switching villages in subsample (cohorts 2021/2024): " r(N)

di as text " "
di as text "==== TWFE (village + wave FE, cluster village) — identical subsample ===="
reghdfe acled_any D_treat, absorb(village_code wave_num) vce(cluster village_code)
di as text "  [ACLED any]    b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat] "  N=" e(N)
reghdfe acled_riots D_treat, absorb(village_code wave_num) vce(cluster village_code)
di as text "  [ACLED riots]  b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat]
reghdfe acled_viol D_treat, absorb(village_code wave_num) vce(cluster village_code)
di as text "  [ACLED violence] b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat]
reghdfe acled_bat D_treat, absorb(village_code wave_num) vce(cluster village_code)
di as text "  [ACLED battles]  b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat]
reghdfe ihs_acled D_treat, absorb(village_code wave_num) vce(cluster village_code)
di as text "  [ihs #events]  b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat]
reghdfe conflict_any D_treat, absorb(village_code wave_num) vce(cluster village_code)
di as text "  [PODES any, same subsample] b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat]

di as text " "
di as text "==== DONE $S_DATE $S_TIME ===="
log close
