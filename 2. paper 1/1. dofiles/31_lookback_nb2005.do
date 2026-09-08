********************************************************************************
* Sensitivitas tahun awal katalog gempa (baru, 2026-08-24).
* Kohort per jendela dibangun oleh coverage/build_lookback_cohorts.py dari
* 3. temp/mmi_event_native_b2005.csv -> 3. temp/firstexp_{1990,1995,2000}.dta
* Keluaran dirakit menjadi tabel oleh coverage/build_lookback_table.py
********************************************************************************
version 19
clear all
set more off
* Akar proyek: hormati variabel lingkungan PROJECT_ROOT bila diset, jika tidak
* pakai jalur penulis. Ditambahkan 2026-08-25 supaya replikator tidak perlu
* menyunting ratusan berkas. CATATAN: Stata membaca env lewat sintaks
* `: environment NAMA`; "$PROJECT_ROOT" adalah makro global Stata, bukan env.
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
capture log close
log using "2. log/31_lookback_nb2005.log", replace text
di as text "==== 31_lookback_nb2005.do  START  $S_DATE $S_TIME ===="
global ctrl_base "bxw_any_hh_elec_3 bxw_any_hh_elec_4 bxw_any_hh_elec_5 bxw_any_hh_elec_6 bxw_any_hh_elec_7 bxw_any_hh_elec_8 bxw_rd_asph_3 bxw_rd_asph_4 bxw_rd_asph_5 bxw_rd_asph_6 bxw_rd_asph_7 bxw_rd_asph_8 bxw_internet_3 bxw_internet_4 bxw_internet_5 bxw_internet_6 bxw_internet_7 bxw_internet_8 bxw_police_3 bxw_police_4 bxw_police_5 bxw_police_6 bxw_police_7 bxw_police_8 bxw_pusk_avail_3 bxw_pusk_avail_4 bxw_pusk_avail_5 bxw_pusk_avail_6 bxw_pusk_avail_7 bxw_pusk_avail_8 bxw_n_schl_prm_3 bxw_n_schl_prm_4 bxw_n_schl_prm_5 bxw_n_schl_prm_6 bxw_n_schl_prm_7 bxw_n_schl_prm_8 bxw_dist_district_cap_3 bxw_dist_district_cap_4 bxw_dist_district_cap_5 bxw_dist_district_cap_6 bxw_dist_district_cap_7 bxw_dist_district_cap_8"

use "4. cleandata/analysis_panel_nb2005.dta", clear
keep if in_sample == 1
gen wave_num = .
forvalues i = 1/7 {
    local yr : word `i' of 2005 2008 2011 2014 2018 2021 2024
    replace wave_num = `i' + 1 if year_podes == `yr'
}
tempfile base
save `base'

* ---- (0) g_wave ASLI dari pipeline ----
use `base', clear
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen byte D_treat = (wave_num >= g_wave & g_wave > 0)
count if D_treat==1
di as text "==== (0) ASLI (pipeline, lookback 1990) ===="
reghdfe conflict_any D_treat $ctrl_base, absorb(village_code wave_num) vce(cluster village_code)

* ---- rekonstruksi per jendela ----
foreach st in 1990 1995 2000 {
    use `base', clear
    merge m:1 id_parent_2003 using "3. temp/firstexp_`st'.dta", ///
        keepusing(g_wave) keep(master match) nogenerate
    replace g_wave = 0 if missing(g_wave)
    gen byte D_treat = (wave_num >= g_wave & g_wave > 0)
    qui su D_treat
    local sh = r(mean)
    di as text ""
    di as text "==== (`st') lookback `st' | share treated = " %5.3f `sh' " ===="
    reghdfe conflict_any D_treat $ctrl_base, absorb(village_code wave_num) vce(cluster village_code)
}

di as text "==== 31_lookback_nb2005.do  DONE  $S_DATE $S_TIME ===="
log close
