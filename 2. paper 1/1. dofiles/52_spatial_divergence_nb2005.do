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
log using "2. log/52_spatial_divergence_nb2005.log", replace text

di _dup(78) "="
di "52_spatial_divergence_nb2005.do  START  $S_DATE  $S_TIME"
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
keep id_parent_2005 village_code wave_num D_treat g_wave y1 y2 y3 y4 y5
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
* Randomisasi spasial pada DIVERGENSI, bukan pada efek level.
* Paper sudah menerapkannya pada konflik komunal; kontras komposisi
* yang jadi tumpuan paper belum pernah diuji dengan cara ini.
* =====================================================================
rename id_parent_2005 id_parent_2003
tempfile base
save `base'

* --- divergensi aktual: theft (y2) dikurangi warga (y5) ---
use `base', clear
quietly reghdfe y2 D_treat, absorb(village_code wave_num) vce(cluster village_code)
local b_theft = _b[D_treat]
quietly reghdfe y5 D_treat, absorb(village_code wave_num) vce(cluster village_code)
local b_warga = _b[D_treat]
local d_actual = `b_theft' - `b_warga'
di as text _n "  theft  = " %8.4f `b_theft'
di as text "  warga  = " %8.4f `b_warga'
di as text "  DIVERGENSI AKTUAL = " %8.4f `d_actual'

* --- undian placebo spasial ---
import delimited "3. temp/spatial_placebo_assignments.csv", clear stringcols(2)
replace id_parent_2003 = string(real(id_parent_2003), "%010.0f") if !mi(real(id_parent_2003))
sort draw
gen long _obs = _n
tempfile placebo
save `placebo'
quietly summ draw
local B = r(max)
preserve
    collapse (min) startobs=_obs (max) endobs=_obs, by(draw)
    mkmat draw startobs endobs, matrix(DIDX)
restore
di as text _n "  undian placebo B = `B'"

tempname PC
postfile `PC' int draw double d_placebo using "3. temp/spatial_divergence_coefs.dta", replace
forvalues b = 1/`B' {
    local s = DIDX[`b', 2]
    local e = DIDX[`b', 3]
    use id_parent_2003 g_wave_placebo in `s'/`e' using `placebo', clear
    rename g_wave_placebo gp
    tempfile pb
    quietly save `pb'
    use `base', clear
    keep if g_wave == 0          // hanya desa tak pernah terpapar: nol efek nyata
    quietly merge m:1 id_parent_2003 using `pb', keep(master match) nogenerate
    gen byte Dp = (wave_num >= gp) & !missing(gp)
    quietly count if Dp == 1
    if r(N) < 50 continue
    capture quietly reghdfe y2 Dp, absorb(village_code wave_num) vce(cluster village_code)
    if _rc {
        * [2026-09-13] Kegagalan per gempa dulu dilewati tanpa jejak, sehingga
        * himpunan gempa bisa menyusut diam-diam dan jumlah yang dilaporkan
        * tabel tetap terlihat wajar. Sekarang setiap gempa yang hilang dicetak.
        di as error "  gempa dilewati, rc=" _rc
        continue
    }
    local t2 = _b[Dp]
    capture quietly reghdfe y5 Dp, absorb(village_code wave_num) vce(cluster village_code)
    if _rc {
        * [2026-09-13] Kegagalan per gempa dulu dilewati tanpa jejak, sehingga
        * himpunan gempa bisa menyusut diam-diam dan jumlah yang dilaporkan
        * tabel tetap terlihat wajar. Sekarang setiap gempa yang hilang dicetak.
        di as error "  gempa dilewati, rc=" _rc
        continue
    }
    post `PC' (`b') (`t2' - _b[Dp])
    if mod(`b',50)==0 di as text "  undian `b'/`B' selesai"
}
postclose `PC'

* --- p-value spasial ---
use "3. temp/spatial_divergence_coefs.dta", clear
quietly count
local Bd = r(N)
quietly count if d_placebo >= `d_actual'
local ge = r(N)
quietly summarize d_placebo, detail
di _n _dup(70) "="
di "HASIL: randomisasi spasial pada divergensi theft - warga"
di _dup(70) "="
di as text "  divergensi aktual        : " %8.4f `d_actual'
di as text "  undian placebo berhasil  : `Bd' dari `B'"
di as text "  rata-rata placebo        : " %8.4f r(mean) "   sd " %8.4f r(sd)
di as text "  persentil 95 placebo     : " %8.4f r(p95)
di as text "  placebo >= aktual        : `ge'"
di as text "  p satu sisi              : " %6.4f (`ge'+1)/(`Bd'+1)
log close
