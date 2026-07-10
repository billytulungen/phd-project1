********************************************************************************
* zz_recover_het_spec.do
* Triangulate the spec behind paper tab_mechanism_het:
*   target: N=214,965 ; xPolice -0.006*(0.003) ; xRoad +0.007*(0.004) ; xDist -0.005(0.009)
* Test treatment {d6_w1 windowed, L1_D_mmi6 calendar, D_treat absorbing}
*      x controls {with L_mblphn, without} , report N + interaction coefs.
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/zz_recover_het_spec.log", replace text

global ctrlM  "L_pop L_n_hh L_any_hh_elec L_rd_asph L_internet L_police L_n_puskesmas L_n_schl_prm L_mblphn L_dist_district_cap"
global ctrlB  "L_pop L_n_hh L_any_hh_elec L_rd_asph L_internet L_police L_n_puskesmas L_n_schl_prm L_dist_district_cap"

* windowed exposure (for d6_w1)
import delimited "3. temp/exposure_windowed_nb2005.csv", clear stringcols(1)
tempfile expo
save `expo'

use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
* absorbing g_wave / D_treat
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024
* windowed d6_w1
merge m:1 id_parent_2003 year_podes using `expo', keep(master match) nogenerate
foreach v in d6_w1 {
    capture replace `v' = 0 if missing(`v')
}
gen byte D_treat = (wave_num >= g_wave & g_wave > 0)

foreach v in L_police L_rd_asph L_dist_district_cap {
    quietly summarize `v'
    gen z_`v' = (`v' - r(mean)) / r(sd)
}

program define _run
    args tname tvar ctrls
    di as text ""
    di as text "==== `tname'  (treat=`tvar', ctrls=`ctrls') ===="
    foreach m in z_L_police z_L_rd_asph z_L_dist_district_cap {
        quietly reghdfe conflict_any c.`tvar'##c.`m' `ctrls', absorb(village_code wave_num) vce(cluster village_code)
        di as text "   x`m': b=" %8.4f _b[c.`tvar'#c.`m'] " SE=" %6.4f _se[c.`tvar'#c.`m'] " t=" %5.2f _b[c.`tvar'#c.`m']/_se[c.`tvar'#c.`m'] "  N=" e(N)
    }
end

_run "A d6_w1 + mblphn"     d6_w1     "$ctrlM"
_run "B d6_w1 no-mblphn"    d6_w1     "$ctrlB"
_run "C L1_D_mmi6 + mblphn" L1_D_mmi6 "$ctrlM"
_run "D D_treat + mblphn"   D_treat   "$ctrlM"

log close
