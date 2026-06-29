********************************************************************************
* 08_analysis_csdid_nb2005.do
* CS(2021) staggered DiD — nb2005 baseline
*
* Treatment: First exposure to MMI >= VI (absorbing, D_interval-based)
*   g_year_wave = first wave_num where D_interval == 1
*   D_treat     = 1 for all waves >= g_year_wave (absorbing version of D_interval)
*
*   NOTE: treatment is based on D_interval (full inter-PODES interval), NOT
*   L1_D_mmi6 (1-year calendar lag). This matches the comparison table which
*   shows 1,446 ever-treated villages and TWFE(D_treat) = -0.0296***.
*   D_interval loaded from: 3. temp/D_interval_nb2005_temp.dta
*
* Estimator: csdid (dripw), time = wave_num (ordinal 1-7), notyet control
*   CRITICAL: use wave_num NOT year_podes — csdid data_check uses
*   min(time_delta) to reconstruct time grid; the 2014→2018 4-year gap
*   breaks the grid when year_podes is used.
*
*   csdid syntax: no cluster() option outside wboot. For wboot SE, add
*   wboot reps(99) rseed(42) to main call.
*
* Output: 5. output/tables/tab_csdid_agg_nb2005.csv
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/08_analysis_csdid_nb2005.log", replace text

di as text "========================================================"
di as text " CS(2021) csdid — nb2005 baseline"
di as text " Date: $S_DATE $S_TIME"
di as text "========================================================"

* ── Load data ─────────────────────────────────────────────────────────────────
use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
di as text "N in_sample: " _N

* ── Panel setup ──────────────────────────────────────────────────────────────
xtset village_code year_podes

* wave_num: ordinal 1-7 (required by csdid — see header note)
bysort id_parent_2003 (year_podes): gen wave_num = _n
label var wave_num "PODES wave ordinal (1=2005, 7=2024)"

* ── Controls ─────────────────────────────────────────────────────────────────
global ctrl_base "L_pop L_n_hh L_any_hh_elec L_rd_asph L_internet L_police L_n_puskesmas L_n_schl_prm L_dist_district_cap"

* ── Merge D_interval from temp ───────────────────────────────────────────────
confirm file "3. temp/D_interval_nb2005_temp.dta"
merge m:1 id_parent_2003 year_podes using "3. temp/D_interval_nb2005_temp.dta", ///
    keepusing(D_interval) keep(1 3) nogenerate
replace D_interval = 0 if missing(D_interval)
label var D_interval "=1 if any event MMI>=VI in inter-PODES interval (non-absorbing)"

* ── Construct g_year_wave from D_interval ────────────────────────────────────
* g_year_wave = first wave_num where D_interval == 1 (first exposure in full interval)
* g_year_wave = 0 for villages where D_interval never = 1 (never treated)
*
* NOTE: villages with g_year_wave = 1 (D_interval=1 at wave 2005) → "always
* treated" in CS2021 sense → csdid drops them automatically. Very few expected.

gen     _g_tmp      = wave_num if D_interval == 1
bysort village_code: egen g_year_wave = min(_g_tmp)
replace g_year_wave = 0 if missing(g_year_wave)
drop _g_tmp
label var g_year_wave "First wave of MMI>=VI exposure (0=never, 1-7=wave_num)"

* ── Construct D_treat (absorbing) for TWFE benchmark ─────────────────────────
gen byte D_treat = (wave_num >= g_year_wave & g_year_wave > 0)
label var D_treat "=1 for all waves >= first D_interval exposure (absorbing)"

* ── Distribution checks ──────────────────────────────────────────────────────
di as text ""
di as text "g_year_wave distribution (0=never, 1-7=wave_num of first exposure):"
tab g_year_wave, missing

di as text ""
di as text "Ever-treated villages (g_year_wave > 0):"
count if g_year_wave > 0 & year_podes == 2005
local n_ever_treated = r(N)
di as text "  N ever-treated: " `n_ever_treated' " (expected: 1446 from comparison table)"

di as text "Always-treated (g_year_wave = 1, csdid will drop):"
count if g_year_wave == 1 & year_podes == 2005
di as text "  N always-treated: " r(N)

di as text ""
di as text "D_treat distribution by wave:"
tab year_podes D_treat, missing

* ── TWFE benchmark with D_treat (absorbing) ──────────────────────────────────
di as text ""
di as text "TWFE benchmark (D_treat absorbing, from D_interval):"
reghdfe conflict_any D_treat $ctrl_base, ///
    absorb(village_code year_podes) vce(cluster village_code)

local twfe_b  = _b[D_treat]
local twfe_se = _se[D_treat]
local twfe_n  = e(N)
di as text "TWFE D_treat: b=" %7.4f `twfe_b' "  SE=" %7.4f `twfe_se' "  N=" `twfe_n'
di as text "  (Comparison table target: -0.0296 SE=0.0065)"

* ── csdid: Main run ──────────────────────────────────────────────────────────
di as text ""
di as text "Running csdid dripw (notyet control, no wboot — point estimates first)..."
di as text "Note: SE from analytical dripw influence function (not wild bootstrap)"

set seed 42

* Run without wboot to get point estimates quickly.
* Add wboot reps(99) rseed(42) for clustered bootstrap SE if needed.
capture noisily csdid conflict_any $ctrl_base, ///
    ivar(village_code)      ///
    time(wave_num)          ///
    gvar(g_year_wave)       ///
    method(dripw)           ///
    notyet

if _rc {
    di as error "csdid failed (rc=" _rc ")."
    di as error "Check: g_year_wave range, wave_num range, and whether controls have sufficient obs"

    * Diagnostic: check if issue is the controls (missing obs at wave 1)
    di as text "Trying csdid WITHOUT controls..."
    capture noisily csdid conflict_any, ///
        ivar(village_code)  ///
        time(wave_num)      ///
        gvar(g_year_wave)   ///
        method(dripw)       ///
        notyet

    if _rc {
        di as error "csdid also failed without controls (rc=" _rc ")."
        log close
        exit _rc
    }
    local controls_used "No controls"
    di as text "csdid succeeded WITHOUT controls"
}
else {
    local controls_used "With controls: $ctrl_base"
}

di as text ""
di as text "csdid complete."
di as text "N = " e(N)
di as text "Control: " e(control_group)
di as text "Controls used: `controls_used'"

* ── Post-estimation: simple ATT ──────────────────────────────────────────────
di as text ""
di as text "── Overall ATT (simple aggregation) ────────────────────────"
csdid_estat simple
mat b_simple = e(b)
mat V_simple = e(V)
local att_simple   = b_simple[1,1]
local attse_simple = sqrt(V_simple[1,1])
di as text "  ATT(simple) = " %8.4f `att_simple' "  SE = " %8.4f `attse_simple'
di as text "  (Comparison table target: -0.0373 SE=0.0143)"

* ── Post-estimation: event-study ─────────────────────────────────────────────
di as text ""
di as text "── Event-study aggregation ──────────────────────────────────"
capture csdid_estat event, window(-3 3)
if _rc {
    di as text "csdid_estat event with window(-3 3) failed — trying without window"
    csdid_estat event
}
mat b_event = e(b)
mat V_event = e(V)

local ncols_event = colsof(b_event)
di as text "  Event-study coefficients:"
forvalues c = 1/`ncols_event' {
    local cnm : word `c' of `: colnames b_event'
    di as text "    [`cnm'] = " %8.4f b_event[1,`c'] "  SE = " %8.4f sqrt(V_event[`c',`c'])
}

* Event-study figure
capture csdid_plot, ///
    title("CS(2021): Effect of First Earthquake Exposure (MMI≥VI) on Conflict") ///
    xtitle("Waves relative to first exposure") ///
    ytitle("ATT estimate") ///
    yline(0, lcolor(gray) lpattern(dash)) ///
    legend(off)
if _rc == 0 {
    graph export "5. output/figures/fig_eventstudy_csdid_nb2005.pdf", replace
    di as text "Saved: 5. output/figures/fig_eventstudy_csdid_nb2005.pdf"
}
else {
    di as text "csdid_plot unavailable (rc=" _rc ") — skipping figure"
}

* ── Post-estimation: by group (cohort) ───────────────────────────────────────
di as text ""
di as text "── By cohort (group aggregation) ───────────────────────────"
csdid_estat group
mat b_group = e(b)
mat V_group = e(V)

local ncols_group = colsof(b_group)
di as text "  Cohort ATTs:"
forvalues c = 1/`ncols_group' {
    local cnm : word `c' of `: colnames b_group'
    di as text "    [`cnm'] = " %8.4f b_group[1,`c'] "  SE = " %8.4f sqrt(V_group[`c',`c'])
}

* ── Save aggregated results to CSV ───────────────────────────────────────────
postfile pf_agg str30 estimator str30 agg_type int col double att se using ///
    "3. temp/csdid_agg_nb2005.dta", replace

post pf_agg ("CS2021_dripw") ("simple") (1) (`att_simple') (`attse_simple')

forvalues c = 1/`ncols_event' {
    local bval = b_event[1,`c']
    local seval = sqrt(V_event[`c',`c'])
    post pf_agg ("CS2021_dripw") ("event") (`c') (`bval') (`seval')
}

forvalues c = 1/`ncols_group' {
    local bval = b_group[1,`c']
    local seval = sqrt(V_group[`c',`c'])
    post pf_agg ("CS2021_dripw") ("group") (`c') (`bval') (`seval')
}

postclose pf_agg

use "3. temp/csdid_agg_nb2005.dta", clear
export delimited using "5. output/tables/tab_csdid_agg_nb2005.csv", replace
di as text "Saved: 5. output/tables/tab_csdid_agg_nb2005.csv"

di as text ""
di as text "========================================================"
di as text " Summary:"
di as text "  TWFE (D_treat absorbing): b=" %7.4f `twfe_b' "  SE=" %7.4f `twfe_se'
di as text "  CS2021 ATT (simple):      b=" %8.4f `att_simple' "  SE=" %8.4f `attse_simple'
di as text "  Control group: notyet"
di as text "  Ever-treated villages: `n_ever_treated'"
di as text "  Controls: `controls_used'"
di as text " DONE: $S_DATE $S_TIME"
di as text "========================================================"

log close
