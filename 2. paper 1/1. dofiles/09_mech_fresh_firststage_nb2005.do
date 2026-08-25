********************************************************************************
* 09_mech_fresh_firststage_nb2005.do
* First-stage tests on the FRESH raw-PODES mechanism panel (09_build_mech_fresh.py
* -> 3. temp/mech_fresh_nb2005.csv). Absorbing windowed first exposure, NO controls.
* Channels & sign hypotheses:
*   gotong_any / gotong_high  UP   collective action after disaster
*   siskam_build, n_linmas    UP   community security effort / monitoring
*   n_worship (ln)            DOWN if venues destroyed (contact) / UP if rebuilt
*   n_tki (ihs)               UP   labor out-migration
*   crime_theft               DOWN if general order improves; ~0 if channel is
*                                  communal-specific  <- DISCRIMINATOR vs conflict
*   agri_income               shift in economic structure
* (Brace-free.) Output: 2. log/09_mech_fresh_firststage_nb2005.log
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
log using "2. log/09_mech_fresh_firststage_nb2005.log", replace text

di as text "==== FRESH mechanism first-stage (raw PODES), windowed exposure ===="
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

merge m:1 id_parent_2003 year_podes using `mech', keep(master match) nogenerate
di as text "  N analysis: " _N
gen double ihs_tki    = asinh(n_tki)
gen double ln_worship = ln(1 + n_worship)
gen double ihs_linmas = asinh(n_linmas)

* ================= TWFE first-stage battery =================
di as text " "
di as text "==== TWFE (village+wave FE, cluster village) ===="
reghdfe gotong_any D_treat, absorb(village_code wave_num) vce(cluster village_code)
di as text "  gotong_any:   b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat] "  N=" e(N)
reghdfe gotong_high D_treat, absorb(village_code wave_num) vce(cluster village_code)
di as text "  gotong_high:  b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat] "  N=" e(N)
reghdfe siskam_build D_treat, absorb(village_code wave_num) vce(cluster village_code)
di as text "  siskam_build: b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat] "  N=" e(N)
reghdfe ihs_linmas D_treat, absorb(village_code wave_num) vce(cluster village_code)
di as text "  ihs_linmas:   b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat] "  N=" e(N)
reghdfe ln_worship D_treat, absorb(village_code wave_num) vce(cluster village_code)
di as text "  ln_worship:   b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat] "  N=" e(N)
reghdfe ihs_tki D_treat, absorb(village_code wave_num) vce(cluster village_code)
di as text "  ihs_tki:      b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat] "  N=" e(N)
reghdfe crime_theft D_treat, absorb(village_code wave_num) vce(cluster village_code)
di as text "  crime_theft:  b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat] "  N=" e(N)
reghdfe agri_income D_treat, absorb(village_code wave_num) vce(cluster village_code)
di as text "  agri_income:  b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat] "  N=" e(N)

* ================= csdid (heterogeneity-robust + pre-trends) =================
di as text " "
di as text "==== csdid gotong_any ===="
set seed 42
capture noisily csdid gotong_any, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
capture noisily csdid_estat simple
capture noisily csdid_estat event

di as text " "
di as text "==== csdid siskam_build ===="
set seed 42
capture noisily csdid siskam_build, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
capture noisily csdid_estat simple
capture noisily csdid_estat event

di as text " "
di as text "==== csdid ihs_tki ===="
set seed 42
capture noisily csdid ihs_tki, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
capture noisily csdid_estat simple
capture noisily csdid_estat event

di as text " "
di as text "==== csdid crime_theft (discriminator) ===="
set seed 42
capture noisily csdid crime_theft, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
capture noisily csdid_estat simple
capture noisily csdid_estat event

di as text " "
di as text "==== csdid ln_worship ===="
set seed 42
capture noisily csdid ln_worship, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
capture noisily csdid_estat simple
capture noisily csdid_estat event

di as text " "
di as text "==== DONE $S_DATE $S_TIME ===="
log close
