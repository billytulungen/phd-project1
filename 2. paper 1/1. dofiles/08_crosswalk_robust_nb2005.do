********************************************************************************
* 08_crosswalk_robust_nb2005.do
* CROSSWALK / BOUNDARY-HARMONIZATION robustness (boundary appendix):
*  (1) NEVER-SPLIT sample: drop the 10,234 parents (of 71,767) that ever map
*      from >1 raw village in any wave (pemekaran-affected), so no collapse
*      rule can drive the estimate.
*  (2) NO-FALLBACK sample: drop parents whose crosswalk ever used the
*      chain_bps_fallback method (120 parents).
* TWFE + csdid on each restricted sample, both flags from
* 3. temp/crosswalk_flags_nb2005.csv.
* (Brace-free.) Output: 2. log/08_crosswalk_robust_nb2005.log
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
log using "2. log/08_crosswalk_robust_nb2005.log", replace text

di as text "==== Crosswalk robustness: never-split & no-fallback samples ===="
di as text " Date: $S_DATE $S_TIME"

import delimited "3. temp/crosswalk_flags_nb2005.csv", clear stringcols(1)
tempfile flags
save `flags'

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
merge m:1 id_parent_2003 using `flags', keep(master match) nogenerate

di as text " "
di as text "==== Sample composition ===="
count
di as text "  full cells: " r(N)
count if ever_split == 1
di as text "  cells in ever-split parents: " r(N)
count if any_fallback == 1
di as text "  cells in fallback parents: " r(N)

di as text " "
di as text "==== Benchmark (full sample) ===="
reghdfe conflict_any D_treat, absorb(village_code wave_num) vce(cluster village_code)
di as text "  RESULT full TWFE: b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat] "  N=" e(N)

di as text " "
di as text "==== (1) NEVER-SPLIT sample ===="
reghdfe conflict_any D_treat if ever_split == 0, absorb(village_code wave_num) vce(cluster village_code)
di as text "  RESULT neversplit TWFE: b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat] "  N=" e(N)
preserve
keep if ever_split == 0
csdid conflict_any, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
csdid_estat simple
di as text "  RESULT neversplit csdid ATT: b=" %8.4f el(r(table),1,1) "  SE=" %7.4f el(r(table),2,1) "  p=" %6.4f el(r(table),4,1)
csdid_estat event
matrix EV = r(table)
di as text "  neversplit Pre_avg b=" %8.4f EV[1,1] " p=" %6.4f EV[4,1]
restore

di as text " "
di as text "==== (2) NO-FALLBACK sample ===="
reghdfe conflict_any D_treat if any_fallback == 0, absorb(village_code wave_num) vce(cluster village_code)
di as text "  RESULT nofallback TWFE: b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat] "  N=" e(N)

di as text " "
di as text "==== DONE ===="
log close
