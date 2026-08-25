********************************************************************************
* diag_tm1_bump_nb2005.do
* Diagnose the t-1 pre-treatment elevation seen in Sun-Abraham / dCdH but NOT in
* csdid (first-exposure spec). Three tests:
*   Part 1: model-free raw conflict means by calendar wave and by event time.
*   Part 2: SA with reference shifted to t-2 + finer leads -> localize the bump.
*   Part 3: SA on conflict_warga (definition-consistent outcome, all waves) ->
*           if pre-trends clean up, the bump is a 2008 conflict-definition artifact.
* Cohort construction = FIRST EXPOSURE, identical to 08_analysis_csdid/sunab.
* Output: 2. log/diag_tm1_bump_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
* Akar proyek: hormati variabel lingkungan PROJECT_ROOT bila diset, jika tidak
* pakai jalur penulis. Ditambahkan 2026-08-25 supaya replikator tidak perlu
* menyunting ratusan berkas. CATATAN: Stata membaca env lewat sintaks
* `: environment NAMA`; "$PROJECT_ROOT" adalah makro global Stata, bukan env.
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/diag_tm1_bump_nb2005.log", replace text

di as text "========================================================"
di as text " t-1 bump diagnosis — nb2005 (first exposure)"
di as text " Date: $S_DATE $S_TIME"
di as text "========================================================"

* ── Part 0: first-exposure g_year (as csdid/SA) ──────────────────────────────
import delimited "4. cleandata/mmi_annual_raster_only.csv", ///
    clear varnames(1) stringcols(_all)
destring year mmi_mean d_mmi5 d_mmi6 d_mmi7 n_events_with_mmi, replace force
gen str10 _id = string(real(id_parent_2003), "%010.0f")
replace id_parent_2003 = _id if !missing(real(id_parent_2003))
drop _id
keep if d_mmi6 == 1
collapse (min) g_year = year, by(id_parent_2003)
tempfile _g
save `_g'

use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
merge m:1 id_parent_2003 using `_g', nogen keepusing(g_year) keep(master match)
replace g_year = 0 if missing(g_year)
xtset village_code year_podes

gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024

gen cohort = .
replace cohort = 1 if g_year > 0    & g_year <= 2002
replace cohort = 2 if g_year > 2002 & g_year <= 2005
replace cohort = 3 if g_year > 2005 & g_year <= 2008
replace cohort = 4 if g_year > 2008 & g_year <= 2011
replace cohort = 5 if g_year > 2011 & g_year <= 2014
replace cohort = 6 if g_year > 2014 & g_year <= 2018
replace cohort = 7 if g_year > 2018 & g_year <= 2021
replace cohort = 8 if g_year > 2021 & g_year <= 2024
gen byte never_treat = (g_year == 0)
drop if inlist(cohort,1,2)          // always-treated, no pre-period

gen rel_time = wave_num - cohort

* ── Part 1a: raw conflict means by calendar wave (2005 anomaly) ──────────────
di as text ""
di as text "── Part 1a: raw conflict means BY CALENDAR WAVE (all in-sample) ──"
di as text "  (conflict definition changes at 2008: 2005=narrow mass-brawl)"
tabstat conflict_any conflict_warga, by(year_podes) statistics(mean n) format(%7.4f)

* ── Part 1b: raw conflict means by EVENT TIME (treated cohorts only) ─────────
di as text ""
di as text "── Part 1b: raw conflict means BY EVENT TIME (rel_time, treated) ──"
di as text "  Model-free: does raw conflict spike at rel_time = -1?"
tabstat conflict_any conflict_warga if !never_treat & inrange(rel_time,-4,4), ///
    by(rel_time) statistics(mean n) format(%7.4f)

di as text ""
di as text "  Never-treated mean (reference level):"
tabstat conflict_any conflict_warga if never_treat, statistics(mean n) format(%7.4f)

* ── Part 2: SA reference = t-2, finer leads (localize bump) ──────────────────
di as text ""
di as text "── Part 2: SA with reference = t-2, finer leads (conflict_any) ──"
di as text "  If bump is localized: g_Tm1 pops positive, g_Tm3/g_Tm4p ~0"
gen byte a_Tm4p = (rel_time <= -4) & !never_treat & !missing(rel_time)
gen byte a_Tm3  = (rel_time == -3) & !never_treat
* reference omitted: rel_time == -2
gen byte a_Tm1  = (rel_time == -1) & !never_treat
gen byte a_Tp0  = (rel_time == 0)  & !never_treat
gen byte a_Tp1  = (rel_time == 1)  & !never_treat
gen byte a_Tp2  = (rel_time == 2)  & !never_treat
gen byte a_Tp3p = (rel_time >= 3)  & !never_treat & !missing(rel_time)

eventstudyinteract conflict_any a_Tm4p a_Tm3 a_Tm1 a_Tp0 a_Tp1 a_Tp2 a_Tp3p, ///
    cohort(cohort) control_cohort(never_treat) ///
    absorb(village_code year_podes) vce(cluster village_code)
mat B = e(b_iw)
mat V = e(V_iw)
di as text ""
di as text "  SA (ref=t-2) coefficients:"
local nm2 "a_Tm4p a_Tm3 a_Tm1 a_Tp0 a_Tp1 a_Tp2 a_Tp3p"
local i = 1
foreach n of local nm2 {
    di as text "    `n' = " %8.4f B[1,`i'] "  SE = " %7.4f sqrt(V[`i',`i']) "  z = " %6.2f B[1,`i']/sqrt(V[`i',`i'])
    local ++i
}

* ── Part 3: SA on conflict_warga (definition-consistent), ref = t-1 ──────────
di as text ""
di as text "── Part 3: SA on conflict_warga (all-wave consistent def), ref=t-1 ──"
di as text "  If Tm2/Tm3 turn n.s.: the bump is a 2008 conflict-definition artifact"
gen byte w_Tm3 = (rel_time <= -3) & !never_treat & !missing(rel_time)
gen byte w_Tm2 = (rel_time == -2) & !never_treat
* reference omitted: rel_time == -1
gen byte w_Tp0 = (rel_time == 0)  & !never_treat
gen byte w_Tp1 = (rel_time == 1)  & !never_treat
gen byte w_Tp2 = (rel_time == 2)  & !never_treat
gen byte w_Tp3 = (rel_time >= 3)  & !never_treat & !missing(rel_time)

eventstudyinteract conflict_warga w_Tm3 w_Tm2 w_Tp0 w_Tp1 w_Tp2 w_Tp3, ///
    cohort(cohort) control_cohort(never_treat) ///
    absorb(village_code year_podes) vce(cluster village_code)
mat B3 = e(b_iw)
mat V3 = e(V_iw)
di as text ""
di as text "  SA conflict_warga coefficients:"
local nm3 "w_Tm3 w_Tm2 w_Tp0 w_Tp1 w_Tp2 w_Tp3"
local i = 1
foreach n of local nm3 {
    di as text "    `n' = " %8.4f B3[1,`i'] "  SE = " %7.4f sqrt(V3[`i',`i']) "  z = " %6.2f B3[1,`i']/sqrt(V3[`i',`i'])
    local ++i
}

di as text ""
di as text "========================================================"
di as text " DONE: $S_DATE $S_TIME"
di as text "========================================================"
log close
