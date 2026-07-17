********************************************************************************
* diag_pretrend_cohort_restricted.do
* Cohort-restricted pre-trend test (b2003)
*
* Purpose: test whether egt=-3 pre-trend failure in R CS2021 diagnostic is
*   driven by thin early cohorts or reflects a genuine violation.
*
* Logic: restrict to cohorts with ≥ 3 observable pre-periods (g_year > 2008)
*   plus never-treated (g_year==0). This drops the 2005 cohort (47.9% of
*   treated obs) and all cohorts first treated ≤ 2008.
*
*   Mapping (b2003, 8 waves: 2002 2005 2008 2011 2014 2018 2021 2024):
*     g_year ≤ 2002  → first PODES wave = 2002  → 0 pre-periods
*     2003 ≤ g_year ≤ 2005 → first PODES wave = 2005 → 1 pre-period
*     2006 ≤ g_year ≤ 2008 → first PODES wave = 2008 → 2 pre-periods
*     2009 ≤ g_year ≤ 2011 → first PODES wave = 2011 → 3 pre-periods ✓
*     2012 ≤ g_year ≤ 2014 → first PODES wave = 2014 → 4 pre-periods ✓
*     2015 ≤ g_year ≤ 2018 → first PODES wave = 2018 → 5 pre-periods ✓
*     2019 ≤ g_year ≤ 2021 → first PODES wave = 2021 → 6 pre-periods ✓
*     2022 ≤ g_year ≤ 2024 → first PODES wave = 2024 → 7 pre-periods ✓
*
* RESTRICTION: keep g_year > 2008 OR g_year == 0
* Output: 2. log/diag_pretrend_cohort_restricted.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/diag_pretrend_cohort_restricted.log", replace text

di _dup(70) "="
di "diag_pretrend_cohort_restricted.do  START  $S_DATE  $S_TIME"
di "Purpose: test whether egt=-3 pre-trend is thin-cohort noise (b2003)"
di _dup(70) "="

* ═══ DEPRECATED 2026-07-17 — DO NOT RUN ═══════════════════════════════════
* This file's control set still contains L_pop / L_n_hh / L_n_puskesmas. After the
* data-layer fix those are honestly MISSING for the waves BPS never collected them
* (they were fabricated zeros before, and a zero never listwise-deletes). Running
* this file would silently estimate on roughly a third of the intended sample and
* still write a clean log. It is NOT called by 00_master_paper1_nb2005.do and feeds
* no paper table. To revive it, port the control set to the Phase-3 definition:
*   L_any_hh_elec L_rd_asph L_internet L_police L_pusk_avail L_n_schl_prm L_dist_district_cap
* See quality_reports/session_logs/2026-07-17_block0-datalayer.md
error 601
* ══════════════════════════════════════════════════════════════════════════

local ctrl "L_pop L_rd_asph L_any_hh_elec L_n_schl_prm L_dist_district_cap"

* ── Part 0: g_year ────────────────────────────────────────────────────────────
capture confirm file "3. temp/_mmi_annual_temp.dta"
if _rc == 0 {
    use "3. temp/_mmi_annual_temp.dta", clear
}
else {
    import delimited "4. cleandata/mmi_annual_raster_only.csv", ///
        clear varnames(1) stringcols(_all)
    destring year mmi_mean D_mmi5 D_mmi6 D_mmi7 n_events_with_mmi, replace force
    gen str10 _id = string(real(id_parent_2003), "%010.0f")
    replace id_parent_2003 = _id if !missing(real(id_parent_2003))
    drop _id
}

keep if D_mmi6 == 1
collapse (min) g_year = year, by(id_parent_2003)
tempfile _g
save `_g'

* ── Part 1: Load full b2003 panel ─────────────────────────────────────────────
use "4. cleandata/podes_mmi_b2003.dta", clear
keep if in_sample == 1

merge m:1 id_parent_2003 using `_g', nogen keepusing(g_year) keep(master match)
replace g_year = 0 if missing(g_year)

di _newline "=== FULL SAMPLE (before cohort restriction) ==="
quietly count
di "  N obs: " r(N)
tab g_year if g_year > 0

* ── Part 2: Apply cohort restriction ─────────────────────────────────────────
di _newline "=== Applying cohort restriction: g_year > 2008 OR g_year == 0 ==="
di "  This keeps villages with ≥3 observable pre-periods (first treated 2011+)"
di "  and drops: early cohorts (g_year ≤ 2002), 2005 cohort, 2008 cohort"

keep if g_year == 0 | g_year > 2008

quietly count
di "  N obs after restriction: " r(N)
quietly bysort village_code (year_podes): gen byte _v1 = (_n == 1)
quietly count if _v1
di "  N villages after restriction: " r(N)
drop _v1
di ""
di "  Retained treated cohorts:"
tab g_year if g_year > 0

* Drop missing controls and outcome
foreach v of local ctrl {
    capture confirm variable `v'
    if _rc == 0 drop if missing(`v')
}
drop if missing(conflict_any)

quietly count
di "  N obs after dropping missing: " _N

* ── Part 3: TWFE event study (wave dummies, km3=ref km2 km1 kp0 kp1 kp2 kp3)
di _newline "=== TWFE event study (restricted sample) ==="

* Map g_year to first PODES wave (integer 1-8)
gen g_wave = .
replace g_wave = 2 if g_year > 2002 & g_year <= 2005
replace g_wave = 3 if g_year > 2005 & g_year <= 2008
replace g_wave = 4 if g_year > 2008 & g_year <= 2011
replace g_wave = 5 if g_year > 2011 & g_year <= 2014
replace g_wave = 6 if g_year > 2014 & g_year <= 2018
replace g_wave = 7 if g_year > 2018 & g_year <= 2021
replace g_wave = 8 if g_year > 2021 & g_year <= 2024
replace g_wave = 0 if g_year == 0   // never treated

bysort village_code (year_podes): gen wave_num = _n

gen k = .
replace k = wave_num - g_wave if g_wave > 0 & !missing(g_wave)
replace k = -3 if !missing(k) & k < -3
replace k =  4 if !missing(k) & k >  4

gen byte km3 = (k == -3) & !missing(k)
gen byte km2 = (k == -2) & !missing(k)
gen byte kp0 = (k ==  0) & !missing(k)
gen byte kp1 = (k ==  1) & !missing(k)
gen byte kp2 = (k ==  2) & !missing(k)
gen byte kp3 = (k ==  3) & !missing(k)
gen byte kp4 = (k ==  4) & !missing(k)

* k=-1 is reference; never-treated (k=.) are controls
di "  Event study: km3 km2 [ref=km1] kp0 kp1 kp2 kp3 kp4"
reghdfe conflict_any km3 km2 kp0 kp1 kp2 kp3 kp4 `ctrl', ///
    absorb(village_code year_podes) vce(cluster village_code)

di ""
di "  === EVENT STUDY COEFFICIENTS (restricted sample) ==="
di "  km3 (egt=-3): b=" %8.4f _b[km3] "  SE=" %7.4f _se[km3] ///
    "  t=" %6.2f (_b[km3]/_se[km3])
di "  km2 (egt=-2): b=" %8.4f _b[km2] "  SE=" %7.4f _se[km2] ///
    "  t=" %6.2f (_b[km2]/_se[km2])
di "  kp0 (egt=0):  b=" %8.4f _b[kp0] "  SE=" %7.4f _se[kp0]
di "  kp1 (egt=+1): b=" %8.4f _b[kp1] "  SE=" %7.4f _se[kp1]

di ""
local km3_t = _b[km3]/_se[km3]
local km2_t = _b[km2]/_se[km2]
di "  >>> km3 t-stat=" %6.2f `km3_t' " — if |t| < 1.96: thin-cohort noise confirmed <<<"
di "  >>> km2 t-stat=" %6.2f `km2_t'

* ── Part 4: csdid restricted sample (reps=50 for speed) ──────────────────────
di _newline "=== CS(2021) restricted sample (reps=50) ==="
di "  gvar(g_year) notyet — cohorts: g_year > 2008 OR g_year == 0"

set seed 42
capture csdid conflict_any `ctrl', ///
    ivar(village_code) time(year_podes) gvar(g_year) ///
    method(dripw) reps(50) rseed(42) notyet

if !_rc {
    di _newline "  Simple ATT (restricted):"
    capture estat simple
    if !_rc {
        mat _s = r(table)
        di "  ATT=" %8.5f _s[1,1] "  SE=" %7.5f _s[2,1]
    }
    di _newline "  Event study (restricted):"
    capture estat event
    if !_rc di "  Wald parallel-trends p-value above (check log)"
}
else {
    di "  csdid failed (rc=" _rc ") — small sample issue"
    di "  TWFE event study above is sufficient for the thin-cohort test"
}

di _newline _dup(70) "="
di "diag_pretrend_cohort_restricted.do  DONE  $S_TIME"
di ""
di "Interpretation guide:"
di "  IF km3 t-stat < 1.96 in restricted sample → egt=-3 failure was thin-cohort noise"
di "  IF km3 t-stat >= 1.96 in restricted sample → genuine pre-trend concern"
di _dup(70) "="

log close
