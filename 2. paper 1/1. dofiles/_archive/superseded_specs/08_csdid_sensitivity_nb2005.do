********************************************************************************
* 08_csdid_sensitivity_nb2005.do
* CS(2021) sensitivity checks — nb2005
*
* Step 1: Rerun dengan never-treated control (diagnose G6 pre-trend)
* Step 2: Rerun excluding G6 cohort (show aggregate robust)
*
* Baseline: 08_analysis_csdid_nb2005.do (notyet, all cohorts, ATT=-0.0243***)
* Output: 5. output/tables/tab_csdid_sensitivity_nb2005.tex
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/08_csdid_sensitivity_nb2005.log", replace text

di as text "========================================================"
di as text " CS(2021) Sensitivity — nb2005"
di as text " Date: $S_DATE $S_TIME"
di as text "========================================================"

* ── Shared setup ─────────────────────────────────────────────────────────────
use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1

xtset village_code year_podes
bysort id_parent_2003 (year_podes): gen wave_num = _n

* Controls (2026-07-17): pop/n_hh dropped -- absent from raw PODES 2014+ (BPS stopped
* disseminating them), so they were fabricated zeros and are now honestly missing.
* Puskesmas count -> binary pusk_avail: PODES 2008 has no count (r604d_3/e_3 do not
* exist), so L_n_puskesmas alone deletes wave 2011. See session log 2026-07-17.
global ctrl_base "L_any_hh_elec L_rd_asph L_internet L_police L_pusk_avail L_n_schl_prm L_dist_district_cap"

merge m:1 id_parent_2003 year_podes using "3. temp/D_interval_nb2005_temp.dta", ///
    keepusing(D_interval) keep(1 3) nogenerate
replace D_interval = 0 if missing(D_interval)

gen     _g_tmp      = wave_num if D_interval == 1
bysort village_code: egen g_year_wave = min(_g_tmp)
replace g_year_wave = 0 if missing(g_year_wave)
drop _g_tmp

set seed 42

* ── STEP 1: Never-treated control ────────────────────────────────────────────
di as text ""
di as text "STEP 1: csdid dengan never-treated control"
di as text "Baseline: notyet, ATT(simple)=-0.0243***"
di as text "(Diagnose: apakah G6 pre-trend failure artefak notyet?)"
di as text "────────────────────────────────────────────────────────"

capture noisily csdid conflict_any $ctrl_base, ///
    ivar(village_code)  ///
    time(wave_num)      ///
    gvar(g_year_wave)   ///
    method(dripw)
    * no notyet = default never-treated control

if _rc {
    di as error "STEP 1 FAILED (rc=" _rc ")"
}
else {
    di as text ""
    di as text "STEP 1 — Overall ATT (simple, never-treated control):"
    csdid_estat simple
    mat b1 = e(b)
    mat V1 = e(V)
    local att1   = b1[1,1]
    local attse1 = sqrt(V1[1,1])

    di as text ""
    di as text "STEP 1 — Pre-trend check (all cohorts):"
    csdid_estat event, window(-3 3)

    di as text ""
    di as text "STEP 1 — Cohort ATTs:"
    csdid_estat group
    mat bg1 = e(b)
    mat Vg1 = e(V)

    di as text ""
    di as text "STEP 1 SUMMARY:"
    di as text "  ATT(simple, never): b=" %8.4f `att1' "  SE=" %8.4f `attse1'
    di as text "  Baseline (notyet):  b=-0.0243  SE=0.0080"
    di as text "  → If G6 pre-trend still fails: problem is real, not notyet artefact"
    di as text "  → If G6 pre-trend clean: artefact — prefer never-treated control"
}

* ── STEP 2: Exclude G6, notyet control ───────────────────────────────────────
di as text ""
di as text "STEP 2: csdid excluding G6 cohort (notyet control)"
di as text "Shows whether aggregate ATT survives without potentially-biased G6"
di as text "────────────────────────────────────────────────────────"

capture noisily csdid conflict_any $ctrl_base if g_year_wave != 6, ///
    ivar(village_code)  ///
    time(wave_num)      ///
    gvar(g_year_wave)   ///
    method(dripw)       ///
    notyet

if _rc {
    di as error "STEP 2 FAILED (rc=" _rc ")"
}
else {
    di as text ""
    di as text "STEP 2 — Overall ATT (simple, G6 excluded):"
    csdid_estat simple
    mat b2 = e(b)
    mat V2 = e(V)
    local att2   = b2[1,1]
    local attse2 = sqrt(V2[1,1])

    di as text ""
    di as text "STEP 2 — Cohort ATTs (G6 excluded):"
    csdid_estat group
    mat bg2 = e(b)
    mat Vg2 = e(V)

    di as text ""
    di as text "STEP 2 SUMMARY:"
    di as text "  ATT(simple, excl G6): b=" %8.4f `att2' "  SE=" %8.4f `attse2'
    di as text "  Baseline (all cohorts): b=-0.0243  SE=0.0080"
}

* ── Cross-comparison ─────────────────────────────────────────────────────────
di as text ""
di as text "========================================================"
di as text " CROSS-COMPARISON:"
di as text "  Baseline (notyet, all):  b=-0.0243  SE=0.0080  ***"
if !_rc {
    di as text "  Never-treated (all):     b=" %8.4f `att1' "  SE=" %8.4f `attse1'
    di as text "  Notyet, excl G6:         b=" %8.4f `att2' "  SE=" %8.4f `attse2'
}
di as text ""
di as text " KEY QUESTION: Apakah ketiga konsisten dalam arah dan signifikansi?"
di as text " → Jika ya: G6 masalah minor, aggregate robust"
di as text " → Jika tidak: G6 lebih krusial dari yang diperkirakan"
di as text "========================================================"

log close
