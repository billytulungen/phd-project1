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
log using "2. log/55_composition_notyet_only_nb2005.log", replace text

di _dup(78) "="
di "55_composition_notyet_only_nb2005.do  START  $S_DATE  $S_TIME"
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
* Kontras komposisi TANPA kolam never-treated.
* Confound regional yang ditemukan uji spasial hidup di kolam itu:
* desa terpapar ada di provinsi bertren pencurian beda dari kolam
* nasional yang didominasi Jawa. Membuangnya mengubah perbandingan
* jadi "kena lebih awal lawan lebih lambat" di wilayah serupa.
* =====================================================================
gen str4 prov4 = substr(id_parent_2005, 1, 2)
egen prov_id = group(prov4)

di _n _dup(78) "="
di "A. SAMPEL PENUH (dengan never-treated) - pembanding"
di _dup(78) "="
preserve
    reshape long y, i(village_code wave_num) j(outcome)
    egen ovill = group(outcome village_code)
    egen owave = group(outcome wave_num)
    quietly reghdfe y ibn.outcome#c.D_treat, absorb(ovill owave) vce(cluster village_code) noconstant
    matrix A = r(table)
    test 2.outcome#c.D_treat = 1.outcome#c.D_treat
    di as text "  theft vs communal : F=" %8.2f r(F) "  p=" %6.4f r(p)
    test 2.outcome#c.D_treat = 5.outcome#c.D_treat
    di as text "  theft vs warga    : F=" %8.2f r(F) "  p=" %6.4f r(p)
restore

di _n _dup(78) "="
di "B. NOT-YET-ONLY (never-treated dan always-treated dibuang)"
di _dup(78) "="
drop if g_wave == 0
drop if g_wave == 2
quietly levelsof village_code
di as text "  desa tersisa : " r(r)
quietly levelsof g_wave
di as text "  kohort       : " r(r)

reshape long y, i(village_code wave_num) j(outcome)
label define OC 1 "Communal" 2 "Theft" 3 "Robbery" 4 "Assault" 5 "Warga", replace
label values outcome OC
egen ovill = group(outcome village_code)
egen owave = group(outcome wave_num)
egen oprovwave = group(outcome prov_id wave_num)

di _n "  -- B1: outcome x village + outcome x wave --"
reghdfe y ibn.outcome#c.D_treat, absorb(ovill owave) vce(cluster village_code) noconstant
test 2.outcome#c.D_treat = 1.outcome#c.D_treat
di as text "  >> theft vs communal : F=" %8.2f r(F) "  p=" %6.4f r(p)
test 2.outcome#c.D_treat = 5.outcome#c.D_treat
di as text "  >> theft vs warga    : F=" %8.2f r(F) "  p=" %6.4f r(p)

di _n "  -- B2: + outcome x PROVINSI x wave --"
reghdfe y ibn.outcome#c.D_treat, absorb(ovill oprovwave) vce(cluster village_code) noconstant
test 2.outcome#c.D_treat = 1.outcome#c.D_treat
di as text "  >> theft vs communal : F=" %8.2f r(F) "  p=" %6.4f r(p)
test 2.outcome#c.D_treat = 5.outcome#c.D_treat
di as text "  >> theft vs warga    : F=" %8.2f r(F) "  p=" %6.4f r(p)
log close
