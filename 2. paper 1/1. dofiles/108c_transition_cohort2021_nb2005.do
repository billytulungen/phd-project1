********************************************************************************
* 108c_transition_cohort2021_nb2005.do   (baru, 2026-09-26)
* Menjawab tinjauan kedua, poin 14 dan 15.
*   (A) Probabilitas transisi konflik: P(Y_t = 1) menurut Y_{t-1} dan menurut
*       pola dua gelombang sebelumnya, pada desa yang tidak pernah terpapar
*       (dinamika alami) dan pada desa terpapar sebelum paparan.
*   (B) Gambar jalur kohort 2021 lawan never-treated (FE desa dan provinsi x
*       gelombang, referensi 2018), gate dan komposit, dengan penanda gempa.
* Tanpa bintang. Output: 5. output/tables/tab_wd_transition_nb2005.tex,
*   5. output/figures/fig_cohort2021_nb2005.pdf,
*   2. log/108c_transition_cohort2021_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/108c_transition_cohort2021_nb2005.log", replace text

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
drop if g_wave == 2   // always-treated
gen str2 prov2 = substr(id_parent_2005, 1, 2)
gen str4 kab4  = substr(id_parent_2005, 1, 4)
egen prov_g = group(prov2)
egen kab_g  = group(kab4)
egen provwave = group(prov_g wave_num)
xtset village_code wave_num

* ── (A) transisi ────────────────────────────────────────────────────────────
tempname ft
file open `ft' using "5. output/tables/tab_wd_transition_nb2005.tex", write replace text
file write `ft' "% DIBANGKITKAN OTOMATIS oleh 1. dofiles/108c_transition_cohort2021_nb2005.do. JANGAN DIEDIT TANGAN." _n
file write `ft' "\begin{tabular}{lcccc}" _n "\toprule" _n
file write `ft' " & \multicolumn{2}{c}{Mass-brawl gate} & \multicolumn{2}{c}{Subtype composite} \\" _n
file write `ft' "\cmidrule(lr){2-3}\cmidrule(lr){4-5}" _n
file write `ft' "Conflict in the previous two waves & Never exposed & Exposed, before exposure & Never exposed & Exposed, before exposure \\" _n "\midrule" _n
foreach y in conflict_gate conflict_any {
    gen l1_`y' = L.`y'
    gen l2_`y' = L2.`y'
}
gen byte grp = cond(g_wave == 0, 0, 1)
gen byte use = (g_wave == 0) | (g_wave >= 3 & wave_num < g_wave)
local rows "0 1 00 01 10 11"
local lab0  "None in the previous wave"
local lab1  "Conflict in the previous wave"
local lab00 "\quad None in either wave"
local lab01 "\quad Previous wave only"
local lab10 "\quad Two waves before only"
local lab11 "\quad Both waves"
foreach r of local rows {
    file write `ft' "`lab`r''"
    foreach y in conflict_gate conflict_any {
        foreach g in 0 1 {
            if strlen("`r'") == 1 local cond "l1_`y' == `r'"
            else local cond "l1_`y' == `=substr("`r'",1,1)' & l2_`y' == `=substr("`r'",2,1)'"
            quietly summarize `y' if use & grp == `g' & `cond'
            local m = r(mean)
            local n = r(N)
            di as text "  RESULT trans `y' grp=`g' hist=`r': P(y=1) = " %6.4f `m' "  N = " `n'
            file write `ft' " & " %5.3f (`m')
        }
    }
    file write `ft' " \\" _n
    if "`r'" == "1" file write `ft' "\addlinespace" _n "\multicolumn{5}{l}{\textit{By the previous two waves}} \\" _n
}
file write `ft' "\bottomrule" _n
file write `ft' "\multicolumn{5}{p{0.95\textwidth}}{\footnotesize Share of village-waves reporting conflict, by the village's reported conflict in the preceding one or two census waves (about three and six years earlier). Never-exposed villages: all waves. Exposed villages: waves before first exposure only. Villages exposed before 2005 are excluded.} \\" _n "\end{tabular}" _n
file close `ft'

* ── (B) jalur kohort 2021 ───────────────────────────────────────────────────
keep if g_wave == 7 | g_wave == 0
gen rel = wave_num - 7 if g_wave == 7
foreach k in 5 4 3 2 {
    gen byte m`k' = (rel == -`k')
}
gen byte p0 = (rel == 0)
gen byte p1 = (rel == 1)
tempname E
postfile `E' str14 outcome int year double b se using "3. temp/cohort2021_path.dta", replace
foreach y in conflict_gate conflict_any {
    quietly reghdfe `y' m5 m4 m3 m2 p0 p1, absorb(village_code provwave) vce(cluster kab_g)
    local yrs "2005 2008 2011 2014 2021 2024"
    local i = 0
    foreach t in m5 m4 m3 m2 p0 p1 {
        local ++i
        local yr : word `i' of `yrs'
        post `E' ("`y'") (`yr') (_b[`t']) (_se[`t'])
        di as text "  RESULT c2021 `y' `yr' = " %8.4f _b[`t'] " (" %6.4f _se[`t'] ")"
    }
    post `E' ("`y'") (2018) (0) (0)
}
postclose `E'
use "3. temp/cohort2021_path.dta", clear
gen lo = b - 1.96*se
gen hi = b + 1.96*se
foreach y in conflict_gate conflict_any {
    local ttl = cond("`y'" == "conflict_gate", "Mass-brawl gate", "Subtype composite")
    twoway (rcap lo hi year if outcome == "`y'", lcolor(gs8)) ///
           (connected b year if outcome == "`y'", sort lcolor(black) mcolor(black) msymbol(O)), ///
        yline(0, lcolor(gs12)) ///
        xline(2018.6, lcolor(maroon) lpattern(dash)) xline(2019.7, lcolor(maroon) lpattern(dash)) ///
        xline(2020.33 2021.33, lcolor(gs10) lpattern(dot)) ///
        xlabel(2005 2008 2011 2014 2018 2021 2024) ///
        text(0.09 2018.6 "Lombok, Palu", place(w) size(vsmall) color(maroon)) ///
        text(0.09 2019.7 "Ambon", place(e) size(vsmall) color(maroon)) ///
        title("`ttl'", size(medium)) xtitle("Census wave") ytitle("Difference from never-exposed villages") ///
        legend(off) graphregion(color(white)) name(`y', replace)
}
graph combine conflict_gate conflict_any, cols(2) graphregion(color(white)) ysize(3) xsize(7) ///
    note("Villages first exposed in the 2021 wave against never-exposed villages, with village and province-by-wave fixed effects; 2018 = 0." "95% intervals clustered by district. Dashed lines: the 2018 Lombok and Palu and 2019 Ambon earthquakes. Dotted lines: the 2021 recall window.", size(vsmall))
graph export "5. output/figures/fig_cohort2021_nb2005.pdf", replace
di as text "  RESULT figure written"
log close
