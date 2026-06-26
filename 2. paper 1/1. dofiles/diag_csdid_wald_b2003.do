********************************************************************************
* diag_csdid_wald_b2003.do
* Extract Wald parallel-trends p-value from canonical Stata csdid (b2003)
* Uses reps(50) for speed — purpose is the Wald test, not publication SE
* Output: 2. log/diag_csdid_wald_b2003.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/diag_csdid_wald_b2003.log", replace text

di _dup(70) "="
di "diag_csdid_wald_b2003.do  START  $S_DATE  $S_TIME"
di "Purpose: extract canonical csdid Wald parallel-trends p-value (b2003)"
di _dup(70) "="

* ── Controls (same as 07_analysis_staggered.do, b2003 without L_mblphn) ───────
local ctrl "L_pop L_rd_asph L_any_hh_elec L_n_schl_prm L_dist_district_cap"

* ── Part 0: Construct g_year from annual MMI raster ───────────────────────────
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

* ── Part 1: Load b2003 panel ──────────────────────────────────────────────────
di _newline "--- Part 1: Load b2003 panel ---"
use "4. cleandata/podes_mmi_b2003.dta", clear
keep if in_sample == 1

merge m:1 id_parent_2003 using `_g', nogen keepusing(g_year) keep(master match)
replace g_year = 0 if missing(g_year)

quietly count
di "  N obs in_sample==1: " r(N)
quietly bysort village_code (year_podes): gen byte _v1 = (_n == 1)
quietly count if _v1
di "  N villages: " r(N)
drop _v1

di _newline "  Treated cohort distribution:"
tab g_year if g_year > 0

* Drop obs with missing controls
foreach v of local ctrl {
    capture confirm variable `v'
    if _rc == 0 {
        drop if missing(`v')
    }
}
drop if missing(conflict_any)

quietly count
di "  N obs after dropping missing: " _N

* ── Part 1b: Map g_year → g_podes_year ──────────────────────────────────────
* csdid requires gvar() values ∈ time() values.
* g_year (continuous 2000-2024) ≠ year_podes values → most cohorts dropped.
* Fix: g_podes_year = first PODES wave year ≥ g_year.
gen g_podes_year = 0
replace g_podes_year = 2002 if g_year > 0    & g_year <= 2002
replace g_podes_year = 2005 if g_year > 2002 & g_year <= 2005
replace g_podes_year = 2008 if g_year > 2005 & g_year <= 2008
replace g_podes_year = 2011 if g_year > 2008 & g_year <= 2011
replace g_podes_year = 2014 if g_year > 2011 & g_year <= 2014
replace g_podes_year = 2018 if g_year > 2014 & g_year <= 2018
replace g_podes_year = 2021 if g_year > 2018 & g_year <= 2021
replace g_podes_year = 2024 if g_year > 2021 & g_year <= 2024

di _newline "  g_podes_year cohort distribution:"
tab g_podes_year if g_podes_year > 0

* ── Part 2: Canonical csdid (reps=50 for speed) ───────────────────────────────
di _newline "--- Part 2: csdid (canonical spec, reps=50) ---"
di "  method(dripw) time(year_podes) gvar(g_podes_year) notyet rseed(42)"
di "  g_podes_year = ceiling map of g_year to PODES wave year"
di ""

set seed 42
csdid conflict_any `ctrl', ///
    ivar(village_code) time(year_podes) gvar(g_podes_year) ///
    method(dripw) reps(50) rseed(42) notyet

* ── Part 3: Simple ATT ────────────────────────────────────────────────────────
di _newline "--- Part 3: Simple ATT ---"
estat simple
di ""
di "  [RECORD: Simple ATT above]"

* ── Part 4: Event study + WALD PARALLEL TRENDS TEST ─────────────────────────
di _newline "--- Part 4: estat event — event study + Wald parallel trends test ---"
di "  >>> RECORDING Wald parallel trends p-value below <<<"
di ""
estat event
di ""
di "  [RECORD: Wald p-value for parallel trends is labelled 'Wald test'"
di "   or 'P-value' in the estat event output above.]"

* ── Part 5: Group ATTs ────────────────────────────────────────────────────────
di _newline "--- Part 5: Group ATTs (per first-treated cohort) ---"
estat group
di ""

* ── Part 6: Calendar ATTs ────────────────────────────────────────────────────
di _newline "--- Part 6: Calendar ATTs (per time period) ---"
estat calendar

di _newline _dup(70) "="
di "diag_csdid_wald_b2003.do  DONE  $S_TIME"
di "Key: check log for 'Wald test' p-value in estat event output (Part 4)"
di _dup(70) "="

log close
