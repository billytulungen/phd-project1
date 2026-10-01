********************************************************************************
* 15_common_sample_mechanism_nb2005.do
* COMMON-SAMPLE composition test (referee P3): estimate communal conflict, theft,
* robbery, and assault on the IDENTICAL villages, waves, controls (none), and
* absorbing D_treat, then FORMALLY test whether the treatment effect differs
* across outcomes (H0: beta_theft = beta_communal). Crime outcomes exist in
* all seven waves (the module is fielded throughout; see auxiliary/crimewaves.do),
* so all four outcomes are restricted to
* those five waves and the same villages.
* Method: stack the four outcomes long; a single reghdfe with outcome-interacted
* village and wave fixed effects reproduces four separate no-controls absorbing
* regressions but permits cross-outcome tests with SEs clustered at the village
* (accounting for the correlation of a village's four outcomes).
* Input:  4. cleandata/podes_mmi_p2005_b2005.dta, 3. temp/mech_fresh_p2005.csv,
*         3. temp/firstexp_windowed_p2005.dta
* Output: 2. log/15_common_sample_mechanism_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
* [2026-09-21] crime module is fielded in ALL SEVEN waves; see
* 1. dofiles/auxiliary/crimewaves.do. Override the global to reproduce the
* retired five-wave sample.
if "$CRIMEWAVES" == "" global CRIMEWAVES 2005, 2008, 2011, 2014, 2018, 2021, 2024
set more off
capture log close
* Akar proyek: hormati variabel lingkungan PROJECT_ROOT bila diset, jika tidak
* pakai jalur penulis. Ditambahkan 2026-08-25 supaya replikator tidak perlu
* menyunting ratusan berkas. CATATAN: Stata membaca env lewat sintaks
* `: environment NAMA`; "$PROJECT_ROOT" adalah makro global Stata, bukan env.
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/15_common_sample_mechanism_nb2005.log", replace text

di as text "==== Common-sample composition test — $S_DATE $S_TIME ===="

* crime outcomes (id_parent_2005 x year_podes)
import delimited "3. temp/mech_fresh_p2005.csv", clear stringcols(1)
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
foreach v in crime_theft crime_robbery crime_assault {
    capture confirm variable `v'
    if _rc gen `v' = .
}
keep id_parent_2005 year_podes crime_theft crime_robbery crime_assault
tempfile crime
save `crime'

use "4. cleandata/podes_mmi_p2005_b2005.dta", clear
keep if in_sample == 1
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024
merge m:1 id_parent_2005 using "3. temp/firstexp_windowed_p2005.dta", keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen byte D_treat = (wave_num >= g_wave) & g_wave >= 2
merge 1:1 id_parent_2005 year_podes using `crime', keep(master match) nogenerate

* common sample: waves where crime is observed AND all four outcomes present
gen byte crimewave = inlist(year_podes, $CRIMEWAVES)
keep if crimewave == 1
rename conflict_any   y1        // communal composite (collective, violent)
rename crime_theft    y2        // theft (individual, economic)
rename crime_robbery  y3        // robbery (property, violent)
rename crime_assault  y4        // assault (individual, violent)
rename conflict_warga y5        // warga: definition-stable communal subtype
keep id_parent_2005 village_code wave_num D_treat y1 y2 y3 y4 y5
* keep only rows with all five outcomes non-missing (a truly common sample)
drop if missing(y1) | missing(y2) | missing(y3) | missing(y4) | missing(y5)
di as text "  common-sample village-waves (all 5 outcomes present): N=" _N
qui levelsof village_code
di as text "  villages = " r(r)

di as text ""
di as text "==== baseline means (common sample) ===="
summ y1 y2 y3 y4 y5

* ================================================================
* Added 2026-07-28: build tab_composition_common_nb2005.tex.
* Everything below runs on the WIDE common sample (y1..y5, D_treat)
* before the reshape to long, so it must come before "reshape long".
* ================================================================
local outnames communal theft robbery assault warga

di as text ""
di as text "==== per-outcome baseline means (D_treat==0 not required; table" ///
    " uses the unconditional common-sample mean already computed above) ===="
forvalues j = 1/5 {
    quietly summarize y`j'
    scalar bmean`j' = r(mean)
}

* ---- Westfall--Young FWER across the 5-outcome family (native reghdfe) ----
di as text ""
di as text "==== WESTFALL-YOUNG FWER adjusted p-values (5-outcome family) ===="
* [2026-07-29] CACHE. wyoung dengan 500 replikasi x 5 regresi reghdfe pada
* ~300rb observasi tidak selesai dalam 3 jam, sehingga langkah ini menyandera
* setiap run master. Perhitungan mahal tidak boleh berada di dalam pengekspor
* tabel: hitung SEKALI, simpan, lalu baca. Untuk memaksa hitung ulang, hapus
* 3. temp/wyoung_fwer_cache.dta (atau set global FORCE_WYOUNG = 1).
local need_wy = 1
local have_wy = 1
if "$FORCE_WYOUNG" != "1" {
    capture confirm file "3. temp/wyoung_fwer_cache.dta"
    if !_rc {
        preserve
            use "3. temp/wyoung_fwer_cache.dta", clear
            mkmat c1 c2 c3 c4 c5, matrix(W_fwer)
        restore
        local need_wy = 0
        di as text "  W_fwer dibaca dari cache (3. temp/wyoung_fwer_cache.dta)"
    }
    else {
        * [2026-09-13] Cabang CACHE HILANG. Sebelumnya cabang ini jatuh diam-diam
        * ke perhitungan wyoung 500 replikasi di bawah, persis yang dilarang
        * catatan di atas: satu langkah menyandera seluruh run master berjam-jam,
        * dan pada mesin ini ia memenuhi disk lalu mati r(603). Cabang CACHE BASI
        * sudah dijaga gerbang WYOUNG_RECOMPUTE untuk alasan yang sama sejak
        * 2026-09-11, tetapi cabang HILANG tidak pernah ikut dijaga. Sekarang
        * kolom FWER dikosongkan dan pekerjaan mahal itu harus diminta eksplisit.
        local need_wy = 0
        local have_wy = 0
        matrix W_fwer = J(5, 5, .)
        di as error "  cache wyoung TIDAK ADA di 3. temp/wyoung_fwer_cache.dta."
        di as error "  Kolom FWER dikosongkan. Hitung terpisah dengan FORCE_WYOUNG=1"
        di as error "  (butuh ruang disk lapang: run 13 Sep mati r(603) karena disk penuh)."
    }
}
if `need_wy' {
    di as text "  menghitung wyoung 500 replikasi -- INI LAMA (berjam-jam)..."
    wyoung y1 y2 y3 y4 y5, ///
        cmd("reghdfe OUTCOMEVAR D_treat, absorb(village_code wave_num) vce(cluster village_code)") ///
        familyp(D_treat) cluster(village_code) reps(500) seed(42)
    matrix W_fwer = r(table)
    preserve
        clear
        svmat W_fwer, names(c)
        save "3. temp/wyoung_fwer_cache.dta", replace
    restore
    di as text "  W_fwer disimpan ke cache"
}
di as text "  W_fwer (rows y1..y5 in order; col 4 = pwyoung):"
matrix list W_fwer

* ---- per-outcome p-values for Benjamini--Hochberg FDR ----
forvalues j = 1/5 {
    quietly reghdfe y`j' D_treat, absorb(village_code wave_num) vce(cluster village_code)
    scalar bD`j' = _b[D_treat]
    scalar pD`j' = 2*ttail(e(df_r), abs(_b[D_treat]/_se[D_treat]))
}

*-------------------------------------------------------------------------------
* PENJAGA KESEGARAN CACHE. Ditambahkan 2026-09-11.
*
* Cache di atas dibaca tanpa syarat, dan itu cacat: cache bertanggal 8 Agustus
* tetap terpakai sesudah panel dibangun ulang 10 September, sehingga tabel
* mencetak baris FWER dari sampel LAMA di sebelah koefisien dari sampel BARU.
* Terukur: cache menyimpan -0,015167 / 0,057588 / -0,013662 sementara estimasi
* berlaku -0,0166 / 0,0522 / -0,0147, dan untuk warga FWER (0,10) dan FDR
* (0,041) jadi berseberangan terhadap ambang 5 persen di dalam satu tabel.
*
* Kolom c1 cache adalah koefisien yang ia hitung, jadi kesegarannya bisa diuji
* langsung. Kalau tidak cocok, cache dibuang dan wyoung dihitung ulang; itu
* memang berjam-jam, tetapi hanya terjadi ketika sampelnya memang berubah.
*-------------------------------------------------------------------------------
if `have_wy' {
matrix BNOW = J(5, 1, .)
matrix BNOW[1,1] = bD1
matrix BNOW[2,1] = bD2
matrix BNOW[3,1] = bD3
matrix BNOW[4,1] = bD4
matrix BNOW[5,1] = bD5
scalar wy_gap = 0
forvalues j = 1/5 {
    scalar wy_gap = max(scalar(wy_gap), abs(W_fwer[`j',1] - BNOW[`j',1]))
}
di as text "  selisih maksimum koefisien cache lawan sampel sekarang = " %10.7f scalar(wy_gap)
if scalar(wy_gap) > 1e-6 {
    di as error "  CACHE wyoung BASI. Baris FWER TIDAK boleh dipakai bersama koefisien ini."
    matrix list W_fwer
    matrix list BNOW
    * Default: kosongkan kolom FWER supaya tabel menampilkan sel kosong, BUKAN
    * angka dari sampel lain. Menghitung ulang wyoung memakan berjam-jam, jadi
    * itu dijalankan terpisah lewat WYOUNG_RECOMPUTE = 1, bukan diam-diam di
    * tengah run master.
    if "$WYOUNG_RECOMPUTE" == "1" {
        di as error "  WYOUNG_RECOMPUTE=1: menghitung ulang. Ini berjam-jam."
        capture erase "3. temp/wyoung_fwer_cache.dta"
        wyoung y1 y2 y3 y4 y5, ///
            cmd("reghdfe OUTCOMEVAR D_treat, absorb(village_code wave_num) vce(cluster village_code)") ///
            familyp(D_treat) cluster(village_code) reps(500) seed(42)
        matrix W_fwer = r(table)
        preserve
            clear
            svmat double W_fwer, names(c)
            save "3. temp/wyoung_fwer_cache.dta", replace
        restore
        di as text "  W_fwer dihitung ulang dan disimpan."
    }
    else {
        forvalues j = 1/5 {
            matrix W_fwer[`j',4] = .
        }
        di as error "  Kolom FWER dikosongkan. Jalankan ulang dengan WYOUNG_RECOMPUTE=1."
    }
}
else {
    di as text "  cache wyoung SEGAR (koefisien cocok dengan sampel sekarang)."
}
}
else {
    di as text "  uji kesegaran dilewati: tidak ada cache untuk diuji."
}

di as text ""
di as text "==== BENJAMINI-HOCHBERG FDR q-values ===="
preserve
clear
set obs 5
gen str10 nm = ""
gen double p = .
forvalues j = 1/5 {
    local nm : word `j' of `outnames'
    replace nm = "`nm'" in `j'
    replace p = scalar(pD`j') in `j'
}
sort p
gen rank = _n
gen double bh = p*5/rank
gen double qval = bh
replace qval = 1 if qval > 1
forvalues i = 4(-1)1 {
    replace qval = qval[`i'+1] if qval[`i'] > qval[`i'+1] in `i'
}
list nm p rank qval, noobs
forvalues j = 1/5 {
    local nm : word `j' of `outnames'
    qui summarize qval if nm == "`nm'"
    scalar q`j' = r(mean)
}
restore

* ---- per-outcome eststo (columns of tab_composition_common_nb2005) ----
label variable D_treat "Absorbing \$D_{treat}\$"
eststo clear
forvalues j = 1/5 {
    local nm : word `j' of `outnames'
    eststo `nm': reghdfe y`j' D_treat, absorb(village_code wave_num) vce(cluster village_code)
    estadd scalar fwerp    = W_fwer[`j',4]
    estadd scalar fdrq     = q`j'
    estadd scalar basemean = bmean`j'
}

* stack outcomes long
gen str4 kabu = substr(id_parent_2005, 1, 4)
egen kab_id = group(kabu)
reshape long y, i(village_code wave_num) j(outcome)
label define oc 1 "communal" 2 "theft" 3 "robbery" 4 "assault" 5 "warga"
label values outcome oc

* stacked regression = four separate no-controls absorbing regressions
di as text ""
di as text "==== stacked, outcome-interacted FE (= separate regressions) ===="
reghdfe y ibn.outcome#c.D_treat, absorb(outcome#village_code outcome#wave_num) ///
    noconstant vce(cluster village_code)

di as text ""
di as text "  outcome-specific D_treat effects:"
di as text "   communal = " %8.4f _b[1.outcome#c.D_treat] " (SE " %6.4f _se[1.outcome#c.D_treat] ")"
di as text "   theft    = " %8.4f _b[2.outcome#c.D_treat] " (SE " %6.4f _se[2.outcome#c.D_treat] ")"
di as text "   robbery  = " %8.4f _b[3.outcome#c.D_treat] " (SE " %6.4f _se[3.outcome#c.D_treat] ")"
di as text "   assault  = " %8.4f _b[4.outcome#c.D_treat] " (SE " %6.4f _se[4.outcome#c.D_treat] ")"
di as text "   warga    = " %8.4f _b[5.outcome#c.D_treat] " (SE " %6.4f _se[5.outcome#c.D_treat] ")"

di as text ""
di as text "==== FORMAL composition tests (cross-outcome, village-clustered) ===="
di as text "  H0: theft == communal"
test 2.outcome#c.D_treat = 1.outcome#c.D_treat
di as text "  RESULT theft_vs_communal: F=" %8.3f r(F) "  p=" %6.4f r(p) ///
    "  diff=" %8.4f (_b[2.outcome#c.D_treat]-_b[1.outcome#c.D_treat])
scalar F_theft_communal    = r(F)
scalar p_theft_communal    = r(p)
scalar diff_theft_communal = (_b[2.outcome#c.D_treat]-_b[1.outcome#c.D_treat])

di as text "  H0: theft == warga (definition-stable subtype)"
test 2.outcome#c.D_treat = 5.outcome#c.D_treat
di as text "  RESULT theft_vs_warga: F=" %8.3f r(F) "  p=" %6.4f r(p) ///
    "  diff=" %8.4f (_b[2.outcome#c.D_treat]-_b[5.outcome#c.D_treat])
scalar F_theft_warga    = r(F)
scalar p_theft_warga    = r(p)
scalar diff_theft_warga = (_b[2.outcome#c.D_treat]-_b[5.outcome#c.D_treat])

di as text "  H0: theft == assault"
test 2.outcome#c.D_treat = 4.outcome#c.D_treat
di as text "  RESULT theft_vs_assault: F=" %8.3f r(F) "  p=" %6.4f r(p)
scalar F_theft_assault = r(F)
scalar p_theft_assault = r(p)

di as text "  H0: theft == robbery (satu-satunya perbandingan yang DITANDAI teori:"
di as text "      teori menyatakan perampokan harus naik LEBIH SEDIKIT daripada pencurian)"
test 2.outcome#c.D_treat = 3.outcome#c.D_treat
di as text "  RESULT theft_vs_robbery: F=" %8.3f r(F) "  p=" %6.4f r(p) ///
    "  diff=" %8.4f (_b[2.outcome#c.D_treat]-_b[3.outcome#c.D_treat])
scalar F_theft_robbery = r(F)
scalar p_theft_robbery = r(p)

di as text "  H0: assault == communal"
test 4.outcome#c.D_treat = 1.outcome#c.D_treat
di as text "  RESULT assault_vs_communal: F=" %8.3f r(F) "  p=" %6.4f r(p)
scalar F_assault_communal = r(F)
scalar p_assault_communal = r(p)

di as text ""
di as text "==== SPATIAL robustness: KABUPATEN-clustered composition test ===="
reghdfe y ibn.outcome#c.D_treat, absorb(outcome#village_code outcome#wave_num) ///
    noconstant vce(cluster kab_id)
di as text "  kabu-clustered: communal=" %8.4f _b[1.outcome#c.D_treat] " (SE " %6.4f _se[1.outcome#c.D_treat] ")" ///
    "  theft=" %8.4f _b[2.outcome#c.D_treat] " (SE " %6.4f _se[2.outcome#c.D_treat] ")" ///
    "  warga=" %8.4f _b[5.outcome#c.D_treat] " (SE " %6.4f _se[5.outcome#c.D_treat] ")"
test 2.outcome#c.D_treat = 1.outcome#c.D_treat
di as text "  RESULT theft_vs_communal_KABU: F=" %8.3f r(F) "  p=" %6.4f r(p)
scalar F_theft_communal_kabu = r(F)
scalar p_theft_communal_kabu = r(p)
test 2.outcome#c.D_treat = 5.outcome#c.D_treat
di as text "  RESULT theft_vs_warga_KABU: F=" %8.3f r(F) "  p=" %6.4f r(p)
scalar F_theft_warga_kabu = r(F)
scalar p_theft_warga_kabu = r(p)
test 2.outcome#c.D_treat = 3.outcome#c.D_treat
di as text "  RESULT theft_vs_robbery_KABU: F=" %8.3f r(F) "  p=" %6.4f r(p)
scalar F_theft_robbery_kabu = r(F)
scalar p_theft_robbery_kabu = r(p)

* ================================================================
* Export tab_composition_common_nb2005.tex (added 2026-07-28).
* Uses the 5 eststo models (communal theft robbery assault warga) built
* above on the wide common sample, augmented with fwerp/fdrq/basemean,
* plus the cross-outcome F-tests computed just above (village- and
* kabupaten-clustered) for the table notes.
* ================================================================
local fmt_Ftc    : display %8.2f F_theft_communal
local fmt_ptc    : display %6.3f p_theft_communal
local fmt_Ftw    : display %8.2f F_theft_warga
local fmt_ptw    : display %6.3f p_theft_warga
local fmt_Fta    : display %8.2f F_theft_assault
local fmt_pta    : display %6.3f p_theft_assault
local fmt_Ftck   : display %8.2f F_theft_communal_kabu
local fmt_ptck   : display %6.3f p_theft_communal_kabu
local fmt_Ftwk   : display %8.2f F_theft_warga_kabu
local fmt_ptwk   : display %6.3f p_theft_warga_kabu
local fmt_Ftr    : display %8.2f F_theft_robbery
local fmt_ptr    : display %6.3f p_theft_robbery
local fmt_Ftrk   : display %8.2f F_theft_robbery_kabu
local fmt_ptrk   : display %6.3f p_theft_robbery_kabu

* [2026-09-14] Baris FWER hanya dicetak kalau BENAR-BENAR terisi. Tanpa cache
* wyoung, W_fwer adalah matriks titik dan esttab tetap mencetak barisnya sebagai
* lima titik, sementara catatan tabel terus menggambarkannya seolah terhitung
* dengan 500 resampling. Itu bukan kolom kosong yang jujur, melainkan kolom yang
* tampak sudah dihitung. Sekarang barisnya hilang kalau kosong, dan catatannya
* ikut menyesuaikan.
local _statlist "fwerp fdrq basemean N"
local _statfmt  "%9.2f %9.3f %9.3f %9.0fc"
local _statlab  `""FWER p (Westfall-Young)" "FDR q (Benjamini-Hochberg)" "Baseline mean" "Observations""'
if missing(W_fwer[1,4]) {
    di as text "  FWER kosong: barisnya TIDAK dicetak ke tabel."
    local _statlist "fdrq basemean N"
    local _statfmt  "%9.3f %9.3f %9.0fc"
    local _statlab  `""FDR q (Benjamini-Hochberg)" "Baseline mean" "Observations""'
}
local _fwernote  "all waves. FWER p is the Westfall--Young step-down family-wise error-rate correction"
local _fwernote2 "(500 village-block bootstrap resamples, seed 42); FDR q is the Benjamini--Hochberg"
if missing(W_fwer[1,4]) {
    local _fwernote  "all waves. Only the Benjamini--Hochberg false-discovery-rate correction is reported here."
    local _fwernote2 "FDR q is the Benjamini--Hochberg"
}

esttab communal theft robbery assault warga using "5. output/tables/tab_composition_common_nb2005.tex", replace ///
    booktabs label mtitles("Communal" "Theft" "Robbery" "Assault" "Warga") ///
    keep(D_treat) b(4) se(4) star(* 0.1 ** 0.05 *** 0.01) ///
    stats(`_statlist', fmt(`_statfmt') ///
        labels(`_statlab')) ///
    nonotes addnotes( ///
        "Each column is a separate absorbing regression (village and wave fixed effects, no" ///
        "controls); with outcome-interacted effects and village clusters these coefficients" ///
        "equal those of the stacked model used for the cross-outcome tests. Each regresses the outcome on window-aligned exposure D_treat, on the common" ///
        "sample of all seven crime-module waves (2005--2024), restricted to" ///
        "village-waves where all five outcomes are non-missing. Communal is the collective" ///
        "violent composite; Theft is individual economic crime; Robbery is property crime" ///
        "with violence; Assault is individual violent crime; Warga is the" ///
        "civilian-versus-civilian communal subtype whose survey definition is stable across" ///
        "`_fwernote'" ///
        "`_fwernote2'" ///
        "false-discovery-rate value computed on the five per-outcome p-values. Formal" ///
        "cross-outcome composition tests, village-clustered, from the outcome-interacted" ///
        "stacked model on this same sample: theft vs.\ communal F=`fmt_Ftc' p=`fmt_ptc';" ///
        "theft vs.\ warga F=`fmt_Ftw' p=`fmt_ptw'; theft vs.\ assault F=`fmt_Fta'" ///
        "p=`fmt_pta'; theft vs.\ robbery F=`fmt_Ftr' p=`fmt_ptr', the comparison the" ///
        "framework signs. Kabupaten-clustered robustness: theft vs.\ communal F=`fmt_Ftck'" ///
        "p=`fmt_ptck'; theft vs.\ warga F=`fmt_Ftwk' p=`fmt_ptwk'; theft vs.\ robbery" ///
        "F=`fmt_Ftrk' p=`fmt_ptrk'. Standard errors clustered at the village level in" ///
        "parentheses. * p\$<\$0.1, ** p\$<\$0.05, *** p\$<\$0.01")

capture confirm file "5. output/tables/tab_composition_common_nb2005.tex"
if _rc {
    di as error _newline "  GAGAL: tab_composition_common_nb2005.tex tidak terbentuk"
}
else {
    di as text _newline "  tabel terkonfirmasi: 5. output/tables/tab_composition_common_nb2005.tex"
}

di as text "15_common_sample_mechanism_nb2005.do DONE $S_DATE $S_TIME"
log close
