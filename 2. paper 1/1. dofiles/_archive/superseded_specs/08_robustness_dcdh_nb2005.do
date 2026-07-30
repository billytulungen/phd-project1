********************************************************************************
* 08_robustness_dcdh_nb2005.do
* dCdH estimator (did_multiplegt_dyn) for nb2005 baseline
* Treatment: L1_D_mmi6 (one-wave lagged MMI>=VI dummy, non-absorbing)
* Outcome:   conflict_any
* Output:    2. log/08_robustness_dcdh_nb2005.log (verification only)
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/08_robustness_dcdh_nb2005.log", replace text

di as text "========================================================"
di as text " dCdH: did_multiplegt_dyn — nb2005 baseline"
di as text " Date: $S_DATE $S_TIME"
di as text "========================================================"

* ── Load data ────────────────────────────────────────────────────────────────
use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
di as text "N after in_sample filter: " _N

* ── Panel declaration ────────────────────────────────────────────────────────
xtset village_code year_podes

* ── Ordinal wave number (required by did_multiplegt_dyn) ─────────────────────
* Use id_parent_2003 ordering to match the staggered DiD convention
bysort id_parent_2003 (year_podes): gen wave_num = _n
label var wave_num "Survey wave ordinal (1=earliest, consistent per parent)"
tab year_podes wave_num

* ── Check treatment variable ─────────────────────────────────────────────────
di as text "L1_D_mmi6 distribution:"
tab L1_D_mmi6, missing
count if L1_D_mmi6 == 1
di as text "Villages ever treated (L1_D_mmi6==1 at any wave):"
bysort village_code: egen _ever_treated = max(L1_D_mmi6)
count if _ever_treated == 1 & year_podes == year_podes[1]
drop _ever_treated

* ── Controls (without L_mblphn to maximise N across waves) ──────────────────
* Controls (2026-07-17): pop/n_hh dropped -- absent from raw PODES 2014+ (BPS stopped
* disseminating them), so they were fabricated zeros and are now honestly missing.
* Puskesmas count -> binary pusk_avail: PODES 2008 has no count (r604d_3/e_3 do not
* exist), so L_n_puskesmas alone deletes wave 2011. See session log 2026-07-17.
global ctrl_base "L_any_hh_elec L_rd_asph L_internet L_police L_pusk_avail L_n_schl_prm L_dist_district_cap"

* ── TWFE benchmark (for comparison) ─────────────────────────────────────────
di as text "TWFE benchmark (L1_D_mmi6):"
reghdfe conflict_any L1_D_mmi6 $ctrl_base, ///
    absorb(village_code year_podes) vce(cluster village_code)
di as text "TWFE: b=" %7.4f _b[L1_D_mmi6] "  SE=" %7.4f _se[L1_D_mmi6] "  N=" e(N)

* ── dCdH: Main specification ─────────────────────────────────────────────────
di as text ""
di as text "C1. dCdH nb2005 — main (conservative SE):"
capture did_multiplegt_dyn conflict_any village_code wave_num L1_D_mmi6, ///
    effects(3) placebo(2)                                                  ///
    controls($ctrl_base)                                                   ///
    cluster(village_code)                                                  ///
    graph_off
if !_rc {
    mat dcdh_b = e(b)
    mat dcdh_V = e(V)
    * Coefficients
    di as text "  Effect_1 = " %8.4f dcdh_b[1,1] "  SE = " %8.4f sqrt(dcdh_V[1,1])
    di as text "  Effect_2 = " %8.4f dcdh_b[1,2] "  SE = " %8.4f sqrt(dcdh_V[2,2])
    di as text "  Effect_3 = " %8.4f dcdh_b[1,3] "  SE = " %8.4f sqrt(dcdh_V[3,3])
    di as text "  Placebo_1 = " %8.4f dcdh_b[1,4] "  SE = " %8.4f sqrt(dcdh_V[4,4])
    di as text "  Placebo_2 = " %8.4f dcdh_b[1,5] "  SE = " %8.4f sqrt(dcdh_V[5,5])
    * Stored scalars
    capture di as text "  N (switchers)    = " e(N_switchers)
    capture di as text "  Placebo p-value  = " %6.4f e(p_jointplacebo)
    capture di as text "  Effects p-value  = " %6.4f e(p_jointeffects)
    ereturn list
}
else {
    di as text "  C1 FAILED (rc=" _rc ")"
    di as text "  Attempting with less_conservative_se..."
    capture did_multiplegt_dyn conflict_any village_code wave_num L1_D_mmi6, ///
        effects(3) placebo(2)                                                  ///
        controls($ctrl_base)                                                   ///
        cluster(village_code)                                                  ///
        graph_off less_conservative_se
    if !_rc {
        mat dcdh_b = e(b)
        di as text "  Effect_1 = " %8.4f dcdh_b[1,1]
        di as text "  Placebo_1 = " %8.4f dcdh_b[1,4]
        ereturn list
    }
    else di as text "  less_conservative_se also failed (rc=" _rc ")"
}

* ── dCdH: same_switchers variant ────────────────────────────────────────────
di as text ""
di as text "C2. dCdH nb2005 — same_switchers:"
capture did_multiplegt_dyn conflict_any village_code wave_num L1_D_mmi6, ///
    effects(3) placebo(2)                                                  ///
    controls($ctrl_base)                                                   ///
    cluster(village_code)                                                  ///
    graph_off same_switchers
if !_rc {
    capture mat _sw = e(b)
    if !_rc {
        di as text "  Effect_1 = " %8.4f _sw[1,1]
        di as text "  Placebo_1 = " %8.4f _sw[1,4]
    }
}
else di as text "  C2 same_switchers failed (rc=" _rc ")"

* ── dCdH: D_mmi6 (contemporaneous treatment) ────────────────────────────────
* Per did_multiplegt_dyn docs: D should be current treatment status.
* D_mmi6 = 1 if MMI>=VI in the 12 months before enumeration (same window as
* conflict_any). Effect_1 = conflict change at wave of first switch vs. prior wave.
di as text ""
di as text "C3. dCdH nb2005 — D_mmi6 (contemporaneous, per dCdH convention):"
di as text "    Note: D_mmi6 and conflict_any share 12-month window — simultaneity caveat"
capture confirm variable D_mmi6
if _rc {
    di as text "C3 SKIPPED: D_mmi6 not in dataset (only L1/L2/L3 lags stored by design)."
    di as text "  → L1_D_mmi6 IS the correct treatment: earthquake 1 calendar yr before survey"
    di as text "  → L1_D_mmi6 pre-dates conflict_any measurement window (no simultaneity)"
}
else {
    di as text "C3. dCdH nb2005 — D_mmi6 (contemporaneous):"
    tab D_mmi6, missing
    capture did_multiplegt_dyn conflict_any village_code wave_num D_mmi6, ///
        effects(3) placebo(2)                                               ///
        controls($ctrl_base)                                                ///
        cluster(village_code)                                               ///
        graph_off
    if !_rc {
        mat dcdh_b3 = e(b)
        mat dcdh_V3 = e(V)
        di as text "  Effect_1 = " %8.4f dcdh_b3[1,1] "  SE = " %8.4f sqrt(dcdh_V3[1,1])
        di as text "  Placebo_1 = " %8.4f dcdh_b3[1,4] "  SE = " %8.4f sqrt(dcdh_V3[4,4])
        capture di as text "  Placebo p-value = " %6.4f e(p_jointplacebo)
        ereturn list
    }
    else di as text "  C3 D_mmi6 failed (rc=" _rc ")"
}

di as text ""
di as text "========================================================"
di as text " DONE: $S_DATE $S_TIME"
di as text "========================================================"

log close
