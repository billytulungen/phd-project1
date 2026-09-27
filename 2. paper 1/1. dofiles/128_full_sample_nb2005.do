********************************************************************************
* 128_full_sample_nb2005.do   (baru, 2026-09-27)
* Uji batasan sampel: desain stacked (seperti 103) pada SEMUA desa panel, tidak
* hanya zona rawan gempa sedang/tinggi. (A) seluruh desa; (B) pembanding hanya
* dari luar zona (desa terpapar tetap semua). Gate dan komposit, tanpa riwayat
* dan riwayat penuh. SE klaster kabupaten; p wild cluster bootstrap klaster
* provinsi (FWL + boottest, Webb, 9.999, seed 42). Tanpa bintang.
* Output: 2. log/128_full_sample_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/128_full_sample_nb2005.log", replace text

import delimited "3. temp/mech_fresh_p2005.csv", clear stringcols(1)
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
keep id_parent_2005 year_podes crime_theft
tempfile crime
save `crime'

use "4. cleandata/podes_mmi_p2005_b2005.dta", clear
gen byte krb = in_sample == 1   // tidak dibatasi: seluruh desa panel (uji batasan zona)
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
keep village_code wave_num g_wave prov_g kab_g krb conflict_any conflict_gate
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
egen sv  = group(stack village_code)
egen spw = group(stack prov_g wave_num)
foreach v in conflict_any conflict_gate {
    egen sSw_`v' = group(stack hS_`v' wave_num), missing
}
gen byte sA = 1
gen byte sB = (g_wave == stack) | (g_wave == 0 & krb == 0)   // pembanding hanya luar zona
egen byte vt = tag(sv)
foreach smp in A B {
    quietly count if vt & s`smp' & g_wave == stack
    local ne = r(N)
    quietly count if vt & s`smp' & g_wave == 0
    di as text "  RESULT sample `smp': exposed village-stacks " `ne' "  comparison village-stacks " r(N)
    foreach y in conflict_gate conflict_any {
        foreach h in none S {
            if "`h'" == "none" local ab "sv spw"
            else local ab "sv spw sSw_`y'"
            quietly reghdfe `y' post if s`smp', absorb(`ab') vce(cluster kab_g)
            local b = _b[post]
            local se = _se[post]
            local N = e(N)
            capture drop _ry _rp
            quietly reghdfe `y' if s`smp', absorb(`ab') resid(_ry)
            quietly reghdfe post if s`smp', absorb(`ab') resid(_rp)
            quietly regress _ry _rp if s`smp', noconstant vce(cluster prov_g)
            quietly boottest _rp, cluster(prov_g) weighttype(webb) reps(9999) seed(42) nograph
            di as text "  RESULT full`smp' `y' hist=`h' = " %8.4f `b' " (" %6.4f `se' ")  WCBp " %6.4f r(p) "  N " `N'
        }
    }
}
log close
