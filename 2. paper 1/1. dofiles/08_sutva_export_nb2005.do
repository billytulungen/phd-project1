********************************************************************************
* 08_sutva_export_nb2005.do
* Step 1 of SUTVA/spatial-spillover test: export the treatment panel + centroids
* for Python KD-tree construction of (a) neighbours' treatment share (spatial lag)
* and (b) donut flags (never-treated villages with a treated neighbour).
* Absorbing windowed first exposure (nb2005).
* Output: 3. temp/sutva_input_nb2005.csv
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
log using "2. log/08_sutva_export_nb2005.log", replace text

di as text "==== SUTVA export - absorbing first exposure (windowed) ===="
di as text " Date: $S_DATE $S_TIME"

* [2026-08-03 FIX] Same defect as 08_conley_fwl_export_nb2005.do: the panel's
* `id_parent_2003` is a LEGACY NAME for the native 2005 boundary (renamed by
* M1_dropin), so 2003-keyed centroids merged onto it compared two different
* universes and dropped ~16% of rows without warning. Use the p2005 centroids and
* rename the key to the legacy name the merge below expects.
import delimited "3. temp/village_centroids_p2005.csv", clear varnames(1) stringcols(1)
rename id_parent_2005 id_parent_2003
destring lon lat, replace force
tempfile cent
save `cent'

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
merge m:1 id_parent_2003 using `cent', keep(master match) nogenerate
drop if missing(lat) | missing(lon)

di as text "  N exported: " _N
keep village_code wave_num D_treat g_wave lat lon
order village_code wave_num D_treat g_wave lat lon
export delimited using "3. temp/sutva_input_nb2005.csv", replace
di as text "  Saved: 3. temp/sutva_input_nb2005.csv"
di as text "==== DONE $S_DATE $S_TIME ===="
log close
