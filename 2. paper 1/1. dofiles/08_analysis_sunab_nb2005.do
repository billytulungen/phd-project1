********************************************************************************
* 08_analysis_sunab_nb2005.do
* Sun & Abraham (2021) interaction-weighted event study — nb2005 baseline
*
* Third heterogeneity-robust staggered estimator alongside CS(2021) csdid and
* dCdH (did_multiplegt_dyn). Uses eventstudyinteract (requires avar).
*
* Treatment: same D_interval construction as 08_analysis_csdid_nb2005.do
*   g_year_wave = first wave_num (1..7) where D_interval == 1 (absorbing)
*   Never-treated (g_year_wave missing) = control cohort for SA.
*   Always-treated (g_year_wave == 1, i.e. exposed at baseline wave 2005)
*     are dropped — no clean pre-period, cannot serve in event study.
*
* Spec: NO controls (baseline wave 2005 has no lagged controls; matches the
*   dCdH main spec in 08_robustness_dcdh_dinterval_nb2005.do). Village + year
*   FE absorbed; SEs clustered at village level.
*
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
di as text " Sun & Abraham (2021) IW event study — nb2005 baseline"
di as text " Date: $S_DATE $S_TIME"
di as text "========================================================"

* ── Dependencies (install once via: ssc install eventstudyinteract; ssc install avar) ──
* Both are pre-installed in this environment; confirm presence and stop if missing.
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

* ── Load data ─────────────────────────────────────────────────────────────────
use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
di as text "N in_sample: " _N

xtset village_code year_podes
bysort id_parent_2003 (year_podes): gen wave_num = _n
label var wave_num "PODES wave ordinal (1=2005, 7=2024)"

* ── Merge D_interval (identical to csdid main) ───────────────────────────────
confirm file "3. temp/D_interval_nb2005_temp.dta"
merge m:1 id_parent_2003 year_podes using "3. temp/D_interval_nb2005_temp.dta", ///
    keepusing(D_interval) keep(1 3) nogenerate
replace D_interval = 0 if missing(D_interval)

* ── Cohort (first-treated wave); missing = never treated ─────────────────────
gen _g_tmp = wave_num if D_interval == 1
bysort village_code: egen cohort = min(_g_tmp)
drop _g_tmp
label var cohort "First wave of MMI>=VI exposure (missing = never treated)"

gen byte never_treat = missing(cohort)
label var never_treat "=1 for never-treated control cohort"

di as text ""
di as text "Cohort distribution (first-treated wave, one row per village):"
preserve
    bysort village_code: keep if _n == 1
    tab cohort, missing
restore

* Drop always-treated (exposed at baseline wave 1 = 2005): no pre-period
count if cohort == 1 & year_podes == 2005
di as text "Always-treated villages (cohort==1) to drop: " r(N)
drop if cohort == 1

* ── Relative time + event-time dummies ───────────────────────────────────────
gen rel_time = wave_num - cohort   // missing for never-treated
label var rel_time "Waves since first exposure (missing = never treated)"

* Leads (pre): bin <=-3; -2 ; reference -1 omitted
gen byte g_Tm3 = (rel_time <= -3) & !never_treat
gen byte g_Tm2 = (rel_time == -2) & !never_treat
* Lags (post): 0,1,2 ; bin >=+3
gen byte g_Tp0 = (rel_time == 0)  & !never_treat
gen byte g_Tp1 = (rel_time == 1)  & !never_treat
gen byte g_Tp2 = (rel_time == 2)  & !never_treat
gen byte g_Tp3 = (rel_time >= 3)  & !never_treat & !missing(rel_time)

* Never-treated: all event dummies already 0 (they anchor the control cohort)

di as text ""
di as text "Event-time dummy sums (obs per relative period):"
foreach v in g_Tm3 g_Tm2 g_Tp0 g_Tp1 g_Tp2 g_Tp3 {
    quietly count if `v' == 1
    di as text "  `v': " r(N)
}

* ── Sun & Abraham IW event study ─────────────────────────────────────────────
di as text ""
di as text "Running eventstudyinteract (SA IW estimator, never-treated control)..."
di as text "  Reference period: rel_time == -1 (omitted)"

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
