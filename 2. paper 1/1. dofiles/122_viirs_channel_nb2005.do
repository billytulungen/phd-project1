********************************************************************************
* 122_viirs_channel_nb2005.do   (baru, 2026-09-27)
* Pemeriksaan ulang hasil cahaya malam (119) dengan VIIRS satu sensor
* (NOAA/EOG VNL tahunan, average_masked, nW/cm2/sr; 3. temp/viirs_village_year.csv
* dari gis/121_viirs_village.py). Gelombang t <- tahun kalender t-1, jadi VIIRS
* tersedia untuk gelombang 2014 (2013), 2018 (2017), 2021 (2020), 2024 (2023).
*   (A) Desain stacked kohort 2018, 2021, 2024 (gelombang 2014-2024): ln(1+rad) dan
*       desa bercahaya (rad > 0), tanpa dan dengan riwayat proksi (kuintil rerata
*       pra-paparan); kohort 2021 terpisah; MMI >= VII terpisah.
*   (B) Studi peristiwa tahunan kohort 2021 lawan never-exposed di provinsi yang
*       sama, 2013-2025, rujukan 2017; seluruh kohort dan subkelompok MMI >= VII.
* SE klaster kabupaten. Tanpa bintang.
* Output: 2. log/122_viirs_channel_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/122_viirs_channel_nb2005.log", replace text

import delimited "3. temp/event_assignment_nb2005.csv", clear stringcols(1 2)
keep id_parent_2005 first_mmi
duplicates drop id_parent_2005, force   // satu intensitas pertama per desa (sama dengan 109a)
tempfile assign
save `assign'

import delimited "3. temp/viirs_village_year.csv", clear stringcols(1)
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
gen lrad = ln(1 + rad_masked)
gen byte lit = rad_masked > 0 if !missing(rad_masked)
keep id_parent_2005 year lrad lit
tempfile viirs
save `viirs'

* ── (A) desain stacked ──────────────────────────────────────────────────────
use "4. cleandata/podes_mmi_p2005_b2005.dta", clear
keep if in_sample == 1   // KRB sedang/tinggi
keep id_parent_2005 village_code year_podes
keep if year_podes >= 2014   // gelombang dengan VIIRS (tahun 2013+)
gen wave_num = .
forvalues i = 4/7 {
    local yr : word `=`i'-3' of 2014 2018 2021 2024
    replace wave_num = `i' + 1 if year_podes == `yr'
}
gen year = year_podes - 1
merge 1:1 id_parent_2005 year using `viirs', keep(master match)
count if _merge == 1
di as text "  RESULT tanpa VIIRS = " r(N)
drop _merge
merge m:1 id_parent_2005 using "3. temp/firstexp_windowed_p2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
keep if g_wave == 0 | inlist(g_wave, 6, 7, 8)   // kohort era instrumen; lainnya tanpa pra-periode VIIRS yang cukup
merge m:1 id_parent_2005 using `assign', keep(master match) nogenerate
gen byte mmi7 = first_mmi >= 7 if !missing(first_mmi)
gen str2 prov2 = substr(id_parent_2005, 1, 2)
gen str4 kab4  = substr(id_parent_2005, 1, 4)
egen prov_g = group(prov2)
egen kab_g  = group(kab4)
tempfile base
save `base'

tempfile stacks
local first = 1
forvalues g = 6/8 {
    use `base', clear
    keep if g_wave == `g' | g_wave == 0
    gen stack = `g'
    gen byte post = (g_wave == `g' & wave_num >= `g')
    gen _t = lrad if wave_num < `g'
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
foreach y in lrad lit {
    quietly summarize `y' if post == 0 & g_wave == stack
    di as text "  RESULT premean `y' = " %6.4f r(mean)
    quietly reghdfe `y' post, absorb(sv spw) vce(cluster kab_g)
    di as text "  RESULT viirs `y' hist=none = " %8.4f _b[post] " (" %6.4f _se[post] ")  N " e(N)
    quietly reghdfe `y' post, absorb(sv spw hw) vce(cluster kab_g)
    di as text "  RESULT viirs `y' hist=q5 = " %8.4f _b[post] " (" %6.4f _se[post] ")"
    gen byte post7 = post & stack == 7
    gen byte posto = post & stack != 7
    quietly reghdfe `y' post7 posto, absorb(sv spw) vce(cluster kab_g)
    di as text "  RESULT viirs `y' cohort2021 = " %8.4f _b[post7] " (" %6.4f _se[post7] ")  others = " %8.4f _b[posto] " (" %6.4f _se[posto] ")"
    quietly reghdfe `y' post7 posto, absorb(sv spw hw) vce(cluster kab_g)
    di as text "  RESULT viirs `y' cohort2021 hist = " %8.4f _b[post7] " (" %6.4f _se[post7] ")"
    drop post7 posto
    gen byte p7 = post & mmi7 == 1
    gen byte p6 = post & mmi7 != 1
    quietly reghdfe `y' p7 p6, absorb(sv spw) vce(cluster kab_g)
    di as text "  RESULT viirs `y' mmi7 = " %8.4f _b[p7] " (" %6.4f _se[p7] ")  mmi6 = " %8.4f _b[p6] " (" %6.4f _se[p6] ")"
    quietly reghdfe `y' p7 p6, absorb(sv spw hw) vce(cluster kab_g)
    di as text "  RESULT viirs `y' mmi7 hist = " %8.4f _b[p7] " (" %6.4f _se[p7] ")"
    drop p7 p6
}

* ── (B) studi peristiwa tahunan kohort 2021 ─────────────────────────────────
use `viirs', clear
merge m:1 id_parent_2005 using "3. temp/firstexp_windowed_p2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
merge m:1 id_parent_2005 using `assign', keep(master match) nogenerate
* hanya desa sampel KRB (file VIIRS sudah dibatasi ke desa sampel)
keep if g_wave == 7 | g_wave == 0   // kohort 2021 lawan never-exposed
gen byte mmi7 = first_mmi >= 7 & g_wave == 7 & !missing(first_mmi)
gen str2 prov2 = substr(id_parent_2005, 1, 2)
gen str4 kab4  = substr(id_parent_2005, 1, 4)
egen prov_g = group(prov2)
egen kab_g  = group(kab4)
egen vid = group(id_parent_2005)
egen provyear = group(prov_g year)
quietly count if g_wave == 7 & year == 2017
di as text "  RESULT es2021 villages = " r(N) "  of which MMI>=VII "
quietly count if mmi7 & year == 2017
di as text "  RESULT es2021 mmi7 villages = " r(N)
foreach y in lrad lit {
    capture drop e*
    forvalues t = 2013/2025 {
        if `t' == 2017 continue
        gen byte e`t' = (g_wave == 7 & year == `t')
        gen byte e7_`t' = (mmi7 & year == `t')
    }
    quietly reghdfe `y' e2013-e2016 e2018-e2025, absorb(vid provyear) vce(cluster kab_g)
    forvalues t = 2013/2025 {
        if `t' == 2017 continue
        di as text "  RESULT es2021 `y' `t' = " %8.4f _b[e`t'] " (" %6.4f _se[e`t'] ")"
    }
    quietly reghdfe `y' e2013-e2016 e2018-e2025 e7_2013-e7_2016 e7_2018-e7_2025, absorb(vid provyear) vce(cluster kab_g)
    forvalues t = 2013/2025 {
        if `t' == 2017 continue
        di as text "  RESULT es2021mmi7extra `y' `t' = " %8.4f _b[e7_`t'] " (" %6.4f _se[e7_`t'] ")"
    }
}
log close
