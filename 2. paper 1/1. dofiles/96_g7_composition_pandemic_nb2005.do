********************************************************************************
* 96_g7_composition_pandemic_nb2005.do   (baru, 2026-09-24)
* Kontras komposisi bertumpu pada kohort 2021 (95). Gelombang pasca-paparan
* pertama kohort itu (2021) jatuh di jendela ingatan Mei 2020-April 2021 (PSBB/
* PPKM). Berkas ini mengestimasi event study bertumpuk KHUSUS kohort 2021 versus
* never-treated, per luaran, dengan lead penuh dan dua lag terpisah: t0 = 2021
* (pandemi) dan t1 = 2024 (pasca-pandemi). Uji kontras pencurian-lawan-komunal
* dilaporkan di tiap periode, dan juga relatif terhadap rata-rata lead
* (untuk menetralkan referensi t-1 yang bisa saja tidak representatif).
* Output: 2. log/96_g7_composition_pandemic_nb2005.log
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
log using "2. log/96_g7_composition_pandemic_nb2005.log", replace text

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
rename conflict_any   y1
rename crime_theft    y2
rename crime_robbery  y3
rename crime_assault  y4
rename conflict_warga y5
rename conflict_gate  y6
gen str2 prov2 = substr(id_parent_2005, 1, 2)
keep id_parent_2005 village_code wave_num prov2 g_wave y1 y2 y3 y4 y5 y6
drop if missing(y1) | missing(y2) | missing(y3) | missing(y4) | missing(y5) | missing(y6)   // sampel bersama
egen prov_id = group(prov2)
quietly count if g_wave == 7 & wave_num == 8
di as text "  RESULT desa kohort 2021 = " r(N)

* relatif thd paparan (gelombang 7); referensi t-1 = gelombang 6 (2018)
gen rel = wave_num - 7 if g_wave == 7
foreach k in 5 4 3 2 {
    gen byte m`k' = (rel == -`k')
}
gen byte p0 = (rel == 0)
gen byte p1 = (rel == 1)

reshape long y, i(village_code wave_num) j(outcome)
egen ovill = group(outcome village_code)
egen oprovwave = group(outcome prov_id wave_num)
egen owave = group(outcome wave_num)

local LAB1 "communal"
local LAB2 "theft"
local LAB3 "robbery"
local LAB4 "assault"
local LAB5 "warga"
local LAB6 "gate"

foreach fe in oprovwave owave {
    di _n _dup(78) "="
    di "FE: `fe'"
    di _dup(78) "="
    quietly reghdfe y ibn.outcome#c.(m5 m4 m3 m2 p0 p1), absorb(ovill `fe') ///
        vce(cluster village_code) noconstant
    di as text "  N = " e(N)
    forvalues j = 1/6 {
        foreach t in m5 m4 m3 m2 p0 p1 {
            di as text "    RESULT `fe' `LAB`j'' `t' = " %8.4f _b[`j'.outcome#c.`t'] ///
                " (" %6.4f _se[`j'.outcome#c.`t'] ")  p = " %6.4f ///
                2*normal(-abs(_b[`j'.outcome#c.`t']/_se[`j'.outcome#c.`t']))
        }
    }
    foreach c in 1 6 {
        foreach t in p0 p1 m2 {
            quietly lincom 2.outcome#c.`t' - `c'.outcome#c.`t'
            di as text "    RESULT `fe' theft-minus-`LAB`c'' `t' = " %8.4f r(estimate) " (" %6.4f r(se) ")  p = " %6.4f r(p)
        }
        * relatif thd rata-rata empat lead (menetralkan pilihan referensi)
        foreach t in p0 p1 {
            quietly lincom (2.outcome#c.`t' - `c'.outcome#c.`t') - ///
                0.25*((2.outcome#c.m5 - `c'.outcome#c.m5) + (2.outcome#c.m4 - `c'.outcome#c.m4) + ///
                      (2.outcome#c.m3 - `c'.outcome#c.m3) + (2.outcome#c.m2 - `c'.outcome#c.m2))
            di as text "    RESULT `fe' theft-minus-`LAB`c'' `t' vs leadavg = " %8.4f r(estimate) " (" %6.4f r(se) ")  p = " %6.4f r(p)
        }
        quietly lincom `c'.outcome#c.p1 - 0.25*(`c'.outcome#c.m5 + `c'.outcome#c.m4 + `c'.outcome#c.m3 + `c'.outcome#c.m2)
        di as text "    RESULT `fe' `LAB`c'' p1 vs leadavg = " %8.4f r(estimate) " (" %6.4f r(se) ")  p = " %6.4f r(p)
        quietly lincom `c'.outcome#c.p0 - 0.25*(`c'.outcome#c.m5 + `c'.outcome#c.m4 + `c'.outcome#c.m3 + `c'.outcome#c.m2)
        di as text "    RESULT `fe' `LAB`c'' p0 vs leadavg = " %8.4f r(estimate) " (" %6.4f r(se) ")  p = " %6.4f r(p)
    }
}
log close
