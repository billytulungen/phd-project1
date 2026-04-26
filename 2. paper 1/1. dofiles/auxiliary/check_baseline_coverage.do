********************************************************************************
* check_baseline_coverage.do
* Balanced panel coverage jika baseline dimulai dari wave berbeda:
*   - All-8: hadir di semua 8 wave (2003-2024)
*   - From-2005: hadir di 7 wave (2005-2024, ignoring 2003)
*   - From-2008: hadir di 6 wave (2008-2024)
*   - From-2011: hadir di 5 wave (2011-2024)
********************************************************************************
version 19
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"

import delimited "3. temp/chain_crosswalk_to_2003.csv", clear varnames(1) ///
    stringcols(1 2 4)
destring year_podes, replace force

foreach yr in 2003 2005 2008 2011 2014 2018 2021 2024 {
    gen byte has_`yr' = (year_podes == `yr')
}
collapse (max) has_2003 has_2005 has_2008 has_2011 ///
               has_2014 has_2018 has_2021 has_2024, by(id_parent_2003)

* N base: unique parents present in each baseline wave
qui count if has_2003 == 1
local n_base_2003 = r(N)
qui count if has_2005 == 1
local n_base_2005 = r(N)
qui count if has_2008 == 1
local n_base_2008 = r(N)
qui count if has_2011 == 1
local n_base_2011 = r(N)

* Balanced: present in all waves from baseline onward
qui count if has_2003+has_2005+has_2008+has_2011+has_2014+has_2018+has_2021+has_2024 == 8
local n_bal_all8 = r(N)

qui count if has_2005+has_2008+has_2011+has_2014+has_2018+has_2021+has_2024 == 7
local n_bal_from2005 = r(N)

qui count if has_2008+has_2011+has_2014+has_2018+has_2021+has_2024 == 6
local n_bal_from2008 = r(N)

qui count if has_2011+has_2014+has_2018+has_2021+has_2024 == 5
local n_bal_from2011 = r(N)

di _dup(70) "="
di "BALANCED PANEL — ALTERNATIVE BASELINE YEARS"
di _dup(70) "="
di ""
di "Baseline | N base | N balanced | % balanced | Waves"
di "---------+--------+------------+------------+-------"
di "    2003 | " `n_base_2003' " | " `n_bal_all8' " | " %5.1f `n_bal_all8'/`n_base_2003'*100 "% | 8 (2003-2024)"
di "    2005 | " `n_base_2005' " | " `n_bal_from2005' " | " %5.1f `n_bal_from2005'/`n_base_2005'*100 "% | 7 (2005-2024)"
di "    2008 | " `n_base_2008' " | " `n_bal_from2008' " | " %5.1f `n_bal_from2008'/`n_base_2008'*100 "% | 6 (2008-2024)"
di "    2011 | " `n_base_2011' " | " `n_bal_from2011' " | " %5.1f `n_bal_from2011'/`n_base_2011'*100 "% | 5 (2011-2024)"
