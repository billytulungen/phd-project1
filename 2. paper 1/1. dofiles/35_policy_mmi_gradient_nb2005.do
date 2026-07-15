********************************************************************************
* 35_policy_mmi_gradient_nb2005.do
* POLICY: MMI as a fast, objective targeting instrument. ShakeMap gives MMI per
* village within hours -- before any conflict/crime data. If distress (theft) scales
* with MMI band, aid can be graduated by MMI. Estimate the theft & communal gradient
* across MMI bands, and the reach (village-waves) per band.
* Reduced-form dose-response (lagged bands), illustrative of the intensity gradient.
* Output: 2. log/35_policy_mmi_gradient_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/35_policy_mmi_gradient_nb2005.log", replace text

* crime outcomes
import delimited "3. temp/mech_fresh_p2005.csv", clear stringcols(1)
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
foreach v in crime_theft crime_robbery crime_assault {
    capture confirm variable `v'
    if _rc gen `v' = .
}
keep id_parent_2005 year_podes crime_theft crime_robbery crime_assault
tempfile crime
save `crime'

use "4. cleandata/podes_mmi_p2005_b2005.dta", clear
keep if in_sample == 1
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024
merge 1:1 id_parent_2005 year_podes using `crime', keep(master match) nogenerate
gen byte crimewave = inlist(year_podes, 2005, 2008, 2018, 2021, 2024)
keep if crimewave == 1

* MMI intensity bands (lagged one wave), mutually exclusive
gen byte band_vi  = (L1_D_mmi6 == 1 & L1_D_mmi7 == 0)   // MMI in [VI, VII)
gen byte band_vii = (L1_D_mmi7 == 1)                    // MMI >= VII

* ---- reach: village-waves and unique villages per band ----
quietly count if band_vi == 1
local n_vi = r(N)
quietly count if band_vii == 1
local n_vii = r(N)
di as text ""
di as text _dup(72) "="
di as text "  REACH (village-waves exposed, lagged):  MMI[VI,VII)=" `n_vi' "   MMI>=VII=" `n_vii'

* ---- gradient: theft & communal by band (village + wave FE, cluster village) ----
foreach y in crime_theft conflict_any {
    quietly summ `y' if band_vi==0 & band_vii==0
    local base = r(mean)
    reghdfe `y' band_vi band_vii, absorb(village_code wave_num) vce(cluster village_code)
    di as text ""
    di as text "  `y' (basis non-exposed = " %5.3f `base' "):"
    di as text "     MMI [VI,VII) : b=" %7.4f _b[band_vi] "  (p=" %5.3f (2*ttail(e(df_r),abs(_b[band_vi]/_se[band_vi]))) ")"
    di as text "     MMI >= VII   : b=" %7.4f _b[band_vii] "  (p=" %5.3f (2*ttail(e(df_r),abs(_b[band_vii]/_se[band_vii]))) ")"
    * burden per band = effect x reach
    di as text "     ==> tambahan/pengurangan `y' village-waves:  [VI,VII)=" ///
        %7.0f (_b[band_vi]*`n_vi') "   >=VII=" %7.0f (_b[band_vii]*`n_vii')
}
di as text _dup(72) "="
di as text "35_policy_mmi_gradient_nb2005.do DONE $S_DATE $S_TIME"
log close
