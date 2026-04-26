********************************************************************************
* check_balanced_coverage.do
* Balanced panel coverage: how many id_parent_2003 appear in all 8 waves?
* Also shows which wave(s) cause the most dropouts.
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

* Count how many waves each id_parent_2003 appears in
bysort id_parent_2003: gen n_waves = _N
bysort id_parent_2003 (year_podes): gen _first = (_n == 1)

qui count if _first
local n_parents = r(N)
di "Unique id_parent_2003: " `n_parents'

di _newline "--- Distribution of wave presence per parent ---"
tab n_waves if _first

qui count if n_waves == 8 & _first
local n_bal = r(N)
local pct_bal = `n_bal' / `n_parents' * 100
di _newline "Parents in ALL 8 waves (balanced): " `n_bal' " (" %5.1f `pct_bal' "% of all parents)"

qui count if n_waves < 8 & _first
local n_unbal = r(N)
local pct_unbal = `n_unbal' / `n_parents' * 100
di "Parents in <8 waves (unbalanced only): " `n_unbal' " (" %5.1f `pct_unbal' "%)"

* --- Which waves are missing for unbalanced parents? -------------------------
di _newline _dup(70) "-"
di "WAVE ABSENCE ANALYSIS — for parents with n_waves < 8"
di _dup(70) "-"

* Build indicator: for each wave, is the parent present?
keep id_parent_2003 year_podes n_waves _first

* Reshape to wide: one row per id_parent_2003
reshape wide year_podes, i(id_parent_2003) j(n_waves)

* Actually, let's do it differently — flag which waves are absent
use "3. temp/chain_crosswalk_to_2003.csv", clear  // reload
import delimited "3. temp/chain_crosswalk_to_2003.csv", clear varnames(1) ///
    stringcols(1 2 4)
destring year_podes, replace force

* For each parent, create flags for each wave
foreach yr in 2003 2005 2008 2011 2014 2018 2021 2024 {
    gen byte has_`yr' = 0
    replace  has_`yr' = 1 if year_podes == `yr'
}

collapse (max) has_2003 has_2005 has_2008 has_2011 has_2014 has_2018 has_2021 has_2024, ///
    by(id_parent_2003)

gen n_waves = has_2003 + has_2005 + has_2008 + has_2011 + has_2014 + has_2018 + has_2021 + has_2024

qui count
local n_parents = r(N)
qui count if n_waves == 8
local n_bal = r(N)
local pct_bal = `n_bal' / `n_parents' * 100

di _newline "=== SUMMARY ==="
di "Total unique id_parent_2003 : " `n_parents'
di "Present in all 8 waves      : " `n_bal' " (" %5.1f `pct_bal' "%)"

di _newline "--- Wave absence rates (% of parents missing that wave) ---"
di "  (among ALL parents, not just unbalanced)"
foreach yr in 2003 2005 2008 2011 2014 2018 2021 2024 {
    qui count if has_`yr' == 0
    local n_miss = r(N)
    local pct = `n_miss' / `n_parents' * 100
    di "  Missing wave `yr': " `n_miss' " (" %5.1f `pct' "%)"
}

di _newline "--- Among unbalanced parents (n_waves < 8): which waves absent? ---"
qui count if n_waves < 8
local n_unbal = r(N)
foreach yr in 2003 2005 2008 2011 2014 2018 2021 2024 {
    qui count if has_`yr' == 0 & n_waves < 8
    local n_miss = r(N)
    local pct = `n_miss' / `n_unbal' * 100
    di "  Missing wave `yr': " `n_miss' " (" %5.1f `pct' "% of unbalanced parents)"
}

di _newline "--- n_waves distribution ---"
tab n_waves

di _newline "=== ATTRITION DECOMPOSITION (2003 base → balanced panel) ==="
qui count if has_2003 == 1
local n_base = r(N)
di "2003 base (self-mapped)     : " `n_base'
di "Balanced panel (all 8)      : " `n_bal'
di "Lost in balancing           : " `n_base' - `n_bal' " (" %5.1f (`n_base'-`n_bal')/`n_base'*100 "% of 2003 base)"

log close
