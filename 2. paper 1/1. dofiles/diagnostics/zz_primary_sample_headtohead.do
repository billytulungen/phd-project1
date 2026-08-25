********************************************************************************
* zz_primary_sample_headtohead.do
* Uji head-to-head: apakah memindahkan spesifikasi primer ke 2008-2024
* benar-benar MENINGKATKAN kualitas identifikasi?   2026-08-10
*
* KENAPA UJI INI, BUKAN UJI PRE-TREND LAGI
* Referee jurnal top field tidak menerima paper karena uji pre-trend-nya lolos.
* Yang dinilai adalah seberapa besar pelanggaran parallel trends yang bisa
* ditanggung hasilnya sebelum runtuh. Itu diukur dengan Rambachan & Roth:
* BREAKDOWN POINT M, yaitu M terbesar di mana identified set masih mengecualikan
* nol. Lolos pre-test dengan breakdown rendah adalah paper yang lemah; gagal
* pre-test dengan breakdown tinggi jauh lebih kuat.
*
* Karena itu klaim "buang wave 2005 memperbaiki identifikasi" HARUS diuji di
* sini, bukan disimpulkan dari p-value pre-trend. Kalau breakdown point tidak
* naik, rekomendasi memindahkan sampel primer TIDAK punya dasar.
*
* Grid mvec sengaja lebih rapat daripada 35_honestdid_csdid_nb2005.do
* (0(0.25)1.5) supaya breakdown point bisa dibaca, bukan hanya "pecah antara
* 0 dan 0.5".
*
* Output: log only (2. log/zz_primary_sample_headtohead.log)
********************************************************************************
version 19
clear all
unicode encoding set "utf-8"
set more off
capture log close
* Akar proyek: hormati variabel lingkungan PROJECT_ROOT bila diset, jika tidak
* pakai jalur penulis. Ditambahkan 2026-08-25 supaya replikator tidak perlu
* menyunting ratusan berkas. CATATAN: Stata membaca env lewat sintaks
* `: environment NAMA`; "$PROJECT_ROOT" adalah makro global Stata, bukan env.
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/zz_primary_sample_headtohead.log", replace text

di as text _dup(78) "="
di as text "Head-to-head sampel primer: penuh vs 2008-2024   $S_DATE $S_TIME"
di as text _dup(78) "="

capture which honestdid
if _rc di as error "honestdid TIDAK terpasang -- bagian sensitivitas akan kosong"
capture which pretrends
if _rc di as error "pretrends TIDAK terpasang -- bagian daya uji akan kosong"

global ctrl_base "b0_any_hh_elec b0_rd_asph b0_internet b0_police b0_pusk_avail b0_n_schl_prm b0_dist_district_cap"

capture program drop _h2h
program define _h2h
    args tag outcome dropw

    di as text _newline(2) _dup(78) "="
    di as text "[`tag'] outcome=`outcome'   `dropw'"
    di as text _dup(78) "="

    use "4. cleandata/analysis_panel_nb2005.dta", clear
    keep if in_sample == 1
    merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
        keepusing(g_wave) keep(master match) nogenerate
    gen wave_num = .
    replace wave_num = 2 if year_podes == 2005
    replace wave_num = 3 if year_podes == 2008
    replace wave_num = 4 if year_podes == 2011
    replace wave_num = 5 if year_podes == 2014
    replace wave_num = 6 if year_podes == 2018
    replace wave_num = 7 if year_podes == 2021
    replace wave_num = 8 if year_podes == 2024
    replace g_wave = 0 if missing(g_wave)
    gen g_wave_cs = g_wave

    capture confirm variable conflict_suku
    if !_rc gen byte conflict_ws = (conflict_warga==1 | conflict_suku==1) if !mi(conflict_warga)

    if "`dropw'" != "" {
        `dropw'
        replace g_wave_cs = 0 if g_wave_cs == 2
    }

    set seed 42
    capture noisily csdid `outcome' $ctrl_base, ///
        ivar(village_code) time(wave_num) gvar(g_wave_cs) method(dripw) notyet long2
    if _rc {
        di as error "  csdid FAILED rc=" _rc
        exit
    }
    quietly csdid_estat simple
    matrix S = r(table)
    di as text "  ATT = " %10.6f S[1,1] "  se=" %9.6f S[2,1] "  p=" %6.4f S[4,1] "  N=" e(N)

    quietly csdid_estat event
    matrix bagg = r(bb)
    matrix vagg = r(vv)
    local K = colsof(bagg)
    local cn : colnames bagg

    * Hitung jumlah pre-period dari NAMA kolom, jangan diasumsikan.
    local npre = 0
    forvalues j = 1/`K' {
        local nm : word `j' of `cn'
        if substr("`nm'",1,2) == "Tm" local ++npre
    }
    local npost = `K' - `npre'
    di as text "  numpre = `npre'   numpost = `npost'"
    if `npre' == 0 | `npost' == 0 {
        di as error "  deteksi pre/post gagal"
        exit
    }

    * Target = ATT teragregasi, yaitu estimand yang benar-benar dilaporkan paper,
    * bukan periode pasca pertama (default honestdid).
    matrix lvec = J(`npost', 1, 1/`npost')

    di as text " "
    di as text "  ---- HonestDiD, Delta^RM, target = ATT teragregasi ----"
    capture noisily honestdid, numpre(`npre') b(bagg) vcov(vagg) ///
        l_vec(lvec) mvec(0 0.25 0.5 0.75 1 1.25 1.5) omit
    if _rc di as error "  honestdid gagal rc=" _rc

    di as text " "
    di as text "  ---- Roth (2022): daya uji pre-test ----"
    capture noisily pretrends, power(0.50) numpre(`npre') b(bagg) v(vagg)
    if !_rc {
        di as text "    slope50 = " %9.6f r(slope)
    }
    else di as error "  pretrends gagal rc=" _rc
end

* Outcome primer sekarang
_h2h "A-FULL" conflict_any ""
_h2h "A-0824" conflict_any "drop if wave_num == 2"

* Outcome definition-consistent
_h2h "W-FULL" conflict_ws ""
_h2h "W-0824" conflict_ws "drop if wave_num == 2"

di as text _newline(2) _dup(78) "="
di as text "CARA BACA"
di as text "Breakdown point = M TERBESAR yang identified set-nya masih"
di as text "  mengecualikan nol. Naik = paper lebih kuat, apa pun p-value"
di as text "  pre-trend-nya. Tidak naik = pemindahan sampel primer tidak"
di as text "  punya dasar dan rekomendasinya harus dibatalkan."
di as text "slope50 naik = pre-test makin tidak berdaya, jadi 'lolos' makin"
di as text "  sedikit artinya. Turun = pre-test makin informatif."
di as text _dup(78) "="

log close
