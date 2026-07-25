********************************************************************************
* 08_covariate_pretrends_nb2005.do
* COVARIATE PRE-TRENDS: csdid event-study aggregates with each main covariate
* as the outcome (no controls, notyet, long2). Object of interest = Pre_avg per
* covariate: whether treated and not-yet-treated villages were on differential
* observable trajectories before first exposure. Post effects are allowed
* (earthquakes destroy infrastructure) and reported for transparency.
*
* long2 (2026-07-25): standard event-study convention, matching the primary
* specification. Pre-treatment coefficients are cumulative deviations from the
* omitted t-1 reference rather than period-to-period changes.
*
* RESTRUCTURED 2026-07-26: the file used to be eight consecutive unguarded csdid
* blocks, so the FIRST failure aborted the whole file and the other seven
* covariates were lost. Under long2, csdid on ln_pop fails with a mata
* conformability error (r3200) because `pop` is honestly missing from the 2014+
* waves, leaving too few estimable pre-treatment cells. The loop below runs each
* covariate under `capture noisily`, so one failure is recorded and the rest
* still run. Failures are listed explicitly at the end rather than passing
* silently.
*
* NOTE FOR THE AUTHOR: ln_pop, ln_hh and n_puskesmas are NOT members of
* $ctrl_base (the live control vector is the seven lagged variables listed in
* 08_analysis_csdid_nb2005.do). Auditing them here, on a sample that differs from
* the estimation sample, does not diagnose the covariates the specification
* actually conditions on. Appendix Table tab:covtrends should either drop these
* three rows or state plainly that they are not control variables.
*
* (Brace-free style retained elsewhere; a loop is used here deliberately.)
* Output: 2. log/08_covariate_pretrends_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "$root"
log using "2. log/08_covariate_pretrends_nb2005.log", replace text

di as text "==== Covariate pre-trends (csdid Pre_avg per covariate, long2) ===="
di as text " Date: $S_DATE $S_TIME"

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
drop if g_wave == 2

gen double ln_pop = ln(1 + pop)
gen double ln_hh  = ln(1 + n_hh)

local covs ln_pop ln_hh any_hh_elec rd_asph internet police n_puskesmas n_schl_prm
local failed ""

foreach v of local covs {

    di as text ""
    di as text "==== `v' ===="

    capture confirm variable `v'
    if _rc {
        di as error "  variable `v' not found -- skipped"
        local failed "`failed' `v'(missing)"
        continue
    }
    quietly count if !missing(`v')
    di as text "  non-missing obs: " r(N)

    capture noisily csdid `v', ivar(village_code) time(wave_num) gvar(g_wave) ///
        method(dripw) notyet long2
    if _rc {
        di as error "  csdid `v' FAILED rc=" _rc
        local failed "`failed' `v'(csdid rc=`=_rc')"
        continue
    }

    capture noisily csdid_estat event
    if _rc {
        di as error "  csdid_estat event `v' FAILED rc=" _rc
        local failed "`failed' `v'(event rc=`=_rc')"
        continue
    }

    matrix EV = r(table)
    di as text "  RESULT `v':  Pre_avg b=" %8.4f EV[1,1] " p=" %6.4f EV[4,1] ///
        "   Post_avg b=" %8.4f EV[1,2] " p=" %6.4f EV[4,2]
}

di as text ""
if "`failed'" == "" di as text "==== all covariates estimated successfully ===="
else                di as error "==== FAILED covariates: `failed' ===="

di as text ""
di as text "==== DONE ===="
log close
