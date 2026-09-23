********************************************************************************
* 37d_honestdid_noctrl_export_nb2005.do   (baru, 2026-09-23)
*
* MENGAPA ADA. Batas HonestDiD adalah kendala yang benar-benar mengikat paper
* ini: di kelas relative-magnitudes polos, himpunan teridentifikasi memuat nol
* sebelum Mbar = 0.5, dan untuk outcome definition-stable jauh lebih awal. Paket
* Stata `honestdid` HANYA menyediakan delta(rm) dan delta(sd); restriksi TANDA
* dan MONOTONISITAS (Rambachan-Roth 2023, bagian 2.4.2) hanya ada di paket R.
* Do-file ini karena itu tidak memanggil honestdid; tugasnya mengekspor vektor
* koefisien event-study dan matriks kovariansnya dari SPESIFIKASI PREFERENSI
* supaya 37b_honestdid_signrestrict.R bisa menjalankan kelas yang berestriksi.
*
* CATATAN EKSPOR LAMA. 3. temp/honest_provwave_{b,V}_*.csv bertanggal 16 Agu
* 2026, dari sebelum pemulihan modul kejahatan (N 211.214 -> 300.018), dan tidak
* ada do-file hidup yang memproduksinya. Berkas baru diberi nama berbeda supaya
* tidak tertukar.
*
* Keluaran: 3. temp/hd37n_b_<outcome>.csv dan 3. temp/hd37n_V_<outcome>.csv
********************************************************************************
version 19
clear all
set more off
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/37d_honestdid_noctrl_export_nb2005.log", replace text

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
* Bin ujung: tanpa ini kategori referensi ikut memuat sel pasca-perlakuan dan
* yardstick RM ikut bias. Sama persis dengan 36_honestdid_preferred.
gen byte leadfar = (rel <= -5) if !mi(rel)
replace leadfar = 0 if mi(leadfar)
gen byte lagfar  = (rel >= 5)  if !mi(rel)
replace lagfar  = 0 if mi(lagfar)

local EVT "leadfar lead4 lead3 lead2 lag0 lag1 lag2 lag3 lag4 lagfar"

foreach y in conflict_any conflict_gate conflict_warga {
    capture confirm variable `y'
    if _rc {
        di as error "  LEWAT: variabel `y' tidak ada"
        continue
    }
    di as text _newline(2) "================ OUTCOME: `y' ================"
    * TANPA $ctrl_bxw. Ini menyamai 22_honestdid_gate_nb2005.do, yaitu produser
    * batas HonestDiD gate yang DIKUTIP paper. Perhatikan: batas komposit yang
    * dikutip paper berasal dari 36_honestdid_preferred yang MEMAKAI kontrol.
    * Jadi battery HonestDiD paper tidak konsisten antar-outcome; di sini kedua
    * varian diekspor supaya restriksi tanda bisa diuji apple-to-apple.
    reghdfe `y' `EVT' if always == 0, ///
        absorb(village_code prov#wave_num) vce(cluster village_code)

    di as text "  RESULT `y' N = " e(N)
    foreach v of local EVT {
        di as text "  RESULT `y' `v' = " %9.6f _b[`v'] "  (" %9.6f _se[`v'] ")"
    }

    * Ambil HANYA sembilan suku yang masuk analisis HonestDiD: 4 pra
    * (leadfar lead4 lead3 lead2) dan 5 pasca (lag0..lag4). lagfar ada di
    * regresi supaya referensi bersih, tetapi BUKAN target sensitivitas.
    local KEEP "leadfar lead4 lead3 lead2 lag0 lag1 lag2 lag3 lag4"
    matrix b9 = J(1,9,.)
    matrix V9 = J(9,9,.)
    local i = 0
    foreach v of local KEEP {
        local ++i
        matrix b9[1,`i'] = _b[`v']
        local j = 0
        foreach w of local KEEP {
            local ++j
            matrix V9[`i',`j'] = e(V)["`v'","`w'"]
        }
    }
    matrix colnames b9 = `KEEP'
    matrix colnames V9 = `KEEP'
    matrix rownames V9 = `KEEP'

    preserve
        clear
        svmat double b9, names(col)
        export delimited using "3. temp/hd37n_b_`y'.csv", replace
    restore
    preserve
        clear
        svmat double V9, names(col)
        export delimited using "3. temp/hd37n_V_`y'.csv", replace
    restore
    di as text "  Tersimpan: 3. temp/hd37n_b_`y'.csv dan hd37n_V_`y'.csv"
}

di as text _newline "37d_honestdid_noctrl_export_nb2005.do DONE $S_DATE $S_TIME"
log close
