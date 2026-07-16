********************************************************************************
* 08_loco_loeo_nb2005.do
* LEAVE-ONE-COHORT-OUT (drop each cohort G3..G8) and LEAVE-ONE-EVENT-OUT
* (drop villages whose FIRST exposure comes from one major earthquake) for
* the Q1 cohort-dependence concern. csdid, dripw, notyet, NO CONTROLS so all
* six cohorts are estimable (mirrors the no-controls benchmark, simple ATT
* -0.019***). Event attribution from gis/08_build_firstexp_loeo_lowint.py.
* (Brace-free.) Output: 2. log/08_loco_loeo_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/08_loco_loeo_nb2005.log", replace text

di as text "==== LOCO + LOEO battery (no controls, all cohorts) ===="
di as text " Date: $S_DATE $S_TIME"

import delimited "3. temp/firstexp_loeo_nb2005.csv", clear stringcols(1)
rename g_wave6 g_wave_chk
tempfile loeo
save `loeo'

use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
merge m:1 id_parent_2003 using `loeo', keep(master match) nogenerate
replace event_group = "never" if missing(event_group)

* cross-check python attribution vs existing g_wave build
quietly count if g_wave > 0 & !missing(g_wave_chk) & g_wave != g_wave_chk
di as text "  CHECK g_wave mismatch (python vs dta): " r(N)

gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024
drop if g_wave == 2
tempfile base
save `base'

* ================= baseline (full sample, no controls) =================
di as text " "
di as text "==== RUN baseline_full ===="
set seed 42
csdid conflict_any, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
csdid_estat simple
mat RS = r(table)
di as text "  RESULT baseline_full: ATT=" %8.4f el(RS,1,1) " SE=" %7.4f el(RS,2,1) " p=" %6.4f el(RS,4,1) " N=" e(N)

* ================= LOCO: drop each cohort =================
use `base', clear
drop if g_wave == 3
di as text "==== RUN loco_G3 ===="
set seed 42
csdid conflict_any, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
csdid_estat simple
mat RS = r(table)
di as text "  RESULT loco_G3: ATT=" %8.4f el(RS,1,1) " SE=" %7.4f el(RS,2,1) " p=" %6.4f el(RS,4,1) " N=" e(N)

use `base', clear
drop if g_wave == 4
di as text "==== RUN loco_G4_padangcohort ===="
set seed 42
csdid conflict_any, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
csdid_estat simple
mat RS = r(table)
di as text "  RESULT loco_G4: ATT=" %8.4f el(RS,1,1) " SE=" %7.4f el(RS,2,1) " p=" %6.4f el(RS,4,1) " N=" e(N)

use `base', clear
drop if g_wave == 5
di as text "==== RUN loco_G5 ===="
set seed 42
csdid conflict_any, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
csdid_estat simple
mat RS = r(table)
di as text "  RESULT loco_G5: ATT=" %8.4f el(RS,1,1) " SE=" %7.4f el(RS,2,1) " p=" %6.4f el(RS,4,1) " N=" e(N)

use `base', clear
drop if g_wave == 6
di as text "==== RUN loco_G6_positivecohort ===="
set seed 42
csdid conflict_any, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
csdid_estat simple
mat RS = r(table)
di as text "  RESULT loco_G6: ATT=" %8.4f el(RS,1,1) " SE=" %7.4f el(RS,2,1) " p=" %6.4f el(RS,4,1) " N=" e(N)

use `base', clear
drop if g_wave == 7
di as text "==== RUN loco_G7 ===="
set seed 42
csdid conflict_any, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
csdid_estat simple
mat RS = r(table)
di as text "  RESULT loco_G7: ATT=" %8.4f el(RS,1,1) " SE=" %7.4f el(RS,2,1) " p=" %6.4f el(RS,4,1) " N=" e(N)

use `base', clear
drop if g_wave == 8
di as text "==== RUN loco_G8 ===="
set seed 42
csdid conflict_any, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
csdid_estat simple
mat RS = r(table)
di as text "  RESULT loco_G8: ATT=" %8.4f el(RS,1,1) " SE=" %7.4f el(RS,2,1) " p=" %6.4f el(RS,4,1) " N=" e(N)

* ================= LOEO: drop villages first-exposed by each major event ====
use `base', clear
drop if event_group == "yogya2006"
di as text "==== RUN loeo_yogya2006 ===="
set seed 42
csdid conflict_any, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
csdid_estat simple
mat RS = r(table)
di as text "  RESULT loeo_yogya2006: ATT=" %8.4f el(RS,1,1) " SE=" %7.4f el(RS,2,1) " p=" %6.4f el(RS,4,1) " N=" e(N)

use `base', clear
drop if event_group == "padang2009"
di as text "==== RUN loeo_padang2009 ===="
set seed 42
csdid conflict_any, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
csdid_estat simple
mat RS = r(table)
di as text "  RESULT loeo_padang2009: ATT=" %8.4f el(RS,1,1) " SE=" %7.4f el(RS,2,1) " p=" %6.4f el(RS,4,1) " N=" e(N)

use `base', clear
drop if event_group == "lombok2018"
di as text "==== RUN loeo_lombok2018 ===="
set seed 42
csdid conflict_any, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
csdid_estat simple
mat RS = r(table)
di as text "  RESULT loeo_lombok2018: ATT=" %8.4f el(RS,1,1) " SE=" %7.4f el(RS,2,1) " p=" %6.4f el(RS,4,1) " N=" e(N)

use `base', clear
drop if event_group == "palu2018"
di as text "==== RUN loeo_palu2018 ===="
set seed 42
csdid conflict_any, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
csdid_estat simple
mat RS = r(table)
di as text "  RESULT loeo_palu2018: ATT=" %8.4f el(RS,1,1) " SE=" %7.4f el(RS,2,1) " p=" %6.4f el(RS,4,1) " N=" e(N)

use `base', clear
drop if event_group == "cianjur2022"
di as text "==== RUN loeo_cianjur2022 ===="
set seed 42
csdid conflict_any, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
csdid_estat simple
mat RS = r(table)
di as text "  RESULT loeo_cianjur2022: ATT=" %8.4f el(RS,1,1) " SE=" %7.4f el(RS,2,1) " p=" %6.4f el(RS,4,1) " N=" e(N)

di as text " "
di as text "==== DONE $S_DATE $S_TIME ===="
log close
