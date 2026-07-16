********************************************************************************
* 14_spatial_randomization_nb2005.do
* SPATIAL randomization inference (referee: cohort-permutation RI destroys the
* spatial structure of earthquakes). Each of 500 placebo draws relocates every
* earthquake footprint to a random archipelago location (nearest-n villages,
* preserving count + compactness + onset timing; built by
* gis/11_build_spatial_randomization.py). We re-estimate the absorbing DiD under
* each placebo geography and compare the actual estimate to the placebo null.
* Input:  4. cleandata/podes_mmi_native_b2005.dta, firstexp_windowed_nb2005.dta,
*         3. temp/spatial_placebo_assignments.csv
* Output: 2. log/14_spatial_randomization_nb2005.log, 3. temp/spatial_placebo_coefs.dta
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/14_spatial_randomization_nb2005.log", replace text

di as text "==== Spatial randomization inference — $S_DATE $S_TIME ===="

* placebo assignments -> dta (sorted by draw), with per-draw row index for fast
* partial reads (use ... in range). Cap at 200 draws (ample for the p-value).
import delimited "3. temp/spatial_placebo_assignments.csv", clear stringcols(2)
replace id_parent_2003 = string(real(id_parent_2003), "%010.0f") if !mi(real(id_parent_2003))
keep if draw <= 200
sort draw
gen long _obs = _n
tempfile placebo
save `placebo'
quietly summ draw
local B = r(max)
* start/end obs per draw
preserve
    collapse (min) startobs=_obs (max) endobs=_obs, by(draw)
    mkmat draw startobs endobs, matrix(DIDX)
restore
di as text "  placebo draws B = `B'"

* base panel (in-sample)
use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
rename g_wave real_g
keep id_parent_2003 village_code wave_num conflict_any real_g
tempfile base
save `base'

* ---- ACTUAL estimate: absorbing D_treat on the full sample (headline spec) ----
use `base', clear
gen byte D_treat = (wave_num >= real_g) & !missing(real_g) & real_g >= 2
reghdfe conflict_any D_treat, absorb(village_code wave_num) vce(cluster village_code)
local actual = _b[D_treat]
di as text "  ACTUAL absorbing D_treat = " %8.4f `actual' "  N=" e(N)

* ---- PLACEBO loop ----
tempname PC
postfile `PC' int draw double b_placebo using "3. temp/spatial_placebo_coefs.dta", replace
forvalues b = 1/`B' {
    local s = DIDX[`b', 2]
    local e = DIDX[`b', 3]
    use id_parent_2003 g_wave_placebo in `s'/`e' using `placebo', clear
    rename g_wave_placebo gp
    tempfile pb
    quietly save `pb'
    use `base', clear
    keep if missing(real_g)          // NEVER-treated only: no real effect can contaminate the null
    quietly merge m:1 id_parent_2003 using `pb', keep(master match) nogenerate
    gen byte Dp = (wave_num >= gp) & !missing(gp)
    quietly reghdfe conflict_any Dp, absorb(village_code wave_num) vce(cluster village_code)
    post `PC' (`b') (_b[Dp])
    if mod(`b',50)==0 di as text "  placebo draw `b'/`B' done"
}
postclose `PC'

* ---- spatial p-value ----
use "3. temp/spatial_placebo_coefs.dta", clear
gen absb = abs(b_placebo)
local aa = abs(`actual')
count if absb >= `aa'
local ge = r(N)
count
local tot = r(N)
qui summ b_placebo
di as text ""
di as text "==================== SPATIAL RANDOMIZATION RESULT ===================="
di as text "  actual estimate        = " %8.4f `actual'
di as text "  placebo mean / sd      = " %8.4f r(mean) " / " %8.4f r(sd)
di as text "  placebo draws          = `tot'"
di as text "  |placebo| >= |actual|  = `ge'"
di as text "  RESULT spatial_p       = " %6.4f `ge'/`tot'
di as text "14_spatial_randomization_nb2005.do DONE $S_DATE $S_TIME"
log close
