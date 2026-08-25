* [2026-07-28] $ctrl_base diganti kontrol BASELINE (bad-control fix);
* sumber data -> analysis_panel_nb2005.dta. Lihat
* quality_reports/2026-07-28_primary_spec_RESOLUTION.md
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
*   (3) exogenous-geographic only (distance to district cap) = $ctrl_demo
*       (was "demographic/geographic"; pop and n_hh no longer exist post-fix)
* For each: csdid ATT + Pre_avg + Post_avg, outcomes conflict_any & _warga.
* (Brace-free.) Output: 2. log/08_badcontrol_baseline_nb2005.log
********************************************************************************
version 19
clear all
unicode encoding set "utf-8"
set more off
capture log close
* Akar proyek: hormati variabel lingkungan PROJECT_ROOT bila diset, jika tidak
* pakai jalur penulis. Ditambahkan 2026-08-25 supaya replikator tidak perlu
* menyunting ratusan berkas. CATATAN: Stata membaca env lewat sintaks
* `: environment NAMA`; "$PROJECT_ROOT" adalah makro global Stata, bukan env.
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/08_badcontrol_baseline_nb2005.log", replace text

di as text "==== Bad-control / baseline-covariate robustness ===="
di as text " Date: $S_DATE $S_TIME"

* Controls (2026-07-17): pop/n_hh dropped -- absent from raw PODES 2014+ (BPS stopped
* disseminating them), so they were fabricated zeros and are now honestly missing.
* Puskesmas count -> binary pusk_avail: PODES 2008 has no count (r604d_3/e_3 do not
* exist), so L_n_puskesmas alone deletes wave 2011. See session log 2026-07-17.
global ctrl_base "b0_any_hh_elec b0_rd_asph b0_internet b0_police b0_pusk_avail b0_n_schl_prm b0_dist_district_cap"
* ═══ REVIVED 2026-07-19 ═══════════════════════════════════════════════════
* The 2026-07-17 deprecation guard (error 601) is REMOVED. Its stated premise was
* wrong: the header claimed this file "feeds no paper table", but it is the sole
* source of Appendix Table~\ref{tab:badcontrol} and of three prose claims in
* main.tex (L1421, L1674, L1686). Guarding it left a published table backed by
* deliberately disabled code.
* The underlying hazard the guard identified was REAL, and is fixed here instead:
* the auxiliary control sets below still named L_pop / L_n_hh / L_n_puskesmas,
* which are honestly missing post-fix and would have listwise-deleted most of the
* sample while still writing a clean log. All three sets are now ported to the
* Phase-3 definition.
* NOTE FOR THE AUTHOR: set (3) can no longer be "demographic/geographic". Its two
* demographic members (pop, n_hh) do not exist in honest PODES 2014+ data, so it
* is now a minimal EXOGENOUS-GEOGRAPHIC set (distance to district capital only).
* This preserves the intent (a maximally pre-treatment, minimal control set) but
* changes what the row measures; the paper text must say "geographic" not
* "demographic-geographic".
* ══════════════════════════════════════════════════════════════════════════

global ctrl_noroad "L_any_hh_elec L_internet L_police L_pusk_avail L_n_schl_prm L_dist_district_cap"
global ctrl_demo   "L_dist_district_cap"
* (4) no covariates at all. Added 2026-07-19: main.tex L1417 claims the covariates
* move the estimate "from -0.019 with no covariates to -0.012 with the full set",
* but no do-file estimated the unconditional CS ATT on this cohort, so the -0.019
* was unreproducible. This spec supplies it.
global ctrl_none   ""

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
xtset village_code year_podes

* ---- baseline (2005) covariates, fixed & time-invariant ----
* 2005 (wave_num==2) is pre-treatment for EVERY estimable cohort (earliest g=3).
global ctrl_baseline ""
* Phase-3 port (2026-07-19): pop/n_hh dropped (honestly missing 2014+),
* n_puskesmas -> pusk_avail (2008 has no count). Building b_pop from an
* all-missing pop would have deleted the whole estimation sample.
foreach v in any_hh_elec rd_asph internet police pusk_avail n_schl_prm dist_district_cap {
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
count if !missing(b_any_hh_elec) & wave_num == 2
di as text "  villages with 2005 baseline covariates: " r(N)

drop if g_wave == 2

* ---- estimation loop ----
tempname pf
postfile `pf' str14 outcome str12 spec double att se p pre pre_p post post_p n ///
    using "3. temp/badcontrol_baseline_nb2005.dta", replace

foreach y in conflict_any conflict_warga {
    foreach s in none base baseline noroad demo {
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
