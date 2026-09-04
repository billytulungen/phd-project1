version 19
clear all
set more off
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
capture log close
log using "2. log/AUDIT_04b_export_evertreated.log", replace text
* PENTING (diperbaiki 2026-09-05). Versi sebelumnya memakai max(L_D_mmi6), yaitu
* bendera paparan lag KALENDER satu tahun. Perlakuan desain ini adalah paparan
* pertama BERJENDELA (g_wave dari firstexp_windowed). Kedua bendera itu jauh
* berbeda: 3.892 desa versus 13.063. Menyaring dengan bendera kalender membuat
* desa yang sudah terpapar menurut desain lolos sebagai "belum pernah terpapar".
use "4. cleandata/analysis_panel_nb2005.dta", clear
keep if in_sample == 1
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
bysort id_parent_2005: egen byte ever6_cal = max(L_D_mmi6)
bysort id_parent_2005: egen byte gw = max(g_wave)
gen byte ever6 = (gw > 0)
keep id_parent_2005 ever6 ever6_cal gw
duplicates drop
qui count if ever6 == 1
di as text "  AUDIT ever_exposed_windowed = " r(N)
qui count if ever6_cal == 1
di as text "  AUDIT ever_treated_calendar = " r(N)
qui count if gw == 2
di as text "  AUDIT always_treated = " r(N)
qui count
di as text "  AUDIT insample = " r(N)
export delimited id_parent_2005 ever6 gw using "3. temp/evertreated_p2005.csv", replace
log close
