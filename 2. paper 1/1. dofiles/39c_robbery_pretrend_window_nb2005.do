********************************************************************************
* 39c_robbery_pretrend_window_nb2005.do
*
* 39b menemukan pra-tren d_tr (theft - robbery) dan level perampokan MENOLAK.
* Tetapi pola leadnya mencurigakan: penolakan tampak digerakkan hampir seluruhnya
* oleh lead terjauh. Gelombang kejahatan adalah ALL SEVEN waves 2005-2024 [comment corrected 2026-09-21; the old five-wave claim was an extraction bug, not a survey fact],
* jadi ada lubang sepuluh tahun dan waktu peristiwa sangat tidak beraturan; sel
* lead terjauh tipis dan tidak sebanding dengan lead dekat.
*
* Di sini dilaporkan (a) jumlah desa di tiap sel lead, supaya ketipisannya
* terlihat, dan (b) uji pra-tren gabungan pada jendela yang dipersempit.
*
* PERINGATAN. Mempersempit jendela SESUDAH melihat hasilnya adalah pre-testing.
* Angka ini diagnostik, untuk mengetahui apa yang menggerakkan penolakan, dan
* tidak boleh dilaporkan sebagai uji yang lolos.
*
* Output: 2. log/39c_robbery_pretrend_window_nb2005.log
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
log using "2. log/39c_robbery_pretrend_window_nb2005.log", replace text
di as text "==== Diagnostik jendela pra-tren ====  $S_DATE $S_TIME"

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
drop if missing(crime_robbery) | missing(crime_assault)
gen str2 prov2 = substr(id_parent_2005,1,2)
egen prov = group(prov2)
drop if g_wave == 2
gen rel = wave_num - g_wave if g_wave > 0
gen d_tr = crime_theft - crime_robbery
* [2026-09-14] d_tc dan d_tw ditambahkan. Naskah mengaitkan diagnostik
* "penolakan runtuh begitu lead terjauh dibuang" pada kontras theft-minus-communal,
* padahal sampai sekarang diagnostik itu hanya pernah dijalankan untuk d_tr. Dua
* seri ini ditambahkan supaya klaim di naskah punya angka miliknya sendiri, bukan
* angka seri lain yang dipinjam.
gen d_tc = crime_theft - conflict_any
gen d_tw = crime_theft - conflict_warga

di as text _newline "  (a) ketebalan tiap sel lead, desa terpapar saja:"
tab rel if inrange(rel,-6,-2), missing

quietly levelsof rel if rel < -1 & !mi(rel), local(PRE)
quietly levelsof rel if rel >= 0 & !mi(rel), local(POST)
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

di as text _newline "  (b) uji gabungan pada jendela penuh dan yang dipersempit:"
foreach y in d_tr d_tc d_tw crime_robbery crime_assault {
    di as text _newline "  --- `y' (FE desa + provinsi x gelombang) ---"
    qui reghdfe `y' `rhs', absorb(village_code prov#wave_num) vce(cluster village_code)
    qui test lead6 lead5 lead4 lead3 lead2
    di as text "    RESULT `y' joint_all      F=" %7.3f r(F) "  p=" %6.4f r(p) "   (lead -6..-2)"
    qui test lead5 lead4 lead3 lead2
    di as text "    RESULT `y' joint_drop6    F=" %7.3f r(F) "  p=" %6.4f r(p) "   (lead -5..-2)"
    qui test lead4 lead3 lead2
    di as text "    RESULT `y' joint_drop65   F=" %7.3f r(F) "  p=" %6.4f r(p) "   (lead -4..-2)"
    qui test lead3 lead2
    di as text "    RESULT `y' joint_near     F=" %7.3f r(F) "  p=" %6.4f r(p) "   (lead -3..-2)"
}

di as text _newline "==== DONE ===="
log close
