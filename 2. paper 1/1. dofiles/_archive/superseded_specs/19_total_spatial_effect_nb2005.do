********************************************************************************
* 19_total_spatial_effect_nb2005.do
* TOTAL spatial effect (referee: compute direct + rings as one system and report
* the population-weighted total, the direct comparison to Amarasinghe et al.
* 2026, who find net-positive displacement). We estimate, in one regression on
* the full in-sample panel, the direct effect on treated villages and the effect
* in each never-treated proximity ring, then aggregate to a village-weighted
* total effect with a delta-method CI. If the total is negative, earthquakes
* reduce total conflict across the affected region; there is no net displacement.
* Input:  4. cleandata/podes_mmi_native_b2005.dta, firstexp_windowed_nb2005.dta,
*         3. temp/displacement_rings_nb2005.csv
* Output: 2. log/19_total_spatial_effect_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/19_total_spatial_effect_nb2005.log", replace text

di as text "==== Total spatial effect (direct + rings) — $S_DATE $S_TIME ===="

* ring exposure (never-treated x wave)
import delimited "3. temp/displacement_rings_nb2005.csv", clear stringcols(1)
replace id_parent_2003 = string(real(id_parent_2003), "%010.0f") if !mi(real(id_parent_2003))
keep id_parent_2003 wave_num ring0_25 ring25_50 ring50_100
tempfile rings
save `rings'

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
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen byte D_treat = (wave_num >= g_wave) & g_wave >= 2
merge 1:1 id_parent_2003 wave_num using `rings', keep(master match) nogenerate
foreach r in ring0_25 ring25_50 ring50_100 {
    replace `r' = 0 if missing(`r')
    * rings only apply to never-treated villages (by construction); zero for treated
    replace `r' = 0 if g_wave >= 2
}

di as text ""
di as text "==== one-system regression: direct + rings ===="
reghdfe conflict_any D_treat ring0_25 ring25_50 ring50_100, absorb(village_code wave_num) vce(cluster village_code)
di as text "  direct   D_treat  = " %8.4f _b[D_treat] " (SE " %6.4f _se[D_treat] ")"
di as text "  ring0_25          = " %8.4f _b[ring0_25] " (SE " %6.4f _se[ring0_25] ")"
di as text "  ring25_50         = " %8.4f _b[ring25_50] " (SE " %6.4f _se[ring25_50] ")"
di as text "  ring50_100        = " %8.4f _b[ring50_100] " (SE " %6.4f _se[ring50_100] ")"

* exposed-and-post village-wave counts per group (weights for the total)
count if D_treat == 1
local nD = r(N)
count if ring0_25 == 1
local n1 = r(N)
count if ring25_50 == 1
local n2 = r(N)
count if ring50_100 == 1
local n3 = r(N)
local ntot = `nD' + `n1' + `n2' + `n3'
di as text ""
di as text "  exposed-post village-waves: direct=`nD' r0_25=`n1' r25_50=`n2' r50_100=`n3'  total=`ntot'"

* village-weighted TOTAL effect = sum(coef_g * n_g) / sum(n_g), with delta-method SE
local wD = `nD'/`ntot'
local w1 = `n1'/`ntot'
local w2 = `n2'/`ntot'
local w3 = `n3'/`ntot'
lincom `wD'*D_treat + `w1'*ring0_25 + `w2'*ring25_50 + `w3'*ring50_100
di as text ""
di as text "  RESULT total_spatial_effect (village-weighted) = " %8.5f r(estimate) ///
    " (SE " %7.5f r(se) ")  95% CI [" %8.5f r(lb) ", " %8.5f r(ub) "]  p=" %6.4f r(p)

* aggregate conflict-village-waves changed = sum(coef_g * n_g)
lincom `nD'*D_treat + `n1'*ring0_25 + `n2'*ring25_50 + `n3'*ring50_100
di as text "  RESULT aggregate_incidents_changed = " %10.1f r(estimate) ///
    " (95% CI [" %10.1f r(lb) ", " %10.1f r(ub) "])"
di as text "19_total_spatial_effect_nb2005.do DONE $S_DATE $S_TIME"
log close
