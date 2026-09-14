********************************************************************************
* 89_signal_moderator_ddd_nb2005.do
*
* UJI MODERATOR SINYAL SEBAGAI BEDA TIGA TINGKAT. [2026-09-15]
*
* Naskah menyebut uji moderator sinyal seluler sebagai bukti mekanisme terkuat
* yang dimilikinya, dan 76 menjalankannya sebagai
*     reghdfe conflict_any c.D_treat##c.sig05, absorb(desa, provinsi x gelombang)
* Bentuk itu BUKAN beda tiga tingkat. Yang tidak ada di dalamnya adalah interaksi
* sig05 x gelombang, dan tanpa interaksi itu koefisien c.D_treat#c.sig05 hanya
* sah kalau desa bersinyal dan desa tak bersinyal akan menempuh tren konflik yang
* paralel seandainya tidak ada gempa.
*
* Asumsi itu tidak enak. Sinyal 2005 dipegang 76 persen desa dan pemegangnya
* sistematis lebih maju, jadi tren yang berbeda antar kedua kelompok sangat
* mungkin, dan seluruh tren berbeda itu akan masuk ke koefisien interaksinya.
*
* Berkas ini menambahkan efek tetap sig05 x gelombang, yang menjadikan ujinya
* beda tiga tingkat sesungguhnya: kedua kelompok boleh bertren beda, dan
* interaksinya diidentifikasi hanya dari perubahan diferensial pada saat paparan.
* Kalau koefisiennya bertahan, klaim mekanisme paper berdiri di atas asumsi yang
* jauh lebih lemah daripada sekarang. Kalau runtuh, yang selama ini terukur
* sebagian adalah tren kelompok, dan itu harus dikatakan.
*
* Empat pasang dijalankan, supaya pembaca melihat sendiri apa yang berubah:
*   S1 desa + gelombang                     (= Panel A kolom 1 di 76)
*   S2 desa + gelombang + sig x gelombang   (DDD)
*   S3 desa + provinsi x gelombang          (= Panel A kolom 2 di 76)
*   S4 desa + provinsi x gelombang + sig x provinsi x gelombang (DDD penuh)
*
* Persiapan panel disalin persis dari 76 supaya angka S1 dan S3 wajib identik
* dengan log itu. Kalau tidak identik, ada yang salah di salinan ini, bukan
* temuan.
*
* Output: 2. log/89_signal_moderator_ddd_nb2005.log
********************************************************************************
version 19
clear all
unicode encoding set "utf-8"
set more off
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
capture log close
log using "2. log/89_signal_moderator_ddd_nb2005.log", replace text
di _dup(78) "="
di "89_signal_moderator_ddd_nb2005.do  START  $S_DATE $S_TIME"
di _dup(78) "="

*-------------------------------------------------------------------------------
* Panel, disalin dari 76.
*-------------------------------------------------------------------------------
use "4. cleandata/podes_mmi_p2005_b2005.dta", clear
keep if in_sample == 1
gen wave_num = .
forvalues i = 1/7 {
    local yr : word `i' of 2005 2008 2011 2014 2018 2021 2024
    replace wave_num = `i' + 1 if year_podes == `yr'
}
merge m:1 id_parent_2005 using "3. temp/firstexp_windowed_p2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
drop if g_wave == 2
gen byte D_treat = (wave_num >= g_wave) & g_wave >= 3

gen _s05 = mblphn if wave_num == 2
bysort id_parent_2005: egen sig05 = max(_s05)
drop if missing(sig05)
gen str2 prov2 = substr(id_parent_2005, 1, 2)
egen prov_id2 = group(prov2)
egen pw = group(prov_id2 wave_num)

* Sel beda-ketiga. sigw menyerap tren kelompok sinyal secara nasional; sigpw
* menyerapnya di dalam tiap provinsi, yang lebih menuntut.
egen sigw  = group(sig05 wave_num)
egen sigpw = group(sig05 prov_id2 wave_num)

qui su sig05 if wave_num == 2
di as text _n "  RESULT share_signal_2005 = " %6.4f r(mean) "   desa = " r(N)
qui tab sig05, missing
di as text "  sig05 biner: nilai berbeda = " r(r)

*-------------------------------------------------------------------------------
* Estimasi
*-------------------------------------------------------------------------------
tempname pf
postfile `pf' str16 outcome str6 spec byte isddd double bint seint pint n ///
    using "3. temp/signal_ddd_nb2005.dta", replace

foreach y in conflict_any conflict_warga {
    forvalues s = 1/4 {
        if `s' == 1 {
            local ab "id_parent_2005 wave_num"
            local lab "S1"
            local dd 0
            local desc "desa + gelombang (bukan DDD, = 76 Panel A kol 1)"
        }
        if `s' == 2 {
            local ab "id_parent_2005 wave_num sigw"
            local lab "S2"
            local dd 1
            local desc "desa + gelombang + sig x gelombang (DDD)"
        }
        if `s' == 3 {
            local ab "id_parent_2005 pw"
            local lab "S3"
            local dd 0
            local desc "desa + prov x gelombang (bukan DDD, = 76 Panel A kol 2)"
        }
        if `s' == 4 {
            local ab "id_parent_2005 pw sigpw"
            local lab "S4"
            local dd 1
            local desc "desa + prov x gelombang + sig x prov x gelombang (DDD penuh)"
        }

        di _n _dup(78) "-"
        di "`y'  |  `lab'  |  `desc'"
        di _dup(78) "-"
        capture noisily reghdfe `y' c.D_treat##c.sig05, absorb(`ab') ///
            vce(cluster id_parent_2005)
        if _rc {
            di as error "  GAGAL `y' `lab' rc=" _rc
            post `pf' ("`y'") ("`lab'") (`dd') (.) (.) (.) (.)
            continue
        }
        local bi = _b[c.D_treat#c.sig05]
        local si = _se[c.D_treat#c.sig05]
        local pi = 2*normal(-abs(`bi'/`si'))
        di as text "    RESULT `y' `lab' inter = " %8.4f `bi' " (" %6.4f `si' ")  p = " %6.4f `pi' "  N = " e(N)
        * Efek di desa bersinyal, yang jadi angka yang dikutip naskah.
        capture quietly lincom D_treat + c.D_treat#c.sig05
        if !_rc di as text "    RESULT `y' `lab' withsig = " %8.4f r(estimate) " (" %6.4f r(se) ")  p = " %6.4f r(p)
        post `pf' ("`y'") ("`lab'") (`dd') (`bi') (`si') (`pi') (e(N))
    }
}
postclose `pf'

*-------------------------------------------------------------------------------
* Ringkasan: seberapa jauh interaksinya bergerak begitu tren kelompok dibebaskan.
*-------------------------------------------------------------------------------
use "3. temp/signal_ddd_nb2005.dta", clear
di _n _dup(78) "="
di "RINGKASAN"
di _dup(78) "="
list, noobs sepby(outcome)

foreach y in conflict_any conflict_warga {
    foreach pair in "S1 S2" "S3 S4" {
        local a : word 1 of `pair'
        local b : word 2 of `pair'
        qui su bint if outcome == "`y'" & spec == "`a'", meanonly
        local ba = r(mean)
        qui su bint if outcome == "`y'" & spec == "`b'", meanonly
        local bb = r(mean)
        qui su pint if outcome == "`y'" & spec == "`b'", meanonly
        local pb = r(mean)
        if missing(`ba') | missing(`bb') continue
        local keep = cond(`pb' < 0.05, "BERTAHAN", cond(`pb' < 0.10, "lemah   ", "RUNTUH  "))
        local ret = 100*`bb'/`ba'
        di as text "  RESULT `y' `a'->`b': " %8.4f `ba' " -> " %8.4f `bb' ///
            "   tersisa " %5.1f `ret' " persen   p = " %6.4f `pb' "   `keep'"
        * [2026-09-15] Kalau spesifikasi DDD tidak menolak, pertanyaan berikutnya
        * selalu sama: apakah itu karena efeknya tidak ada, atau karena
        * spesifikasi itu memang tidak sanggup mendeteksinya. MDE memisahkan
        * keduanya. Konvensi sama dengan 71b dan 82: daya 80 persen, uji dua sisi
        * 5 persen, yaitu 1,96 + 0,842 = 2,802 kali galat baku.
        qui su seint if outcome == "`y'" & spec == "`b'", meanonly
        local seb = r(mean)
        local mde = 2.802 * `seb'
        local rel = `mde' / abs(`bb')
        local verdict = cond(`mde' > abs(`bb'), "TIDAK BISA", "bisa      ")
        di as text "         MDE `b' = " %7.4f `mde' "  lawan estimasi " %8.4f `bb' ///
            "  yaitu " %5.1f `rel' " kali   `verdict' mendeteksi efek sebesar estimasinya sendiri"
    }
}

di _n _dup(78) "="
di "89_signal_moderator_ddd_nb2005.do  DONE  $S_DATE $S_TIME"
di _dup(78) "="
log close
