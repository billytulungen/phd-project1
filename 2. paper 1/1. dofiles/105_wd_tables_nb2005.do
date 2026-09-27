********************************************************************************
* 105_wd_tables_nb2005.do   (baru, 2026-09-25)
* Tabel 1, 2, dan 4 untuk naskah World Development. Sampel dan tumpukan persis
* seperti 99 (sampel bersama lima luaran, always-treated dikeluarkan).
*   Tabel 1: rata-rata luaran, desa terpapar sebelum paparan lawan never-treated
*   Tabel 2: desain standar (tanpa riwayat), gabungan dan per kohort, dan tanpa
*            kohort 2021; SE klaster kabupaten
*   Tabel 4: empat tindak, tanpa riwayat dan seluruh jalur; SE kabupaten dan
*            p wild bootstrap klaster provinsi (FWL + boottest)
* Tanpa bintang (pedoman AEA).
* Output: 5. output/tables/tab_wd_desc_nb2005.tex, tab_wd_standard_nb2005.tex,
*         tab_wd_acts_nb2005.tex; 2. log/105_wd_tables_nb2005.log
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
log using "2. log/105_wd_tables_nb2005.log", replace text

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


* ── Tabel 1 ─────────────────────────────────────────────────────────────────
preserve
use `base', clear
gen byte grp = cond(g_wave >= 3, 1, 0)
gen byte pre = (g_wave >= 3 & wave_num < g_wave) | g_wave == 0
local r = 0
foreach v in conflict_gate conflict_any crime_theft crime_robbery crime_assault {
    local ++r
    quietly summarize `v' if grp == 1 & pre
    local m1_`r' = r(mean)
    quietly summarize `v' if grp == 0
    local m0_`r' = r(mean)
    di as text "  RESULT desc `v': exposed pre = " %6.4f `m1_`r'' "  never = " %6.4f `m0_`r''
}
quietly levelsof village_code if grp == 1
local nv1 = r(r)
quietly levelsof village_code if grp == 0
local nv0 = r(r)
di as text "  RESULT desc villages exposed = `nv1'  never = `nv0'"
restore
tempname f1
file open `f1' using "5. output/tables/tab_wd_desc_nb2005.tex", write replace text
file write `f1' "% DIBANGKITKAN OTOMATIS oleh 1. dofiles/105_wd_tables_nb2005.do. JANGAN DIEDIT TANGAN." _n
file write `f1' "\begin{tabular}{lcc}" _n "\toprule" _n " & Exposed villages, & Never-exposed \\" _n " & before exposure & villages \\" _n "\midrule" _n
local L1 "Any mass brawl (gate)"
local L2 "Communal conflict (subtype composite)"
local L3 "Theft"
local L4 "Robbery"
local L5 "Assault"
forvalues r = 1/5 {
    file write `f1' "`L`r''" " & " %5.3f (`m1_`r'') " & " %5.3f (`m0_`r'') " \\" _n
}
file write `f1' "\addlinespace" _n "Villages & " %9.0fc (`nv1') " & " %9.0fc (`nv0') " \\" _n "\bottomrule" _n
file write `f1' "\multicolumn{3}{p{0.8\textwidth}}{\footnotesize Share of village-waves reporting each act in the preceding twelve months. Exposed villages are first shaken at MMI \(\geq\) VI between the 2008 and 2024 waves; their means use waves before first exposure. Villages already exposed before 2005 are excluded.} \\" _n "\end{tabular}" _n
file close `f1'

* ── Tabel 2 ─────────────────────────────────────────────────────────────────
foreach y in conflict_gate conflict_any {
    quietly reghdfe `y' post, absorb(sv spw) vce(cluster kab_g)
    local T_`y'_all  = _b[post]
    local S_`y'_all  = _se[post]
    local N_`y'_all  = e(N)
    local C_`y'_all  = e(N_clust)
    quietly summarize `y' if g_wave > 0 & stack == g_wave & wave_num < stack
    local M_`y' = r(mean)
    quietly reghdfe `y' post if stack != 7, absorb(sv spw) vce(cluster kab_g)
    local T_`y'_no7  = _b[post]
    local S_`y'_no7  = _se[post]
    di as text "  RESULT std `y' all = " %8.4f `T_`y'_all' " (" %6.4f `S_`y'_all' ")  no2021 = " %8.4f `T_`y'_no7' " (" %6.4f `S_`y'_no7' ")"
    forvalues g = 3/8 {
        quietly reghdfe `y' post if stack == `g', absorb(sv spw) vce(cluster kab_g)
        local T_`y'_`g' = _b[post]
        local S_`y'_`g' = _se[post]
        di as text "    RESULT std `y' cohort`g' = " %8.4f _b[post] " (" %6.4f _se[post] ")"
    }
}
forvalues g = 3/8 {
    quietly levelsof village_code if stack == `g' & g_wave == `g'
    local n_`g' = r(r)
}
do "1. dofiles/auxiliary/wd_tabfmt.do"
local W3 "2008"
local W4 "2011"
local W5 "2014"
local W6 "2018"
local W7 "2021"
local W8 "2024"
tempname f2
file open `f2' using "5. output/tables/tab_wd_standard_nb2005.tex", write replace text
file write `f2' "% DIBANGKITKAN OTOMATIS oleh 1. dofiles/105_wd_tables_nb2005.do. JANGAN DIEDIT TANGAN." _n
file write `f2' "\begin{tabular}{lccc}" _n "\toprule" _n " & Exposed & Mass-brawl & Subtype \\" _n " & villages & gate & composite \\" _n " & & (1) & (2) \\" _n "\midrule" _n
foreach c in all 3 4 5 6 7 8 no7 {
    if "`c'" == "all" {
        local lab "All cohorts"
        local nn = `n_3' + `n_4' + `n_5' + `n_6' + `n_7' + `n_8'
    }
    else if "`c'" == "no7" {
        local lab "All cohorts except 2021"
        local nn = `n_3' + `n_4' + `n_5' + `n_6' + `n_8'
    }
    else {
        local lab "First exposed in `W`c'' wave"
        local nn = `n_`c''
    }
    if "`c'" == "no7" file write `f2' "\addlinespace" _n
    wdnum `T_conflict_gate_`c''
    local b1 "`r(s)'"
    wdnum `T_conflict_any_`c''
    local b2 "`r(s)'"
    wdse `S_conflict_gate_`c''
    local s1 "`r(s)'"
    wdse `S_conflict_any_`c''
    local s2 "`r(s)'"
    file write `f2' "`lab' & " %9.0fc (`nn') " & `b1' & `b2' \\" _n " & & `s1' & `s2' \\" _n
    if "`c'" == "all" file write `f2' "\addlinespace" _n
}
wdnum `M_conflict_gate'
local m1 "`r(s)'"
wdnum `M_conflict_any'
local m2 "`r(s)'"
file write `f2' "\midrule" _n "Pre-exposure mean, exposed villages & & `m1' & `m2' \\" _n
file write `f2' "Observations (all cohorts) & & " %12.0fc (`N_conflict_gate_all') " & " %12.0fc (`N_conflict_any_all') " \\" _n
file write `f2' "Districts (clusters) & & " %5.0f (`C_conflict_gate_all') " & " %5.0f (`C_conflict_any_all') " \\" _n
file write `f2' "Village-by-stack effects & & Yes & Yes \\" _n "Province-by-wave-by-stack effects & & Yes & Yes \\" _n "\bottomrule" _n
file write `f2' "\multicolumn{4}{p{0.85\textwidth}}{\footnotesize An observation is a village in a census wave within the stack of one cohort of first exposure at MMI VI or above; each stack contains that cohort and all villages never exposed through 2024. Linear probability model of the effect of first exposure on the probability that the village reports each outcome in the preceding twelve months, without controls for the history of conflict. Each row is a separate regression. Standard errors clustered by district in parentheses.} \\" _n "\end{tabular}" _n
file close `f2'

* ── Tabel 4 ─────────────────────────────────────────────────────────────────
local c = 0
foreach y in conflict_any crime_theft crime_robbery crime_assault {
    foreach h in none S {
        local ++c
        if "`h'" == "none" local ab "sv spw"
        else local ab "sv spw sSw_`y'"
        quietly reghdfe `y' post, absorb(`ab') vce(cluster kab_g)
        local b`c' = _b[post]
        local s`c' = _se[post]
        capture drop _ry _rp
        quietly reghdfe `y', absorb(`ab') resid(_ry)
        quietly reghdfe post, absorb(`ab') resid(_rp)
        quietly regress _ry _rp, noconstant vce(cluster prov_g)
        quietly boottest _rp, cluster(prov_g) weighttype(webb) reps(9999) seed(42) nograph
        local p`c' = r(p)
        di as text "  RESULT acts `y' hist=`h' = " %8.4f `b`c'' " (" %6.4f `s`c'' ")  WCB p " %6.4f `p`c''
    }
}
tempname f4
file open `f4' using "5. output/tables/tab_wd_acts_nb2005.tex", write replace text
file write `f4' "% DIBANGKITKAN OTOMATIS oleh 1. dofiles/105_wd_tables_nb2005.do. JANGAN DIEDIT TANGAN." _n
file write `f4' "\begin{tabular}{lcccccccc}" _n "\toprule" _n
file write `f4' " & \multicolumn{2}{c}{Communal conflict} & \multicolumn{2}{c}{Theft} & \multicolumn{2}{c}{Robbery} & \multicolumn{2}{c}{Assault} \\" _n
file write `f4' "\cmidrule(lr){2-3}\cmidrule(lr){4-5}\cmidrule(lr){6-7}\cmidrule(lr){8-9}" _n
file write `f4' "History control & None & Full & None & Full & None & Full & None & Full \\" _n "\midrule" _n "First exposure"
forvalues c = 1/8 {
    file write `f4' " & " %7.4f (`b`c'')
}
file write `f4' " \\" _n " "
forvalues c = 1/8 {
    file write `f4' " & (" %6.4f (`s`c'') ")"
}
file write `f4' " \\" _n "Wild bootstrap \(p\)"
forvalues c = 1/8 {
    file write `f4' " & " %5.3f (`p`c'')
}
file write `f4' " \\" _n "\bottomrule" _n
file write `f4' "\multicolumn{9}{p{0.95\textwidth}}{\footnotesize Stacked design as in Table 3; each act conditions on its own pre-exposure history. Standard errors clustered by district in parentheses; wild cluster bootstrap with province clusters (28), Webb weights, 9,999 replications.} \\" _n "\end{tabular}" _n
file close `f4'
di as text "  RESULT tables written"
log close
