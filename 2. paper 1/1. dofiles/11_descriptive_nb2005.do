********************************************************************************
* 11_descriptive_nb2005.do
* Verified descriptive statistics for the CURRENT primary analysis variables
* (windowed exposure + the 7-control ctrl_base), to refresh the hand-built
* Table tab:descriptive so it matches the analysis after the 2026-07-17
* data-layer fix (Population/households/mobile/puskesmas-count are no longer
* analysis controls). Numbers are read from this log into the LaTeX table.
* Output: 2. log/11_descriptive_nb2005.log  (numbers only; table hand-built)
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/11_descriptive_nb2005.log", replace text

di _dup(70) "="
di "11_descriptive_nb2005.do  START  $S_DATE  $S_TIME"
di _dup(70) "="

* ── windowed exposure merge (same construction as the benchmark analysis) ──────
import delimited "3. temp/exposure_windowed_nb2005.csv", clear stringcols(1)
tempfile expo
save `expo'

use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
merge m:1 id_parent_2003 year_podes using `expo', keep(master match) nogenerate
foreach v of varlist mmi_w1 d6_w1 {
    capture replace `v' = 0 if missing(`v')
}

* ── the exact variables the paper describes and uses ───────────────────────────
* Panel A outcomes; Panel B/C windowed exposure; Panel D the 7 ctrl_base controls.
local svars conflict_any conflict_warga mmi_w1 d6_w1 ///
    L_any_hh_elec L_rd_asph L_internet L_police L_pusk_avail L_n_schl_prm L_dist_district_cap

di _n "==== SUMMARY (mean sd min max N) ===="
foreach v of local svars {
    quietly summarize `v'
    di as text %-22s "`v'" " mean=" %10.4f r(mean) " sd=" %10.4f r(sd) ///
        " min=" %9.4f r(min) " max=" %12.4f r(max) " N=" %9.0f r(N)
}

di _n "11_descriptive_nb2005.do  DONE  $S_TIME"
log close
