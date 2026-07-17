********************************************************************************
* 30_twfe_defcheck_nb2005.do
* EXPLORATORY (referee main74 #1): is the composite pre-trend a 2005-definition
* artifact? csdid ignores the 2005 wave mechanically (no-op, see 29_), so test it
* two ways that DO use the 2005 wave:
*   (A) TWFE event study (uses all waves) on full 2005-2024 vs restricted 2008-2024
*       -> do the pre-leads (esp. e_m2) shrink when the narrow-def 2005 wave is dropped?
*   (B) CS estat event Tm2 on both panels -> does the +0.022 lead (whose g4/Padang
*       component is the 2005 wave) change when 2005 is dropped?
* NOT written into the paper. Output: 2. log/30_twfe_defcheck_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/30_twfe_defcheck_nb2005.log", replace text

* Controls (2026-07-17): pop/n_hh dropped -- absent from raw PODES 2014+ (BPS stopped
* disseminating them), so they were fabricated zeros and are now honestly missing.
* Puskesmas count -> binary pusk_avail: PODES 2008 has no count (r604d_3/e_3 do not
* exist), so L_n_puskesmas alone deletes wave 2011. See session log 2026-07-17.
global ctrl_base "L_any_hh_elec L_rd_asph L_internet L_police L_pusk_avail L_n_schl_prm L_dist_district_cap"

use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
xtset village_code year_podes
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024
gen g_wave_cs = g_wave
replace g_wave_cs = 0 if missing(g_wave_cs)

* event time relative to first exposure (treated only); never-treated = all dummies 0
gen rel = wave_num - g_wave_cs if g_wave_cs > 0
gen byte e_m3 = (rel <= -3) & (g_wave_cs > 0) & !missing(rel)
gen byte e_m2 = (rel == -2) & (g_wave_cs > 0)
gen byte e_m1 = (rel == -1) & (g_wave_cs > 0)          // reference (omitted)
gen byte e_0  = (rel ==  0) & (g_wave_cs > 0)
gen byte e_p1 = (rel ==  1) & (g_wave_cs > 0)
gen byte e_p2 = (rel ==  2) & (g_wave_cs > 0)
gen byte e_p3 = (rel >=  3) & (g_wave_cs > 0) & !missing(rel)

foreach panel in FULL_2005_2024 RESTRICT_2008_2024 {
    preserve
    if "`panel'" == "RESTRICT_2008_2024" keep if year_podes >= 2008
    di as text _newline(2) _dup(72) "#"
    di as text "PANEL: `panel'"
    di as text _dup(72) "#"

    * ---- (A) TWFE event study (e_m1 omitted as reference) ----
    di as text _newline "=== (A) TWFE event study: `panel' :: conflict_any ==="
    reghdfe conflict_any e_m3 e_m2 e_0 e_p1 e_p2 e_p3 $ctrl_base, ///
        absorb(village_code wave_num) vce(cluster village_code)
    di as text "  PRE-LEADS: e_m3 b=" %7.4f _b[e_m3] " (p=" %5.3f (2*ttail(e(df_r),abs(_b[e_m3]/_se[e_m3]))) ")" ///
        "   e_m2 b=" %7.4f _b[e_m2] " (p=" %5.3f (2*ttail(e(df_r),abs(_b[e_m2]/_se[e_m2]))) ")"
    test e_m3 e_m2
    di as text "  JOINT pre-lead test (e_m3=e_m2=0): F=" %6.3f r(F) "  p=" %6.4f r(p)

    * ---- (B) CS estat event Tm2 ----
    di as text _newline "=== (B) CS estat event: `panel' :: conflict_any ==="
    set seed 42
    capture noisily csdid conflict_any $ctrl_base, ivar(village_code) time(wave_num) ///
        gvar(g_wave_cs) method(dripw) notyet
    if _rc==0 {
        capture noisily estat event
    }
    restore
}

di as text _newline "30_twfe_defcheck_nb2005.do DONE $S_DATE $S_TIME"
log close
