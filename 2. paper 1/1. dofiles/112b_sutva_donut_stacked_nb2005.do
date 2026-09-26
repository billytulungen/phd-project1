********************************************************************************
* 112b_sutva_donut_stacked_nb2005.do   (baru, 2026-09-26)
* Uji SUTVA untuk desain stacked naskah World Development (pedoman Bellemare:
* limpahan ke unit pembanding). Tumpukan dibangun persis seperti 103.
*   (A) Donat: buang desa pembanding (never-exposed) yang berjarak < 25 km atau
*       < 50 km dari desa terpapar kohort tumpukan itu (jarak dari 112a).
*   (B) Cincin: pertahankan semua pembanding, tambahkan indikator pasca-paparan
*       untuk pembanding dalam 0-25 km dan 25-50 km. Koefisiennya mengukur
*       limpahan ke pembanding dekat relatif terhadap pembanding jauh.
* Tanpa dan dengan pola riwayat penuh; SE klaster kabupaten. Tanpa bintang.
* Output: 2. log/112b_sutva_donut_stacked_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/112b_sutva_donut_stacked_nb2005.log", replace text

import delimited "3. temp/donut_dist_p2005.csv", clear stringcols(1)
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
rename g_wave_stack stack
tempfile dist
save `dist'

import delimited "3. temp/mech_fresh_p2005.csv", clear stringcols(1)
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
keep id_parent_2005 year_podes crime_theft
tempfile crime
save `crime'

use "4. cleandata/podes_mmi_p2005_b2005.dta", clear
keep if in_sample == 1   // KRB sedang/tinggi
gen wave_num = .
forvalues i = 1/7 {
    local yr : word `i' of 2005 2008 2011 2014 2018 2021 2024
    replace wave_num = `i' + 1 if year_podes == `yr'
}
merge m:1 id_parent_2005 using "3. temp/firstexp_windowed_p2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
drop if g_wave == 2   // always-treated: tanpa pra-periode
merge 1:1 id_parent_2005 year_podes using `crime', keep(master match) nogenerate
drop if missing(conflict_any) | missing(conflict_gate) | missing(crime_theft)   // sampel bersama (sama dengan 103)
gen str2 prov2 = substr(id_parent_2005, 1, 2)
gen str4 kab4  = substr(id_parent_2005, 1, 4)
egen prov_g = group(prov2)
egen kab_g  = group(kab4)
keep id_parent_2005 village_code wave_num g_wave prov_g kab_g conflict_any conflict_gate
tempfile base
save `base'

tempfile stacks
local first = 1
forvalues g = 3/8 {
    use `base', clear
    keep if g_wave == `g' | g_wave == 0
    gen stack = `g'
    gen byte post = (g_wave == `g' & wave_num >= `g')
    foreach v in conflict_any conflict_gate {
        local sS ""
        forvalues w = 2/`=`g'-1' {
            gen _t = `v' if wave_num == `w'
            bysort village_code: egen _h`w' = max(_t)
            drop _t
            local sS "`sS' _h`w'"
        }
        egen hS_`v' = group(`sS'), missing
        drop _h*
    }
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
merge m:1 id_parent_2005 stack using `dist', keep(master match)
count if _merge == 1
di as text "  RESULT tanpa jarak (master only) = " r(N)
drop _merge
egen sv  = group(stack village_code)
egen spw = group(stack prov_g wave_num)
foreach v in conflict_any conflict_gate {
    egen sSw_`v' = group(stack hS_`v' wave_num), missing
}
count
di as text "  RESULT N stacked = " r(N)
gen byte ctrl = (g_wave == 0)
gen byte near25 = ctrl & dist_km < 25
gen byte near50 = ctrl & dist_km < 50
gen byte ring1 = near25 & wave_num >= stack
gen byte ring2 = ctrl & dist_km >= 25 & dist_km < 50 & wave_num >= stack
egen byte vt = tag(sv)
foreach r in 25 50 {
    count if vt & near`r'
    di as text "  RESULT pembanding-tumpukan dalam `r' km = " r(N)
}
count if vt & ctrl
di as text "  RESULT pembanding-tumpukan total = " r(N)

foreach y in conflict_gate conflict_any {
    foreach h in none S {
        if "`h'" == "none" local ab "sv spw"
        else local ab "sv spw sSw_`y'"
        quietly reghdfe `y' post, absorb(`ab') vce(cluster kab_g)
        di as text "  RESULT sutva `y' hist=`h' all = " %8.4f _b[post] " (" %6.4f _se[post] ")  N " e(N)
        foreach r in 25 50 {
            quietly reghdfe `y' post if !near`r', absorb(`ab') vce(cluster kab_g)
            di as text "  RESULT sutva `y' hist=`h' donut`r' = " %8.4f _b[post] " (" %6.4f _se[post] ")  N " e(N)
        }
        quietly reghdfe `y' post ring1 ring2, absorb(`ab') vce(cluster kab_g)
        di as text "  RESULT sutva `y' hist=`h' ring: post = " %8.4f _b[post] " (" %6.4f _se[post] ")  ring0-25 = " %8.4f _b[ring1] " (" %6.4f _se[ring1] ")  ring25-50 = " %8.4f _b[ring2] " (" %6.4f _se[ring2] ")"
    }
}
log close
