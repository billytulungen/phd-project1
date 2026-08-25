********************************************************************************
* diag_lowint_nocontrols_nb2005.do
* ITEM #17 reconciliation: reproduce, on a COMMON NO-CONTROLS TWFE basis, both
*   (1) the MMI>=VI absorbing effect  (benchmark the paper cites as -0.019)
*   (2) the low-intensity MMI[3,5) placebo (the paper cites -0.0115, p<0.001)
* Both use absorbing first-exposure D, absorb(village_code wave_num),
* vce(cluster village_code), NO covariates -- the "common no-controls basis"
* the main text (subsec:placebo_ri) claims. Sample constructions are copied
* verbatim from 08_robust_extra_absorbing_nb2005.do (benchmark) and
* 08_placebo_lowint_nb2005.do (placebo).
* (Brace-free.) Output: 2. log/diag_lowint_nocontrols_nb2005.log
********************************************************************************
* DIPULIHKAN 2026-08-24 dari _archive/diagnostics. Versi 21 Jul 2026 mendahului
* perbaikan bad-control 28 Jul dan konvensi long2; angkanya (-0.0113 / -0.0047)
* masih dikutip di main.tex Bagian Gradien Intensitas dan perlu diperbarui.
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
log using "2. log/32_lowint_nocontrols_nb2005.log", replace text

di as text "==== ITEM #17: low-intensity vs MMI>=VI, NO-CONTROLS TWFE ===="
di as text " Date: $S_DATE $S_TIME"

* ================================================================
* (1) BENCHMARK: MMI>=VI absorbing D_treat, NO CONTROLS
*     (sample construction copied from 08_robust_extra_absorbing_nb2005.do)
* ================================================================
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

di as text " "
di as text "==== (1) MMI>=VI, no controls ===="
reghdfe conflict_any D_treat, absorb(village_code wave_num) vce(cluster village_code)
scalar b1 = _b[D_treat]
scalar se1 = _se[D_treat]
scalar p1 = 2*ttail(e(df_r), abs(_b[D_treat]/_se[D_treat]))
scalar n1 = e(N)
di as text "  RESULT MMI>=VI no-ctrl (TWFE): b=" %8.4f b1 " SE=" %7.4f se1 " p=" %6.4f p1 " N=" %12.0fc n1

di as text " "
di as text "==== (1b) MMI>=VI, no controls, CS(2021) ===="
set seed 42
csdid conflict_any, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet long2
csdid_estat simple
mat RS1 = r(table)
scalar cb1 = el(RS1,1,1)
scalar cse1 = el(RS1,2,1)
scalar cp1 = el(RS1,4,1)
di as text "  RESULT MMI>=VI no-ctrl (CS): b=" %8.4f cb1 " SE=" %7.4f cse1 " p=" %6.4f cp1 " N=" %12.0fc e(N)

* ================================================================
* (2) PLACEBO: low-intensity MMI[3,5) absorbing D_low, NO CONTROLS
*     (sample construction copied from 08_placebo_lowint_nb2005.do)
* ================================================================
import delimited "3. temp/firstexp_lowint_nb2005.csv", clear stringcols(1)
tempfile lowint
save `lowint'

import delimited "3. temp/firstexp_thresholds_nb2005.csv", clear stringcols(1)
keep if !missing(g_wave5)
keep id_parent_2003
gen byte ever5 = 1
tempfile ever5f
save `ever5f'

use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
merge m:1 id_parent_2003 using `ever5f', keep(master match) nogenerate
drop if ever5 == 1
merge m:1 id_parent_2003 using `lowint', keep(master match) nogenerate
replace g_wave_low = 0 if missing(g_wave_low)
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024
drop if g_wave_low == 2
gen byte D_low = (wave_num >= g_wave_low & g_wave_low > 0)

di as text " "
di as text "==== (2) low-intensity MMI[3,5), no controls ===="
reghdfe conflict_any D_low, absorb(village_code wave_num) vce(cluster village_code)
scalar b2 = _b[D_low]
scalar se2 = _se[D_low]
scalar p2 = 2*ttail(e(df_r), abs(_b[D_low]/_se[D_low]))
scalar n2 = e(N)
di as text "  RESULT low-int no-ctrl (TWFE): b=" %8.4f b2 " SE=" %7.4f se2 " p=" %6.4f p2 " N=" %12.0fc n2

di as text " "
di as text "==== (2b) low-intensity, no controls, CS(2021) ===="
set seed 42
csdid conflict_any, ivar(village_code) time(wave_num) gvar(g_wave_low) method(dripw) notyet
csdid_estat simple
mat RS2 = r(table)
scalar cb2 = el(RS2,1,1)
scalar cse2 = el(RS2,2,1)
scalar cp2 = el(RS2,4,1)
di as text "  RESULT low-int no-ctrl (CS): b=" %8.4f cb2 " SE=" %7.4f cse2 " p=" %6.4f cp2 " N=" %12.0fc e(N)

di as text " "
di as text "==== SUMMARY (item #17) ===="
di as text "  (1)  MMI>=VI no-ctrl TWFE : b=" %8.4f b1 "  SE=" %7.4f se1 "  p=" %6.4f p1 "  N=" %12.0fc n1
di as text "  (1b) MMI>=VI no-ctrl CS   : b=" %8.4f cb1 "  SE=" %7.4f cse1 "  p=" %6.4f cp1
di as text "  (2)  low-int no-ctrl TWFE : b=" %8.4f b2 "  SE=" %7.4f se2 "  p=" %6.4f p2 "  N=" %12.0fc n2
di as text "  (2b) low-int no-ctrl CS   : b=" %8.4f cb2 "  SE=" %7.4f cse2 "  p=" %6.4f cp2
di as text "==== DONE $S_DATE $S_TIME ===="
log close
