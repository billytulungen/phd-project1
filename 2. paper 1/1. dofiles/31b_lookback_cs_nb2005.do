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
log using "2. log/31b_lookback_cs_nb2005.log", replace text
di as text "==== 31b_lookback_cs_nb2005.do  START  $S_DATE $S_TIME ===="
global ctrl_base "b0_any_hh_elec b0_rd_asph b0_internet b0_police b0_pusk_avail b0_n_schl_prm b0_dist_district_cap"

use "4. cleandata/analysis_panel_nb2005.dta", clear
keep if in_sample == 1
gen wave_num = .
forvalues i = 1/7 {
    local yr : word `i' of 2005 2008 2011 2014 2018 2021 2024
    replace wave_num = `i' + 1 if year_podes == `yr'
}
tempfile base
save `base'

* ---- (0) g_wave ASLI ----
use `base', clear
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
di as text "==== CS (0) ASLI pipeline ===="
set seed 42
capture noisily csdid conflict_any $ctrl_base, ///
    ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet long2
if !_rc {
    di as text "  N = " e(N)
    csdid_estat simple
}

foreach st in 1990 1995 2000 {
    use `base', clear
    merge m:1 id_parent_2003 using "3. temp/firstexp_`st'.dta", ///
        keepusing(g_wave) keep(master match) nogenerate
    replace g_wave = 0 if missing(g_wave)
    di as text ""
    di as text "==== CS (`st') lookback `st' ===="
    set seed 42
    capture noisily csdid conflict_any $ctrl_base, ///
        ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet long2
    if !_rc {
        di as text "  N = " e(N)
        csdid_estat simple
    }
}

di as text "==== 31b_lookback_cs_nb2005.do  DONE  $S_DATE $S_TIME ===="
log close
