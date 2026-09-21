********************************************************************************
* 39_diffoutcome_eventstudy_nb2005.do
* Pra-tren untuk LUARAN YANG DISELISIHKAN, yaitu estimand yang sebenarnya
* dipertahankan paper.
*
* MASALAH. Paper dua kali menyatakan kontras komposisi "requires no pre-test"
* (main.tex:961 dan 1428). Untuk penggunaan sempitnya, menolak keruntuhan
* pelaporan yang seragam, itu benar. Sebagai ESTIMAT KAUSAL dari pergeseran
* komposisi, itu tidak benar: estimand yang diselisihkan tidak lolos dari syarat
* pra-tren, ia MENUKARNYA. Yang relevan adalah pra-tren selisihnya, dan pra-tren
* theft sendiri gagal (-0.043, p=0.04).
*
* YANG DIHITUNG. Event study atas Delta = theft - warga dan Delta = theft -
* komposit pada sampel bersama, dengan uji pra-tren gabungan. Kalau pra-tren
* selisihnya lolos, klaim paper menjadi fakta terhitung, bukan framing. Kalau
* gagal, paper harus menyatakannya, dan itu lebih baik diketahui sekarang.
*
* CATATAN DESAIN. Gelombang kejahatan hanya ALL SEVEN waves 2005-2024 [comment corrected 2026-09-21; the old five-wave claim was an extraction bug, not a survey fact], jadi
* waktu peristiwa TIDAK berurutan. Itu membatasi apa yang bisa dituntut dari
* diagnostik ini, dan dilaporkan apa adanya.
*
* Output: 2. log/39_diffoutcome_eventstudy_nb2005.log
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
log using "2. log/39_diffoutcome_eventstudy_nb2005.log", replace text

di as text "==== Pra-tren luaran yang diselisihkan ===="
di as text " Date: $S_DATE $S_TIME"

* luaran kejahatan berasal dari CSV, bukan dari dta panel (lihat 15_common_sample)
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
drop if missing(conflict_any) | missing(crime_theft) | missing(conflict_warga)

gen str2 prov2 = substr(id_parent_2005,1,2)
egen prov = group(prov2)
drop if g_wave == 2
gen rel = wave_num - g_wave if g_wave > 0

di as text _newline "  sebaran waktu peristiwa pada sampel bersama:"
tab rel, missing

* dua luaran selisih
gen d_tw = crime_theft - conflict_warga     // theft - warga (estimand level guncangan)
gen d_tc = crime_theft - conflict_any       // theft - komposit (celah sampel bersama)

* dummy waktu peristiwa dengan bin ujung, referensi rel = -1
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

foreach y in d_tw d_tc {
    di as text _newline(2) _dup(78) "="
    di as text "SELISIH: `y'"
    di as text _dup(78) "="

    * (1) FE desa + gelombang
    local rhs
    foreach k of local PRE {
        local a = -(`k')
        local rhs `rhs' lead`a'
    }
    foreach k of local POST {
        local rhs `rhs' lag`k'
    }
    capture noisily reghdfe `y' `rhs', absorb(village_code wave_num) vce(cluster village_code)
    if !_rc {
        local pretest
        foreach k of local PRE {
            local a = -(`k')
            local pretest `pretest' lead`a'
        }
        capture test `pretest'
        if !_rc di as text "  RESULT `y' wave-FE joint pretrend: F=" %7.3f r(F) "  p=" %6.4f r(p)
    }

    * (2) FE desa + provinsi x gelombang
    capture noisily reghdfe `y' `rhs', absorb(village_code prov#wave_num) vce(cluster village_code)
    if !_rc {
        capture test `pretest'
        if !_rc di as text "  RESULT `y' provwave joint pretrend: F=" %7.3f r(F) "  p=" %6.4f r(p)
        di as text "  koefisien pasca-paparan:"
        foreach k of local POST {
            di as text "    lag`k' = " %8.5f _b[lag`k'] "  (se " %7.5f _se[lag`k'] ")"
        }
    }
}

di as text _newline "==== DONE ===="
log close
