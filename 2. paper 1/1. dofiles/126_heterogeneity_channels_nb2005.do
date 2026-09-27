********************************************************************************
* 126_heterogeneity_channels_nb2005.do   (baru, 2026-09-27)
* Uji heterogenitas menurut saluran (Bagian 3.1), DITETAPKAN SEBELUM ESTIMASI
* (quality_reports/session_logs/2026-09-24_audit_followup.md, Tahap 34).
* Desain stacked seperti 103, tanpa riwayat dan riwayat penuh; gate dan komposit.
* Untuk tiap ciri M (tetap, diukur sebelum paparan): post x (1-M) dan post x M
* dalam satu regresi; selisih (M - bukan M) dengan SE klaster kabupaten dan p wild
* cluster bootstrap klaster provinsi (FWL + boottest, Webb, 9.999, seed 42).
*   M1 polar  : polarisasi etnis kabupaten (Bazzi, 2000) > median sampel
*   M2 police : ada kantor polisi di desa pada PODES 2005
*   M3 agri   : pertanian sumber penghasilan utama pada PODES 2005
*   M4 mmi7   : guncangan pertama MMI >= VII (pembanding M = 0)
* Tanpa bintang. Output: 5. output/tables/tab_wd_heterogeneity_nb2005.tex,
*   2. log/126_heterogeneity_channels_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/126_heterogeneity_channels_nb2005.log", replace text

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
foreach m in mpolar mpolice magri mmi7 {
    quietly count if wave_num == 2 & !missing(`m')
    local n = r(N)
    quietly summarize `m' if wave_num == 2
    di as text "  RESULT ciri `m': share = " %5.3f r(mean) "  non-missing villages = " `n'
}
keep village_code wave_num g_wave prov_g kab_g conflict_any conflict_gate mpolar mpolice magri mmi7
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
postfile `R' str8 m str16 y str4 h double b0 s0 b1 s1 d sd pd using "3. temp/heterogeneity.dta", replace
foreach m in mpolar mpolice magri mmi7 {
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

use "3. temp/heterogeneity.dta", clear
tempname fh
do "1. dofiles/auxiliary/wd_tabfmt.do"
file open `fh' using "5. output/tables/tab_wd_heterogeneity_nb2005.tex", write replace text
file write `fh' "% DIBANGKITKAN OTOMATIS oleh 1. dofiles/126_heterogeneity_channels_nb2005.do. JANGAN DIEDIT TANGAN." _n
file write `fh' "\begin{tabular}{llcccccc}" _n "\toprule" _n
file write `fh' " & & \multicolumn{3}{c}{No history} & \multicolumn{3}{c}{Full history} \\" _n
file write `fh' "\cmidrule(lr){3-5}\cmidrule(lr){6-8}" _n
file write `fh' "Characteristic & Outcome & Without & With & Difference & Without & With & Difference \\" _n " & & (1) & (2) & (3) & (4) & (5) & (6) \\" _n "\midrule" _n
local L_mpolar  "High ethnic polarisation (district)"
local L_mpolice "Police station in 2005"
local L_magri   "Farming main income in 2005"
local L_mmi7   "First shaking MMI VII or above"
local Y_conflict_gate "Gate"
local Y_conflict_any  "Composite"
foreach m in mpolar mpolice magri mmi7 {
    foreach y in conflict_gate conflict_any {
        local l1 "`L_`m'' & `Y_`y''"
        local l2 " & "
        local l3 " & "
        foreach h in none S {
            foreach v in b0 b1 d {
                quietly summarize `v' if m == "`m'" & y == "`y'" & h == "`h'"
                wdnum `r(mean)'
                local l1 "`l1' & `r(s)'"
            }
            foreach v in s0 s1 sd {
                quietly summarize `v' if m == "`m'" & y == "`y'" & h == "`h'"
                wdse `r(mean)'
                local l2 "`l2' & `r(s)'"
            }
            quietly summarize pd if m == "`m'" & y == "`y'" & h == "`h'"
            local l3 "`l3' & & & [`: di %5.3f r(mean)']"
        }
        file write `fh' "`l1' \\" _n "`l2' \\" _n "`l3' \\" _n
        if "`y'" == "conflict_gate" local L_`m' ""
    }
    file write `fh' "\addlinespace" _n
}
file write `fh' "\bottomrule" _n
file write `fh' "\multicolumn{8}{p{0.97\textwidth}}{\footnotesize Effect of first exposure to MMI VI or above for villages without and with each characteristic, and the difference, in the stacked design. All characteristics are measured before exposure and were chosen before estimation: district ethnic polarisation above the sample median, computed from the 2000 population census as in \citet{bazzi_gudgeon2021}; a police station in the village in 2005; farming as the village's main source of income in 2005; and first damaging shaking at MMI VII or above. Standard errors clustered by district in parentheses; wild cluster bootstrap p-values for the difference, clustered by province (Webb weights, 9,999 replications), in brackets.} \\" _n
file write `fh' "\end{tabular}" _n
file close `fh'
log close
