version 19
unicode encoding set "utf-8"
clear all
set more off
cd "/Users/billytulungen/PhD Project/2. paper 1"

* ── Inspect podes_mmi_b2003.dta ──────────────────────────────────────────────
use "4. cleandata/podes_mmi_b2003.dta", clear
keep if in_sample == 1

describe village_code year_podes conflict_any conflict_intergroup ///
    L_mmi_mean L_D_mmi6 L1_D_mmi6 L2_D_mmi6 L3_D_mmi6 ///
    in_sample id_parent_2003

di "=== Wave-year distribution ==="
tab year_podes

di "=== Conflict mean by year ==="
tabstat conflict_any conflict_intergroup, by(year_podes) stat(mean n)

di "=== MMI treatment distribution ==="
tabstat L_D_mmi6 L_mmi_mean, stat(mean min max n)

* ── Inspect _mmi_annual_temp.dta ─────────────────────────────────────────────
di _newline "=== _mmi_annual_temp variables ==="
use "3. temp/_mmi_annual_temp.dta", clear
describe
di "Rows: " _N
tab year if !missing(D_mmi6)
di "=== D_mmi6 distribution ==="
tabstat D_mmi6, by(year) stat(mean sum n) nototal
