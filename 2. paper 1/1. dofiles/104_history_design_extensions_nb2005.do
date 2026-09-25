********************************************************************************
* 104_history_design_extensions_nb2005.do   (baru, 2026-09-25)
* Perluasan desain berkontrol riwayat (98) untuk naskah World Development:
*   (A) event study gabungan tanpa riwayat dan dengan seluruh jalur -> Gambar 2
*   (B) sensitivitas panjang riwayat: 1, 2, 3 gelombang terakhir, seluruh jalur
*   (C) inferensi tingkat gempa: klaster = gempa pertama (desa terpapar) atau
*       provinsi (pembanding); CR1 dan wild bootstrap (FWL + boottest)
*   (D) tiga guncangan paling merusak (Lombok, Palu, Ambon) terpisah
* Tumpukan persis seperti 98. Tanpa bintang (pedoman AEA).
* Output: 2. log/104_history_design_extensions_nb2005.log
*         5. output/figures/fig_eventstudy_history_nb2005.pdf
*         3. temp/es_history_coefs.dta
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
log using "2. log/104_history_design_extensions_nb2005.log", replace text

import delimited "3. temp/mech_fresh_p2005.csv", clear stringcols(1)
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
keep id_parent_2005 year_podes crime_theft
tempfile crime
save `crime'

import delimited "3. temp/event_assignment_nb2005.csv", clear stringcols(1 2)
keep id_parent_2005 first_event_id
duplicates drop id_parent_2005, force
tempfile assign
save `assign'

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
merge m:1 id_parent_2005 using `assign', keep(master match) nogenerate
keep village_code wave_num g_wave prov_g kab_g prov2 first_event_id conflict_any conflict_gate crime_theft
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
        local s1 ""
        local s3 ""
        forvalues w = 2/`=`g'-1' {
            gen _t = `v' if wave_num == `w'
            bysort village_code: egen _h`w' = max(_t)
            drop _t
            local sS "`sS' _h`w'"
            if `w' >= `g' - 2 local sL "`sL' _h`w'"
            if `w' >= `g' - 1 local s1 "`s1' _h`w'"
            if `w' >= `g' - 3 local s3 "`s3' _h`w'"
        }
        egen hS_`v' = group(`sS'), missing
        egen hL_`v' = group(`sL'), missing
        egen h1_`v' = group(`s1'), missing
        egen h3_`v' = group(`s3'), missing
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
    egen s1w_`v' = group(stack h1_`v' wave_num), missing
    egen s3w_`v' = group(stack h3_`v' wave_num), missing
}
count
di as text "  RESULT N stacked = " r(N)
tab stack if post == 1 & wave_num == stack


* ── (A) event study gabungan ─────────────────────────────────────────────────
gen rel = wave_num - stack if g_wave == stack
gen byte e_m4 = rel <= -4 & !missing(rel)
gen byte e_m3 = rel == -3
gen byte e_m2 = rel == -2
gen byte e_p0 = rel == 0
gen byte e_p1 = rel == 1
gen byte e_p2 = rel >= 2 & !missing(rel)
tempname E
postfile `E' str14 outcome str4 hist int k double b se using "3. temp/es_history_coefs.dta", replace
foreach y in conflict_gate conflict_any {
    foreach h in none S {
        if "`h'" == "none" local ab "sv spw"
        else local ab "sv spw sSw_`y'"
        quietly reghdfe `y' e_m4 e_m3 e_m2 e_p0 e_p1 e_p2, absorb(`ab') vce(cluster kab_g)
        local k = -4
        foreach t in e_m4 e_m3 e_m2 e_p0 e_p1 e_p2 {
            if "`t'" == "e_p0" local k = 0
            post `E' ("`y'") ("`h'") (`k') (_b[`t']) (_se[`t'])
            di as text "  RESULT es `y' hist=`h' `t' = " %8.4f _b[`t'] " (" %6.4f _se[`t'] ")"
            local ++k
        }
        post `E' ("`y'") ("`h'") (-1) (0) (0)
    }
}
postclose `E'

* ── (B) sensitivitas panjang riwayat ────────────────────────────────────────
foreach y in conflict_gate conflict_any {
    foreach h in none 1 L 3 S {
        if "`h'" == "none" local ab "sv spw"
        else local ab "sv spw s`h'w_`y'"
        quietly reghdfe `y' post, absorb(`ab') vce(cluster kab_g)
        di as text "  RESULT len `y' hist=`h' = " %8.4f _b[post] " (" %6.4f _se[post] ")  p " %6.4f 2*ttail(e(df_r),abs(_b[post]/_se[post]))
    }
}

* ── (C) inferensi tingkat gempa ─────────────────────────────────────────────
gen str24 eqcl = cond(g_wave == stack & first_event_id != "", "E" + first_event_id, "P" + prov2)
egen eq_g = group(eqcl)
quietly levelsof eqcl if g_wave == stack
di as text "  RESULT gempa (klaster terpapar) = " r(r)
foreach y in conflict_gate conflict_any {
    foreach h in none S {
        if "`h'" == "none" local ab "sv spw"
        else local ab "sv spw sSw_`y'"
        quietly reghdfe `y' post, absorb(`ab') vce(cluster eq_g)
        di as text _n "  RESULT eq `y' hist=`h' = " %8.4f _b[post] " CR1 se " %6.4f _se[post] " p " %6.4f 2*ttail(e(df_r),abs(_b[post]/_se[post])) "  klaster " e(N_clust)
        capture drop _ry _rp
        quietly reghdfe `y', absorb(`ab') resid(_ry)
        quietly reghdfe post, absorb(`ab') resid(_rp)
        quietly regress _ry _rp, noconstant vce(cluster eq_g)
        quietly boottest _rp, cluster(eq_g) weighttype(webb) reps(9999) seed(42) nograph
        di as text "  RESULT eq `y' hist=`h' WCB p = " %6.4f r(p) "  CI = [" %7.4f r(CI)[1,1] ", " %7.4f r(CI)[1,2] "]"
    }
}
capture drop _ry _rp

* ── (D) tiga guncangan paling merusak, dalam tumpukan kohort 2021 ───────────
preserve
keep if stack == 7
foreach e in us1000g3ub us1000h3p4 us70005lfd {
    gen byte post_`e' = post & first_event_id == "`e'"
}
gen byte post_other = post & !inlist(first_event_id, "us1000g3ub", "us1000h3p4", "us70005lfd")
foreach y in conflict_gate conflict_any {
    foreach h in none S {
        if "`h'" == "none" local ab "sv spw"
        else local ab "sv spw sSw_`y'"
        quietly reghdfe `y' post_us1000g3ub post_us1000h3p4 post_us70005lfd post_other, absorb(`ab') vce(cluster kab_g)
        di as text "  RESULT big3 `y' hist=`h': Lombok " %7.4f _b[post_us1000g3ub] " (" %6.4f _se[post_us1000g3ub] ")  Palu " %7.4f _b[post_us1000h3p4] " (" %6.4f _se[post_us1000h3p4] ")  Ambon " %7.4f _b[post_us70005lfd] " (" %6.4f _se[post_us70005lfd] ")  lain " %7.4f _b[post_other] " (" %6.4f _se[post_other] ")"
    }
}
restore

* ── Gambar 2 ─────────────────────────────────────────────────────────────────
use "3. temp/es_history_coefs.dta", clear
gen lo = b - 1.96*se
gen hi = b + 1.96*se
gen kx = k + cond(hist == "none", -0.08, 0.08)
foreach y in conflict_gate conflict_any {
    local ttl = cond("`y'" == "conflict_gate", "Mass-brawl gate", "Subtype composite")
    twoway (rcap lo hi kx if outcome == "`y'" & hist == "none", lcolor(gs9)) ///
           (connected b kx if outcome == "`y'" & hist == "none", lcolor(gs9) mcolor(gs9) msymbol(O) lpattern(dash) sort) ///
           (rcap lo hi kx if outcome == "`y'" & hist == "S", lcolor(black)) ///
           (connected b kx if outcome == "`y'" & hist == "S", lcolor(black) mcolor(black) msymbol(D) sort), ///
        yline(0, lcolor(gs12)) xline(-0.5, lcolor(gs12) lpattern(dot)) ///
        xlabel(-4 "{&le}-4" -3 "-3" -2 "-2" -1 "-1" 0 "0" 1 "1" 2 "{&ge}2") ///
        title("`ttl'", size(medium)) xtitle("Waves relative to first exposure") ytitle("Effect") ///
        legend(order(2 "No history control" 4 "Full pre-exposure history") rows(1) size(small) position(6)) ///
        graphregion(color(white)) name(`y', replace)
}
graph combine conflict_gate conflict_any, cols(2) graphregion(color(white)) ysize(3) xsize(7)
graph export "5. output/figures/fig_eventstudy_history_nb2005.pdf", replace
di as text "  RESULT figure 2 written"
log close
