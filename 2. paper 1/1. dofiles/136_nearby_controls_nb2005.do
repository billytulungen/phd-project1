********************************************************************************
* 136_nearby_controls_nb2005.do   (baru, 2026-09-27)
* Pembanding dekat berbentuk cincin donat: desa terpapar hanya dibandingkan
* dengan desa never-exposed pada pita jarak tertentu dari desa terpapar kohort
* tumpukan yang sama (jarak dari 112a, sama dengan uji donat 112b). Desa yang
* terlalu dekat (< 10 atau < 25 km) dibuang karena bisa ikut terdampak
* (bantuan, pengungsi, guncangan di bawah MMI VI); pita: 0-50, 10-50, 10-100,
* 25-100 km, dibandingkan dengan semua never-exposed. Gagasan: desa
* tetangga yang tidak terguncang berbagi kondisi lokal dan jalur konflik
* wilayahnya, sehingga bisa menjadi counterfactual yang lebih dekat.
* FE desa x tumpukan dan provinsi x gelombang x tumpukan (seperti desain utama),
* tanpa dan dengan riwayat penuh.
* SE klaster kabupaten; p wild cluster bootstrap klaster provinsi (FWL +
* boottest, Webb, 9.999, seed 42). Tanpa bintang.
* Output: 5. output/tables/tab_wd_nearby_nb2005.tex,
*         2. log/136_nearby_controls_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/136_nearby_controls_nb2005.log", replace text

import delimited "3. temp/donut_dist_p2005.csv", clear stringcols(1)
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
rename g_wave_stack stack
tempfile dist
save `dist'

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
drop if missing(conflict_any) | missing(conflict_gate) | missing(crime_theft)   // sampel bersama (sama dengan 103)
gen str2 prov2 = substr(id_parent_2005, 1, 2)
gen str4 kab4  = substr(id_parent_2005, 1, 4)
egen prov_g = group(prov2)
egen kab_g  = group(kab4)
keep id_parent_2005 village_code wave_num g_wave prov_g kab_g conflict_any conflict_gate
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
merge m:1 id_parent_2005 stack using `dist', keep(master match)
count if _merge == 1
di as text "  RESULT tanpa jarak (master only) = " r(N)
drop _merge
egen sv  = group(stack village_code)
egen spw = group(stack prov_g wave_num)
foreach v in conflict_any conflict_gate {
    egen sSw_`v' = group(stack hS_`v' wave_num), missing
}
count
di as text "  RESULT N stacked = " r(N)
gen byte ctrl = (g_wave == 0)
gen byte near25 = ctrl & dist_km < 25
gen byte near50 = ctrl & dist_km < 50
gen byte b0_50   = ctrl & dist_km < 50
gen byte b10_50  = ctrl & dist_km >= 10 & dist_km < 50
gen byte b10_100 = ctrl & dist_km >= 10 & dist_km < 100
gen byte b25_100 = ctrl & dist_km >= 25 & dist_km < 100
egen sw = group(stack wave_num)
egen byte vt = tag(sv)
foreach r in 0_50 10_50 10_100 25_100 {
    quietly count if vt & b`r'
    di as text "  RESULT pembanding-tumpukan pita `r' km = " r(N)
}

capture program drop nb_est
program define nb_est, rclass
    syntax varname [if], ab(string)
    quietly reghdfe `varlist' post `if', absorb(`ab') vce(cluster kab_g)
    return scalar b  = _b[post]
    return scalar se = _se[post]
    return scalar N  = e(N)
    tempvar s
    gen byte `s' = e(sample)
    capture drop _ry _rp
    quietly reghdfe `varlist' if `s', absorb(`ab') resid(_ry)
    quietly reghdfe post if `s', absorb(`ab') resid(_rp)
    quietly regress _ry _rp if `s', noconstant vce(cluster prov_g)
    quietly boottest _rp, cluster(prov_g) weighttype(webb) reps(9999) seed(42) nograph
    return scalar p = r(p)
    drop _ry _rp
    * desa terpapar yang punya pembanding di sel provinsi-nya (informatif)
    quietly count if `s' & vt & !ctrl
    return scalar ntr = r(N)
    quietly count if `s' & vt & ctrl
    return scalar nct = r(N)
end

tempname R
postfile `R' str16 y str8 samp str4 fe str4 h double b se p N ntr nct using "3. temp/nearby_controls.dta", replace
foreach y in conflict_gate conflict_any {
    foreach r in all 0_50 10_50 10_100 25_100 {
        if "`r'" == "all" local cnd "if 1"
        else local cnd "if !ctrl | b`r'"
        foreach f in spw {
            foreach h in none S {
                local ab "sv `f'"
                if "`h'" == "S" local ab "`ab' sSw_`y'"
                nb_est `y' `cnd', ab(`ab')
                post `R' ("`y'") ("`r'") ("`f'") ("`h'") (r(b)) (r(se)) (r(p)) (r(N)) (r(ntr)) (r(nct))
                di as text "  RESULT near `y' r=`r' fe=`f' hist=`h' = " %8.4f r(b) " (" %6.4f r(se) ")  WCBp " %6.4f r(p) "  N " r(N) "  terpapar " r(ntr) "  pembanding " r(nct)
            }
        }
    }
}
postclose `R'

* ── tabel: FE provinsi x gelombang (desain utama) ───────────────────────────
use "3. temp/nearby_controls.dta", clear
tempname fh
file open `fh' using "5. output/tables/tab_wd_nearby_nb2005.tex", write replace
file write `fh' "% DIBANGKITKAN OTOMATIS oleh 1. dofiles/136_nearby_controls_nb2005.do. JANGAN DIEDIT TANGAN." _n
file write `fh' "\begin{tabular}{lccccc}" _n "\toprule" _n
file write `fh' "Comparison villages & All never-exposed & 0--50 km & 10--50 km & 10--100 km & 25--100 km \\" _n "\midrule" _n
foreach y in conflict_gate conflict_any {
    if "`y'" == "conflict_gate" local lab "Mass-brawl gate"
    else local lab "Subtype composite"
    file write `fh' "\multicolumn{6}{l}{\textit{`lab'}} \\" _n
    foreach h in none S {
        if "`h'" == "none" local hl "\quad Standard design"
        else local hl "\quad Full conflict history"
        local lb "`hl'"
        local ls ""
        local lp ""
        foreach r in all 0_50 10_50 10_100 25_100 {
            quietly summarize b if y == "`y'" & samp == "`r'" & fe == "spw" & h == "`h'"
            local lb = "`lb' & " + string(r(mean), "%6.4f")
            quietly summarize se if y == "`y'" & samp == "`r'" & fe == "spw" & h == "`h'"
            local ls = "`ls' & (" + string(r(mean), "%6.4f") + ")"
            quietly summarize p if y == "`y'" & samp == "`r'" & fe == "spw" & h == "`h'"
            local lp = "`lp' & [" + string(r(mean), "%5.3f") + "]"
        }
        file write `fh' "`lb' \\" _n "`ls' \\" _n "`lp' \\" _n
    }
    file write `fh' "\addlinespace" _n
}
local lc "Comparison villages (village-stacks)"
foreach r in all 0_50 10_50 10_100 25_100 {
    quietly summarize nct if y == "conflict_gate" & samp == "`r'" & fe == "spw" & h == "none"
    local lc = "`lc' & " + string(r(mean), "%9.0fc")
}
file write `fh' "`lc' \\" _n "\bottomrule" _n
file write `fh' "\multicolumn{6}{p{0.95\textwidth}}{\footnotesize Effect of first exposure to MMI VI or above in the stacked design with village-by-stack and province-by-wave-by-stack effects, when the comparison villages are restricted to never-exposed villages in a distance band around the exposed villages of the same cohort (distance between village centroids to the nearest exposed village). Bands that start at 10 or 25 kilometres leave out the closest villages, which may share relief, displaced families or weaker shaking with the exposed ones. Full conflict history adds effects for the village's full pre-exposure conflict history by stack and wave. Exposed villages whose province has no comparison village in the restricted set carry no weight. Standard errors clustered by district in parentheses; wild cluster bootstrap p-values clustered by province (Webb weights, 9,999 replications) in brackets.} \\" _n
file write `fh' "\end{tabular}" _n
file close `fh'
log close
