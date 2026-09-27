********************************************************************************
* 103_reversion_table_figure_nb2005.do   (baru, 2026-09-25)
* Tabel utama dan gambar untuk pembingkaian ulang (temuan reversi).
* Tabel: efek paparan pertama pada gate dan komposit dalam desain stacked
*   (tumpukan dibangun persis seperti 98), tanpa kontrol riwayat, pola dua
*   gelombang terakhir, dan seluruh jalur pra-paparan; SE klaster desa dan
*   kabupaten; p dan SK 95% wild cluster bootstrap klaster provinsi (FWL +
*   boottest, Webb, 9.999 replikasi, seed 42). Tanpa bintang (pedoman AEA).
* Gambar: sebaran 100 efek gempa palsu (dari 101) dan estimasi gempa sungguhan.
* Output: 5. output/tables/tab_reversion_main_nb2005.tex
*         5. output/figures/fig_placebo_reversion_nb2005.pdf
*         2. log/103_reversion_table_figure_nb2005.log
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
log using "2. log/103_reversion_table_figure_nb2005.log", replace text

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


* ── tabel ────────────────────────────────────────────────────────────────────
local c = 0
foreach y in conflict_gate conflict_any {
    foreach h in none L S {
        local ++c
        if "`h'" == "none" local ab "sv spw"
        else local ab "sv spw s`h'w_`y'"
        quietly reghdfe `y' post, absorb(`ab') vce(cluster village_code)
        local b`c'  = _b[post]
        local sv`c' = _se[post]
        local N`c'  = e(N)
        quietly reghdfe `y' post, absorb(`ab') vce(cluster kab_g)
        local sk`c' = _se[post]
        local nk`c' = e(N_clust)
        capture drop _ry _rp
        quietly reghdfe `y', absorb(`ab') resid(_ry)
        quietly reghdfe post, absorb(`ab') resid(_rp)
        quietly regress _ry _rp, noconstant vce(cluster prov_g)
        quietly boottest _rp, cluster(prov_g) weighttype(webb) reps(9999) seed(42) nograph
        local pw`c' = r(p)
        local lo`c' = r(CI)[1,1]
        local hi`c' = r(CI)[1,2]
        di as text "  RESULT col`c' `y' hist=`h': b=" %8.4f `b`c'' " se_v=" %6.4f `sv`c'' " se_k=" %6.4f `sk`c'' " WCB p=" %6.4f `pw`c'' " CI=[" %7.4f `lo`c'' ", " %7.4f `hi`c'' "] N=" `N`c''
    }
}
quietly summarize conflict_gate if post == 0 & g_wave == stack
local mg = r(mean)
quietly summarize conflict_any if post == 0 & g_wave == stack
local ma = r(mean)
di as text "  RESULT pre-exposure mean gate=" %6.4f `mg' " any=" %6.4f `ma'

do "1. dofiles/auxiliary/wd_tabfmt.do"
tempname fh
file open `fh' using "5. output/tables/tab_reversion_main_nb2005.tex", write replace text
file write `fh' "% tab_reversion_main_nb2005.tex" _n "% DIBANGKITKAN OTOMATIS oleh 1. dofiles/103_reversion_table_figure_nb2005.do. JANGAN DIEDIT TANGAN." _n
file write `fh' "\begin{tabular}{lcccccc}" _n "\toprule" _n
file write `fh' " & \multicolumn{3}{c}{Mass-brawl gate} & \multicolumn{3}{c}{Subtype composite} \\" _n
file write `fh' "\cmidrule(lr){2-4}\cmidrule(lr){5-7}" _n
file write `fh' " & (1) & (2) & (3) & (4) & (5) & (6) \\" _n "\midrule" _n
local lb "First exposure"
local ls ""
local lp ""
local lc "\quad Wild bootstrap 95\% interval"
forvalues c = 1/6 {
    wdnum `b`c''
    local lb "`lb' & `r(s)'"
    wdse `sk`c''
    local ls "`ls' & `r(s)'"
    local lp = "`lp' & [" + strtrim(string(`pw`c'', "%5.3f")) + "]"
    wdnum `lo`c''
    local l1 "`r(s)'"
    wdnum `hi`c''
    local lc "`lc' & [`l1', `r(s)']"
}
file write `fh' "`lb' \\" _n " `ls' \\" _n "\quad Wild bootstrap \(p\) `lp' \\" _n "`lc' \\" _n "\addlinespace" _n
file write `fh' "Conflict history held fixed & None & Last two waves & Full & None & Last two waves & Full \\" _n
file write `fh' "Village-by-stack effects & Yes & Yes & Yes & Yes & Yes & Yes \\" _n
file write `fh' "Province-by-wave-by-stack effects & Yes & Yes & Yes & Yes & Yes & Yes \\" _n
wdnum `mg'
local m1 "`r(s)'"
wdnum `ma'
local m2 "`r(s)'"
file write `fh' "Pre-exposure mean, exposed villages & \multicolumn{3}{c}{`m1'} & \multicolumn{3}{c}{`m2'} \\" _n
file write `fh' "Observations"
forvalues c = 1/6 {
    file write `fh' " & " %9.0fc (`N`c'')
}
file write `fh' " \\" _n "Districts (clusters)"
forvalues c = 1/6 {
    file write `fh' " & " %4.0f (`nk`c'')
}
file write `fh' " \\" _n "\bottomrule" _n
file write `fh' "\multicolumn{7}{p{0.95\textwidth}}{\footnotesize An observation is a village in a census wave within the stack of one cohort of first exposure at MMI VI or above (2008 to 2024 waves); each stack contains that cohort and all villages never exposed through 2024. Linear probability model of the effect of first exposure on the probability that the village reports each outcome in the preceding twelve months. Columns 2, 3, 5 and 6 add fixed effects for the village's pattern of reported conflict in the last two, or in every, pre-exposure wave, interacted with stack and wave. Standard errors clustered by district in parentheses. Wild cluster bootstrap p-values and 95 percent intervals use province clusters (28), Webb weights and 9,999 replications after partialling out the fixed effects.} \\" _n
file write `fh' "\end{tabular}" _n
file close `fh'

* ── gambar ───────────────────────────────────────────────────────────────────
use "3. temp/placebo_reversion_draws.dta", clear
local rg = `b1'
local ra = `b4'
twoway (histogram b_gate, width(0.001) color(gs11) lcolor(gs8)), ///
    xline(`rg', lcolor(black) lwidth(thick) lpattern(solid)) xline(0, lcolor(gs6) lpattern(dash)) ///
    xscale(range(-0.03 0.005)) xlabel(-0.03(0.01)0) ///
    title("Mass-brawl gate", size(medium)) text(120 `rg' " Actual earthquakes", place(e) size(small)) xtitle("Estimated effect") ytitle("Density") ///
    graphregion(color(white)) name(g1, replace) legend(off)
twoway (histogram b_any, width(0.001) color(gs11) lcolor(gs8)), ///
    xline(`ra', lcolor(black) lwidth(thick) lpattern(solid)) xline(0, lcolor(gs6) lpattern(dash)) ///
    xscale(range(-0.03 0.005)) xlabel(-0.03(0.01)0) ///
    title("Subtype composite", size(medium)) text(120 `ra' " Actual earthquakes", place(e) size(small)) xtitle("Estimated effect") ytitle("Density") ///
    graphregion(color(white)) name(g2, replace) legend(off)
graph combine g1 g2, cols(2) graphregion(color(white)) ysize(3) xsize(7) ///
    note("Bars: 100 placebo draws assigning fake exposure to never-exposed villages with the same pre-exposure conflict history." "Solid line: estimate for actual earthquakes. Dashed line: zero.", size(vsmall))
graph export "5. output/figures/fig_placebo_reversion_nb2005.pdf", replace
di as text "  RESULT figure written"
log close
