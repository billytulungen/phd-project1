********************************************************************************
* diag_csdid_wald_nb2005.do
* Extract Wald parallel-trends p-value from corrected Stata csdid (nb2005)
* Uses reps(50) for speed — purpose is Wald test, not publication SEs
* Output: 2. log/diag_csdid_wald_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/diag_csdid_wald_nb2005.log", replace text

di _dup(70) "="
di "diag_csdid_wald_nb2005.do  START  $S_DATE  $S_TIME"
di "Purpose: extract canonical csdid Wald parallel-trends p-value (nb2005)"
di "Corrected spec: time(wave_num) gvar(g_wave) — fixes irregular year_podes spacing"
di _dup(70) "="

* ── Controls (nb2005 with L_mblphn) ─────────────────────────────────────────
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

local ctrl "L_pop L_rd_asph L_any_hh_elec L_n_schl_prm L_dist_district_cap L_n_hh L_internet L_mblphn L_police L_n_puskesmas"

* ── Part 0: Construct g_year from annual MMI raster ──────────────────────────
di _newline "--- Part 0: g_year from annual MMI raster ---"

capture confirm file "3. temp/_mmi_annual_temp.dta"
if _rc == 0 {
    use "3. temp/_mmi_annual_temp.dta", clear
    di "  Source: 3. temp/_mmi_annual_temp.dta"
}
else {
    import delimited "4. cleandata/mmi_annual_raster_only.csv", ///
        clear varnames(1) stringcols(_all)
    destring year mmi_mean D_mmi5 D_mmi6 D_mmi7 n_events_with_mmi, replace force
    gen str10 _id = string(real(id_parent_2003), "%010.0f")
    replace id_parent_2003 = _id if !missing(real(id_parent_2003))
    drop _id
    di "  Source: 4. cleandata/mmi_annual_raster_only.csv"
}

keep if D_mmi6 == 1
collapse (min) g_year = year, by(id_parent_2003)

quietly count
di "  Ever-treated villages (D_mmi6==1): " r(N)
tab g_year

tempfile _g
save `_g'

* ── Part 1: Load nb2005 panel ─────────────────────────────────────────────────
di _newline "--- Part 1: Load nb2005 panel ---"
use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1

merge m:1 id_parent_2003 using `_g', nogen keepusing(g_year) keep(master match)
replace g_year = 0 if missing(g_year)

quietly count
di "  N obs in_sample==1: " r(N)
quietly bysort village_code (year_podes): gen byte _v1 = (_n == 1)
quietly count if _v1
di "  N villages: " r(N)
drop _v1

di _newline "  g_year distribution (treated only):"
tab g_year if g_year > 0

* Drop obs with missing controls
foreach v of local ctrl {
    capture confirm variable `v'
    if _rc == 0 {
        drop if missing(`v')
    }
    else {
        di "  NOTE: control `v' not in dataset — skipped"
    }
}
drop if missing(conflict_any)

quietly count
di "  N obs after dropping missing: " _N

* ── Part 1b: Map to wave ordinal (nb2005: year_podes in {2005,...,2024}) ────
* In nb2005 the panel starts at 2005. wave_num uses SAME 1-8 mapping as b2003
* so that g_wave definitions are comparable. 2002 obs do not exist in nb2005.
* Result: time(wave_num) grid = {2,3,4,5,6,7,8} — regular unit spacing.
* g_wave=1 (g_year≤2002) and g_wave=2 (g_year 2003-2005) villages are
* "always treated" in the nb2005 panel → dropped by csdid notyet.

gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024

gen g_wave = 0   // never treated
replace g_wave = 1 if g_year > 0    & g_year <= 2002
replace g_wave = 2 if g_year > 2002 & g_year <= 2005
replace g_wave = 3 if g_year > 2005 & g_year <= 2008
replace g_wave = 4 if g_year > 2008 & g_year <= 2011
replace g_wave = 5 if g_year > 2011 & g_year <= 2014
replace g_wave = 6 if g_year > 2014 & g_year <= 2018
replace g_wave = 7 if g_year > 2018 & g_year <= 2021
replace g_wave = 8 if g_year > 2021 & g_year <= 2024

di _newline "  g_wave distribution (all, incl. never-treated):"
tab g_wave
di _newline "  g_wave=1 and g_wave=2 = always treated in nb2005 → dropped by csdid notyet"

* ── Part 2: CS(2021) csdid — corrected spec ──────────────────────────────────
di _newline "--- Part 2: csdid (nb2005 corrected spec, reps=50) ---"
di "  time(wave_num=2..8)  gvar(g_wave)  method(dripw)  notyet  rseed(42)"
di "  g_wave=1,2 always-treated → auto-dropped"
di ""

set seed 42
csdid conflict_any `ctrl', ///
    ivar(village_code) time(wave_num) gvar(g_wave) ///
    method(dripw) reps(50) rseed(42) notyet

* ── Part 3: Simple ATT ────────────────────────────────────────────────────────
di _newline "--- Part 3: Simple ATT ---"
estat simple
di ""
di "  [RECORD: Simple ATT above]"

* ── Part 4: Event study + WALD PARALLEL TRENDS TEST ──────────────────────────
di _newline "--- Part 4: estat event — event study + Wald parallel trends test ---"
di "  >>> RECORDING Wald parallel-trends p-value below <<<"
di ""
estat event
di ""
di "  [RECORD: Wald p-value labelled 'Wald test' in estat event output above]"

* ── Part 5: Group ATTs ────────────────────────────────────────────────────────
di _newline "--- Part 5: Group ATTs (per first-treated wave) ---"
estat group
di ""

* ── Part 6: Calendar ATTs ────────────────────────────────────────────────────
di _newline "--- Part 6: Calendar ATTs (per wave) ---"
estat calendar

di _newline _dup(70) "="
di "diag_csdid_wald_nb2005.do  DONE  $S_TIME"
di "Key: check Part 4 for Wald test p-value (parallel trends test)"
di "     Pre_avg should be n.s. if nb2005 is clean"
di _dup(70) "="

log close
