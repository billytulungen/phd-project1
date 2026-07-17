********************************************************************************
* 26_pretrend_joint_nb2005.do
* Referee (main73, priority #2): report the JOINT pre-trend Wald test across all
* leads, not only Pre_avg (which averages leads and can mask offsetting signs).
* Replicates the EXACT published windowed spec of 11_export_staggered_windowed
* (window-aligned first exposure) for BOTH co-primary outcomes.
* Output: 2. log/26_pretrend_joint_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/26_pretrend_joint_nb2005.log", replace text

* Controls (2026-07-17): pop/n_hh dropped -- absent from raw PODES 2014+ (BPS stopped
* disseminating them), so they were fabricated zeros and are now honestly missing.
* Puskesmas count -> binary pusk_avail: PODES 2008 has no count (r604d_3/e_3 do not
* exist), so L_n_puskesmas alone deletes wave 2011. See session log 2026-07-17.
global ctrl_base "L_any_hh_elec L_rd_asph L_internet L_police L_pusk_avail L_n_schl_prm L_dist_district_cap"

capture confirm file "3. temp/firstexp_windowed_nb2005.dta"
if _rc {
    di as error "Run 08_build_firstexp_windowed_nb2005.do first."
    exit 601
}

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

foreach y in conflict_any conflict_warga {
    di _newline(2) _dup(70) "="
    di as text "OUTCOME: `y'  (windowed spec, dripw, notyet)"
    di _dup(70) "="
    set seed 42
    csdid `y' $ctrl_base, ivar(village_code) time(wave_num) gvar(g_wave_cs) ///
        method(dripw) notyet

    di _newline "  [a] Simple ATT:"
    estat simple

    di _newline "  [b] Event study leads/lags (Pre_avg AVERAGES the leads):"
    estat event

    di _newline "  [c] JOINT pre-trend Wald test (all leads = 0):"
    capture noisily estat pretrend
    if _rc {
        di as text "  estat pretrend failed (rc=" _rc "); trying csdid_estat"
        capture noisily csdid_estat pretrend
    }
}

di _newline _dup(70) "="
di "26_pretrend_joint_nb2005.do  DONE  $S_DATE $S_TIME"
di _dup(70) "="
log close
