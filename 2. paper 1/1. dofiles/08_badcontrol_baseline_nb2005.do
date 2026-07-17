********************************************************************************
* 08_badcontrol_baseline_nb2005.do
* BAD-CONTROL ROBUSTNESS (referee: lagged time-varying controls may carry
* post-treatment values for treated villages; rd_asph is itself a mechanism
* outcome). Re-estimates the headline CS(2021) ATT under control sets that
* cannot be post-treatment "bad controls":
*   (0) headline lagged controls (reference)               = $ctrl_base
*   (1) baseline covariates fixed at 2005, time-invariant  = $ctrl_baseline
*       (unambiguously pre-treatment for every estimable cohort g>=3)
*   (2) drop rd_asph from lagged set (road is a mechanism) = $ctrl_noroad
*   (3) demographic/geographic only (pop, hh, distance)    = $ctrl_demo
* For each: csdid ATT + Pre_avg + Post_avg, outcomes conflict_any & _warga.
* (Brace-free.) Output: 2. log/08_badcontrol_baseline_nb2005.log
********************************************************************************
version 19
clear all
unicode encoding set "utf-8"
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/08_badcontrol_baseline_nb2005.log", replace text

di as text "==== Bad-control / baseline-covariate robustness ===="
di as text " Date: $S_DATE $S_TIME"

* Controls (2026-07-17): pop/n_hh dropped -- absent from raw PODES 2014+ (BPS stopped
* disseminating them), so they were fabricated zeros and are now honestly missing.
* Puskesmas count -> binary pusk_avail: PODES 2008 has no count (r604d_3/e_3 do not
* exist), so L_n_puskesmas alone deletes wave 2011. See session log 2026-07-17.
global ctrl_base "L_any_hh_elec L_rd_asph L_internet L_police L_pusk_avail L_n_schl_prm L_dist_district_cap"
* ═══ DEPRECATED 2026-07-17 — DO NOT RUN ═══════════════════════════════════
* This file's control set still contains L_pop / L_n_hh / L_n_puskesmas. After the
* data-layer fix those are honestly MISSING for the waves BPS never collected them
* (they were fabricated zeros before, and a zero never listwise-deletes). Running
* this file would silently estimate on roughly a third of the intended sample and
* still write a clean log. It is NOT called by 00_master_paper1_nb2005.do and feeds
* no paper table. To revive it, port the control set to the Phase-3 definition:
*   L_any_hh_elec L_rd_asph L_internet L_police L_pusk_avail L_n_schl_prm L_dist_district_cap
* See quality_reports/session_logs/2026-07-17_block0-datalayer.md
error 601
* ══════════════════════════════════════════════════════════════════════════

global ctrl_noroad "L_pop L_n_hh L_any_hh_elec L_internet L_police L_n_puskesmas L_n_schl_prm L_dist_district_cap"
global ctrl_demo "L_pop L_n_hh L_dist_district_cap"

use "4. cleandata/podes_mmi_native_b2005.dta", clear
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
xtset village_code year_podes

* ---- baseline (2005) covariates, fixed & time-invariant ----
* 2005 (wave_num==2) is pre-treatment for EVERY estimable cohort (earliest g=3).
global ctrl_baseline ""
foreach v in pop n_hh any_hh_elec rd_asph internet police n_puskesmas n_schl_prm dist_district_cap {
    capture confirm variable `v'
    if _rc {
        di as error "  MISSING contemporaneous var `v' — cannot build baseline"
        continue
    }
    gen double _t05 = `v' if wave_num == 2
    bysort village_code (wave_num): egen double b_`v' = max(_t05)
    drop _t05
    global ctrl_baseline "$ctrl_baseline b_`v'"
}
di as text "  baseline covariate set: $ctrl_baseline"
count if !missing(b_pop) & wave_num == 2
di as text "  villages with 2005 baseline pop: " r(N)

drop if g_wave == 2

* ---- estimation loop ----
tempname pf
postfile `pf' str14 outcome str12 spec double att se p pre pre_p post post_p n ///
    using "3. temp/badcontrol_baseline_nb2005.dta", replace

foreach y in conflict_any conflict_warga {
    foreach s in base baseline noroad demo {
        di as text " "
        di as text "==== `y' | controls = `s' ===="
        set seed 42
        capture noisily csdid `y' ${ctrl_`s'}, ///
            ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
        if _rc {
            di as error "  csdid `y' `s' FAILED rc=" _rc
            continue
        }
        local N = e(N)
        csdid_estat simple
        matrix S = r(table)
        csdid_estat event
        matrix E = r(table)
        di as text "  RESULT `y' `s': ATT=" %8.4f S[1,1] " SE=" %7.4f S[2,1] " p=" %6.4f S[4,1] ///
            "  Pre_avg=" %8.4f E[1,1] " p=" %6.4f E[4,1] "  Post_avg=" %8.4f E[1,2] " p=" %6.4f E[4,2] "  N=" `N'
        post `pf' ("`y'") ("`s'") (S[1,1]) (S[2,1]) (S[4,1]) (E[1,1]) (E[4,1]) (E[1,2]) (E[4,2]) (`N')
    }
}
postclose `pf'

use "3. temp/badcontrol_baseline_nb2005.dta", clear
list, sepby(outcome) noobs
export delimited using "5. output/tables/tab_badcontrol_baseline_nb2005.csv", replace

di as text " "
di as text "==== DONE ===="
log close
