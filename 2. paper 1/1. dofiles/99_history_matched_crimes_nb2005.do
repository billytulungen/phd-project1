********************************************************************************
* 99_history_matched_crimes_nb2005.do   (baru, 2026-09-24)
* Pendamping 98: kontras untuk keempat tindak (komunal, pencurian, perampokan,
* penganiayaan) dengan riwayat per luaran, klaster desa/kabupaten/provinsi.
* Perluasan 97 ke SEMUA kohort. Desain stacked: untuk tiap kohort g = 3..8
* (2008..2024) satu tumpukan berisi desa kohort g dan never-treated. Riwayat
* konflik = pola luaran pada SEMUA gelombang pra-paparan kohort itu (2..g-1)
* ("S"), atau dua gelombang terakhir sebelum paparan ("L"). FE: desa x tumpukan,
* provinsi x gelombang x tumpukan, dan (opsional) pola riwayat x gelombang x
* tumpukan. Kohort always-treated tidak masuk (tidak punya pra-periode).
* Luaran level: gate dan komposit. Kontras: pencurian lawan komunal (komposit).
* Klaster: desa dan kabupaten. Output: 2. log/99_history_matched_crimes_nb2005.log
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
log using "2. log/99_history_matched_crimes_nb2005.log", replace text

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
drop if g_wave == 2   // always-treated: tanpa pra-periode
merge 1:1 id_parent_2005 year_podes using `crime', keep(master match) nogenerate
drop if missing(conflict_any) | missing(conflict_gate) | missing(crime_theft) | missing(crime_robbery) | missing(crime_assault)   // sampel bersama
gen str2 prov2 = substr(id_parent_2005, 1, 2)
gen str4 kab4  = substr(id_parent_2005, 1, 4)
egen prov_g = group(prov2)
egen kab_g  = group(kab4)
keep village_code wave_num g_wave prov_g kab_g conflict_any conflict_gate crime_theft crime_robbery crime_assault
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
    foreach v in conflict_any conflict_gate crime_theft crime_robbery crime_assault {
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
foreach v in conflict_any conflict_gate crime_theft crime_robbery crime_assault {
    egen sSw_`v' = group(stack hS_`v' wave_num), missing
    egen sLw_`v' = group(stack hL_`v' wave_num), missing
}
count
di as text "  RESULT N stacked = " r(N)
tab stack if post == 1 & wave_num == stack

* ── (B) kontras empat tindak, riwayat per luaran ─────────────────────────────
keep sv spw stack village_code kab_g prov_g wave_num post conflict_any crime_theft crime_robbery crime_assault sSw_* sLw_*
rename conflict_any  y1
rename crime_theft   y2
rename crime_robbery y3
rename crime_assault y4
gen long rid = _n
reshape long y, i(rid) j(outcome)
gen hS = .
replace hS = sSw_conflict_any  if outcome == 1
replace hS = sSw_crime_theft   if outcome == 2
replace hS = sSw_crime_robbery if outcome == 3
replace hS = sSw_crime_assault if outcome == 4
egen osv  = group(outcome sv)
egen ospw = group(outcome spw)
egen ohS  = group(outcome hS)
local LAB1 communal
local LAB2 theft
local LAB3 robbery
local LAB4 assault
foreach h in none S {
    if "`h'" == "none" local ab "osv ospw"
    else local ab "osv ospw ohS"
    foreach cl in village_code kab_g prov_g {
        quietly reghdfe y ibn.outcome#c.post, absorb(`ab') vce(cluster `cl') noconstant
        di as text _n "  -- hist=`h'  cluster=`cl'  N=" e(N) "  nclust=" e(N_clust)
        forvalues j = 1/4 {
            di as text "    RESULT hist=`h' cl=`cl' `LAB`j'' = " %7.4f _b[`j'.outcome#c.post] " (" %6.4f _se[`j'.outcome#c.post] ")  p " %6.4f 2*ttail(e(df_r),abs(_b[`j'.outcome#c.post]/_se[`j'.outcome#c.post]))
        }
        foreach j in 1 3 4 {
            quietly lincom 2.outcome#c.post - `j'.outcome#c.post
            di as text "    RESULT hist=`h' cl=`cl' theft-`LAB`j'' = " %7.4f r(estimate) " (" %6.4f r(se) ")  p " %6.4f r(p)
        }
    }
}
log close
