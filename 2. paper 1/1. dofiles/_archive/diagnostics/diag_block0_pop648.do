********************************************************************************
* diag_block0_pop648.do
* diag_block0_post found 648 obs with NON-MISSING pop in waves 2014-2024, where
* BPS disseminates no population at all. Expected 0. Locate them before re-running
* 12a: the new assert (L_pop must be missing outside 2008/2011/2014) would fail on
* their lags, and more importantly a non-missing pop where none exists means some
* upstream step is inventing values.
* Read-only, aggregate only.
* Output: 2. log/diag_block0_pop648.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/diag_block0_pop648.log", replace text

di as text "==== locate the 648 non-missing pop at 2014+ — $S_DATE $S_TIME ===="

use year_podes pop n_hh prov_id province type id_raw_str ///
    using "3. temp/podes_full_preaggregate.dta", clear

di as text _newline "-- which waves? --"
tabulate year_podes if !mi(pop) & year_podes >= 2014

di as text _newline "-- values: are they real or sentinel? --"
summarize pop if !mi(pop) & year_podes >= 2014, detail

di as text _newline "-- which provinces? --"
tabulate prov_id if !mi(pop) & year_podes >= 2014, missing

di as text _newline "-- village type (desa/kelurahan/other)? --"
capture tabulate type if !mi(pop) & year_podes >= 2014, missing

di as text _newline "-- do the same id_raw_str also have pop in 2011? (carry-over?) --"
preserve
    keep if !mi(pop) & year_podes >= 2014
    keep id_raw_str
    duplicates drop
    tempfile suspects
    save `suspects'
    quietly count
    di as text "  unique suspect villages = " r(N)
restore
merge m:1 id_raw_str using `suspects', keep(match) nogenerate
di as text "  their pop across ALL waves:"
tabstat pop, by(year_podes) statistics(n mean min max)

di as text _newline "==== diag_block0_pop648.do DONE $S_DATE $S_TIME ===="
log close
