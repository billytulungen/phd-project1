********************************************************************************
* 08_analysis_csdid_nb2005.do
* CS(2021) staggered DiD — nb2005 baseline
*
* Treatment: First exposure to MMI >= VI (absorbing)
*   g_year_wave = first wave_num where L1_D_mmi6 == 1
*   D_treat     = 1 for all waves >= g_year_wave (absorbing)
*
* Estimator: csdid (dripw), time = wave_num (ordinal 1-7)
*   CRITICAL: use wave_num NOT year_podes — csdid data_check uses
*   min(time_delta) to reconstruct time grid; the 2014→2018 4-year gap
*   breaks the grid when year_podes is used.
*
* Post-estimation: attgt, event, simple, group aggregations
* Output: 5. output/tables/tab_csdid_nb2005.tex
*         5. output/tables/tab_csdid_agg_nb2005.csv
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

* Verify wave_num ↔ year_podes mapping
di as text "Wave_num to year_podes mapping:"
tab year_podes wave_num

* ── Controls ─────────────────────────────────────────────────────────────────
global ctrl_base "L_pop L_n_hh L_any_hh_elec L_rd_asph L_internet L_police L_n_puskesmas L_n_schl_prm L_dist_district_cap"

* ── Construct g_year_wave ─────────────────────────────────────────────────────
* g_year_wave = first wave_num where village first experienced MMI >= VI
*   (proxied by L1_D_mmi6 == 1: earthquake in calendar year before survey)
* g_year_wave = 0 for villages never treated (L1_D_mmi6 never = 1)
*
* NOTE: villages with L1_D_mmi6 = 1 at wave_num = 1 (wave 2005, i.e., earthquake
* in 2004) → g_year_wave = 1 → always treated → csdid drops these automatically.

gen     _g_tmp      = wave_num if L1_D_mmi6 == 1
bysort village_code: egen g_year_wave = min(_g_tmp)
replace g_year_wave = 0 if missing(g_year_wave)
drop _g_tmp
label var g_year_wave "First wave of MMI>=VI exposure (0=never, 1-7=wave_num)"

* ── Construct D_treat (absorbing) for TWFE benchmark ─────────────────────────
gen byte D_treat = (wave_num >= g_year_wave & g_year_wave > 0)
label var D_treat "=1 for all waves >= first MMI>=VI exposure (absorbing)"

* ── Distribution checks ──────────────────────────────────────────────────────
di as text ""
di as text "g_year_wave distribution (0=never, 1-7=wave_num of first exposure):"
tab g_year_wave, missing

di as text ""
di as text "Ever-treated villages (g_year_wave > 0):"
count if g_year_wave > 0 & year_podes == 2005
local n_ever_treated = r(N)
di as text "  N ever-treated: " `n_ever_treated'

di as text "Always-treated (g_year_wave = 1, dropped by csdid):"
count if g_year_wave == 1 & year_podes == 2005
di as text "  N always-treated (will be dropped): " r(N)

di as text ""
di as text "D_treat distribution by wave:"
tab year_podes D_treat, missing

* ── TWFE benchmark with D_treat (absorbing) ──────────────────────────────────
di as text ""
di as text "TWFE benchmark (D_treat absorbing):"
reghdfe conflict_any D_treat $ctrl_base, ///
    absorb(village_code year_podes) vce(cluster village_code)

local twfe_b  = _b[D_treat]
local twfe_se = _se[D_treat]
local twfe_n  = e(N)
di as text "TWFE D_treat: b=" %7.4f `twfe_b' "  SE=" %7.4f `twfe_se' "  N=" `twfe_n'

* ── csdid: Main run ──────────────────────────────────────────────────────────
di as text ""
di as text "Running csdid (this may take 10-20 min with 500 bootstrap reps)..."
di as text "Method: dripw | Time: wave_num | Control: never-treated (auto → notyet if needed)"

set seed 42

capture csdid conflict_any $ctrl_base,   ///
    ivar(village_code)                    ///
    time(wave_num)                        ///
    gvar(g_year_wave)                     ///
    method(dripw)                         ///
    reps(500)                             ///
    rseed(42)                             ///
    cluster(village_code)                 ///
    agg(attgt)

if _rc {
    di as error "csdid (never treated) failed (rc=" _rc "). Trying notyet..."
    capture csdid conflict_any $ctrl_base, ///
        ivar(village_code)                 ///
        time(wave_num)                     ///
        gvar(g_year_wave)                  ///
        method(dripw)                      ///
        reps(500)                          ///
        rseed(42)                          ///
        cluster(village_code)              ///
        agg(attgt)                         ///
        notyet
    if _rc {
        di as error "csdid also failed with notyet (rc=" _rc ")."
        log close
        exit _rc
    }
    local control_used "Not yet treated"
}
else {
    local control_used "Never treated"
}

di as text ""
di as text "csdid complete. Control group: `control_used'"
di as text "N = " e(N)
di as text "Groups (g_year_wave levels used): " e(glev)
di as text "Control: " e(control_group)

* ── Post-estimation: simple ATT ──────────────────────────────────────────────
di as text ""
di as text "── Overall ATT (simple aggregation) ────────────────────────"
csdid_estat simple
mat b_simple = e(b)
mat V_simple = e(V)
local att_simple  = b_simple[1,1]
local attse_simple = sqrt(V_simple[1,1])
di as text "  ATT(simple) = " %8.4f `att_simple' "  SE = " %8.4f `attse_simple'

* ── Post-estimation: event-study ─────────────────────────────────────────────
di as text ""
di as text "── Event-study aggregation ──────────────────────────────────"
csdid_estat event, window(-3 3)
mat b_event = e(b)
mat V_event = e(V)

local ncols_event = colsof(b_event)
di as text "  Event-study coefficients:"
forvalues c = 1/`ncols_event' {
    local cnm : word `c' of `: colnames b_event'
    di as text "    [`cnm'] = " %8.4f b_event[1,`c'] "  SE = " %8.4f sqrt(V_event[`c',`c'])
}

* ── Event-study figure (export here before data changes) ─────────────────────
capture csdid_plot, title("CS(2021): Effect of First Earthquake Exposure (MMI≥VI) on Conflict") ///
    xtitle("Waves relative to first exposure") ///
    ytitle("ATT estimate") ///
    yline(0, lcolor(gray) lpattern(dash)) ///
    legend(off)

if _rc == 0 {
    graph export "5. output/figures/fig_eventstudy_csdid_nb2005.pdf", replace
    di as text "Saved: 5. output/figures/fig_eventstudy_csdid_nb2005.pdf"
}
else {
    di as text "csdid_plot not available (rc=" _rc ") — skipping figure"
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

* ── Save aggregated results to CSV (for reference) ───────────────────────────
* simple
postfile pf_agg str30 estimator str30 agg_type int col double att se using ///
    "3. temp/csdid_agg_nb2005.dta", replace

* Simple ATT
post pf_agg ("CS2021_dripw") ("simple") (1) (`att_simple') (`attse_simple')

* Event study
forvalues c = 1/`ncols_event' {
    local cnm : word `c' of `: colnames b_event'
    local bval = b_event[1,`c']
    local seval = sqrt(V_event[`c',`c'])
    post pf_agg ("CS2021_dripw") ("event") (`c') (`bval') (`seval')
}

* Group ATTs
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
di as text "  Control group: `control_used'"
di as text "  Ever-treated villages: `n_ever_treated'"
di as text " DONE: $S_DATE $S_TIME"
di as text "========================================================"

log close
