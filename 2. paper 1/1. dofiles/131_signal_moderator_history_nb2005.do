********************************************************************************
* 131_signal_moderator_history_nb2005.do   (baru, 2026-09-27)
* EKSPLORATIF (di luar daftar yang ditetapkan pada Tahap 34): uji ulang moderator
* sinyal ponsel naskah lama (paper1_journal.tex; 76/89/91) dengan desain stacked
* naskah WD, tanpa dan dengan riwayat penuh. M = ada sinyal ponsel (mblphn) pada
* PODES 2005, dipatok sebelum kohort mana pun terpapar. Cara estimasi sama dengan
* 126: post x (1-M) dan post x M, selisih dengan SE klaster kabupaten dan p wild
* cluster bootstrap klaster provinsi. Tanpa bintang.
* Output: 2. log/131_signal_moderator_history_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/131_signal_moderator_history_nb2005.log", replace text

import delimited "3. temp/polarization_kab.csv", clear stringcols(1)
keep kab eth_polar00
rename kab kab4
replace kab4 = string(real(kab4), "%04.0f") if !mi(real(kab4))
tempfile pol
save `pol'

import delimited "3. temp/event_assignment_nb2005.csv", clear stringcols(1 2)
keep id_parent_2005 first_mmi
duplicates drop id_parent_2005, force   // satu intensitas pertama per desa (sama dengan 109a)
tempfile assign
save `assign'

import delimited "3. temp/mech_fresh_p2005.csv", clear stringcols(1)
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
keep id_parent_2005 year_podes crime_theft agri_income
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
* ciri dasar 2005 (tetap per desa)
bysort village_code: egen byte msig = max(cond(wave_num == 2, mblphn, .))
bysort village_code: egen byte police05 = max(cond(wave_num == 2, police, .))
bysort village_code: egen byte agri05   = max(cond(wave_num == 2, agri_income, .))
merge m:1 kab4 using `pol', keep(master match)
quietly count if _merge == 1 & wave_num == 2
di as text "  RESULT desa tanpa data polarisasi = " r(N)
drop _merge
merge m:1 id_parent_2005 using `assign', keep(master match) nogenerate
quietly summarize eth_polar00 if wave_num == 2, detail
local med = r(p50)
gen byte mpolar = eth_polar00 > `med' if !missing(eth_polar00)
gen byte mpolice = police05
gen byte magri = agri05
gen byte mmi7 = (first_mmi >= 7 & !missing(first_mmi) & g_wave >= 3)
foreach m in msig {
    quietly count if wave_num == 2 & !missing(`m')
    local n = r(N)
    quietly summarize `m' if wave_num == 2
    di as text "  RESULT ciri `m': share = " %5.3f r(mean) "  non-missing villages = " `n'
}
keep village_code wave_num g_wave prov_g kab_g conflict_any conflict_gate msig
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

tempname R
postfile `R' str8 m str16 y str4 h double b0 s0 b1 s1 d sd pd using "3. temp/signal_moderator.dta", replace
foreach m in msig {
    gen byte p1 = post * (`m' == 1)
    gen byte p0 = post * (`m' == 0)
    foreach y in conflict_gate conflict_any {
        foreach h in none S {
            if "`h'" == "none" local ab "sv spw"
            else local ab "sv spw sSw_`y'"
            quietly reghdfe `y' p0 p1 if !missing(`m'), absorb(`ab') vce(cluster kab_g)
            local b0 = _b[p0]
            local s0 = _se[p0]
            local b1 = _b[p1]
            local s1 = _se[p1]
            quietly lincom p1 - p0
            local d = r(estimate)
            local sd = r(se)
            capture drop _ry _r0 _r1
            quietly reghdfe `y' if !missing(`m'), absorb(`ab') resid(_ry)
            quietly reghdfe p0 if !missing(`m'), absorb(`ab') resid(_r0)
            quietly reghdfe p1 if !missing(`m'), absorb(`ab') resid(_r1)
            quietly regress _ry _r0 _r1 if !missing(`m'), noconstant vce(cluster prov_g)
            capture quietly boottest (_r1 = _r0), cluster(prov_g) weighttype(webb) reps(9999) seed(42) nograph
            local pd = cond(_rc, ., r(p))
            post `R' ("`m'") ("`y'") ("`h'") (`b0') (`s0') (`b1') (`s1') (`d') (`sd') (`pd')
            di as text "  RESULT het `m' `y' hist=`h': M=0 " %8.4f `b0' " (" %6.4f `s0' ")  M=1 " %8.4f `b1' " (" %6.4f `s1' ")  diff " %8.4f `d' " (" %6.4f `sd' ")  WCBp " %6.4f `pd'
        }
    }
    drop p1 p0
}
postclose `R'

log close
