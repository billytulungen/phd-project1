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
log using "2. log/45_proportional_composition_nb2005.log", replace text

di _dup(78) "="
di "45_proportional_composition_nb2005.do  START  $S_DATE  $S_TIME"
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

* ============ PART 1: absolut lawan proporsional, per outcome ================
di _n _dup(78) "-"
di "PART 1: LPM (absolut) vs Poisson FE (proporsional), per outcome"
di _dup(78) "-"
di as text ""
di as text "  outcome     basis   LPM b       LPM/basis   Poisson b   exp(b)-1"
tempname R
postfile `R' str12 outc double base double blpm double selpm double bpois double sepois ///
    using "3. temp/_propcomp.dta", replace
forvalues j = 1/5 {
    quietly summarize y`j' if D_treat == 0
    local base = r(mean)
    quietly reghdfe y`j' D_treat, absorb(village_code wave_num) vce(cluster village_code)
    local b1 = _b[D_treat]
    local s1 = _se[D_treat]
    capture quietly ppmlhdfe y`j' D_treat, absorb(village_code wave_num) cluster(village_code)
    if _rc {
        local b2 = .
        local s2 = .
    }
    else {
        local b2 = _b[D_treat]
        local s2 = _se[D_treat]
    }
    post `R' ("`L`j''") (`base') (`b1') (`s1') (`b2') (`s2')
    di as text "  " %-10s "`L`j''" " " %6.3f `base' "  " %8.4f `b1' ///
        "   " %8.1f 100*`b1'/`base' "%  " %8.4f `b2' "   " %7.1f 100*(exp(`b2')-1) "%"
}
postclose `R'

* ================ PART 2: uji formal pada skala proporsional =================
di _n _dup(78) "-"
di "PART 2: model bertumpuk. H0: efek proporsional pencurian = komunal"
di _dup(78) "-"

preserve
    gen long _row = _n
    reshape long y, i(_row) j(outcome)
    label define outc 1 "Communal" 2 "Theft" 3 "Robbery" 4 "Assault" 5 "Warga"
    label values outcome outc
    egen long ovill = group(outcome village_code)
    egen long owave = group(outcome wave_num)

    di as text ""
    di as text "  (a) LPM bertumpuk, replika uji yang sudah dipakai paper"
    quietly reghdfe y ibn.outcome#c.D_treat, absorb(ovill owave) vce(cluster village_code)
    quietly test 2.outcome#c.D_treat = 1.outcome#c.D_treat
    di as text "      pencurian vs komunal: F = " %8.2f r(F) "  p = " %6.4f r(p)
    quietly test 2.outcome#c.D_treat = 5.outcome#c.D_treat
    di as text "      pencurian vs warga  : F = " %8.2f r(F) "  p = " %6.4f r(p)

    di as text ""
    di as text "  (b) Poisson bertumpuk: koefisien adalah efek PROPORSIONAL"
    capture noisily quietly ppmlhdfe y ibn.outcome#c.D_treat, absorb(ovill owave) cluster(village_code)
    if _rc {
        di as error "      ppmlhdfe gagal, rc = " _rc
    }
    else {
        di as text "      N = " e(N)
        forvalues j = 1/5 {
            di as text "      `L`j''" _col(20) %8.4f _b[`j'.outcome#c.D_treat] ///
                "  (" %6.4f _se[`j'.outcome#c.D_treat] ")" ///
                "   setara " %7.1f 100*(exp(_b[`j'.outcome#c.D_treat])-1) " persen"
        }
        quietly test 2.outcome#c.D_treat = 1.outcome#c.D_treat
        local Fp1 = r(F)
        local pp1 = r(p)
        di as text "      pencurian vs komunal: F = " %8.2f `Fp1' "  p = " %6.4f `pp1'
        quietly test 2.outcome#c.D_treat = 5.outcome#c.D_treat
        local Fp2 = r(F)
        local pp2 = r(p)
        di as text "      pencurian vs warga  : F = " %8.2f `Fp2' "  p = " %6.4f `pp2'
        * Perbandingan yang DITANDAI teori, pada skala proporsional. Ini yang
        * paling menentukan: basis perampokan hanya 0,029 lawan pencurian 0,412,
        * jadi cerita "motif menaikkan semua kejahatan properti secara
        * proporsional" hanya bisa disingkirkan pada skala ini, bukan pada
        * skala absolut.
        quietly test 2.outcome#c.D_treat = 3.outcome#c.D_treat
        local Fp3 = r(F)
        local pp3 = r(p)
        di as text "      RESULT pois_theft_vs_robbery: F = " %8.2f `Fp3' "  p = " %6.4f `pp3'
        di as text "      RESULT pois_robbery_b = " %8.4f _b[3.outcome#c.D_treat] ///
            "  (se " %6.4f _se[3.outcome#c.D_treat] ")  setara " ///
            %7.1f 100*(exp(_b[3.outcome#c.D_treat])-1) " persen"
        di as text "      RESULT pois_assault_b = " %8.4f _b[4.outcome#c.D_treat] ///
            "  (se " %6.4f _se[4.outcome#c.D_treat] ")  setara " ///
            %7.1f 100*(exp(_b[4.outcome#c.D_treat])-1) " persen"
        di as text ""
        di as text "  Tafsir: kalau p di (b) tetap kecil, divergensi bertahan pada"
        di as text "  skala proporsional dan framing komposisi bebas skala."
    }
restore

* ============================== ringkasan CSV ================================
use "3. temp/_propcomp.dta", clear
gen double lpm_pct  = 100*blpm/base
gen double pois_pct = 100*(exp(bpois)-1)
list outc base blpm lpm_pct bpois pois_pct, noobs sep(0)
export delimited "5. output/proportional_composition.csv", replace

di _n _dup(78) "="
di "45_proportional_composition_nb2005.do  DONE  $S_DATE  $S_TIME"
di _dup(78) "="
log close
