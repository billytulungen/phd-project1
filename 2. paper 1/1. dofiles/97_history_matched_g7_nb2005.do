********************************************************************************
* 97_history_matched_g7_nb2005.do   (baru, 2026-09-24)
* Uji reversi. Kohort 2021 (G7) memikul efek level dan kontras komposisi (95),
* dan konflik komunalnya sudah turun ~6 poin antara 2014 dan 2018, sebelum gempa
* (96). Lantai reversi di Lampiran C hanya mengondisikan pada level 2005. Berkas
* ini membandingkan G7 dengan never-treated yang punya JALUR konflik pra-paparan
* identik: FE pola-riwayat x gelombang, di atas FE desa dan prov x gelombang.
*   ketat  : pola 2005, 2008, 2011, 2014, 2018 (5 gelombang pra-paparan G7)
*   longgar: pola 2014 dan 2018 saja
* Luaran level: gate (riwayat gate) dan komposit (riwayat komposit). Kontras:
* komunal, pencurian, perampokan, gate bertumpuk; riwayat = riwayat komposit.
* Output: 2. log/97_history_matched_g7_nb2005.log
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
log using "2. log/97_history_matched_g7_nb2005.log", replace text

import delimited "3. temp/mech_fresh_p2005.csv", clear stringcols(1)
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
keep id_parent_2005 year_podes crime_theft crime_robbery crime_assault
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
keep if g_wave == 7 | g_wave == 0   // kohort 2021 lawan never-treated
merge 1:1 id_parent_2005 year_podes using `crime', keep(master match) nogenerate
keep if inlist(year_podes, $CRIMEWAVES)
drop if missing(conflict_any) | missing(conflict_gate) | missing(crime_theft) | missing(crime_robbery)   // sampel bersama
gen str2 prov2 = substr(id_parent_2005, 1, 2)
egen prov_g = group(prov2)
egen provwave = group(prov_g wave_num)

* riwayat per desa (gelombang 2..6 = 2005..2018, semuanya pra-paparan untuk G7)
foreach v in conflict_any conflict_gate {
    forvalues w = 2/6 {
        gen _t = `v' if wave_num == `w'
        bysort village_code: egen h`w'_`v' = max(_t)
        drop _t
    }
}
egen histS_any  = group(h2_conflict_any h3_conflict_any h4_conflict_any h5_conflict_any h6_conflict_any), missing
egen histL_any  = group(h5_conflict_any h6_conflict_any), missing
egen histS_gate = group(h2_conflict_gate h3_conflict_gate h4_conflict_gate h5_conflict_gate h6_conflict_gate), missing
egen histL_gate = group(h5_conflict_gate h6_conflict_gate), missing
quietly tab histS_any
di as text "  RESULT pola riwayat ketat (komposit) = " r(r)

gen byte post = (g_wave == 7 & wave_num >= 7)
gen byte p0   = (g_wave == 7 & wave_num == 7)
gen byte p1   = (g_wave == 7 & wave_num == 8)
quietly count if g_wave == 7 & wave_num == 8
di as text "  RESULT desa G7 = " r(N)

di _n "===== (A) EFEK LEVEL ====="
foreach y in conflict_gate conflict_any {
    local s = cond("`y'" == "conflict_gate", "gate", "any")
    foreach h in none L S {
        if "`h'" == "none" local ab "village_code provwave"
        else local ab "village_code provwave i.hist`h'_`s'#i.wave_num"
        quietly reghdfe `y' post, absorb(`ab') vce(cluster village_code)
        di as text "  RESULT `y' hist=`h' post = " %8.4f _b[post] " (" %6.4f _se[post] ")  p = " %6.4f 2*ttail(e(df_r),abs(_b[post]/_se[post])) "  N=" e(N)
        quietly reghdfe `y' p0 p1, absorb(`ab') vce(cluster village_code)
        di as text "  RESULT `y' hist=`h' p0 = " %8.4f _b[p0] " (" %6.4f _se[p0] ")  p = " %6.4f 2*ttail(e(df_r),abs(_b[p0]/_se[p0])) ///
            "   p1 = " %8.4f _b[p1] " (" %6.4f _se[p1] ")  p = " %6.4f 2*ttail(e(df_r),abs(_b[p1]/_se[p1]))
    }
}

di _n "===== (B) KONTRAS KOMPOSISI (bertumpuk) ====="
rename conflict_any  y1
rename crime_theft   y2
rename crime_robbery y3
rename conflict_gate y4
keep village_code wave_num provwave histS_any histL_any post p0 p1 y1 y2 y3 y4
reshape long y, i(village_code wave_num) j(outcome)
egen ovill = group(outcome village_code)
egen oprovwave = group(outcome provwave)
egen ohS = group(outcome histS_any wave_num), missing
egen ohL = group(outcome histL_any wave_num), missing
foreach h in none L S {
    if "`h'" == "none" local ab "ovill oprovwave"
    else local ab "ovill oprovwave oh`h'"
    quietly reghdfe y ibn.outcome#c.(p0 p1), absorb(`ab') vce(cluster village_code) noconstant
    foreach t in p0 p1 {
        di as text "  RESULT comp hist=`h' `t': communal = " %7.4f _b[1.outcome#c.`t'] " (" %6.4f _se[1.outcome#c.`t'] ")  theft = " %7.4f _b[2.outcome#c.`t'] " (" %6.4f _se[2.outcome#c.`t'] ")  gate = " %7.4f _b[4.outcome#c.`t'] " (" %6.4f _se[4.outcome#c.`t'] ")"
        quietly lincom 2.outcome#c.`t' - 1.outcome#c.`t'
        di as text "  RESULT comp hist=`h' `t': theft-communal = " %7.4f r(estimate) " (" %6.4f r(se) ")  p = " %6.4f r(p)
        quietly lincom 2.outcome#c.`t' - 3.outcome#c.`t'
        di as text "  RESULT comp hist=`h' `t': theft-robbery  = " %7.4f r(estimate) " (" %6.4f r(se) ")  p = " %6.4f r(p)
    }
    quietly reghdfe y ibn.outcome#c.post, absorb(`ab') vce(cluster village_code) noconstant
    quietly lincom 2.outcome#c.post - 1.outcome#c.post
    di as text "  RESULT comp hist=`h' post: communal = " %7.4f _b[1.outcome#c.post] " (" %6.4f _se[1.outcome#c.post] ")  theft-communal = " %7.4f r(estimate) " (" %6.4f r(se) ")  p = " %6.4f r(p)
}
log close
