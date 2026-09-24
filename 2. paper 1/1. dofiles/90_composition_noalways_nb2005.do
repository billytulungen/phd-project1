********************************************************************************
* 90_composition_noalways_nb2005.do   (baru, 2026-09-24)
* Tindak lanjut audit (temuan 13 dan observasi spesifikasi). Model komposisi
* bertumpuk 78 dijalankan ulang TANPA kohort always-treated (g_wave == 2), agar
* sampelnya sama dengan Persamaan (1) dan dengan uji pra-tren kontras (85,
* yang sudah membuang kohort itu). Tiga spesifikasi 78 diulang apa adanya.
* Tidak menulis tabel; output hanya baris RESULT di log.
* Output: 2. log/90_composition_noalways_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
* [2026-09-21] crime module is fielded in ALL SEVEN waves; see
* 1. dofiles/auxiliary/crimewaves.do. Override the global to reproduce the
* retired five-wave sample.
if "$CRIMEWAVES" == "" global CRIMEWAVES 2005, 2008, 2011, 2014, 2018, 2021, 2024
set more off
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
capture log close
log using "2. log/90_composition_noalways_nb2005.log", replace text
di _dup(78) "="
di "90_composition_noalways_nb2005.do  START  $S_DATE $S_TIME"
di _dup(78) "="
set seed 42

*-------------------------------------------------------------------------------
* Sampel bersama, replika persis dari 50.
*-------------------------------------------------------------------------------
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
forvalues i = 1/7 {
    local yr : word `i' of 2005 2008 2011 2014 2018 2021 2024
    replace wave_num = `i' + 1 if year_podes == `yr'
}
merge m:1 id_parent_2005 using "3. temp/firstexp_windowed_p2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen byte D_treat = (wave_num >= g_wave) & g_wave >= 2
drop if g_wave == 2   // [90] kohort always-treated dibuang
merge 1:1 id_parent_2005 year_podes using `crime', keep(master match) nogenerate
keep if inlist(year_podes, $CRIMEWAVES)
rename conflict_any   y1
rename crime_theft    y2
rename crime_robbery  y3
rename crime_assault  y4
rename conflict_warga y5
gen str2 prov2 = substr(id_parent_2005, 1, 2)
* [2026-09-13] g_wave dipertahankan. Naskah membela keputusan MEMPERTAHANKAN
* kohort always-treated di sampel kejahatan dengan tiga angka (theft naik dari
* +0.052 ke +0.074, F theft-lawan-komunal naik dari 54.0 ke 91.3, dan uji
* theft-lawan-perampokan di bawah FE provinsi-kali-gelombang praktis tak
* berubah), tetapi tidak ada berkas hidup yang menghitung varian buang-kohort
* itu. Blok di akhir berkas ini menghitungnya, jadi klaim itu bisa direplikasi.
keep id_parent_2005 village_code wave_num D_treat prov2 g_wave y1 y2 y3 y4 y5
drop if missing(y1) | missing(y2) | missing(y3) | missing(y4) | missing(y5)
egen prov_id = group(prov2)
quietly levelsof village_code
local nvill : display %9.0fc r(r)
local nvill = trim("`nvill'")
quietly levelsof prov_id
local nprov = r(r)
di as text _n "  RESULT sampel bersama: desa = `nvill'   provinsi = `nprov'"

reshape long y, i(village_code wave_num) j(outcome)
egen ovill = group(outcome village_code)
egen owave = group(outcome wave_num)
egen oprovwave = group(outcome prov_id wave_num)

*-------------------------------------------------------------------------------
* Tiga spesifikasi. Koefisien diambil langsung, bukan lewat estimates restore.
*-------------------------------------------------------------------------------
local SPECNAME1 "A. wave FE (LPM)"
local SPECNAME2 "B. province x wave FE (LPM)"
local SPECNAME3 "C. province x wave FE (Poisson)"

forvalues c = 1/3 {
    di _n _dup(78) "-"
    di "`SPECNAME`c''"
    di _dup(78) "-"
    local ok`c' = 1
    if `c' == 1 {
        quietly reghdfe y ibn.outcome#c.D_treat, absorb(ovill owave) ///
            vce(cluster village_code) noconstant
    }
    else if `c' == 2 {
        quietly reghdfe y ibn.outcome#c.D_treat, absorb(ovill oprovwave) ///
            vce(cluster village_code) noconstant
    }
    else {
        capture quietly ppmlhdfe y ibn.outcome#c.D_treat, ///
            absorb(ovill oprovwave) cluster(village_code)
        local ok`c' = (_rc == 0)
    }
    if `ok`c'' {
        local N`c' = e(N)
        forvalues j = 1/5 {
            local b`c'_`j'  = _b[`j'.outcome#c.D_treat]
            local s`c'_`j'  = _se[`j'.outcome#c.D_treat]
            local p`c'_`j'  = 2*normal(-abs(`b`c'_`j''/`s`c'_`j''))
            di as text "    RESULT spec`c' outcome`j' = " %9.4f `b`c'_`j'' " (" %7.4f `s`c'_`j'' ")  p = " %6.4f `p`c'_`j''
        }
        quietly test 2.outcome#c.D_treat = 1.outcome#c.D_treat
        local Fc`c' = r(F)
        local Pc`c' = r(p)
        quietly test 2.outcome#c.D_treat = 5.outcome#c.D_treat
        local Fw`c' = r(F)
        local Pw`c' = r(p)
        quietly test 2.outcome#c.D_treat = 3.outcome#c.D_treat
        local Fr`c' = r(F)
        local Pr`c' = r(p)
        di as text "    RESULT spec`c' theft_vs_communal F = " %8.2f `Fc`c'' "  p = " %6.4f `Pc`c''
        di as text "    RESULT spec`c' theft_vs_warga    F = " %8.2f `Fw`c'' "  p = " %6.4f `Pw`c''
        di as text "    RESULT spec`c' theft_vs_robbery  F = " %8.2f `Fr`c'' "  p = " %6.4f `Pr`c''
    }
    else di as error "    spesifikasi `c' gagal, rc = " _rc
}

*-------------------------------------------------------------------------------
* Tabel LaTeX.
*-------------------------------------------------------------------------------
di as text _n "  RESULT N_stacked = " %12.0fc e(N)
log close
