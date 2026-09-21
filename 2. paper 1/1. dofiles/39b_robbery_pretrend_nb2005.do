********************************************************************************
* 39b_robbery_pretrend_nb2005.do
*
* MASALAH. Perampokan memikul beban argumen di paper: cerita "motif naik"
* memprediksi pencurian dan perampokan bergerak bersama, jadi margin perampokan
* itulah yang memisahkan cerita itu dari cerita kami. Tetapi tidak ada satu pun
* uji pra-tren yang dilaporkan untuk perampokan, entah pada levelnya maupun pada
* selisihnya. Preseden literatur jelas menuntutnya: Murillo dkk. (2024)
* menjalankan event study terpisah untuk kelima jenis kejahatan dan menolak
* menafsirkan tiga yang gagal secara kausal; Garcia Hombrados (2020, JEBO)
* menampilkan blok "Lead var. (Parallel trends)" untuk setiap luaran mekanisme.
*
* YANG DIHITUNG. Struktur, sampel, efek tetap, dan klaster persis sama dengan
* 39_diffoutcome_eventstudy_nb2005.do, ditambah:
*   (a) d_tr = theft - robbery. Ini estimand yang sebenarnya ditandai teori,
*       karena teori hanya menandai perbandingannya, bahwa perampokan harus naik
*       lebih sedikit daripada pencurian, bukan level perampokan.
*   (b) level crime_robbery dan crime_assault, sebagai pelengkap.
*   (c) d_tc diulang sebagai kontrol replikasi terhadap 39.
* Lead individual dilaporkan, bukan hanya uji gabungan, supaya kelihatan lead
* mana yang menggerakkan penolakan kalau ada.
*
* CATATAN DESAIN. Gelombang kejahatan hanya ALL SEVEN waves 2005-2024 [comment corrected 2026-09-21; the old five-wave claim was an extraction bug, not a survey fact], jadi
* waktu peristiwa tidak berurutan. Batas itu berlaku sama untuk semua luaran di
* sini dan dilaporkan apa adanya.
*
* Output: 2. log/39b_robbery_pretrend_nb2005.log
********************************************************************************
version 19
clear all
* [2026-09-21] crime module is fielded in ALL SEVEN waves; see
* 1. dofiles/auxiliary/crimewaves.do. Override the global to reproduce the
* retired five-wave sample.
if "$CRIMEWAVES" == "" global CRIMEWAVES 2005, 2008, 2011, 2014, 2018, 2021, 2024
unicode encoding set "utf-8"
set more off
capture log close
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/39b_robbery_pretrend_nb2005.log", replace text

di as text "==== Pra-tren perampokan, penganiayaan, dan selisih theft-robbery ===="
di as text " Date: $S_DATE $S_TIME"

tempfile crime
import delimited "3. temp/mech_fresh_p2005.csv", clear stringcols(1)
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
keep id_parent_2005 year_podes crime_theft crime_robbery crime_assault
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
merge m:1 id_parent_2005 using "3. temp/firstexp_windowed_p2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)

merge 1:1 id_parent_2005 year_podes using `crime', keep(master match) nogenerate
keep if inlist(year_podes, $CRIMEWAVES)

* sampel bersama IDENTIK dengan 39: butuh komposit, theft, dan warga tidak hilang,
* ditambah robbery dan assault karena keduanya dipakai di sini.
drop if missing(conflict_any) | missing(crime_theft) | missing(conflict_warga)
drop if missing(crime_robbery) | missing(crime_assault)

gen str2 prov2 = substr(id_parent_2005,1,2)
egen prov = group(prov2)
drop if g_wave == 2
gen rel = wave_num - g_wave if g_wave > 0

qui count
di as text _newline "  N baris sampel bersama = " r(N)
di as text "  sebaran waktu peristiwa:"
tab rel, missing

gen d_tr = crime_theft - crime_robbery      // ESTIMAND YANG DITANDAI TEORI
gen d_tc = crime_theft - conflict_any       // kontrol replikasi terhadap 39

quietly levelsof rel if rel < -1 & !mi(rel), local(PRE)
quietly levelsof rel if rel >= 0 & !mi(rel), local(POST)
di as text "  lead tersedia: `PRE'   lag tersedia: `POST'"

foreach k of local PRE {
    local a = -(`k')
    gen byte lead`a' = (rel == `k') if !mi(rel)
    replace lead`a' = 0 if mi(lead`a')
}
foreach k of local POST {
    gen byte lag`k' = (rel == `k') if !mi(rel)
    replace lag`k' = 0 if mi(lag`k')
}

local rhs
foreach k of local PRE {
    local a = -(`k')
    local rhs `rhs' lead`a'
}
foreach k of local POST {
    local rhs `rhs' lag`k'
}
local pretest
foreach k of local PRE {
    local a = -(`k')
    local pretest `pretest' lead`a'
}

foreach y in d_tr crime_robbery crime_assault d_tc {
    di as text _newline(2) _dup(78) "="
    di as text "LUARAN: `y'"
    di as text _dup(78) "="
    qui summarize `y' if rel == -1
    di as text "  rata-rata pada rel = -1 : " %8.5f r(mean) "   N = " r(N)

    * (1) FE desa + gelombang
    capture noisily reghdfe `y' `rhs', absorb(village_code wave_num) vce(cluster village_code)
    if !_rc {
        di as text "  --- FE desa + gelombang ---"
        foreach k of local PRE {
            local a = -(`k')
            di as text "    RESULT `y' waveFE lead`a' = " %9.5f _b[lead`a'] ///
                "  (se " %8.5f _se[lead`a'] ")  p = " %6.4f 2*ttail(e(df_r), abs(_b[lead`a']/_se[lead`a']))
        }
        capture test `pretest'
        if !_rc di as text "    RESULT `y' waveFE joint pretrend: F=" %7.3f r(F) "  p=" %6.4f r(p)
    }

    * (2) FE desa + provinsi x gelombang  (spesifikasi preferensi paper)
    capture noisily reghdfe `y' `rhs', absorb(village_code prov#wave_num) vce(cluster village_code)
    if !_rc {
        di as text "  --- FE desa + provinsi x gelombang (preferensi) ---"
        foreach k of local PRE {
            local a = -(`k')
            di as text "    RESULT `y' provwave lead`a' = " %9.5f _b[lead`a'] ///
                "  (se " %8.5f _se[lead`a'] ")  p = " %6.4f 2*ttail(e(df_r), abs(_b[lead`a']/_se[lead`a']))
        }
        capture test `pretest'
        if !_rc di as text "    RESULT `y' provwave joint pretrend: F=" %7.3f r(F) "  p=" %6.4f r(p)
        foreach k of local POST {
            di as text "    RESULT `y' provwave lag`k' = " %9.5f _b[lag`k'] "  (se " %8.5f _se[lag`k'] ")"
        }
    }
}

*-------------------------------------------------------------------------------
* Estimasi absorbing sederhana untuk keempat luaran, sebagai rujukan besaran.
*-------------------------------------------------------------------------------
di _newline(2) _dup(78) "="
di "EFEK ABSORBING PADA SAMPEL YANG SAMA (rujukan besaran)"
di _dup(78) "="
gen byte D_treat = (wave_num >= g_wave) & g_wave >= 3
foreach y in crime_theft crime_robbery crime_assault d_tr {
    qui reghdfe `y' D_treat, absorb(village_code prov#wave_num) vce(cluster village_code)
    di as text "    RESULT absorbing `y' = " %9.5f _b[D_treat] "  (se " %8.5f _se[D_treat] ")  p = " ///
        %6.4f 2*ttail(e(df_r), abs(_b[D_treat]/_se[D_treat])) "  N = " e(N)
}

di as text _newline "==== DONE ===="
log close
