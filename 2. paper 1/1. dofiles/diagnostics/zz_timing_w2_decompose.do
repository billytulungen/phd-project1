********************************************************************************
* zz_timing_w2_decompose.do
* Is the entire timing effect just Palu+Lombok inside the COVID wave?
*
* The timing gradient produced no decay at all. Instead the whole effect sits in
* ONE window: d6_w2 (a shock 24-36 months before enumeration) is large and highly
* significant while w0, w1 and w3 are near zero. A shock 8 months ago doing
* nothing while one 30 months ago moves conflict by 60-160% of baseline is not a
* physical mechanism; it is the signature of composition.
*
* And the composition is known: of the 2,098 in-sample d6_w2 cells, 36.7% sit in
* wave 2021 and 33.3% in wave 2014. Wave 2021's w2 window is exactly where Palu
* (28 Sep 2018) and Lombok (5 Aug 2018) land -- 32 and 33 months before the May
* 2021 enumeration -- and wave 2021 is also the COVID conflict collapse
* (conflict_any 0.0316 -> 0.0172, a 46% drop).
*
* If dropping wave 2021 collapses the w2 coefficient, the "earthquake effect" is
* Palu+Lombok interacted with COVID, and no FE structure available in this panel
* can separate them.
*
* Output: 5. output/tables/tab_timing_w2_decompose.csv
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project"
cd "2. paper 1"
log using "2. log/zz_timing_w2_decompose.log", replace text

import delimited "3. temp/exposure_windowed_p2005.csv", clear stringcols(1)
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
destring year_podes d6_w0 d6_w1 d6_w2 d6_w3, replace force
keep id_parent_2005 year_podes d6_w0 d6_w1 d6_w2 d6_w3
tempfile expo
save `expo'

use "4. cleandata/analysis_panel_nb2005.dta", clear
keep if in_sample == 1
merge m:1 id_parent_2005 year_podes using `expo', keep(master match) nogenerate
foreach v of varlist d6_w0 d6_w1 d6_w2 d6_w3 {
    replace `v' = 0 if missing(`v')
}
gen str2 prov_s2 = substr(id_parent_2005, 1, 2)
destring prov_s2, gen(prov) force

tempname pf
postfile `pf' str20 sample str16 outcome str8 term double b se p n ///
    using "3. temp/_w2dec.dta", replace

foreach S in ALL NO2021 NO2021_2014 {
    if "`S'" == "ALL"          local IF ""
    if "`S'" == "NO2021"       local IF "if year_podes != 2021"
    if "`S'" == "NO2021_2014"  local IF "if !inlist(year_podes, 2021, 2014)"

    di as text _newline _dup(74) "="
    di as text "SAMPEL = `S'"
    di as text _dup(74) "="
    foreach y in conflict_any conflict_gate conflict_desa {
        qui reghdfe `y' d6_w0 d6_w1 d6_w2 d6_w3 `IF', ///
            absorb(village_code year_podes) vce(cluster village_code)
        di as text _newline "  `y'  N=" e(N)
        foreach t in d6_w0 d6_w1 d6_w2 d6_w3 {
            post `pf' ("`S'") ("`y'") ("`t'") (_b[`t']) (_se[`t']) ///
                (2*normal(-abs(_b[`t']/_se[`t']))) (e(N))
            di as text "    " %-6s "`t'" " b=" %10.6f _b[`t'] " se=" %9.6f _se[`t'] ///
                " p=" %6.4f 2*normal(-abs(_b[`t']/_se[`t']))
        }
    }
}
postclose `pf'

use "3. temp/_w2dec.dta", clear
format b se %10.6f
format p %8.4f
list, sepby(sample outcome) noobs
export delimited using "5. output/tables/tab_timing_w2_decompose.csv", replace

log close
