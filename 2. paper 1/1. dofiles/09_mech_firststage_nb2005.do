********************************************************************************
* 09_mech_firststage_nb2005.do
* First-stage mechanism test (PODES channels): does the earthquake move the
* mediator in the conflict-reducing direction? Same design as main (absorbing
* windowed first exposure, D_treat) but MECHANISM VARIABLE as outcome.
* NO controls (ctrl_base contains lagged versions of these infrastructure vars).
* Sign logic:
*   contact-disruption: mech_contact_opportunity DOWN, mech_no_* (lost infra) UP
*   coordination:       mech_social_order_proxy / state_capacity / police UP
* (Brace-free.) Output: 2. log/09_mech_firststage_nb2005.log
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
log using "2. log/09_mech_firststage_nb2005.log", replace text

di as text "==== First-stage mechanism test (PODES, windowed first exposure) ===="
di as text " Date: $S_DATE $S_TIME"

* treatment + sample (identical to main analyses)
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

* attach mechanism variables
merge 1:1 village_code year_podes using "4. cleandata/mechanism_podes_nb2005.dta", ///
    keepusing(mech_contact_opportunity mech_social_order_proxy mech_state_capacity ///
              mech_no_internet mech_no_mobile_signal mech_no_asphalt_road ///
              mech_has_police mech_has_puskesmas) keep(master match) nogenerate

di as text "  N analysis: " _N

* ================= CONTACT-DISRUPTION channel =================
di as text " "
di as text "==== Contact-disruption channel ===="
di as text "  (expect: contact_opportunity DOWN; no_internet/no_mobile/no_asphalt UP = infra lost)"
reghdfe mech_contact_opportunity D_treat, absorb(village_code wave_num) vce(cluster village_code)
di as text "  contact_opportunity: b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat]
reghdfe mech_no_internet D_treat, absorb(village_code wave_num) vce(cluster village_code)
di as text "  no_internet:         b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat]
reghdfe mech_no_mobile_signal D_treat, absorb(village_code wave_num) vce(cluster village_code)
di as text "  no_mobile_signal:    b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat]
reghdfe mech_no_asphalt_road D_treat, absorb(village_code wave_num) vce(cluster village_code)
di as text "  no_asphalt_road:     b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat]

* ================= COORDINATION / SOCIAL-ORDER channel =================
di as text " "
di as text "==== Coordination / social-order channel ===="
di as text "  (expect: social_order/state_capacity/police/puskesmas UP)"
reghdfe mech_social_order_proxy D_treat, absorb(village_code wave_num) vce(cluster village_code)
di as text "  social_order_proxy:  b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat]
reghdfe mech_state_capacity D_treat, absorb(village_code wave_num) vce(cluster village_code)
di as text "  state_capacity:      b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat]
reghdfe mech_has_police D_treat, absorb(village_code wave_num) vce(cluster village_code)
di as text "  has_police:          b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat]
reghdfe mech_has_puskesmas D_treat, absorb(village_code wave_num) vce(cluster village_code)
di as text "  has_puskesmas:       b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat]

* ================= csdid + pre-trends for the two channel indices =================
di as text " "
di as text "==== csdid: contact_opportunity (pre-trend check) ===="
set seed 42
capture noisily csdid mech_contact_opportunity, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
capture noisily csdid_estat simple
capture noisily csdid_estat event

di as text " "
di as text "==== csdid: social_order_proxy (pre-trend check) ===="
set seed 42
capture noisily csdid mech_social_order_proxy, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
capture noisily csdid_estat simple
capture noisily csdid_estat event

di as text " "
di as text "==== DONE $S_DATE $S_TIME ===="
log close
