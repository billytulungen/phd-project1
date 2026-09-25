********************************************************************************
* 107_placebo1000_support_nb2005.do   (baru, 2026-09-26)
* Menindaklanjuti tinjauan: (A) tabel common support per kohort; (B) plasebo
* gempa palsu 1.000 undian dengan pengambilan desa palsu di dalam strata
* PROVINSI x kohort x pola riwayat (101 hanya kohort x riwayat); persentil
* estimasi gempa sungguhan dalam sebaran plasebo; gambar baru.
* Tumpukan persis seperti 98/101. Tanpa bintang (pedoman AEA).
* Output: 5. output/tables/tab_wd_support_nb2005.tex
*         5. output/figures/fig_placebo1000_nb2005.pdf
*         3. temp/placebo1000_draws.dta
*         2. log/107_placebo1000_support_nb2005.log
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
log using "2. log/107_placebo1000_support_nb2005.log", replace text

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


* ── estimasi asli ──────────────────────────────────────────────────────────
quietly reghdfe conflict_gate post, absorb(sv spw) vce(cluster kab_g)
local rg = _b[post]
quietly reghdfe conflict_any post, absorb(sv spw) vce(cluster kab_g)
local ra = _b[post]
di as text "  RESULT real gate = " %8.4f `rg' "  any = " %8.4f `ra'

egen byte vtag = tag(sv)
gen byte treated = (g_wave == stack)

* ── (A) common support ───────────────────────────────────────────────────────
egen n_ctl_h  = total(vtag * !treated), by(stack hS_conflict_any)
egen n_ctl_ph = total(vtag * !treated), by(stack prov_g hS_conflict_any)
egen n_trt_ph = total(vtag * treated),  by(stack prov_g hS_conflict_any)
local W3 "2008"
local W4 "2011"
local W5 "2014"
local W6 "2018"
local W7 "2021"
local W8 "2024"
tempname fs
file open `fs' using "5. output/tables/tab_wd_support_nb2005.tex", write replace text
file write `fs' "% DIBANGKITKAN OTOMATIS oleh 1. dofiles/107_placebo1000_support_nb2005.do. JANGAN DIEDIT TANGAN." _n
file write `fs' "\begin{tabular}{lcccc}" _n "\toprule" _n
file write `fs' " & Exposed & Distinct & \multicolumn{2}{c}{Share of exposed villages with a never-exposed} \\" _n
file write `fs' " & villages & histories & \multicolumn{2}{c}{village of identical history} \\" _n
file write `fs' "\cmidrule(lr){4-5}" _n " & & & in the cohort & in the same province \\" _n "\midrule" _n
local tt = 0
local th = 0
local tp = 0
forvalues g = 3/8 {
    quietly count if vtag & treated & stack == `g'
    local nt = r(N)
    quietly count if vtag & treated & stack == `g' & n_ctl_h > 0
    local nh = r(N)
    quietly count if vtag & treated & stack == `g' & n_ctl_ph > 0
    local np = r(N)
    quietly levelsof hS_conflict_any if stack == `g' & treated
    local nd = r(r)
    local tt = `tt' + `nt'
    local th = `th' + `nh'
    local tp = `tp' + `np'
    di as text "  RESULT support cohort`g': exposed " `nt' "  histories " `nd' "  with support(cohort) " %5.3f `nh'/`nt' "  with support(province) " %5.3f `np'/`nt'
    file write `fs' "First exposed in `W`g'' wave & " %6.0fc (`nt') " & " %3.0f (`nd') " & " %5.3f (`nh'/`nt') " & " %5.3f (`np'/`nt') " \\" _n
}
di as text "  RESULT support all: exposed " `tt' "  cohort " %5.3f `th'/`tt' "  province " %5.3f `tp'/`tt'
file write `fs' "\addlinespace" _n "All cohorts & " %6.0fc (`tt') " & & " %5.3f (`th'/`tt') " & " %5.3f (`tp'/`tt') " \\" _n "\bottomrule" _n
file write `fs' "\multicolumn{5}{p{0.9\textwidth}}{\footnotesize History is the village's pattern of reported communal conflict in every wave before its cohort's first exposure. Support means that at least one never-exposed village in the same stack, or in the same stack and province, has an identical pattern. Exposed villages without support contribute nothing to the estimates that condition on the full history.} \\" _n "\end{tabular}" _n
file close `fs'

* ── (B) plasebo 1.000 undian, strata provinsi x kohort x riwayat ─────────────
egen n_cell = total(vtag * treated), by(stack prov_g hS_conflict_any)
drop if treated   // desa terpapar asli keluar dari sampel plasebo
tempname P
postfile `P' int draw double b_gate b_any long n_fake using "3. temp/placebo1000_draws.dta", replace
set seed 42
forvalues r = 1/1000 {
    quietly {
        capture drop u rk fake_v fake post_f
        gen double u = runiform() if vtag
        bysort stack prov_g hS_conflict_any (u): gen long rk = _n if vtag
        gen byte fake_v = (rk <= n_cell) if vtag
        egen byte fake = max(fake_v), by(sv)
        gen byte post_f = fake & wave_num >= stack
        count if fake_v == 1
        local nf = r(N)
        reghdfe conflict_gate post_f, absorb(sv spw)
        local bg = _b[post_f]
        reghdfe conflict_any post_f, absorb(sv spw)
        local ba = _b[post_f]
    }
    post `P' (`r') (`bg') (`ba') (`nf')
    if mod(`r', 50) == 0 di as text "  undian `r': gate " %8.4f `bg' "  komposit " %8.4f `ba' "  n_palsu " `nf'
}
postclose `P'

use "3. temp/placebo1000_draws.dta", clear
foreach v in b_gate b_any {
    local real = cond("`v'" == "b_gate", `rg', `ra')
    quietly summarize `v', detail
    local m = r(mean)
    local sd = r(sd)
    _pctile `v', percentiles(2.5 97.5)
    local q1 = r(r1)
    local q2 = r(r2)
    quietly count if `v' <= `real'
    local pr = r(N) / _N
    quietly count if `v' < 0
    local neg = r(N)
    di as text "  RESULT p1000 `v': mean " %8.4f `m' " sd " %6.4f `sd' " q2.5 " %8.4f `q1' " q97.5 " %8.4f `q2' "  real " %8.4f `real' " percentile_real " %5.3f `pr' "  negative " `neg' "/" _N
}
quietly summarize n_fake
di as text "  RESULT p1000 n_fake mean = " %8.1f r(mean) " min " r(min) " max " r(max)

twoway (histogram b_gate, width(0.0005) color(gs11) lcolor(gs8)), ///
    xline(`rg', lcolor(black) lwidth(thick) lpattern(solid)) xline(0, lcolor(gs6) lpattern(dash)) ///
    xscale(range(-0.035 0.005)) xlabel(-0.03(0.01)0) ///
    title("Mass-brawl gate", size(medium)) xtitle("Estimated effect") ytitle("Density") ///
    graphregion(color(white)) name(g1, replace) legend(off)
twoway (histogram b_any, width(0.0005) color(gs11) lcolor(gs8)), ///
    xline(`ra', lcolor(black) lwidth(thick) lpattern(solid)) xline(0, lcolor(gs6) lpattern(dash)) ///
    xscale(range(-0.035 0.005)) xlabel(-0.03(0.01)0) ///
    title("Subtype composite", size(medium)) xtitle("Estimated effect") ytitle("Density") ///
    graphregion(color(white)) name(g2, replace) legend(off)
graph combine g1 g2, cols(2) graphregion(color(white)) ysize(3) xsize(7) ///
    note("Bars: 1,000 placebo draws assigning fake exposure to never-exposed villages with the same pre-exposure conflict history," "drawn within province, cohort and history. Solid line: estimate for actual earthquakes. Dashed line: zero.", size(vsmall))
graph export "5. output/figures/fig_placebo1000_nb2005.pdf", replace
di as text "  RESULT figure written"
log close
