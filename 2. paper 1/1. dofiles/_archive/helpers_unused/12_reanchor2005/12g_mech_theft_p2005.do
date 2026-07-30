********************************************************************************
* 12g_mech_theft_p2005.do
* Theft/crime mechanism first-stage on the NATIVE 2005-parent panel.
* Mirrors 09_mech_fresh_firststage_nb2005.do: absorbing windowed first exposure,
* NO controls. crime_theft expected UP (individual predation) while communal
* conflict falls (collective-vs-individual discrimination).
*
* Input:  3. temp/mech_fresh_p2005.csv, podes_mmi_p2005_b2005.dta, firstexp_windowed_p2005.dta
* Output: 3. temp/p2005_mech.dta
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/12g_mech_theft_p2005.log", replace text

di as text "==== 2005-parent theft/crime mechanism — $S_DATE $S_TIME ===="

import delimited "3. temp/mech_fresh_p2005.csv", clear stringcols(1)
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
foreach v in crime_theft crime_robbery crime_assault {
    capture confirm variable `v'
    if _rc gen `v' = .
}
tempfile mech
save `mech'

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
gen byte D_treat = (wave_num >= g_wave & g_wave > 0)
merge m:1 id_parent_2005 year_podes using `mech', keep(master match) nogenerate

tempname pf
postfile `pf' str16 outcome str10 stat double b se n using "3. temp/p2005_mech.dta", replace

di as text ""
di as text "==== TWFE absorbing D_treat (no controls) ===="
foreach y in crime_theft crime_robbery crime_assault {
    qui summ `y'
    local base = r(mean)
    qui reghdfe `y' D_treat, absorb(village_code wave_num) vce(cluster village_code)
    post `pf' ("`y'") ("Dtreat") (_b[D_treat]) (_se[D_treat]) (e(N))
    di as text "  `y': b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat] "  N=" e(N) "  base=" %6.4f `base'
}

di as text ""
di as text "==== csdid crime_theft (pre-trend + ATT) ===="
set seed 42
capture noisily csdid crime_theft, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
if !_rc {
    qui csdid_estat simple
    mat T = r(table)
    post `pf' ("crime_theft") ("CS_ATT") (T[1,1]) (T[2,1]) (e(N))
    di as text "  CS ATT theft: b=" %8.4f T[1,1] " se=" %7.4f T[2,1]
    qui csdid_estat event
    mat E = r(table)
    local cn : colnames E
    local j = 1
    foreach c of local cn {
        if "`c'" == "Pre_avg" {
            post `pf' ("crime_theft") ("CS_Preavg") (E[1,`j']) (E[2,`j']) (e(N))
            di as text "  CS Pre_avg theft: b=" %8.4f E[1,`j'] " se=" %7.4f E[2,`j']
        }
        local ++j
    }
}
else di as error "  csdid crime_theft FAILED rc=`_rc'"

postclose `pf'
use "3. temp/p2005_mech.dta", clear
gen t = b/se
format b se t %9.4f
di as text ""
di as text "==================== 2005 MECHANISM ===================="
list outcome stat b se t n, noobs
di as text "12g_mech_theft_p2005.do DONE $S_DATE $S_TIME"
log close
