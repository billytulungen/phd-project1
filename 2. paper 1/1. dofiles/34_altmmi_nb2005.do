********************************************************************************
* 08_altmmi_nb2005.do
* ALTERNATIVE MMI EXPOSURE CONSTRUCTIONS (referee item: exposure validation).
* Re-estimates the absorbing windowed first-exposure design with cohorts
* built from four raster-to-village aggregation rules (zonal re-run in
* gis/08_build_altmmi_zonal.py):
*   mean  = area-weighted pixel mean (reproduces main construction)
*   max   = pixel max within boundary
*   med   = pixel median within boundary
*   cent  = raster value at village representative point
* Plus: drop the largest 5% of villages by polygon area (mean MMI in large
* polygons is noisiest). TWFE + csdid ATT + Pre_avg per construction.
* (Brace-free.) Output: 2. log/08_altmmi_nb2005.log
********************************************************************************
* DIPULIHKAN 2026-08-24: intermediate dibangun ulang dari raster (drive BILLY
* kini ter-mount); long2 ditambahkan agar sebanding dgn spesifikasi CS utama.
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
log using "2. log/34_altmmi_nb2005.log", replace text

di as text "==== Alternative MMI constructions ===="
di as text " Date: $S_DATE $S_TIME"

import delimited "3. temp/firstexp_altmmi_nb2005.csv", clear stringcols(1)
tempfile alt
save `alt'
import delimited "3. temp/village_area_2003.csv", clear stringcols(1)
tempfile area
save `area'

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
merge m:1 id_parent_2003 using `alt', keep(master match) nogenerate
merge m:1 id_parent_2003 using `area', keep(master match) nogenerate
replace g_wave_mean = 0 if missing(g_wave_mean)
replace g_wave_max  = 0 if missing(g_wave_max)
replace g_wave_med  = 0 if missing(g_wave_med)
replace g_wave_cent = 0 if missing(g_wave_cent)

* sanity: mean-based rebuild should match production cohorts
count if g_wave != g_wave_mean & g_wave > 2 & g_wave_mean > 2
di as text "  SANITY estimable-cohort mismatch (prod vs rebuilt mean): " r(N)
tab g_wave g_wave_mean if g_wave > 0 | g_wave_mean > 0, missing

* ============ (1) mean rebuild ============
di as text " "
di as text "==== construction: MEAN (rebuild) ===="
preserve
drop if g_wave_mean == 2
gen byte D_treat = (wave_num >= g_wave_mean & g_wave_mean > 0)
reghdfe conflict_any D_treat, absorb(village_code wave_num) vce(cluster village_code)
di as text "  RESULT mean TWFE: b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat] "  N=" e(N)
csdid conflict_any, ivar(village_code) time(wave_num) gvar(g_wave_mean) method(dripw) notyet long2
csdid_estat simple
di as text "  RESULT mean csdid ATT: b=" %8.4f el(r(table),1,1) "  SE=" %7.4f el(r(table),2,1) "  p=" %6.4f el(r(table),4,1)
csdid_estat event
matrix EV = r(table)
di as text "  mean Pre_avg b=" %8.4f EV[1,1] " p=" %6.4f EV[4,1]
restore

* ============ (2) max ============
di as text " "
di as text "==== construction: MAX ===="
preserve
drop if g_wave_max == 2
gen byte D_treat = (wave_num >= g_wave_max & g_wave_max > 0)
reghdfe conflict_any D_treat, absorb(village_code wave_num) vce(cluster village_code)
di as text "  RESULT max TWFE: b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat] "  N=" e(N)
csdid conflict_any, ivar(village_code) time(wave_num) gvar(g_wave_max) method(dripw) notyet long2
csdid_estat simple
di as text "  RESULT max csdid ATT: b=" %8.4f el(r(table),1,1) "  SE=" %7.4f el(r(table),2,1) "  p=" %6.4f el(r(table),4,1)
csdid_estat event
matrix EV = r(table)
di as text "  max Pre_avg b=" %8.4f EV[1,1] " p=" %6.4f EV[4,1]
restore

* ============ (3) median ============
di as text " "
di as text "==== construction: MEDIAN ===="
preserve
drop if g_wave_med == 2
gen byte D_treat = (wave_num >= g_wave_med & g_wave_med > 0)
reghdfe conflict_any D_treat, absorb(village_code wave_num) vce(cluster village_code)
di as text "  RESULT med TWFE: b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat] "  N=" e(N)
csdid conflict_any, ivar(village_code) time(wave_num) gvar(g_wave_med) method(dripw) notyet long2
csdid_estat simple
di as text "  RESULT med csdid ATT: b=" %8.4f el(r(table),1,1) "  SE=" %7.4f el(r(table),2,1) "  p=" %6.4f el(r(table),4,1)
csdid_estat event
matrix EV = r(table)
di as text "  med Pre_avg b=" %8.4f EV[1,1] " p=" %6.4f EV[4,1]
restore

* ============ (4) centroid ============
di as text " "
di as text "==== construction: CENTROID ===="
preserve
drop if g_wave_cent == 2
gen byte D_treat = (wave_num >= g_wave_cent & g_wave_cent > 0)
reghdfe conflict_any D_treat, absorb(village_code wave_num) vce(cluster village_code)
di as text "  RESULT cent TWFE: b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat] "  N=" e(N)
csdid conflict_any, ivar(village_code) time(wave_num) gvar(g_wave_cent) method(dripw) notyet long2
csdid_estat simple
di as text "  RESULT cent csdid ATT: b=" %8.4f el(r(table),1,1) "  SE=" %7.4f el(r(table),2,1) "  p=" %6.4f el(r(table),4,1)
csdid_estat event
matrix EV = r(table)
di as text "  cent Pre_avg b=" %8.4f EV[1,1] " p=" %6.4f EV[4,1]
restore

* ============ (5) drop largest 5% villages (main cohorts) ============
di as text " "
di as text "==== drop largest 5% villages by area (main mean construction) ===="
quietly summarize area_km2 if wave_num == 6, detail
local p95 = r(p95)
di as text "  area p95 (km2): " %8.1f `p95'
preserve
drop if g_wave == 2
drop if area_km2 > `p95' & !missing(area_km2)
gen byte D_treat = (wave_num >= g_wave & g_wave > 0)
reghdfe conflict_any D_treat, absorb(village_code wave_num) vce(cluster village_code)
di as text "  RESULT droplarge TWFE: b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat] "  N=" e(N)
csdid conflict_any, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet long2
csdid_estat simple
di as text "  RESULT droplarge csdid ATT: b=" %8.4f el(r(table),1,1) "  SE=" %7.4f el(r(table),2,1) "  p=" %6.4f el(r(table),4,1)
csdid_estat event
matrix EV = r(table)
di as text "  droplarge Pre_avg b=" %8.4f EV[1,1] " p=" %6.4f EV[4,1]
restore

di as text " "
di as text "==== DONE ===="
log close
