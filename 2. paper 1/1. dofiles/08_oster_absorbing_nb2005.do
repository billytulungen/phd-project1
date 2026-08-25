* [2026-07-28] $ctrl_base diganti kontrol BASELINE (bad-control fix);
* sumber data -> analysis_panel_nb2005.dta. Lihat
* quality_reports/2026-07-28_primary_spec_RESOLUTION.md
********************************************************************************
* 08_oster_absorbing_nb2005.do
* Oster (2019) coefficient-stability test — absorbing window-aligned first
* exposure LPM (nb2005). delta = selection on unobservables (rel. to observables)
* needed to null the effect; delta>1 => robust. Both outcomes. (Brace-free.)
* Output: 2. log/08_oster_absorbing_nb2005.log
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
log using "2. log/08_oster_absorbing_nb2005.log", replace text

di as text "==== Oster (2019) delta - absorbing first exposure (windowed) ===="
di as text " Date: $S_DATE $S_TIME"

* Controls (2026-07-17): pop/n_hh dropped -- absent from raw PODES 2014+ (BPS stopped
* disseminating them), so they were fabricated zeros and are now honestly missing.
* Puskesmas count -> binary pusk_avail: PODES 2008 has no count (r604d_3/e_3 do not
* exist), so L_n_puskesmas alone deletes wave 2011. See session log 2026-07-17.
global ctrl_base "bxw_any_hh_elec_3 bxw_any_hh_elec_4 bxw_any_hh_elec_5 bxw_any_hh_elec_6 bxw_any_hh_elec_7 bxw_any_hh_elec_8 bxw_rd_asph_3 bxw_rd_asph_4 bxw_rd_asph_5 bxw_rd_asph_6 bxw_rd_asph_7 bxw_rd_asph_8 bxw_internet_3 bxw_internet_4 bxw_internet_5 bxw_internet_6 bxw_internet_7 bxw_internet_8 bxw_police_3 bxw_police_4 bxw_police_5 bxw_police_6 bxw_police_7 bxw_police_8 bxw_pusk_avail_3 bxw_pusk_avail_4 bxw_pusk_avail_5 bxw_pusk_avail_6 bxw_pusk_avail_7 bxw_pusk_avail_8 bxw_n_schl_prm_3 bxw_n_schl_prm_4 bxw_n_schl_prm_5 bxw_n_schl_prm_6 bxw_n_schl_prm_7 bxw_n_schl_prm_8 bxw_dist_district_cap_3 bxw_dist_district_cap_4 bxw_dist_district_cap_5 bxw_dist_district_cap_6 bxw_dist_district_cap_7 bxw_dist_district_cap_8"

use "4. cleandata/analysis_panel_nb2005.dta", clear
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

* ================= conflict_any =================
di as text " "
di as text "==== conflict_any ===="
areg conflict_any D_treat $ctrl_base i.wave_num, absorb(village_code) cluster(village_code)
local rt_a = e(r2)
local rmax_a = min(1.3*`rt_a', 1)
di as text "  beta_tilde=" %8.4f _b[D_treat] "  R2_tilde=" %6.4f `rt_a' "  Rmax(1.3R)=" %6.4f `rmax_a'
psacalc delta D_treat, rmax(`rmax_a')
di as text "  >>> delta (Rmax=1.3R) = " %7.3f r(delta)
psacalc delta D_treat, rmax(1)
di as text "  >>> delta (Rmax=1.00) = " %7.3f r(delta)

* ================= conflict_warga =================
di as text " "
di as text "==== conflict_warga ===="
areg conflict_warga D_treat $ctrl_base i.wave_num, absorb(village_code) cluster(village_code)
local rt_w = e(r2)
local rmax_w = min(1.3*`rt_w', 1)
di as text "  beta_tilde=" %8.4f _b[D_treat] "  R2_tilde=" %6.4f `rt_w' "  Rmax(1.3R)=" %6.4f `rmax_w'
psacalc delta D_treat, rmax(`rmax_w')
di as text "  >>> delta (Rmax=1.3R) = " %7.3f r(delta)
psacalc delta D_treat, rmax(1)
di as text "  >>> delta (Rmax=1.00) = " %7.3f r(delta)

di as text " "
di as text "==== DONE $S_DATE $S_TIME ===="
log close
