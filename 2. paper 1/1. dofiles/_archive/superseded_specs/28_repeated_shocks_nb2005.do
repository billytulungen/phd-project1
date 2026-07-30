********************************************************************************
* 28_repeated_shocks_nb2005.do
* Referee (main73, #4 repeated shocks): the absorbing first-exposure design ignores
* that ~1 in 6 exposed villages are struck by MMI>=VI in more than one wave. Test
* whether a SECOND/subsequent shock adds anything beyond the first (re-exposure),
* and whether the effect scales with the cumulative number of shocks.
* Uses per-wave D_exposure_interval (=1 if any MMI>=VI in the inter-wave window).
* Output: 2. log/28_repeated_shocks_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/28_repeated_shocks_nb2005.log", replace text

* Controls (2026-07-17): pop/n_hh dropped -- absent from raw PODES 2014+ (BPS stopped
* disseminating them), so they were fabricated zeros and are now honestly missing.
* Puskesmas count -> binary pusk_avail: PODES 2008 has no count (r604d_3/e_3 do not
* exist), so L_n_puskesmas alone deletes wave 2011. See session log 2026-07-17.
global ctrl_base "L_any_hh_elec L_rd_asph L_internet L_police L_pusk_avail L_n_schl_prm L_dist_district_cap"

use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
xtset village_code year_podes

* per-wave exposure indicator already in panel: D_exposure_interval
quietly summarize D_exposure_interval
di as text "  D_exposure_interval mean (share of village-waves exposed) = " %6.4f r(mean)

* cumulative number of MMI>=VI shocks up to and including each wave
bysort village_code (year_podes): gen int n_cum = sum(D_exposure_interval)
* absorbing first exposure (>=1 shock so far); re-exposure (>=2 shocks so far)
gen byte D_first = (n_cum >= 1)
gen byte D_reexp = (n_cum >= 2)

* describe the repeated-shock structure in the ESTIMATION sample
bysort village_code (year_podes): gen byte _last = (_n == _N)
bysort village_code: egen int tot_shocks = max(n_cum)
di as text ""
di as text "  Repeated-shock structure among ever-treated villages (in_sample):"
tab tot_shocks if _last & tot_shocks >= 1

* ── [1] Re-exposure on top of absorbing first exposure (composite + warga) ─────
foreach y in conflict_any conflict_warga {
    di as text _newline "=== `y': D_first + D_reexp (incremental re-exposure) ==="
    reghdfe `y' D_first D_reexp $ctrl_base, absorb(village_code year_podes) vce(cluster village_code)
    di as text "  b(D_first) = " %7.4f _b[D_first] "  b(D_reexp) = " %7.4f _b[D_reexp] ///
        "  p(D_reexp) = " %6.4f (2*ttail(e(df_r), abs(_b[D_reexp]/_se[D_reexp])))
}

* ── [2] Cumulative-dose specification (per-additional-shock effect) ────────────
foreach y in conflict_any conflict_warga {
    di as text _newline "=== `y': cumulative shock count (dose) ==="
    reghdfe `y' n_cum $ctrl_base, absorb(village_code year_podes) vce(cluster village_code)
    di as text "  b(n_cum) = " %7.4f _b[n_cum] "  SE = " %6.4f _se[n_cum] ///
        "  p = " %6.4f (2*ttail(e(df_r), abs(_b[n_cum]/_se[n_cum])))
}

di as text _newline "28_repeated_shocks_nb2005.do DONE $S_DATE $S_TIME"
log close
