********************************************************************************
* 22_convergence_nb2005.do
* Tabel konvergensi: satu efek, lima desain dgn asumsi identifikasi berbeda.
* Baris 1-4 diestimasi di sini pada sampel & kontrol yang sama; baris 5
* (stacked lokal dalam-gempa) diambil dari 16_local_stacked_nb2005.do.
* Output: 3. temp/convergence_nb2005.csv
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
log using "2. log/22_convergence_nb2005.log", replace text

global ctrl_bxw "bxw_any_hh_elec_3 bxw_any_hh_elec_4 bxw_any_hh_elec_5 bxw_any_hh_elec_6 bxw_any_hh_elec_7 bxw_any_hh_elec_8 bxw_rd_asph_3 bxw_rd_asph_4 bxw_rd_asph_5 bxw_rd_asph_6 bxw_rd_asph_7 bxw_rd_asph_8 bxw_internet_3 bxw_internet_4 bxw_internet_5 bxw_internet_6 bxw_internet_7 bxw_internet_8 bxw_police_3 bxw_police_4 bxw_police_5 bxw_police_6 bxw_police_7 bxw_police_8 bxw_pusk_avail_3 bxw_pusk_avail_4 bxw_pusk_avail_5 bxw_pusk_avail_6 bxw_pusk_avail_7 bxw_pusk_avail_8 bxw_n_schl_prm_3 bxw_n_schl_prm_4 bxw_n_schl_prm_5 bxw_n_schl_prm_6 bxw_n_schl_prm_7 bxw_n_schl_prm_8 bxw_dist_district_cap_3 bxw_dist_district_cap_4 bxw_dist_district_cap_5 bxw_dist_district_cap_6 bxw_dist_district_cap_7 bxw_dist_district_cap_8"
global ctrl_b0  "b0_any_hh_elec b0_rd_asph b0_internet b0_police b0_pusk_avail b0_n_schl_prm b0_dist_district_cap"

use "4. cleandata/analysis_panel_nb2005.dta", clear
keep if in_sample == 1
gen wave_num = .
forvalues i = 1/7 {
    local yr : word `i' of 2005 2008 2011 2014 2018 2021 2024
    replace wave_num = `i' + 1 if year_podes == `yr'
}
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen str2 prov2 = substr(id_parent_2003,1,2)
egen prov = group(prov2)
gen byte always = (g_wave == 2)
gen byte D_abs  = (wave_num >= g_wave & g_wave > 0)
gen byte D_dur2 = (wave_num >= g_wave & wave_num <= g_wave + 1 & g_wave > 0)
gen rel = wave_num - g_wave if g_wave > 0
foreach k in 4 3 2 {
    gen byte lead`k' = (rel == -`k') if !mi(rel)
    replace lead`k' = 0 if mi(lead`k')
}
foreach k in 0 1 2 3 4 {
    gen byte lag`k' = (rel == `k') if !mi(rel)
    replace lag`k' = 0 if mi(lag`k')
}

* DITAMBAHKAN 2026-08-28. Cacat yang sama seperti 23_preferred dan 36_honestdid:
* rel membentang -6..+5 tetapi hanya lead2-4 dan lag0-4 diberi dummy, sehingga
* sel rel=-6,-5 DAN rel=+5 jatuh ke kategori referensi bersama rel=-1. Baseline
* karenanya memuat observasi PASCA-perlakuan. Tabel konvergensi masih memuat
* angka pra-perbaikan (-0.0137/-0.0175, p=0.462) sementara tabel preferred sudah
* diperbarui, sehingga kedua tabel di paper yang sama saling bertentangan.
gen byte leadfar = (rel <= -5) if !mi(rel)
replace leadfar = 0 if mi(leadfar)
gen byte lagfar  = (rel >= 5)  if !mi(rel)
replace lagfar  = 0 if mi(lagfar)
qui su conflict_any if rel < 0 & !mi(rel)
local premean = r(mean)
di as text "  rata-rata pra-paparan = " %6.4f `premean'

tempname pf
postfile `pf' str40 desain double b se p pre_p n using "3. temp/convergence_nb2005.dta", replace

* (1) TWFE absorbing, FE prov x wave
qui reghdfe conflict_any D_abs $ctrl_bxw if always==0, absorb(village_code prov#wave_num) vce(cluster village_code)
local n=e(N)
qui reghdfe conflict_any leadfar lead4 lead3 lead2 lag0 lag1 lag2 lag3 lag4 lagfar $ctrl_bxw if always==0, absorb(village_code prov#wave_num) vce(cluster village_code)
qui test lead4 lead3 lead2
local pp=r(p)
qui reghdfe conflict_any D_abs $ctrl_bxw if always==0, absorb(village_code prov#wave_num) vce(cluster village_code)
post `pf' ("TWFE absorbing, prov x wave FE") (_b[D_abs]) (_se[D_abs]) (2*normal(-abs(_b[D_abs]/_se[D_abs]))) (`pp') (`n')

* (2) Perlakuan berdurasi dua gelombang
qui reghdfe conflict_any D_dur2 $ctrl_bxw if always==0, absorb(village_code prov#wave_num) vce(cluster village_code)
post `pf' ("Finite-duration (two waves), prov x wave FE") (_b[D_dur2]) (_se[D_dur2]) (2*normal(-abs(_b[D_dur2]/_se[D_dur2]))) (`pp') (e(N))

* (3)-(4) Event study lag0 & lag1
qui reghdfe conflict_any leadfar lead4 lead3 lead2 lag0 lag1 lag2 lag3 lag4 lagfar $ctrl_bxw if always==0, absorb(village_code prov#wave_num) vce(cluster village_code)
post `pf' ("Event study, wave of exposure")     (_b[lag0]) (_se[lag0]) (2*normal(-abs(_b[lag0]/_se[lag0]))) (`pp') (e(N))
post `pf' ("Event study, one wave after")       (_b[lag1]) (_se[lag1]) (2*normal(-abs(_b[lag1]/_se[lag1]))) (`pp') (e(N))

* (5) Callaway-Sant'Anna
set seed 42
qui csdid conflict_any $ctrl_b0, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet long2
local ncs = e(N)
qui csdid_estat simple
matrix S = r(table)
post `pf' ("Callaway-Sant'Anna (2021), wave FE") (S[1,1]) (S[2,1]) (S[4,1]) (.) (`ncs')
postclose `pf'

use "3. temp/convergence_nb2005.dta", clear
gen premean = `premean'
list, noobs
export delimited using "3. temp/convergence_nb2005.csv", replace
log close
