********************************************************************************
* 45_proportional_composition_nb2005.do
*
* PERTANYAAN. Kontras komposisi didefinisikan dalam POIN PERSEN ABSOLUT, padahal
* basis outcome-nya berbeda lebih dari satu orde besaran: pencurian sekitar 41
* persen, konflik komunal 2,4 persen, warga 1,6 persen. Asumsi parallel trends
* pada SELISIH outcome bergantung pada skala. Dalam poin absolut pencurian naik
* jauh lebih besar; dalam persentase dari basisnya sendiri, konflik komunal
* justru turun lebih besar. Kalau divergensinya tidak bertahan pada skala
* proporsional, framing "komposisi" harus ditulis ulang.
*
* DESAIN. Sampel bersama direplikasi persis dari 15_common_sample_mechanism.
*   PART 1  Per outcome: LPM (absolut) dan Poisson FE (proporsional) berdampingan,
*           dengan basis pra-paparan dan efek proporsional tersirat.
*   PART 2  Uji formal: model bertumpuk dengan perlakuan berinteraksi outcome,
*           versi Poisson dari uji yang sudah dipakai paper dalam LPM. Hipotesis
*           nol: koefisien pencurian = koefisien komunal.
*   PART 3  Bootstrap blok desa atas selisih proporsional.
*
* TIDAK MENGUBAH apa pun. Semua keluaran memakai nama baru.
* Output: 2. log/45_proportional_composition_nb2005.log
*         5. output/proportional_composition.csv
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
log using "2. log/51_provwave_absorption_nb2005.log", replace text

di _dup(78) "="
di "50_composition_provwave_nb2005.do  START  $S_DATE  $S_TIME"
di _dup(78) "="
set seed 42

* ===================== sampel bersama, replika 15_common_sample ==============
* Sumber kejahatan persis seperti 15_common_sample_mechanism.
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
merge m:1 id_parent_2005 using "3. temp/firstexp_windowed_p2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen byte D_treat = (wave_num >= g_wave) & g_wave >= 2
merge 1:1 id_parent_2005 year_podes using `crime', keep(master match) nogenerate
keep if inlist(year_podes, $CRIMEWAVES)
rename conflict_any   y1
rename crime_theft    y2
rename crime_robbery  y3
rename crime_assault  y4
rename conflict_warga y5
keep id_parent_2005 village_code wave_num D_treat y1 y2 y3 y4 y5
drop if missing(y1) | missing(y2) | missing(y3) | missing(y4) | missing(y5)
di as text "  sampel bersama: N = " _N
quietly levelsof village_code
di as text "  desa = " r(r)

local L1 "Communal"
local L2 "Theft"
local L3 "Robbery"
local L4 "Assault"
local L5 "Warga"
* =====================================================================
* Apakah hasil komposisi bertahan di bawah province x wave, spesifikasi
* yang aturan paper sendiri sebut preferen? Selama ini kontras itu hanya
* diestimasi di bawah wave FE, struktur yang placebo-nya gagal.
* =====================================================================
gen str4 prov4 = substr(id_parent_2005, 1, 2)
egen prov_id = group(prov4)
quietly levelsof prov_id
di as text _n "  provinsi dalam sampel bersama: " r(r)


* =====================================================================
* Berapa banyak variasi perlakuan yang tersisa DI DALAM sel provinsi x
* gelombang pada sampel komposisi 5 gelombang? Kalau sedikit, province x
* wave bukan uji yang informatif di sini, melainkan penyerap perlakuan.
* =====================================================================
di _n _dup(78) "="
di "DIAGNOSTIK PENYERAPAN: sampel komposisi (5 gelombang)"
di _dup(78) "="

egen pw = group(prov_id wave_num)
quietly levelsof pw
di as text "  sel provinsi x gelombang            : " r(r)

bysort pw: egen pw_mean = mean(D_treat)
bysort pw: egen pw_n     = count(D_treat)
gen byte mixed = (pw_mean > 0 & pw_mean < 1)
quietly levelsof pw if mixed==1
di as text "  sel yang PUNYA treated dan untreated: " r(r)
quietly count if mixed==0
di as text "  observasi di sel tanpa variasi       : " r(N) " dari " _N ///
   "  (" %5.1f 100*r(N)/_N " persen)"

* varians perlakuan sebelum dan sesudah menyerap province x wave
quietly summarize D_treat
local v_raw = r(Var)
quietly reghdfe D_treat, absorb(village_code wave_num) residuals(r_wave)
quietly summarize r_wave
local v_wave = r(Var)
quietly reghdfe D_treat, absorb(village_code pw) residuals(r_pw)
quietly summarize r_pw
local v_pw = r(Var)
di as text _n "  varians D_treat mentah              : " %8.6f `v_raw'
di as text "  sisa setelah village + wave FE      : " %8.6f `v_wave' ///
   "  (" %5.1f 100*`v_wave'/`v_raw' " persen)"
di as text "  sisa setelah village + prov x wave  : " %8.6f `v_pw' ///
   "  (" %5.1f 100*`v_pw'/`v_raw' " persen)"
di as text "  >> province x wave menyerap tambahan  " ///
   %5.1f 100*(1 - `v_pw'/`v_wave') " persen varians perlakuan"

* pembanding: berapa yang diserap pada sampel LEVEL 7 gelombang?
di _n as text "  (pembanding di paper: kabupaten x wave menyerap 62 persen)"
log close
