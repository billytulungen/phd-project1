********************************************************************************
* 12g2_mech_crime_all_p2005.do
* Complete the crime-composition table on the NATIVE 2005-parent panel with ONE
* consistent specification: csdid (dripw, not-yet-treated), NO controls, for all
* three crime outcomes (theft, robbery, assault). Fixes the chimera flagged by
* the Fable audit (the printed +0.0593 theft was a with-controls run whose
* pre-trend FAILS; the declared no-controls theft is +0.0704 with clean PT).
*
* Input:  3. temp/mech_fresh_p2005.csv, podes_mmi_p2005_b2005.dta,
*         3. temp/firstexp_windowed_p2005.dta
* Output: 3. temp/p2005_crime_all.dta  (+ log)
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
* Akar proyek: hormati variabel lingkungan PROJECT_ROOT bila diset, jika tidak
* pakai jalur penulis. Ditambahkan 2026-08-25 supaya replikator tidak perlu
* menyunting ratusan berkas. CATATAN: Stata membaca env lewat sintaks
* `: environment NAMA`; "$PROJECT_ROOT" adalah makro global Stata, bukan env.
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/12g2_mech_crime_all_p2005.log", replace text

di as text "==== 2005 crime composition (no controls, all outcomes) — $S_DATE $S_TIME ===="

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
merge m:1 id_parent_2005 year_podes using `mech', keep(master match) nogenerate

tempname pf
postfile `pf' str16 outcome str10 stat double b se n base using "3. temp/p2005_crime_all.dta", replace

foreach y in crime_theft crime_robbery crime_assault {
    di as text ""
    di as text "==== csdid `y' (dripw, notyet, NO controls) ===="
    qui summ `y'
    local base = r(mean)
    set seed 42
    capture noisily csdid `y', ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
    if !_rc {
        qui csdid_estat simple
        mat T = r(table)
        post `pf' ("`y'") ("CS_ATT") (T[1,1]) (T[2,1]) (e(N)) (`base')
        di as text "  `y' CS ATT: b=" %8.4f T[1,1] " se=" %7.4f T[2,1] " t=" %6.2f T[1,1]/T[2,1] " N=" e(N) " base=" %6.4f `base'
        qui csdid_estat event
        mat E = r(table)
        local cn : colnames E
        local j = 1
        foreach c of local cn {
            if "`c'" == "Pre_avg" {
                post `pf' ("`y'") ("CS_Preavg") (E[1,`j']) (E[2,`j']) (e(N)) (`base')
                di as text "  `y' CS Pre_avg: b=" %8.4f E[1,`j'] " se=" %7.4f E[2,`j'] " p=" %6.3f 2*normal(-abs(E[1,`j']/E[2,`j']))
            }
            local ++j
        }
    }
    else di as error "  csdid `y' FAILED rc=`_rc'"
}

postclose `pf'
use "3. temp/p2005_crime_all.dta", clear
gen t = b/se
format b se t base %9.4f
di as text ""
di as text "==================== 2005 CRIME COMPOSITION (no controls) ===================="
list outcome stat b se t n base, noobs
di as text "12g2_mech_crime_all_p2005.do DONE $S_DATE $S_TIME"
log close
