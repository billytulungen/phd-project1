********************************************************************************
* 08_analysis_sunab_nb2005.do
* Sun & Abraham (2021) interaction-weighted event study — nb2005 baseline
*
* Third heterogeneity-robust staggered estimator alongside CS(2021) csdid and
* dCdH (did_multiplegt_dyn). Uses eventstudyinteract (requires avar).
*
* Treatment: FIRST EXPOSURE to MMI >= VI (absorbing), IDENTICAL construction to
*   08_analysis_csdid_nb2005.do — SA is a cohort/absorbing estimator, so it must
*   share csdid's first-exposure cohort definition (NOT the dCdH D_interval
*   switching measure).
*   g_year = first year d_mmi6==1 (annual ShakeMap MMI, village-parent level).
*   Binned to first-observing PODES wave -> g_wave; wave_num grid 2..8.
*   g_wave = 1 (<=2002) or 2 (2003-2005) = always-treated in nb2005 -> DROPPED
*     (no clean pre-period; matches csdid notyet). Cohorts 3..8 estimated.
*   Never-treated (g_wave==0) = control cohort.
*
* Spec: NO controls (baseline wave 2005 has no lagged controls; matches dCdH main
*   spec). Village + year FE absorbed; SEs clustered at village level.
* Event window: leads Tm3(<=-3), Tm2; reference = -1 (omitted); lags Tp0..Tp2,
*   Tp3(>=+3). Leads test parallel trends (should be ~0).
*
* Output: 2. log/08_analysis_sunab_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/08_analysis_sunab_nb2005.log", replace text

di as text "========================================================"
di as text " Sun & Abraham (2021) IW event study — nb2005 (FIRST EXPOSURE)"
di as text " Date: $S_DATE $S_TIME"
di as text "========================================================"

* ── Dependencies (install once: ssc install eventstudyinteract; ssc install avar) ──
capture which eventstudyinteract
if _rc {
    di as error "eventstudyinteract not installed — run: ssc install eventstudyinteract"
    exit 111
}
capture which avar
if _rc {
    di as error "avar not installed (eventstudyinteract dependency) — run: ssc install avar"
    exit 111
}

* ── Part 0: first-exposure g_year from annual MMI raster (as in csdid) ────────
di as text ""
di as text "── Part 0: g_year = first year d_mmi6==1 (first exposure) ──"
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
di as text "  Ever-treated village-parents (d_mmi6==1 ever): " r(N)
tempfile _g
save `_g'

* ── Part 1: Load nb2005 panel + merge first-exposure g_year ──────────────────
use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
di as text "N in_sample: " _N

merge m:1 id_parent_2003 using `_g', nogen keepusing(g_year) keep(master match)
replace g_year = 0 if missing(g_year)

xtset village_code year_podes

* ── Part 1b: wave_num ordinal + g_wave (first-observing wave) ────────────────
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024
label var wave_num "PODES wave ordinal (2=2005 ... 8=2024)"

gen cohort = .
replace cohort = 1 if g_year > 0    & g_year <= 2002
replace cohort = 2 if g_year > 2002 & g_year <= 2005
replace cohort = 3 if g_year > 2005 & g_year <= 2008
replace cohort = 4 if g_year > 2008 & g_year <= 2011
replace cohort = 5 if g_year > 2011 & g_year <= 2014
replace cohort = 6 if g_year > 2014 & g_year <= 2018
replace cohort = 7 if g_year > 2018 & g_year <= 2021
replace cohort = 8 if g_year > 2021 & g_year <= 2024
label var cohort "First-exposure wave (missing = never treated)"

gen byte never_treat = (g_year == 0)
label var never_treat "=1 for never-treated control cohort"

di as text ""
di as text "Cohort distribution (one row per village):"
preserve
    bysort village_code: keep if _n == 1
    tab cohort, missing
restore

* Drop always-treated (cohort 1,2 = first exposure <=2005 = no pre-period)
count if inlist(cohort,1,2) & year_podes == 2005
di as text "Always-treated villages (cohort 1 or 2) to drop: " r(N)
drop if inlist(cohort,1,2)

* ── Relative time + event-time dummies ───────────────────────────────────────
gen rel_time = wave_num - cohort   // missing for never-treated
label var rel_time "Waves since first exposure (missing = never treated)"

gen byte g_Tm3 = (rel_time <= -3) & !never_treat & !missing(rel_time)
gen byte g_Tm2 = (rel_time == -2) & !never_treat
gen byte g_Tp0 = (rel_time == 0)  & !never_treat
gen byte g_Tp1 = (rel_time == 1)  & !never_treat
gen byte g_Tp2 = (rel_time == 2)  & !never_treat
gen byte g_Tp3 = (rel_time >= 3)  & !never_treat & !missing(rel_time)

di as text ""
di as text "Event-time dummy sums (obs per relative period):"
foreach v in g_Tm3 g_Tm2 g_Tp0 g_Tp1 g_Tp2 g_Tp3 {
    quietly count if `v' == 1
    di as text "  `v': " r(N)
}

* ── Sun & Abraham IW event study ─────────────────────────────────────────────
di as text ""
di as text "Running eventstudyinteract (SA IW, never-treated control, ref=-1)..."
eventstudyinteract conflict_any g_Tm3 g_Tm2 g_Tp0 g_Tp1 g_Tp2 g_Tp3, ///
    cohort(cohort)              ///
    control_cohort(never_treat) ///
    absorb(village_code year_podes) ///
    vce(cluster village_code)

* ── Extract + print coefficients ─────────────────────────────────────────────
mat b_sa = e(b_iw)
mat V_sa = e(V_iw)

di as text ""
di as text "── Sun-Abraham IW event-study coefficients ─────────────────"
di as text "  (Tm* = pre-trends, should be ~0; Tp* = dynamic effects)"
local names "g_Tm3 g_Tm2 g_Tp0 g_Tp1 g_Tp2 g_Tp3"
local i = 1
foreach nm of local names {
    local b  = b_sa[1,`i']
    local se = sqrt(V_sa[`i',`i'])
    local z  = `b'/`se'
    di as text "  `nm' = " %8.4f `b' "  SE = " %7.4f `se' "  z = " %6.2f `z'
    local ++i
}

di as text ""
di as text "========================================================"
di as text " DONE: $S_DATE $S_TIME"
di as text " Pre-trend check: g_Tm3, g_Tm2 should be near zero / n.s."
di as text "========================================================"

log close
