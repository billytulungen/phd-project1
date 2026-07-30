********************************************************************************
* verif_B_nagari.do
* BLOK 1: apakah unit nagari (West Sumatra) sebanding dengan desa/kelurahan?
*
* Latar: memulihkan 457 desa West Sumatra (2026-07-27) menjatuhkan headline dari
* -0.0090*** ke -0.0032 n.s. Dekomposisi awal menunjukkan SELURUH anomali ada di
* unit nagari (type==3), bukan di provinsi 13 per se.
*
* Kriteria putusan dikunci SEBELUM melihat hasil (lihat rencana):
*   - +0.034 HILANG pada conflict_warga DAN simulasi agregasi bisa menghasilkannya
*       -> artefak pengukuran -> nagari keluar dari sampel primer
*   - +0.034 BERTAHAN pada conflict_warga DAN pre-trend nagari bersih
*       -> efek nyata -> sampel penuh tetap primer
*   - campuran -> sampel penuh tetap primer (konservatif), dilaporkan terbuka
*
* Output: log saja (2. log/verif_B_nagari.log)
********************************************************************************
version 19
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/verif_B_nagari.log", replace text

di _dup(78) "="
di "VERIF B: apakah nagari unit yang sebanding?   $S_DATE $S_TIME"
di _dup(78) "="

global ctrl_base "L_any_hh_elec L_rd_asph L_internet L_police L_pusk_avail L_n_schl_prm L_dist_district_cap"

* ---------------------------------------------------------------- bangun panel
import delimited "3. temp/exposure_windowed_nb2005.csv", clear stringcols(1)
tempfile expo
qui save `expo'

use "3. temp/firstexp_windowed_p2005.dta", clear
rename id_parent_2005 id_parent_2003
keep id_parent_2003 g_wave coh_year
tempfile fx
qui save `fx'

use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024
merge m:1 id_parent_2003 year_podes using `expo', keep(master match) nogenerate
foreach v of varlist mmi_w0 mmi_w1 mmi_w2 mmi_w3 d6_w0 d6_w1 d6_w2 d6_w3 d5_w1 d7_w1 {
    replace `v' = 0 if missing(`v')
}
merge m:1 id_parent_2003 using `fx', keep(master match) nogenerate

gen prov = substr(id_parent_2003, 1, 2)
gen byte p13 = prov == "13"
bysort id_parent_2003: egen byte nagari = max(type == 3)
gen byte d6_nag  = d6_w1 * nagari
gen byte d6_p13d = d6_w1 * p13 * (nagari == 0)

di _newline "  panel siap: N=" _N

* ============================================================== B1. dekomposisi
di _newline(2) _dup(78) "="
di "B1. DEKOMPOSISI RESMI — outcome conflict_any"
di _dup(78) "="
preserve
    keep id_parent_2003 nagari p13
    duplicates drop
    di "  desa unik in_sample : " _N
    tab p13 nagari
restore
di _newline "  treated village-wave per kelompok:"
table nagari p13, stat(sum d6_w1) stat(frequency) nototals

di _newline "  [B1a] baseline penuh:"
reghdfe conflict_any d6_w1 $ctrl_base, absorb(village_code wave_num) vce(cluster village_code)

di _newline "  [B1b] dekomposisi tiga arah:"
reghdfe conflict_any d6_w1 d6_p13d d6_nag $ctrl_base, absorb(village_code wave_num) vce(cluster village_code)
di "     d6_w1   = efek di luar prov 13"
di "     d6_p13d = tambahan prov-13 NON-nagari"
di "     d6_nag  = tambahan NAGARI"
test d6_p13d == 0
test d6_nag == 0
test d6_p13d == d6_nag

di _newline "  [B1c] buang seluruh nagari:"
reghdfe conflict_any d6_w1 $ctrl_base if nagari == 0, absorb(village_code wave_num) vce(cluster village_code)

* ================================================= B2. UJI PEMISAH: conflict_warga
di _newline(2) _dup(78) "="
di "B2. UJI PEMISAH — conflict_warga (definisi stabil lintas gelombang)"
di _dup(78) "="
capture confirm variable conflict_warga
if _rc {
    di as error "  conflict_warga TIDAK ADA — uji pemisah tidak bisa dijalankan"
}
else {
    di "  cakupan conflict_warga:"
    tab wave_num if !mi(conflict_warga), m
    di _newline "  rerata conflict_warga nagari vs bukan:"
    table nagari, stat(mean conflict_warga) stat(sd conflict_warga) stat(count conflict_warga) nototals

    di _newline "  [B2a] baseline penuh, conflict_warga:"
    reghdfe conflict_warga d6_w1 $ctrl_base, absorb(village_code wave_num) vce(cluster village_code)

    di _newline "  [B2b] dekomposisi tiga arah, conflict_warga:"
    reghdfe conflict_warga d6_w1 d6_p13d d6_nag $ctrl_base, absorb(village_code wave_num) vce(cluster village_code)
    di "     >>> KUNCI: apakah d6_nag masih positif-signifikan di sini?"
    test d6_nag == 0

    di _newline "  [B2c] buang nagari, conflict_warga:"
    reghdfe conflict_warga d6_w1 $ctrl_base if nagari == 0, absorb(village_code wave_num) vce(cluster village_code)
}

* ============================================================ B3. pre-trend
di _newline(2) _dup(78) "="
di "B3. PRE-TREND TERPISAH: nagari vs non-nagari"
di _dup(78) "="
gen rel = wave_num - g_wave
label var rel "Waktu relatif terhadap gelombang paparan pertama"
di "  distribusi waktu relatif (hanya yang pernah terpapar):"
tab rel if !mi(g_wave), m

foreach grp in 0 1 {
    local lbl = cond(`grp'==0, "NON-NAGARI", "NAGARI")
    di _newline "  [B3.`grp'] event study, `lbl':"
    capture noisily reghdfe conflict_any ib(-1).rel $ctrl_base if nagari == `grp' & !mi(g_wave), ///
        absorb(village_code wave_num) vce(cluster village_code)
    if !_rc {
        di "     uji gabungan lead (rel <= -2):"
        capture noisily testparm i(-4/-2).rel
    }
}

* ================================================ B4. simulasi agregasi formal
di _newline(2) _dup(78) "="
di "B4. UJI FORMAL: bisakah agregasi max-atas-jorong MEMBALIK tanda?"
di _dup(78) "="
di "  Nagari mengamati konflik = union atas k jorong."
di "  Jika tiap jorong punya prob p dan gempa menurunkannya p -> p-d (d>0),"
di "  maka nagari teramati: P = 1-(1-p)^k  ->  P' = 1-(1-p+d)^k."
di "  Selisih P'-P harus NEGATIF untuk semua p,d,k jika efek per-jorong negatif."
di ""
di "     k     p       d    P(pra)   P(pasca)   selisih"
di "  " _dup(52) "-"
foreach k in 2 5 10 {
    foreach p in 0.01 0.03 0.05 {
        foreach d in 0.005 0.01 0.02 {
            local Ppre  = 1 - (1-`p')^`k'
            local Ppost = 1 - (1-`p'+`d')^`k'
            local diff  = `Ppost' - `Ppre'
            di "  " %4.0f `k' "  " %6.3f `p' "  " %6.3f `d' "  " %8.4f `Ppre' "  " %8.4f `Ppost' "  " %9.5f `diff'
        }
    }
}
di ""
di "  >>> Jika SEMUA selisih negatif, agregasi TIDAK BISA menghasilkan +0.034."
di "  >>> Tanda positif menuntut penjelasan lain: efek per-jorong yang benar-benar"
di "      positif, ATAU perbedaan definisi/instrumen pengukuran, BUKAN agregasi."

* =============================================== B5. banding sumber pengukuran
di _newline(2) _dup(78) "="
di "B5. BANDING PENGUKURAN: nagari vs desa"
di _dup(78) "="
di "  level & varians outcome per gelombang:"
table wave_num nagari, stat(mean conflict_any) stat(count conflict_any) nototals
di _newline "  non-respons conflict_any per gelombang (nagari vs bukan):"
gen byte miss_ca = mi(conflict_any)
table wave_num nagari, stat(mean miss_ca) nototals
di _newline "  jumlah jorong yang teragregasi (n_raw_villages) — bukan sumber agregasi jorong:"
table nagari, stat(mean n_raw_villages) stat(max n_raw_villages) nototals
di "  CATATAN: agregasi jorong->nagari terjadi DI DALAM cleaner, bukan di"
di "  collapse parent-2005, sehingga n_raw_villages TIDAK menangkapnya."

di _newline(2) "==== VERIF B SELESAI  $S_TIME ===="
log close
