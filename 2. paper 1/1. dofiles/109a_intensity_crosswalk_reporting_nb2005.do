********************************************************************************
* 109a_intensity_crosswalk_reporting_nb2005.do   (baru, 2026-09-26)
* Tinjauan kedua, kelompok 2 (desain stacked, tumpukan = 98):
*   (A) Heterogenitas intensitas: efek menurut MMI paparan pertama
*       [6, 6.5), [6.5, 7), >= 7; tanpa dan dengan riwayat seluruh jalur.
*   (B) Crosswalk: hanya desa yang tidak pernah dimekarkan (had_pemekaran = 0
*       di semua gelombang).
*   (C) Plasebo pelaporan: umur dan jenis kelamin kepala desa (responden yang
*       sama), tanpa dan dengan riwayat konflik.
* SE klaster kabupaten. Tanpa bintang.
* Output: 2. log/109a_intensity_crosswalk_reporting_nb2005.log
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
log using "2. log/109a_intensity_crosswalk_reporting_nb2005.log", replace text

import delimited "3. temp/mech_fresh_p2005.csv", clear stringcols(1)
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
keep id_parent_2005 year_podes crime_theft
tempfile crime
save `crime'

import delimited "3. temp/event_assignment_nb2005.csv", clear stringcols(1 2)
keep id_parent_2005 first_mmi
duplicates drop id_parent_2005, force
tempfile assign
save `assign'
import delimited "3. temp/placebo_admin_nb2005.csv", clear stringcols(1)
rename id_parent_2003 id_parent_2005   // nilai native 2005 (lihat CLAUDE.md)
keep id_parent_2005 year_podes kades_age kades_female
duplicates drop id_parent_2005 year_podes, force
tempfile plac
save `plac'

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
merge 1:1 id_parent_2005 year_podes using `plac', keep(master match) nogenerate
bysort village_code: egen ever_split = max(had_pemekaran)
keep village_code wave_num g_wave prov_g kab_g conflict_any conflict_gate crime_theft first_mmi ever_split kades_age kades_female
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


* ── (A) intensitas ──────────────────────────────────────────────────────────
gen byte ibin = .
replace ibin = 1 if g_wave == stack & first_mmi >= 6   & first_mmi < 6.5
replace ibin = 2 if g_wave == stack & first_mmi >= 6.5 & first_mmi < 7
replace ibin = 3 if g_wave == stack & first_mmi >= 7   & !missing(first_mmi)
egen byte vt = tag(sv)
tab stack ibin if vt & g_wave == stack, missing
forvalues b = 1/3 {
    gen byte post_i`b' = post & ibin == `b'
}
foreach y in conflict_gate conflict_any {
    foreach h in none S {
        if "`h'" == "none" local ab "sv spw"
        else local ab "sv spw sSw_`y'"
        quietly reghdfe `y' post_i1 post_i2 post_i3, absorb(`ab') vce(cluster kab_g)
        di as text "  RESULT intensity `y' hist=`h': [6,6.5) " %7.4f _b[post_i1] " (" %6.4f _se[post_i1] ")  [6.5,7) " %7.4f _b[post_i2] " (" %6.4f _se[post_i2] ")  >=7 " %7.4f _b[post_i3] " (" %6.4f _se[post_i3] ")"
    }
}

* ── (B) desa tanpa pemekaran ────────────────────────────────────────────────
quietly count if vt & ever_split == 0 & g_wave == stack
di as text "  RESULT nosplit desa terpapar = " r(N)
foreach y in conflict_gate conflict_any {
    foreach h in none S {
        if "`h'" == "none" local ab "sv spw"
        else local ab "sv spw sSw_`y'"
        quietly reghdfe `y' post if ever_split == 0, absorb(`ab') vce(cluster kab_g)
        di as text "  RESULT nosplit `y' hist=`h' = " %8.4f _b[post] " (" %6.4f _se[post] ")  p " %6.4f 2*ttail(e(df_r),abs(_b[post]/_se[post])) "  N " e(N)
    }
}

* ── (C) plasebo pelaporan ───────────────────────────────────────────────────
foreach y in kades_female kades_age {
    foreach h in none S {
        if "`h'" == "none" local ab "sv spw"
        else local ab "sv spw sSw_conflict_any"
        quietly reghdfe `y' post, absorb(`ab') vce(cluster kab_g)
        quietly summarize `y' if e(sample) & g_wave == stack & post == 0
        di as text "  RESULT report `y' hist=`h' = " %8.4f _b[post] " (" %6.4f _se[post] ")  p " %6.4f 2*ttail(e(df_r),abs(_b[post]/_se[post])) "  pre-mean " %7.3f r(mean) "  N " e(N)
    }
}
log close
