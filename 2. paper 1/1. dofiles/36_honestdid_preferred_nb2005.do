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

* DITAMBAHKAN 2026-08-27. Tanpa bin ujung, 221 sel rel=-6, 942 sel rel=-5 dan
* terutama 880 sel rel=+5 tidak punya dummy sendiri, sehingga ikut terserap ke
* kategori referensi bersama rel=-1. Baseline jadi memuat observasi PASCA-
* perlakuan, yang membiaskan seluruh lead/lag dan karenanya juga yardstick RM
* serta himpunan teridentifikasi. Bin ujung membuat referensi murni rel=-1.
gen byte leadfar = (rel <= -5) if !mi(rel)
replace leadfar = 0 if mi(leadfar)
gen byte lagfar  = (rel >= 5)  if !mi(rel)
replace lagfar  = 0 if mi(lagfar)

* [2026-09-23] $ctrl_bxw DIBUANG. Sebelumnya berkas ini satu-satunya anggota
* battery HonestDiD yang mengondisikan pada kontrol baseline x gelombang,
* sedangkan 22_honestdid_gate dan tabel level utama 17_gate_primary tidak.
* Akibatnya batas komposit dan batas gate yang dikutip berdampingan di Bagian 6
* berasal dari spesifikasi BERBEDA, dan angka sensitivitas bukan sensitivitas
* dari estimasi yang dibelanya. Anchor yang benar adalah spesifikasi tabel level
* (17_gate_primary), yaitu tanpa kontrol. Varian berkontrol tetap dilaporkan,
* berdampingan, di tab_honest_signrestrict (produser 37/37b/37d/37e).
reghdfe conflict_any leadfar lead4 lead3 lead2 lag0 lag1 lag2 lag3 lag4 lagfar ///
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
* DIKOREKSI 2026-08-27. honestdid tanpa l_vec menargetkan periode pasca PERTAMA
* (lag0), bukan lag1 dan bukan ATT teragregasi; lihat default l_vec paket. Versi
* sebelumnya mencetak "lag1" dan membagi yardstick dengan _b[lag1], sehingga
* rasionya salah (0.641 alih-alih 0.821) dan prosa paper menyebut himpunan itu
* "aggregated". Kini keduanya dilaporkan, meniru 35_honestdid_csdid part A/B.
di as text "  efek yg dipertahankan (lag0) : " %8.5f _b[lag0]
di as text "  rasio yardstick/efek (lag0)  : " %6.3f `mx'/abs(_b[lag0])

capture which honestdid
if !_rc {
    di as text ""
    di as text "==== (A) HonestDiD RM, target = periode pasca pertama (default) ===="
    capture noisily honestdid, pre(1/4) post(5/9) mvec(0(0.25)2) coefplot
    if _rc di as error "  honestdid (A) gagal rc=" _rc

    di as text ""
    di as text "==== (B) HonestDiD RM, target = ATT teragregasi (l_vec seragam) ===="
    matrix lvec = J(5, 1, 1/5)
    capture noisily honestdid, pre(1/4) post(5/9) l_vec(lvec) mvec(0(0.25)2)
    if _rc di as error "  honestdid (B) gagal rc=" _rc

    * (C) Estimand yang benar-benar dipertahankan paper. Bagian 5.1 menyatakan
    * efeknya hidup di gelombang paparan dan satu sesudahnya, dan tiga lag
    * berikutnya bersama-sama tak terbedakan dari nol (p=0.38). Rata-rata
    * seragam atas LIMA lag karena itu mengencerkan efek yang ada.
    di as text ""
    di as text "==== (C) HonestDiD RM, target = rata-rata lag0 dan lag1 ===="
    matrix lvec2 = (0.5 \ 0.5 \ 0 \ 0 \ 0)
    capture noisily honestdid, pre(1/4) post(5/9) l_vec(lvec2) mvec(0(0.25)2)
    if _rc di as error "  honestdid (C) gagal rc=" _rc
}
log close
