********************************************************************************
* 37_pretrend_decomp_nb2005.do
* MENGAPA uji Wald gabungan pra-perlakuan menolak, dan apakah penolakannya fatal.
*
* MASALAH YANG DIJAWAB. Di bawah FE gelombang konvensional, uji Wald gabungan
* atas seluruh sel ATT(g,t) pra-perlakuan MENOLAK untuk kedua luaran:
* chi2(15)=42,9 (p<0,001) komposit dan chi2(15)=29,4 (p=0,014) warga. Rata-rata
* lead tidak signifikan, dan spesifikasi preferensi provinsi x gelombang lolos
* (p=0,46 dan 0,71). Referee menilai ini batas kredibilitas identifikasi, dan
* menambah estimator ketujuh tidak menjawabnya.
*
* Yang MENJAWAB adalah menginterogasi diagnostiknya sendiri:
*   (1) sel mana yang menyumbang penolakan, diukur lewat z^2 tiap sel;
*   (2) apakah penolakan terkonsentrasi pada satu kohort atau menyebar;
*   (3) bila satu kohort dibuang, apakah uji lolos DAN efeknya bertahan.
*
* Kalau terkonsentrasi dan efeknya bertahan, penolakan itu terdiagnosis, bukan
* fatal. Kalau menyebar, paper harus mengatakannya apa adanya. Skrip ini
* ditulis untuk bisa memberi jawaban KEDUA-DUANYA, bukan hanya yang menyenangkan.
*
* Output: 2. log/37_pretrend_decomp_nb2005.log
********************************************************************************
version 19
clear all
unicode encoding set "utf-8"
set more off
capture log close
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/37_pretrend_decomp_nb2005.log", replace text

di as text "==== Dekomposisi penolakan pra-tren gabungan ===="
di as text " Date: $S_DATE $S_TIME"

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
drop if g_wave == 2

foreach y in conflict_any conflict_warga {
    di as text _newline(2) _dup(78) "="
    di as text "OUTCOME: `y'"
    di as text _dup(78) "="

    * (A) benchmark penuh: FE gelombang, seluruh kohort
    set seed 42
    capture noisily csdid `y', ivar(village_code) time(wave_num) gvar(g_wave) ///
        method(dripw) notyet long2
    if _rc {
        di as error "  csdid FAILED rc=" _rc
        continue
    }
    csdid_estat simple
    matrix S = r(table)
    di as text "  RESULT `y' FULL ATT: b=" %8.4f S[1,1] "  p=" %6.4f S[4,1]
    csdid_estat pretrend
    di as text "  RESULT `y' FULL pretrend: chi2=" %8.2f r(chi2) "  df=" r(df) "  p=" %6.4f r(p)

    * (B) buang tiap kohort bergiliran: apakah penolakan terkonsentrasi?
    quietly levelsof g_wave if g_wave > 2, local(GS)
    foreach g of local GS {
        preserve
        quietly drop if g_wave == `g'
        set seed 42
        capture noisily csdid `y', ivar(village_code) time(wave_num) gvar(g_wave) ///
            method(dripw) notyet long2
        if _rc {
            di as error "  drop g=`g': csdid FAILED rc=" _rc
            restore
            continue
        }
        csdid_estat simple
        matrix S2 = r(table)
        local att = S2[1,1]
        local pat = S2[4,1]
        capture csdid_estat pretrend
        if !_rc {
            di as text "  RESULT `y' drop g=`g': ATT=" %8.4f `att' " (p=" %5.3f `pat' ")" ///
                "   pretrend chi2=" %7.2f r(chi2) " df=" r(df) " p=" %6.4f r(p)
        }
        restore
    }
}

di as text _newline "==== DONE ===="
log close
