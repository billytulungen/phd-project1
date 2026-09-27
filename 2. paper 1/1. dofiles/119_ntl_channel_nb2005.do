********************************************************************************
* 119_ntl_channel_nb2005.do   (baru, 2026-09-27)
* Uji coba: apakah gempa menggerakkan aktivitas ekonomi desa yang terukur dari
* cahaya malam (saluran "kerusakan mata pencaharian" yang tadinya tak berproksi)?
* Cahaya malam: harmonisasi DMSP-VIIRS Li dkk. (DN 0-63), rata-rata per desa
* (3. temp/ntl_village_year.csv dari gis/118_ntl_village.py). Gelombang t
* dipasangkan dengan tahun kalender t-1 (tahun penuh terakhir sebelum
* pencacahan Mei). Patahan sensor 2013/2014 diserap efek gelombang.
*   (A) Desain stacked seperti 103: ln(1+DN) dan desa bercahaya (DN>0), tanpa dan
*       dengan riwayat pra-paparan proksi (kuintil rerata ln DN pra-paparan).
*   (B) Menurut kohort (2021 terpisah) dan menurut intensitas (MMI >= VII).
*   (C) Studi peristiwa tahunan kohort 2021 lawan never-exposed dalam provinsi
*       yang sama, 2010-2024, rujukan 2017.
* SE klaster kabupaten. Tanpa bintang.
* Output: 2. log/119_ntl_channel_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/119_ntl_channel_nb2005.log", replace text

import delimited "3. temp/ntl_village_year.csv", clear stringcols(1)
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
gen lntl = ln(1 + ntl)
gen byte lit = ntl > 0
keep id_parent_2005 year ntl lntl lit
tempfile ntl
save `ntl'

use "4. cleandata/podes_mmi_p2005_b2005.dta", clear
keep if in_sample == 1   // KRB sedang/tinggi
keep id_parent_2005 village_code year_podes conflict_gate
gen wave_num = .
forvalues i = 1/7 {
    local yr : word `i' of 2005 2008 2011 2014 2018 2021 2024
    replace wave_num = `i' + 1 if year_podes == `yr'
}
gen year = year_podes - 1   // tahun penuh terakhir sebelum pencacahan
merge 1:1 id_parent_2005 year using `ntl', keep(master match)
count if _merge == 1
di as text "  RESULT tanpa NTL = " r(N)
drop _merge
merge m:1 id_parent_2005 using "3. temp/firstexp_windowed_p2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
drop if g_wave == 2   // always-treated: tanpa pra-periode
gen str2 prov2 = substr(id_parent_2005, 1, 2)
gen str4 kab4  = substr(id_parent_2005, 1, 4)
egen prov_g = group(prov2)
egen kab_g  = group(kab4)
* intensitas guncangan pertama (dari 109a: MMI >= VII) bila tersedia
preserve
import delimited "3. temp/event_assignment_nb2005.csv", clear stringcols(1 2)
keep id_parent_2005 first_mmi
duplicates drop id_parent_2005, force   // satu intensitas pertama per desa (sama dengan 109a)
tempfile assign
save `assign'
restore
merge m:1 id_parent_2005 using `assign', keep(master match) nogenerate
gen byte mmi7 = first_mmi >= 7 if !missing(first_mmi)
local have7 = 1
tempfile base
save `base'

* ── (A)-(B) desain stacked ──────────────────────────────────────────────────
tempfile stacks
local first = 1
forvalues g = 3/8 {
    use `base', clear
    keep if g_wave == `g' | g_wave == 0
    gen stack = `g'
    gen byte post = (g_wave == `g' & wave_num >= `g')
    gen _t = lntl if wave_num < `g'
    bysort village_code: egen _m = mean(_t)
    xtile hq = _m, nq(5)
    drop _t _m
    if `first' {
        save `stacks'
        local first = 0
    }
    else {
        append using `stacks'
        save `stacks', replace
    }
}
use `stacks', clear
egen sv  = group(stack village_code)
egen spw = group(stack prov_g wave_num)
egen hw  = group(stack hq wave_num), missing
foreach y in lntl lit {
    quietly summarize `y' if post == 0 & g_wave == stack
    di as text "  RESULT premean `y' = " %6.4f r(mean)
    quietly reghdfe `y' post, absorb(sv spw) vce(cluster kab_g)
    di as text "  RESULT ntl `y' hist=none = " %8.4f _b[post] " (" %6.4f _se[post] ")  N " e(N)
    quietly reghdfe `y' post, absorb(sv spw hw) vce(cluster kab_g)
    di as text "  RESULT ntl `y' hist=q5 = " %8.4f _b[post] " (" %6.4f _se[post] ")"
    gen byte post7 = post & stack == 7
    gen byte posto = post & stack != 7
    quietly reghdfe `y' post7 posto, absorb(sv spw) vce(cluster kab_g)
    di as text "  RESULT ntl `y' cohort2021 = " %8.4f _b[post7] " (" %6.4f _se[post7] ")  others = " %8.4f _b[posto] " (" %6.4f _se[posto] ")"
    drop post7 posto
    if `have7' {
        gen byte p7 = post & mmi7 == 1
        gen byte p6 = post & mmi7 != 1
        quietly reghdfe `y' p7 p6, absorb(sv spw) vce(cluster kab_g)
        di as text "  RESULT ntl `y' mmi7 = " %8.4f _b[p7] " (" %6.4f _se[p7] ")  mmi6 = " %8.4f _b[p6] " (" %6.4f _se[p6] ")"
        drop p7 p6
    }
}

* ── (C) studi peristiwa tahunan kohort 2021 ─────────────────────────────────
import delimited "3. temp/ntl_village_year.csv", clear stringcols(1)
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
gen lntl = ln(1 + ntl)
keep if year >= 2010
merge m:1 id_parent_2005 using "3. temp/firstexp_windowed_p2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
keep if g_wave == 7 | g_wave == 0   // kohort 2021 lawan never-exposed
gen str2 prov2 = substr(id_parent_2005, 1, 2)
gen str4 kab4  = substr(id_parent_2005, 1, 4)
egen prov_g = group(prov2)
egen kab_g  = group(kab4)
egen vid = group(id_parent_2005)
egen provyear = group(prov_g year)
forvalues t = 2010/2024 {
    if `t' == 2017 continue
    gen byte y`t' = (g_wave == 7 & year == `t')
}
quietly reghdfe lntl y2010-y2016 y2018-y2024, absorb(vid provyear) vce(cluster kab_g)
forvalues t = 2010/2024 {
    if `t' == 2017 continue
    di as text "  RESULT es2021 lntl `t' = " %8.4f _b[y`t'] " (" %6.4f _se[y`t'] ")"
}
log close
