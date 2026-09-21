********************************************************************************
* 54_spatial_divergence_corrected.do
*
* DIPERBAIKI 2026-09-09. Rutin ini gagal sebagai W.23 pada uji jalan pipeline
* dengan rc=601 karena membaca tiga berkas dari path scratchpad SESI yang
* di-hardcode:
*     diag_base.dta, diag_nvbase.dta, spatial_placebo_villageuniform.csv
* Ketiganya dibuat ad hoc di sesi lama, tidak punya pembangkit terdaftar, dan
* direktorinya sudah tidak ada. Akibatnya hasil p yang dikutip naskah untuk
* inferensi spasial divergensi tidak bisa direproduksi siapa pun.
*
* PERBAIKANNYA. Kedua panel diagnostik dibangun DI SINI dari sumber durable,
* memakai konstruksi sampel bersama yang sama dengan 50 dan 78. Berkas undian
* plasebo diambil dari 3. temp/spatial_placebo_assignments.csv, keluaran
* gis/11_build_spatial_randomization.py, yang samplernya sudah default
* "village" alias seragam-desa, yaitu koreksi yang dimaksud nama berkas lama.
*
* Output: 2. log/54_spatial_divergence_corrected.log
*         3. temp/vu_divergence_coefs.dta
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
log using "2. log/54_spatial_divergence_corrected.log", replace text
di _dup(78) "="
di "54_spatial_divergence_corrected.do  START  $S_DATE $S_TIME"
di _dup(78) "="

*-------------------------------------------------------------------------------
* Panel sampel bersama, konstruksi identik dengan 50/78. y2 = pencurian,
* y5 = konflik warga. Dua bentuk disimpan: dengan D_treat (diag_base) dan tanpa,
* berkunci id_parent untuk digabung dengan undian plasebo (diag_nvbase).
*-------------------------------------------------------------------------------
import delimited "3. temp/mech_fresh_p2005.csv", clear stringcols(1)
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
keep id_parent_2005 year_podes crime_theft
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
gen double g_wave_keep = g_wave
merge 1:1 id_parent_2005 year_podes using `crime', keep(master match) nogenerate
keep if inlist(year_podes, $CRIMEWAVES)
rename crime_theft    y2
rename conflict_warga y5
rename id_parent_2005 id_parent_2003
keep id_parent_2003 village_code wave_num D_treat y2 y5 g_wave_keep
drop if missing(y2) | missing(y5)
di as text "  sampel bersama: baris = " _N
tempfile diagbase
save `diagbase'
* Basis plasebo: HANYA desa yang tidak pernah diperlakukan, supaya efek perlakuan
* nyata tidak mencemari distribusi null. Inilah arti "nv" pada nama berkas lama.
preserve
    keep if g_wave_keep == 0
    di as text "  basis plasebo, desa tak pernah diperlakukan: baris = " _N
    tempfile diagnv
    save `diagnv'
restore

* divergensi aktual, presisi penuh
use `diagbase', clear
quietly reghdfe y2 D_treat, absorb(village_code wave_num) vce(cluster village_code)
local b2 = _b[D_treat]
quietly reghdfe y5 D_treat, absorb(village_code wave_num) vce(cluster village_code)
local d_act = `b2' - _b[D_treat]
di as text _n "  divergensi aktual = " %9.6f `d_act'

* sampler TERKOREKSI: seragam menurut desa, bukan menurut luas
import delimited "3. temp/spatial_placebo_assignments.csv", clear stringcols(2)
replace id_parent_2003 = string(real(id_parent_2003), "%010.0f") if !mi(real(id_parent_2003))
sort draw
gen long _obs = _n
tempfile pl
save `pl'
quietly summ draw
local B = r(max)
preserve
    collapse (min) s=_obs (max) e=_obs, by(draw)
    mkmat draw s e, matrix(IX)
restore
di as text "  undian = `B'"

tempname PV
postfile `PV' int draw double dv using "3. temp/vu_divergence_coefs.dta", replace
forvalues b = 1/`B' {
    local s = IX[`b',2]
    local e = IX[`b',3]
    use id_parent_2003 g_wave_placebo in `s'/`e' using `pl', clear
    rename g_wave_placebo gp
    tempfile pb
    quietly save `pb'
    use `diagnv', clear
    quietly merge m:1 id_parent_2003 using `pb', keep(master match) nogenerate
    gen byte Dp = (wave_num >= gp) & !missing(gp)
    quietly count if Dp == 1
    if r(N) < 50 continue
    capture quietly reghdfe y2 Dp, absorb(village_code wave_num) vce(cluster village_code)
    if _rc continue
    local t2 = _b[Dp]
    capture quietly reghdfe y5 Dp, absorb(village_code wave_num) vce(cluster village_code)
    if _rc continue
    post `PV' (`b') (`t2' - _b[Dp])
    if mod(`b',100)==0 di as text "  undian `b'/`B'"
}
postclose `PV'

use "3. temp/vu_divergence_coefs.dta", clear
quietly count
local N = r(N)
quietly summarize dv
local m = r(mean)
local sd = r(sd)
quietly count if dv >= `d_act'
local ge = r(N)
di _n _dup(70) "="
di "SAMPLER TERKOREKSI (seragam menurut desa)"
di _dup(70) "="
di as text "  divergensi aktual   : " %9.6f `d_act'
di as text "  undian berhasil     : `N' dari `B'"
di as text "  rata-rata null      : " %9.6f `m' "   sd " %9.6f `sd'
di as text "  jarak dari pusat    : " %6.2f (`d_act'-`m')/`sd' " sd"
di as text "  placebo >= aktual   : `ge'"
di as text "  p satu sisi         : " %6.4f (`ge'+1)/(`N'+1)
log close
