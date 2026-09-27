********************************************************************************
* 120_instrumental_era_nb2005.do   (baru, 2026-09-27)
* Patahan kualitas ShakeMap 2013: sebelum 2013 rekonstruksi model dan cakupan
* tidak lengkap, sejak 2013 instrumental dan lengkap. Desain stacked (seperti 103)
* dipisah menurut era kohort:
*   era rekonstruksi : kohort gelombang 2008, 2011, 2014 (gempa Mei 2005 - Mei 2014;
*                      kohort 2014 sebagian besar sebelum 2013)
*   era instrumental : kohort gelombang 2018, 2021, 2024 (gempa sejak Mei 2014)
* Gate dan komposit, tanpa riwayat dan riwayat penuh. SE klaster kabupaten; p dan
* SK 95% wild cluster bootstrap klaster provinsi (FWL + boottest, Webb, 9.999,
* seed 42); SK 90% untuk uji ekuivalensi. Tanpa bintang.
* Output: 2. log/120_instrumental_era_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/120_instrumental_era_nb2005.log", replace text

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
keep village_code wave_num g_wave prov_g kab_g conflict_any conflict_gate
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
gen byte era = cond(stack >= 6, 2, 1)   // 1 rekonstruksi, 2 instrumental
egen sv  = group(stack village_code)
egen spw = group(stack prov_g wave_num)
foreach v in conflict_any conflict_gate {
    egen sSw_`v' = group(stack hS_`v' wave_num), missing
}
foreach e in 1 2 {
    local lab = cond(`e' == 1, "reconstructed", "instrumental")
    quietly count if era == `e' & post == 1 & wave_num == stack
    di as text "  RESULT era `lab' exposed villages = " r(N)
    foreach y in conflict_gate conflict_any {
        quietly summarize `y' if era == `e' & post == 0 & g_wave == stack
        di as text "  RESULT era `lab' premean `y' = " %6.4f r(mean)
        foreach h in none S {
            if "`h'" == "none" local ab "sv spw"
            else local ab "sv spw sSw_`y'"
            quietly reghdfe `y' post if era == `e', absorb(`ab') vce(cluster kab_g)
            local b = _b[post]
            local s = _se[post]
            local N = e(N)
            capture drop _ry _rp
            quietly reghdfe `y' if era == `e', absorb(`ab') resid(_ry)
            quietly reghdfe post if era == `e', absorb(`ab') resid(_rp)
            quietly regress _ry _rp if era == `e', noconstant vce(cluster prov_g)
            quietly boottest _rp, cluster(prov_g) weighttype(webb) reps(9999) seed(42) nograph
            local p = r(p)
            local lo = r(CI)[1,1]
            local hi = r(CI)[1,2]
            quietly boottest _rp, cluster(prov_g) weighttype(webb) reps(9999) seed(42) level(90) nograph
            local lo90 = r(CI)[1,1]
            local hi90 = r(CI)[1,2]
            di as text "  RESULT era `lab' `y' hist=`h' = " %8.4f `b' " (" %6.4f `s' ")  WCBp " %6.4f `p' ///
                "  CI95 [" %7.4f `lo' ", " %7.4f `hi' "]  CI90 [" %7.4f `lo90' ", " %7.4f `hi90' "]  N " `N'
        }
    }
}
log close
