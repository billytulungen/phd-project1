********************************************************************************
* 09_mech_crime_split_nb2005.do
* Collective-vs-individual violence discrimination, extension: assault
* (penganiayaan) and robbery (perampokan/pencurian dgn kekerasan) — INDIVIDUAL
* violence outcomes. If these RISE (like theft) while communal MASS fighting
* falls, the operative channel is disruption of COLLECTIVE-violence capacity,
* not reduced grievance or improved order.
* Waves: all seven (2005--2024); see auxiliary/crimewaves.do. Windowed absorbing first exposure.
* (Brace-free.) Output: 2. log/09_mech_crime_split_nb2005.log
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
log using "2. log/09_mech_crime_split_nb2005.log", replace text

di as text "==== Crime split: assault & robbery (individual violence) ===="
di as text " Date: $S_DATE $S_TIME"

import delimited "3. temp/mech_fresh_nb2005.csv", clear stringcols(1)
tempfile mech
save `mech'

use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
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
drop if g_wave == 2
gen byte D_treat = (wave_num >= g_wave & g_wave > 0)
merge m:1 id_parent_2003 year_podes using `mech', ///
    keepusing(crime_assault crime_robbery crime_theft) keep(master match) nogenerate

quietly summarize crime_assault
di as text "  base assault = " %6.4f r(mean)
quietly summarize crime_robbery
di as text "  base robbery = " %6.4f r(mean)

di as text " "
di as text "==== TWFE ===="
reghdfe crime_assault D_treat, absorb(village_code wave_num) vce(cluster village_code)
di as text "  crime_assault: b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat] "  N=" e(N)
reghdfe crime_robbery D_treat, absorb(village_code wave_num) vce(cluster village_code)
di as text "  crime_robbery: b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat] "  N=" e(N)

di as text " "
di as text "==== csdid crime_assault ===="
set seed 42
capture noisily csdid crime_assault, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
capture noisily csdid_estat simple
capture noisily csdid_estat event

di as text " "
di as text "==== csdid crime_robbery ===="
set seed 42
capture noisily csdid crime_robbery, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
capture noisily csdid_estat simple
capture noisily csdid_estat event

di as text " "
di as text "==== DONE $S_DATE $S_TIME ===="
di as text " Compare: theft +0.061*** (Pre p=.995); communal conflict -0.029***"
log close
