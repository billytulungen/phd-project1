********************************************************************************
* 40_coverage_robust_nb2005.do
* Ketahanan terhadap cakupan ShakeMap yang tidak lengkap.
*
* MASALAH YANG BELUM PERNAH DIUNGKAP PAPER. Paparan dibangun dengan mencocokkan
* desa-tahun ke rekaman ShakeMap. Bila tidak ada rekaman, barisnya DIISI NOL.
* Komentar di 12b_merge_mmi_p2005.do menyatakan bahayanya sendiri: desa tanpa
* geometri "can never appear in the MMI CSV either, so its exposure is not 'no
* earthquake' but 'unmeasurable'", dan zero-fill akan mengubahnya menjadi "a
* silent never-treated control". Bendera L1_has_mmi_record dan has_geometry
* dibuat justru untuk menjaga perbedaan itu, tetapi paper tidak menyebutkannya
* sama sekali, dan tidak ada baris ketahanan yang memakainya.
*
* Besarannya tidak kecil: 110.866 dari 303.457 baris in_sample, atau 36,5
* persen, adalah zero-fill pada L1.
*
* ARAH BIASNYA. Desa yang sebenarnya terguncang tetapi tak terekam masuk ke
* kolam kontrol. Kontrol tercemar unit terlakukan menarik estimat KE ARAH NOL,
* jadi dugaan awalnya konservatif. Skrip ini mengujinya, bukan mengasumsikannya,
* dan ditulis untuk bisa mengembalikan jawaban yang tidak menyenangkan.
*
* Output: 2. log/40_coverage_robust_nb2005.log
********************************************************************************
set more off
* Akar proyek: hormati variabel lingkungan PROJECT_ROOT bila diset, jika tidak
* pakai jalur penulis. Ditambahkan 2026-08-25 supaya replikator tidak perlu
* menyunting ratusan berkas. CATATAN: Stata membaca env lewat sintaks
* `: environment NAMA`; "$PROJECT_ROOT" adalah makro global Stata, bukan env.
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
* [2026-09-11] Berkas ini dulu membuka "2. log/23_preferred_nb2005.log" dengan
* `replace`, menulis persiapan datanya ke sana, lalu menutupnya dan membuka log
* miliknya sendiri dua puluh baris kemudian. Akibatnya jejak audit spesifikasi
* PREFERENSI musnah pada setiap run master: log 23 di disk berisi 57 baris milik
* berkas ini, bertanggal saat 40 berjalan. Tidak ada angka yang berubah, tetapi
* provenans hilang, dan provenans adalah alasan log itu ada.
log using "2. log/40_coverage_robust_nb2005.log", replace text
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
gen byte D_abs = (wave_num >= g_wave & g_wave > 0)

* (log sudah dibuka di atas)

di as text "==== Ketahanan cakupan ShakeMap — $S_DATE $S_TIME ===="

di as text _newline "==== (0) berapa besar zero-fill, per gelombang ===="
tab year_podes L1_has_mmi_record if in_sample==1, row nofreq
di as text _newline "  geometri:"
tab has_geometry if in_sample==1, missing

foreach y in conflict_any conflict_warga {
    di as text _newline(2) _dup(78) "="
    di as text "OUTCOME: `y'"
    di as text _dup(78) "="

    di as text _newline "  ---- (A) dasar: seluruh sampel ----"
    qui reghdfe `y' D_abs $ctrl_bxw if always==0, ///
        absorb(village_code prov#wave_num) vce(cluster village_code)
    di as text "  RESULT `y' base: b=" %9.5f _b[D_abs] "  se=" %8.5f _se[D_abs] ///
        "  p=" %6.4f (2*ttail(e(df_r), abs(_b[D_abs]/_se[D_abs]))) "  N=" e(N)

    di as text _newline "  ---- (B) hanya baris dengan rekaman ShakeMap (L1) ----"
    qui reghdfe `y' D_abs $ctrl_bxw if always==0 & L1_has_mmi_record==1, ///
        absorb(village_code prov#wave_num) vce(cluster village_code)
    di as text "  RESULT `y' measured: b=" %9.5f _b[D_abs] "  se=" %8.5f _se[D_abs] ///
        "  p=" %6.4f (2*ttail(e(df_r), abs(_b[D_abs]/_se[D_abs]))) "  N=" e(N)

    di as text _newline "  ---- (C) hanya desa bergeometri ----"
    qui reghdfe `y' D_abs $ctrl_bxw if always==0 & has_geometry==1, ///
        absorb(village_code prov#wave_num) vce(cluster village_code)
    di as text "  RESULT `y' geom: b=" %9.5f _b[D_abs] "  se=" %8.5f _se[D_abs] ///
        "  p=" %6.4f (2*ttail(e(df_r), abs(_b[D_abs]/_se[D_abs]))) "  N=" e(N)

    di as text _newline "  ---- (D) hanya era cakupan penuh (2014 dst) ----"
    qui reghdfe `y' D_abs $ctrl_bxw if always==0 & year_podes >= 2014, ///
        absorb(village_code prov#wave_num) vce(cluster village_code)
    di as text "  RESULT `y' post2014: b=" %9.5f _b[D_abs] "  se=" %8.5f _se[D_abs] ///
        "  p=" %6.4f (2*ttail(e(df_r), abs(_b[D_abs]/_se[D_abs]))) "  N=" e(N)
}

di as text _newline "==== DONE ===="
log close
