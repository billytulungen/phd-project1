********************************************************************************
* check_dropout_timing.do
* Untuk 2003-base parents (n=68,816): mengapa 16.1% tidak muncul di semua 8 wave?
* Fokus: first missing wave, last observed wave, dan pattern missingness.
********************************************************************************
version 19
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/check_dropout_timing.log", replace text

di _dup(70) "="
di "DROPOUT TIMING — 2003-base parents only"
di _dup(70) "="

import delimited "3. temp/chain_crosswalk_to_2003.csv", clear varnames(1) ///
    stringcols(1 2 4)
destring year_podes, replace force

* Create wave flags (max = appeared in that wave)
foreach yr in 2003 2005 2008 2011 2014 2018 2021 2024 {
    gen byte has_`yr' = (year_podes == `yr')
}

collapse (max) has_2003 has_2005 has_2008 has_2011 has_2014 has_2018 has_2021 has_2024, ///
    by(id_parent_2003)

gen byte n_waves_present = has_2003 + has_2005 + has_2008 + has_2011 ///
                         + has_2014 + has_2018 + has_2021 + has_2024

* Restrict to 2003-base parents only
keep if has_2003 == 1
qui count
local n_base = r(N)
di "2003-base parents: " `n_base'

qui count if n_waves_present == 8
local n_bal = r(N)
di "Balanced (all 8): " `n_bal' " (" %5.1f `n_bal'/`n_base'*100 "%)"

qui count if n_waves_present < 8
local n_drop = r(N)
di "Lost to balancing: " `n_drop' " (" %5.1f `n_drop'/`n_base'*100 "%)"


* ===========================================================================
* PART A: Per-wave absence — among 2003-base parents that ARE unbalanced
* ===========================================================================
di _newline _dup(70) "-"
di "PART A: Which waves are most absent? (2003-base parents, n_waves < 8)"
di _dup(70) "-"

qui count if n_waves_present < 8
local n_unbal = r(N)
di "(Unbalanced parents: " `n_unbal' ")"
di ""
di "  Wave   | N absent | % of unbalanced | % of 2003 base"
di "  " _dup(57) "-"
foreach yr in 2005 2008 2011 2014 2018 2021 2024 {
    qui count if has_`yr' == 0 & n_waves_present < 8
    local n_miss  = r(N)
    local pct_unb = `n_miss' / `n_unbal'  * 100
    local pct_base = `n_miss' / `n_base'  * 100
    di "  Wave `yr' | " %8.0f `n_miss' " | " %15.1f `pct_unb' "% | " %14.1f `pct_base' "%"
}


* ===========================================================================
* PART B: First missing wave (for unbalanced parents)
* ===========================================================================
di _newline _dup(70) "-"
di "PART B: First missing wave (among unbalanced 2003-base parents)"
di _dup(70) "-"

* Encode first missing wave (the earliest wave they skip)
* Waves in chronological order: 2005 2008 2011 2014 2018 2021 2024
* A parent "first drops" at wave T if has_T==0 and all prior waves present
* (Note: has_2003 is always 1 for this subset)

gen byte first_miss = .
replace first_miss = 2005 if has_2005 == 0 & first_miss == .
replace first_miss = 2008 if has_2005 == 1 & has_2008 == 0 & first_miss == .
replace first_miss = 2011 if has_2005 == 1 & has_2008 == 1 & has_2011 == 0 & first_miss == .
replace first_miss = 2014 if has_2005 == 1 & has_2008 == 1 & has_2011 == 1 & has_2014 == 0 & first_miss == .
replace first_miss = 2018 if has_2005 == 1 & has_2008 == 1 & has_2011 == 1 & has_2014 == 1 & has_2018 == 0 & first_miss == .
replace first_miss = 2021 if has_2005 == 1 & has_2008 == 1 & has_2011 == 1 & has_2014 == 1 & has_2018 == 1 & has_2021 == 0 & first_miss == .
replace first_miss = 2024 if has_2005 == 1 & has_2008 == 1 & has_2011 == 1 & has_2014 == 1 & has_2018 == 1 & has_2021 == 1 & has_2024 == 0 & first_miss == .
* first_miss == . iff n_waves_present == 8 (balanced)

di ""
di "  First missing wave | N parents | % of unbalanced | % of 2003 base"
di "  " _dup(62) "-"
foreach yr in 2005 2008 2011 2014 2018 2021 2024 {
    qui count if first_miss == `yr'
    local n_fm    = r(N)
    local pct_unb  = `n_fm' / `n_unbal'  * 100
    local pct_base = `n_fm' / `n_base'   * 100
    di "  First miss `yr'  | " %9.0f `n_fm' " | " %15.1f `pct_unb' "% | " %14.1f `pct_base' "%"
}


* ===========================================================================
* PART C: Last observed wave (for unbalanced parents)
* ===========================================================================
di _newline _dup(70) "-"
di "PART C: Last observed wave (among unbalanced 2003-base parents)"
di _dup(70) "-"

gen byte last_obs = .
replace last_obs = 2003 if n_waves_present < 8 & has_2003 == 1
foreach yr in 2005 2008 2011 2014 2018 2021 2024 {
    replace last_obs = `yr' if has_`yr' == 1 & n_waves_present < 8
}

di ""
di "  Last observed wave | N parents | % of unbalanced | % of 2003 base"
di "  " _dup(62) "-"
foreach yr in 2003 2005 2008 2011 2014 2018 2021 2024 {
    qui count if last_obs == `yr' & n_waves_present < 8
    local n_lo    = r(N)
    local pct_unb  = `n_lo' / `n_unbal'  * 100
    local pct_base = `n_lo' / `n_base'   * 100
    di "  Last obs `yr'     | " %9.0f `n_lo' " | " %15.1f `pct_unb' "% | " %14.1f `pct_base' "%"
}


* ===========================================================================
* PART D: Missingness pattern for the biggest dropout group
* ===========================================================================
di _newline _dup(70) "-"
di "PART D: Top 10 missingness patterns (unbalanced 2003-base parents)"
di _dup(70) "-"

* Encode pattern as string
gen pattern = ""
foreach yr in 2005 2008 2011 2014 2018 2021 2024 {
    replace pattern = pattern + cond(has_`yr'==1, "`yr' ", "---- ")
}
replace pattern = strtrim(pattern)

* Count each pattern
keep if n_waves_present < 8
contract pattern, freq(n) percent(pct)
gsort -n
di ""
di "  N     | Pct  | Pattern (waves present among 2005-2024)"
di "  " _dup(60) "-"
forval i = 1 / `=min(_N, 10)' {
    local n_i   = n[`i']
    local pct_i = pct[`i']
    local pat_i = pattern[`i']
    di "  " %6.0f `n_i' " | " %4.1f `pct_i' "% | " "`pat_i'"
}

log close
