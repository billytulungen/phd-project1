********************************************************************************
* 98_history_matched_stacked_nb2005.do   (baru, 2026-09-24)
* Perluasan 97 ke SEMUA kohort. Desain stacked: untuk tiap kohort g = 3..8
* (2008..2024) satu tumpukan berisi desa kohort g dan never-treated. Riwayat
* konflik = pola luaran pada SEMUA gelombang pra-paparan kohort itu (2..g-1)
* ("S"), atau dua gelombang terakhir sebelum paparan ("L"). FE: desa x tumpukan,
* provinsi x gelombang x tumpukan, dan (opsional) pola riwayat x gelombang x
* tumpukan. Kohort always-treated tidak masuk (tidak punya pra-periode).
* Luaran level: gate dan komposit. Kontras: pencurian lawan komunal (komposit).
* Klaster: desa dan kabupaten. Output: 2. log/98_history_matched_stacked_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
if "$CRIMEWAVES" == "" global CRIMEWAVES 2005, 2008, 2011, 2014, 2018, 2021, 2024
set more off
capture log close
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/98_history_matched_stacked_nb2005.log", replace text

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
drop if missing(conflict_any) | missing(conflict_gate) | missing(crime_theft)   // sampel bersama
gen str2 prov2 = substr(id_parent_2005, 1, 2)
gen str4 kab4  = substr(id_parent_2005, 1, 4)
egen prov_g = group(prov2)
egen kab_g  = group(kab4)
keep village_code wave_num g_wave prov_g kab_g conflict_any conflict_gate crime_theft
tempfile base
save `base'

* ── bangun tumpukan ─────────────────────────────────────────────────────────
tempfile stacks
local first = 1
forvalues g = 3/8 {
    use `base', clear
    keep if g_wave == `g' | g_wave == 0
    gen stack = `g'
    gen byte post = (g_wave == `g' & wave_num >= `g')
    foreach v in conflict_any conflict_gate crime_theft {
        * pola riwayat penuh (S) dan dua gelombang terakhir (L)
        local sS ""
        local sL ""
        forvalues w = 2/`=`g'-1' {
            gen _t = `v' if wave_num == `w'
            bysort village_code: egen _h`w' = max(_t)
            drop _t
            local sS "`sS' _h`w'"
            if `w' >= `g' - 2 local sL "`sL' _h`w'"
        }
        egen hS_`v' = group(`sS'), missing
        egen hL_`v' = group(`sL'), missing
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
foreach v in conflict_any conflict_gate crime_theft {
    egen sSw_`v' = group(stack hS_`v' wave_num), missing
    egen sLw_`v' = group(stack hL_`v' wave_num), missing
}
count
di as text "  RESULT N stacked = " r(N)
tab stack if post == 1 & wave_num == stack

* ── (A) level, gabungan dan per kohort ───────────────────────────────────────
foreach y in conflict_gate conflict_any {
    foreach h in none L S {
        if "`h'" == "none" local ab "sv spw"
        else local ab "sv spw s`h'w_`y'"
        quietly reghdfe `y' post, absorb(`ab') vce(cluster village_code)
        local b = _b[post]
        local s1 = _se[post]
        quietly reghdfe `y' post, absorb(`ab') vce(cluster kab_g)
        di as text "  RESULT pooled `y' hist=`h' = " %8.4f `b' "  se_desa " %6.4f `s1' " p " %6.4f 2*normal(-abs(`b'/`s1')) ///
            "  se_kab " %6.4f _se[post] " p " %6.4f 2*normal(-abs(`b'/_se[post]))
        forvalues g = 3/8 {
            quietly reghdfe `y' post if stack == `g', absorb(`ab') vce(cluster village_code)
            di as text "    RESULT cohort`g' `y' hist=`h' = " %8.4f _b[post] " (" %6.4f _se[post] ")  p " %6.4f 2*ttail(e(df_r),abs(_b[post]/_se[post]))
        }
    }
}

* ── (B) kontras pencurian lawan komunal (riwayat per luaran) ────────────────
keep sv spw stack village_code kab_g wave_num post conflict_any crime_theft sSw_conflict_any sLw_conflict_any sSw_crime_theft sLw_crime_theft
rename conflict_any y1
rename crime_theft  y2
gen long rid = _n
reshape long y, i(rid) j(outcome)
gen hS = cond(outcome == 1, sSw_conflict_any, sSw_crime_theft)
gen hL = cond(outcome == 1, sLw_conflict_any, sLw_crime_theft)
egen osv  = group(outcome sv)
egen ospw = group(outcome spw)
egen ohS  = group(outcome hS)
egen ohL  = group(outcome hL)
foreach h in none L S {
    if "`h'" == "none" local ab "osv ospw"
    else local ab "osv ospw oh`h'"
    quietly reghdfe y ibn.outcome#c.post, absorb(`ab') vce(cluster village_code) noconstant
    quietly lincom 2.outcome#c.post - 1.outcome#c.post
    di as text "  RESULT contrast hist=`h': communal = " %7.4f _b[1.outcome#c.post] " theft = " %7.4f _b[2.outcome#c.post] ///
        "  theft-communal = " %7.4f r(estimate) " (" %6.4f r(se) ") p " %6.4f r(p) "  [desa]"
    quietly reghdfe y ibn.outcome#c.post, absorb(`ab') vce(cluster kab_g) noconstant
    quietly lincom 2.outcome#c.post - 1.outcome#c.post
    di as text "  RESULT contrast hist=`h': theft-communal se_kab " %6.4f r(se) " p " %6.4f r(p)
}
log close
