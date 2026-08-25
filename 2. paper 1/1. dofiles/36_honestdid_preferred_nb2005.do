********************************************************************************
* 36_honestdid_preferred_nb2005.do   (baru, 2026-08-24)
* HonestDiD (Rambachan-Roth) pada SPESIFIKASI PREFERENSI: FE provinsi x gelombang,
* kohort always-treated dibuang. Analisis yang ada sebelumnya terpasang pada
* spesifikasi FE-gelombang yang kini bukan lagi utama dan yang gagal uji pra-tren;
* karena yardstick relative-magnitudes dihitung dari deviasi antar-lead
* pra-perlakuan, spesifikasi dengan pra-tren lebih bersih menghasilkan verdict
* yang berbeda. Output: 3. temp/honestdid_preferred_nb2005.csv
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
log using "2. log/36_honestdid_preferred_nb2005.log", replace text
global ctrl_bxw "bxw_any_hh_elec_3 bxw_any_hh_elec_4 bxw_any_hh_elec_5 bxw_any_hh_elec_6 bxw_any_hh_elec_7 bxw_any_hh_elec_8 bxw_rd_asph_3 bxw_rd_asph_4 bxw_rd_asph_5 bxw_rd_asph_6 bxw_rd_asph_7 bxw_rd_asph_8 bxw_internet_3 bxw_internet_4 bxw_internet_5 bxw_internet_6 bxw_internet_7 bxw_internet_8 bxw_police_3 bxw_police_4 bxw_police_5 bxw_police_6 bxw_police_7 bxw_police_8 bxw_pusk_avail_3 bxw_pusk_avail_4 bxw_pusk_avail_5 bxw_pusk_avail_6 bxw_pusk_avail_7 bxw_pusk_avail_8 bxw_n_schl_prm_3 bxw_n_schl_prm_4 bxw_n_schl_prm_5 bxw_n_schl_prm_6 bxw_n_schl_prm_7 bxw_n_schl_prm_8 bxw_dist_district_cap_3 bxw_dist_district_cap_4 bxw_dist_district_cap_5 bxw_dist_district_cap_6 bxw_dist_district_cap_7 bxw_dist_district_cap_8"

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
gen rel = wave_num - g_wave if g_wave > 0
foreach k in 4 3 2 {
    gen byte lead`k' = (rel == -`k') if !mi(rel)
    replace lead`k' = 0 if mi(lead`k')
}
foreach k in 0 1 2 3 4 {
    gen byte lag`k' = (rel == `k') if !mi(rel)
    replace lag`k' = 0 if mi(lag`k')
}

reghdfe conflict_any lead4 lead3 lead2 lag0 lag1 lag2 lag3 lag4 $ctrl_bxw ///
    if always == 0, absorb(village_code prov#wave_num) vce(cluster village_code)

di as text ""
di as text "==== YARDSTICK relative-magnitudes ===="
local p4 = _b[lead4]
local p3 = _b[lead3]
local p2 = _b[lead2]
local d1 = abs(`p3' - `p4')
local d2 = abs(`p2' - `p3')
local d3 = abs(0     - `p2')
local mx = max(`d1',`d2',`d3')
di as text "  lead4 = " %8.5f `p4' "  lead3 = " %8.5f `p3' "  lead2 = " %8.5f `p2'
di as text "  deviasi antar-lead berurutan: " %7.5f `d1' ", " %7.5f `d2' ", " %7.5f `d3'
di as text "  MAX deviasi (yardstick M=1)  : " %7.5f `mx'
di as text "  efek yg dipertahankan (lag1) : " %8.5f _b[lag1]
di as text "  rasio yardstick/efek         : " %6.3f `mx'/abs(_b[lag1])

capture which honestdid
if !_rc {
    di as text ""
    di as text "==== HonestDiD, relative magnitudes, target lag1 ===="
    capture noisily honestdid, pre(1/3) post(4/8) mvec(0(0.25)2) coefplot
    if _rc di as error "  honestdid gagal rc=" _rc
}
log close
