********************************************************************************
* 08_displacement_export_nb2005.do
* Export the displacement-ring INPUT keyed on the STABLE id_parent_2003
* (native-2005 codes under the legacy name), NOT the re-numbered village_code.
* Unlike 08_sutva_export, this KEEPS the always-treated (g_wave==2) cohort so
* that "distance to nearest already-treated village" reflects the 2005 cohort
* too. Never-treated villages get g_wave==0.
* Input:  4. cleandata/podes_mmi_native_b2005.dta, firstexp_windowed_nb2005.dta,
*         3. temp/village_centroids_p2005.csv (fresh, id_parent_2005)
* Output: 3. temp/displacement_input_nb2005.csv
*         (id_parent_2003, wave_num, g_wave, lat, lon)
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
log using "2. log/08_displacement_export_nb2005.log", replace text

di as text "==== displacement input export (stable key) — $S_DATE $S_TIME ===="

* fresh native-2005 centroids; rename key to legacy name used by the panel
import delimited "3. temp/village_centroids_p2005.csv", clear varnames(1) stringcols(1)
destring lon lat, replace force
rename id_parent_2005 id_parent_2003
tempfile cent
save `cent'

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

merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)   // never-treated

merge m:1 id_parent_2003 using `cent', keep(master match) keepusing(lat lon)
di as text "  centroid merge: matched=" r(N)
count if _merge == 3
count if _merge == 1
drop if _merge == 1   // villages without a centroid cannot be placed
drop _merge
drop if missing(lat) | missing(lon)

di as text ""
di as text "==== g_wave composition (in-sample) ===="
tab g_wave if wave_num == 2

keep id_parent_2003 wave_num g_wave lat lon
order id_parent_2003 wave_num g_wave lat lon
export delimited using "3. temp/displacement_input_nb2005.csv", replace
di as text "  exported rows: " _N
di as text "08_displacement_export_nb2005.do DONE $S_DATE $S_TIME"
log close
