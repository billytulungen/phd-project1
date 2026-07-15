********************************************************************************
* 34_policy_scale_nb2005.do
* POLICY SCALE: translate the estimates into concrete, measurable burden counts on
* the common crime-wave sample (theft + communal on the SAME base). Produces:
*   - number of treated post-exposure village-waves (the denominator)
*   - additional theft village-waves = b_theft x N_treated
*   - fewer communal village-waves   = |b_communal| x N_treated
*   - the "targeting gap" ratio (theft rises vs communal falls)
* NOT a cost-benefit analysis of any intervention (no policy effect is estimated).
* Output: 2. log/34_policy_scale_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/34_policy_scale_nb2005.log", replace text

* crime outcomes (id_parent_2005 x year_podes)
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
merge m:1 id_parent_2005 using "3. temp/firstexp_windowed_p2005.dta", keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen byte D_treat = (wave_num >= g_wave) & g_wave >= 2
merge 1:1 id_parent_2005 year_podes using `crime', keep(master match) nogenerate
gen byte crimewave = inlist(year_podes, 2005, 2008, 2018, 2021, 2024)
keep if crimewave == 1

* ---- denominators ----
quietly count if D_treat == 1
local Ntw = r(N)
quietly count if D_treat == 1 & !missing(crime_theft)
local Ntw_theft = r(N)
bysort village_code (year_podes): gen byte _v1 = (_n == 1)
quietly count if g_wave >= 2 & _v1
local Nvill = r(N)
di as text ""
di as text _dup(70) "="
di as text "  Treated post-exposure village-waves (D_treat==1)   = " `Ntw'
di as text "     ... with theft observed                         = " `Ntw_theft'
di as text "  Unique ever-treated villages (g_wave>=2)           = " `Nvill'

* ---- effects on the SAME sample ----
quietly summ crime_theft if D_treat == 0
local base_theft = r(mean)
quietly summ conflict_any if D_treat == 0
local base_comm = r(mean)
reghdfe crime_theft D_treat, absorb(village_code wave_num) vce(cluster village_code)
local b_theft = _b[D_treat]
di as text "  THEFT effect: b(D_treat) = " %7.4f `b_theft' "  (base " %5.3f `base_theft' ")"
reghdfe conflict_any D_treat, absorb(village_code wave_num) vce(cluster village_code)
local b_comm = _b[D_treat]
di as text "  COMMUNAL effect: b(D_treat) = " %7.4f `b_comm' "  (base " %5.3f `base_comm' ")"

* ---- burden counts ----
local add_theft = `b_theft' * `Ntw_theft'
local few_comm  = `b_comm'  * `Ntw'
di as text ""
di as text "  ==> ADDITIONAL theft village-waves  = " %8.0f `add_theft' ///
    "   (= " %6.4f `b_theft' " x " `Ntw_theft' ")"
di as text "  ==> FEWER communal village-waves    = " %8.0f `few_comm' ///
    "   (= " %6.4f `b_comm' " x " `Ntw' ")"
di as text "  ==> TARGETING GAP ratio (theft up : communal down) = " ///
    %4.1f (`b_theft'/abs(`b_comm')) " : 1"
di as text _dup(70) "="
di as text "34_policy_scale_nb2005.do DONE $S_DATE $S_TIME"
log close
