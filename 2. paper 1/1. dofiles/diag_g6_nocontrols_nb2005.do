********************************************************************************
* diag_g6_nocontrols_nb2005.do
* Cohort-G6 check: under the with-controls csdid, all g6 group-time ATTs are
* "(omitted)" (not estimable). Run the windowed csdid WITHOUT controls to obtain
* estimable cohort ATTs incl. G6 for the appendix table note. (Brace-free.)
* Output: 2. log/diag_g6_nocontrols_nb2005.log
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
log using "2. log/diag_g6_nocontrols_nb2005.log", replace text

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
set seed 42
csdid conflict_any, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
csdid_estat simple
csdid_estat group
log close
