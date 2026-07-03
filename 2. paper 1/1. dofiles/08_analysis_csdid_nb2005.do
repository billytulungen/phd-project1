********************************************************************************
* 08_analysis_csdid_nb2005.do
* CS(2021) staggered DiD — nb2005 baseline
*
* Treatment: FIRST EXPOSURE to MMI >= VI (absorbing), from annual ShakeMap MMI.
*   g_year = first calendar year in which D_mmi6 == 1 (village-parent level),
*            from 4. cleandata/mmi_annual_raster_only.csv.
*   This is the canonical CS(2021) cohort definition (first-treatment timing),
*   NOT the inter-PODES D_interval switching measure (that feeds dCdH instead).
*
*   Exposure years are binned into the PODES wave that first observes them:
*     g_wave = 1 (g_year<=2002)  -> always-treated in nb2005 -> dropped by notyet
*     g_wave = 2 (2003-2005), 3 (2006-2008), 4 (2009-2011), 5 (2012-2014),
*              6 (2015-2018), 7 (2019-2021), 8 (2022-2024)
*   wave_num grid: 2005=2, 2008=3, 2011=4, 2014=5, 2018=6, 2021=7, 2024=8.
*
* Estimator: csdid (dripw), time = wave_num, gvar = g_wave, notyet control.
*   Analytical dripw influence-function SEs (no bootstrap).
*   CRITICAL: use the ordinal wave grid NOT year_podes — the 2014->2018 4-year
*   gap breaks csdid's min(time_delta) grid reconstruction under year_podes.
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
di as text " CS(2021) csdid — nb2005 baseline (FIRST EXPOSURE)"
di as text " Date: $S_DATE $S_TIME"
di as text "========================================================"

* ── Controls ─────────────────────────────────────────────────────────────────
global ctrl_base "L_pop L_n_hh L_any_hh_elec L_rd_asph L_internet L_police L_n_puskesmas L_n_schl_prm L_dist_district_cap"

* ── Part 0: first-exposure g_year from annual MMI raster ─────────────────────
di as text ""
di as text "── Part 0: g_year = first year D_mmi6==1 (first exposure) ──"
import delimited "4. cleandata/mmi_annual_raster_only.csv", ///
    clear varnames(1) stringcols(_all)
* NOTE: import delimited lowercases D_mmi* -> d_mmi*
destring year mmi_mean d_mmi5 d_mmi6 d_mmi7 n_events_with_mmi, replace force
gen str10 _id = string(real(id_parent_2003), "%010.0f")
replace id_parent_2003 = _id if !missing(real(id_parent_2003))
drop _id

keep if d_mmi6 == 1
collapse (min) g_year = year, by(id_parent_2003)
quietly count
di as text "  Ever-treated village-parents (D_mmi6==1 ever): " r(N)
tempfile _g
save `_g'

* ── Part 1: Load nb2005 panel ────────────────────────────────────────────────
use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
di as text "N in_sample: " _N

merge m:1 id_parent_2003 using `_g', nogen keepusing(g_year) keep(master match)
replace g_year = 0 if missing(g_year)

* ── Part 1b: wave_num ordinal + g_wave (bin exposure to first-observing wave) ─
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024
label var wave_num "PODES wave ordinal (2=2005 ... 8=2024)"

gen g_wave = 0   // never treated
replace g_wave = 1 if g_year > 0    & g_year <= 2002
replace g_wave = 2 if g_year > 2002 & g_year <= 2005
replace g_wave = 3 if g_year > 2005 & g_year <= 2008
replace g_wave = 4 if g_year > 2008 & g_year <= 2011
replace g_wave = 5 if g_year > 2011 & g_year <= 2014
replace g_wave = 6 if g_year > 2014 & g_year <= 2018
replace g_wave = 7 if g_year > 2018 & g_year <= 2021
replace g_wave = 8 if g_year > 2021 & g_year <= 2024
label var g_wave "First-exposure wave (0=never; 1,2=always-treated in nb2005)"

* ── Panel setup ──────────────────────────────────────────────────────────────
xtset village_code year_podes

* ── Distribution checks ──────────────────────────────────────────────────────
di as text ""
di as text "g_wave distribution (0=never, 1-8=first-exposure wave):"
tab g_wave, missing

di as text ""
di as text "Ever-treated villages (g_wave > 0):"
count if g_wave > 0 & year_podes == 2005
local n_ever_treated = r(N)
di as text "  N ever-treated: " `n_ever_treated'

di as text "Always-treated (g_wave = 1 or 2, csdid notyet will drop):"
count if inlist(g_wave,1,2) & year_podes == 2005
di as text "  N always-treated: " r(N)

* ── D_treat (absorbing) for TWFE benchmark ───────────────────────────────────
gen byte D_treat = (wave_num >= g_wave & g_wave > 0)
label var D_treat "=1 for all waves >= first-exposure wave (absorbing)"

di as text ""
di as text "TWFE benchmark (D_treat absorbing, first exposure):"
reghdfe conflict_any D_treat $ctrl_base, ///
    absorb(village_code year_podes) vce(cluster village_code)
local twfe_b  = _b[D_treat]
local twfe_se = _se[D_treat]
local twfe_n  = e(N)
di as text "TWFE D_treat: b=" %7.4f `twfe_b' "  SE=" %7.4f `twfe_se' "  N=" `twfe_n'

* ── csdid: Main run (analytical dripw, notyet) ───────────────────────────────
di as text ""
di as text "Running csdid dripw (first exposure, notyet control, analytical SE)..."
set seed 42
capture noisily csdid conflict_any $ctrl_base, ///
    ivar(village_code)  ///
    time(wave_num)      ///
    gvar(g_wave)        ///
    method(dripw)       ///
    notyet

if _rc {
    di as error "csdid failed (rc=" _rc "). Trying WITHOUT controls..."
    capture noisily csdid conflict_any, ///
        ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
    if _rc {
        di as error "csdid also failed without controls (rc=" _rc ")."
        log close
        exit _rc
    }
    local controls_used "No controls"
}
else local controls_used "With controls: $ctrl_base"

di as text ""
di as text "csdid complete.  N = " e(N) "   Control: " e(control_group)
di as text "Controls used: `controls_used'"

* ── Overall ATT (simple aggregation) ─────────────────────────────────────────
di as text ""
di as text "── Overall ATT (simple aggregation) ────────────────────────"
csdid_estat simple
mat b_simple = r(table)
local att_simple = b_simple[1,1]
local attse_simple = b_simple[2,1]

* ── Event study + Wald parallel-trends test ──────────────────────────────────
di as text ""
di as text "── Event study (estat event) — Pre_avg = parallel-trends test ──"
csdid_estat event
mat b_event = r(table)

* ── By cohort (group aggregation) ────────────────────────────────────────────
di as text ""
di as text "── By cohort (group aggregation) ───────────────────────────"
csdid_estat group

* ── Event-study figure ───────────────────────────────────────────────────────
capture csdid_plot, ///
    title("CS(2021): First Earthquake Exposure (MMI>=VI) on Conflict") ///
    xtitle("Waves relative to first exposure") ///
    ytitle("ATT estimate") ///
    yline(0, lcolor(gray) lpattern(dash)) legend(off)
if _rc == 0 {
    graph export "5. output/figures/fig_eventstudy_csdid_nb2005.pdf", replace
    di as text "Saved: 5. output/figures/fig_eventstudy_csdid_nb2005.pdf"
}

* ── Summary ──────────────────────────────────────────────────────────────────
di as text ""
di as text "========================================================"
di as text " Summary (FIRST EXPOSURE spec):"
di as text "  TWFE (D_treat absorbing): b=" %7.4f `twfe_b' "  SE=" %7.4f `twfe_se'
di as text "  CS2021 ATT (simple):      b=" %8.4f `att_simple' "  SE=" %8.4f `attse_simple'
di as text "  Ever-treated villages: `n_ever_treated'"
di as text "  Control group: notyet"
di as text " DONE: $S_DATE $S_TIME"
di as text "========================================================"

log close
