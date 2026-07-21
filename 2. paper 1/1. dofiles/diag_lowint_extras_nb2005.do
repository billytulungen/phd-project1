********************************************************************************
* diag_lowint_extras_nb2005.do
* ITEM #17 (cont.): verify the two remaining stale numbers in the low-intensity
* placebo passage (appendix subsec, main.tex L3090-3101):
*   (3) no-controls MMI>=VII effect  (paper claims -0.030)
*   (4) low-intensity placebo pre-trend joint test (paper claims p=0.12)
* No covariates, absorbing first exposure, to stay on the paper's "common
* no-controls basis." (Brace-free.) Output: 2. log/diag_lowint_extras_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/diag_lowint_extras_nb2005.log", replace text

di as text "==== ITEM #17 extras: MMI>=VII no-ctrl + low-int pre-trend ===="
di as text " Date: $S_DATE $S_TIME"

* ================= (3) MMI>=VII no controls =================
import delimited "3. temp/firstexp_thresholds_nb2005.csv", clear stringcols(1)
keep id_parent_2003 g_wave7
tempfile thr7
save `thr7'

use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
merge m:1 id_parent_2003 using `thr7', keep(master match) nogenerate
replace g_wave7 = 0 if missing(g_wave7)
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024
drop if g_wave7 == 2
gen byte D7 = (wave_num >= g_wave7 & g_wave7 > 0)

di as text " "
di as text "==== (3a) MMI>=VII no-ctrl TWFE ===="
reghdfe conflict_any D7, absorb(village_code wave_num) vce(cluster village_code)
di as text "  RESULT VII TWFE: b=" %8.4f _b[D7] " SE=" %7.4f _se[D7] " p=" %6.4f 2*ttail(e(df_r),abs(_b[D7]/_se[D7])) " N=" %12.0fc e(N)

di as text " "
di as text "==== (3b) MMI>=VII no-ctrl CS(2021) ===="
set seed 42
csdid conflict_any, ivar(village_code) time(wave_num) gvar(g_wave7) method(dripw) notyet
csdid_estat simple
mat R7 = r(table)
di as text "  RESULT VII CS: b=" %8.4f el(R7,1,1) " SE=" %7.4f el(R7,2,1) " p=" %6.4f el(R7,4,1) " N=" %12.0fc e(N)

* ================= (4) low-intensity pre-trend =================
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

di as text " "
di as text "==== (4) low-int pre-trend (csdid event + joint pre test) ===="
set seed 42
csdid conflict_any, ivar(village_code) time(wave_num) gvar(g_wave_low) method(dripw) notyet
estat pretrend
di as text "  PRETREND lowint: chi2=" %8.3f r(pretrend) " df=" r(pretrend_df) " p=" %6.4f r(pretrend_p)

di as text " "
di as text "==== DONE $S_DATE $S_TIME ===="
log close
