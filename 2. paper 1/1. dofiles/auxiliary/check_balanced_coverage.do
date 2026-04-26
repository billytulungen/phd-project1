********************************************************************************
* check_balanced_coverage.do
* Balanced panel coverage: how many id_parent_2003 appear in all 8 waves?
* Uses collapse (max) has_YYYY approach — correct for pemekaran (n children > 1).
********************************************************************************
version 19
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/check_balanced_coverage.log", replace text

di _dup(70) "="
di "BALANCED PANEL COVERAGE — chain_crosswalk_to_2003.csv"
di _dup(70) "="

import delimited "3. temp/chain_crosswalk_to_2003.csv", clear varnames(1) ///
    stringcols(1 2 4)
destring year_podes, replace force
di "Total crosswalk entries: " _N

* Create wave-presence flags (1 if parent appears in that wave)
foreach yr in 2003 2005 2008 2011 2014 2018 2021 2024 {
    gen byte has_`yr' = (year_podes == `yr')
}

* Collapse to one row per id_parent_2003
collapse (max) has_2003 has_2005 has_2008 has_2011 has_2014 has_2018 has_2021 has_2024, ///
    by(id_parent_2003)

gen byte n_waves_present = has_2003 + has_2005 + has_2008 + has_2011 ///
                         + has_2014 + has_2018 + has_2021 + has_2024

qui count
local n_parents = r(N)

qui count if has_2003 == 1
local n_base = r(N)

qui count if n_waves_present == 8
local n_bal = r(N)
local pct_bal_of_all  = `n_bal' / `n_parents' * 100
local pct_bal_of_base = `n_bal' / `n_base'    * 100

di _newline "=== SUMMARY ==="
di "Total unique id_parent_2003    : " `n_parents'
di "In 2003 base (has_2003 == 1)   : " `n_base'
di "Present in ALL 8 waves         : " `n_bal'
di "  as % of all parents          : " %5.1f `pct_bal_of_all'  "%"
di "  as % of 2003 base            : " %5.1f `pct_bal_of_base' "%"

di _newline "--- Wave coverage distribution (N unique parents per n waves present) ---"
tab n_waves_present

di _newline "--- Wave absence rates (among ALL parents) ---"
foreach yr in 2003 2005 2008 2011 2014 2018 2021 2024 {
    qui count if has_`yr' == 0
    local n_miss = r(N)
    local pct = `n_miss' / `n_parents' * 100
    di "  Wave `yr' absent: " `n_miss' " (" %5.1f `pct' "% of all parents)"
}

di _newline "--- Wave absence rates (among parents with n_waves_present < 8) ---"
qui count if n_waves_present < 8
local n_unbal = r(N)
di "(Unbalanced parents: " `n_unbal' ")"
foreach yr in 2003 2005 2008 2011 2014 2018 2021 2024 {
    qui count if has_`yr' == 0 & n_waves_present < 8
    local n_miss = r(N)
    local pct = `n_miss' / `n_unbal' * 100
    di "  Wave `yr' absent: " `n_miss' " (" %5.1f `pct' "% of unbalanced parents)"
}

di _newline "=== ATTRITION: 2003 base → balanced panel ==="
di "2003 base (self-mapped)     : " `n_base'
di "Balanced (all 8 waves)      : " `n_bal'
local loss = `n_base' - `n_bal'
local pct_loss = `loss' / `n_base' * 100
di "Lost in balancing           : " `loss' " (" %5.1f `pct_loss' "% of 2003 base)"

log close
