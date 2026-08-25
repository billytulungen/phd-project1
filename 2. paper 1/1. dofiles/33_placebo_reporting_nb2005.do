********************************************************************************
* 08_placebo_reporting_nb2005.do
* REPORTING-ARTIFACT FALSIFICATION: neutral village-administration placebo
* outcomes (village-head age, village-head female) from the SAME PODES form,
* filed by the SAME reporter (kades), with no plausible earthquake channel.
* If the negative conflict effect were a post-quake reporting artifact, these
* items should also shift. Waves: 2005,2008,2014,2018,2021,2024 (2011 excluded,
* apparatus-block coding unverifiable). Builder: gis/08_build_placebo_admin.py.
* Design: windowed absorbing first exposure (standard). TWFE + csdid pre-trends.
* Also re-runs conflict_any TWFE on the identical 6-wave subsample so the
* placebo table can show effect-vs-null on the same sample.
* (Brace-free.) Output: 2. log/08_placebo_reporting_nb2005.log
********************************************************************************
* DIPULIHKAN 2026-08-24: opsi long2 ditambahkan agar konvensi pre-trend sama
* dengan spesifikasi CS utama. Tabel tab:placebo_admin di main.tex terjangkar
* pada vintage Juli dan angkanya berbeda.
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
log using "2. log/33_placebo_reporting_nb2005.log", replace text

di as text "==== Reporting-artifact placebo: kades age & female ===="
di as text " Date: $S_DATE $S_TIME"

import delimited "3. temp/placebo_admin_nb2005.csv", clear stringcols(1)
tempfile plac
save `plac'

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

merge m:1 id_parent_2003 year_podes using `plac', keep(master match) nogenerate

di as text " "
di as text "==== Placebo availability by wave ===="
tabstat kades_age kades_female, by(year_podes) stat(n mean) format(%9.4f)

di as text " "
di as text "==== Baseline means (D_treat==0 cells, ever-treated villages) ===="
summarize kades_age if D_treat == 0 & g_wave > 0
di as text "  base kades_age:    " %8.3f r(mean) "  Nbase=" r(N)
summarize kades_female if D_treat == 0 & g_wave > 0
di as text "  base kades_female: " %8.4f r(mean) "  Nbase=" r(N)

* ================= TWFE (village+wave FE, cluster village) =================
di as text " "
di as text "==== TWFE ===="
reghdfe kades_age D_treat, absorb(village_code wave_num) vce(cluster village_code)
di as text "  RESULT kades_age:    b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat] "  N=" e(N)
reghdfe kades_female D_treat, absorb(village_code wave_num) vce(cluster village_code)
di as text "  RESULT kades_female: b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat] "  N=" e(N)

* conflict on the IDENTICAL subsample (waves with placebo data, non-missing placebo)
reghdfe conflict_any D_treat if !missing(kades_female), absorb(village_code wave_num) vce(cluster village_code)
di as text "  RESULT conflict_any (same subsample): b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat] "  N=" e(N)

* ================= csdid: ATT + pre-trend per placebo =================
di as text " "
di as text "==== csdid kades_female (notyet, no controls) ===="
csdid kades_female, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet long2
csdid_estat simple
di as text "  RESULT csdid ATT kades_female: b=" %8.4f el(r(table),1,1) "  SE=" %7.4f el(r(table),2,1) "  p=" %6.4f el(r(table),4,1)
csdid_estat pretrend
di as text "  RESULT pretrend chi2 p (kades_female): " %6.4f r(pchi2)
csdid_estat event
matrix EV = r(table)
di as text "  Pre_avg  b=" %8.4f EV[1,1] "  p=" %6.4f EV[4,1]
di as text "  Post_avg b=" %8.4f EV[1,2] "  p=" %6.4f EV[4,2]

di as text " "
di as text "==== csdid kades_age (notyet, no controls) ===="
csdid kades_age, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet long2
csdid_estat simple
di as text "  RESULT csdid ATT kades_age: b=" %8.4f el(r(table),1,1) "  SE=" %7.4f el(r(table),2,1) "  p=" %6.4f el(r(table),4,1)
csdid_estat pretrend
di as text "  RESULT pretrend chi2 p (kades_age): " %6.4f r(pchi2)
csdid_estat event
matrix EV2 = r(table)
di as text "  Pre_avg  b=" %8.4f EV2[1,1] "  p=" %6.4f EV2[4,1]
di as text "  Post_avg b=" %8.4f EV2[1,2] "  p=" %6.4f EV2[4,2]

di as text " "
di as text "==== DONE ===="
log close
