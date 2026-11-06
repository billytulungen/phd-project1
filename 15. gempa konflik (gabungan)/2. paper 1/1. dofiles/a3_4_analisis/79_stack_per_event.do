* 79_stack_per_event.do  (2026-10-07)  -- DESAIN v2: estimasi per episode (stacked, pembanding bersih)
* Data: 4. cleandata/stack_a3.dta (25_episode_window_a3.py). Satu tumpukan per episode; kelas 0 control, 1 felt (IV-V),
* 2 VI, 3 VII+. Spesifikasi per tumpukan: y = FE unit + FE pool_g x gelombang + bin waktu-kejadian x kelas; acuan k = -1;
* klaster kabupaten 2005. Lalu: (a) forest per episode, (b) rata-rata tertimbang n_e dan setara, (c) uji t
* Ibragimov-Mueller atas estimasi episode, uji tanda, (d) regresi bertumpuk gabungan (FE unit x tumpukan, pool_g x
* gelombang x tumpukan). Dosis: post VI vs post VII+ terpisah; felt sebagai hampir-plasebo.
* Output: 2. log/79_stack_per_event.log; 5. output/tables/79_stack_per_event.csv; 5. output/figures/79_forest_gate.png

clear all
set more off
set linesize 200
global ROOT "/Users/billytulungen/PhD Project/2. paper 1"
cap log close
log using "$ROOT/2. log/79_stack_per_event.log", replace text

import delimited "$ROOT/4. cleandata/episode_map_a3.csv", clear varnames(1) stringcols(_all)
keep ep label n_treated fe_level first_post
destring ep n_treated first_post, replace
rename ep stack
save "$ROOT/3. temp/79_epmap.dta", replace

use "$ROOT/4. cleandata/stack_a3.dta", clear
destring kab4 prov2, replace
gen pw = pool_g * 100 + wave_num
gen spw = stack * 100000 + pw
egen us = group(stack unit)

* bin waktu-kejadian (treated: cls 2-3; felt: cls 1); acuan k = -1
gen tr = cls >= 2
gen fl = cls == 1
gen b_m3 = tr & k <= -3
gen b_m2 = tr & k == -2
gen b_p0 = tr & k == 0
gen b_p1 = tr & k == 1
gen b_p2 = tr & k >= 2 & k < .
gen f_m3 = fl & k <= -3
gen f_m2 = fl & k == -2
gen f_p0 = fl & k == 0
gen f_p1 = fl & k == 1
gen f_p2 = fl & k >= 2 & k < .
gen p6 = (cls == 2) & k == 0
gen p7 = (cls == 3) & k == 0
local bins b_m3 b_m2 b_p0 b_p1 b_p2 f_m3 f_m2 f_p0 f_p1 f_p2

* ringkasan tumpukan
preserve
    keep if year_podes == 2005
    tab stack cls
restore

tempname H
postfile `H' int stack str14 outcome str8 fe int nT int nF int nC double b0 se0 b1 se1 b2 se2 bm2 sem2 bm3 sem3 pre_p ///
    double fp0 fse0 p6 se6 p7 se7 long N using "$ROOT/3. temp/79_est.dta", replace

levelsof stack, local(stacks)
foreach y in conflict_gate conflict_desa conflict_warga {
    foreach s of local stacks {
        qui count if stack == `s' & year_podes == 2005 & cls >= 2
        local nT = r(N)
        qui count if stack == `s' & year_podes == 2005 & cls == 1
        local nF = r(N)
        qui count if stack == `s' & year_podes == 2005 & cls == 0
        local nC = r(N)
        di _n "=== `y' | stack `s' | treated `nT' felt `nF' control `nC' ==="
        cap noi reghdfe `y' `bins' if stack == `s', absorb(unit pw) vce(cluster kab4)
        if _rc != 0 continue
        local N = e(N)
        foreach v in b_m3 b_m2 b_p0 b_p1 b_p2 f_p0 {
            cap local B_`v' = _b[`v']
            cap local S_`v' = _se[`v']
            if _rc | missing(`S_`v'') | `S_`v'' == 0 {
                local B_`v' = .
                local S_`v' = .
            }
        }
        cap test b_m3 b_m2
        local prep = cond(_rc == 0, r(p), .)
        * dosis pada k = 0
        cap noi reghdfe `y' b_m3 b_m2 p6 p7 b_p1 b_p2 f_m3 f_m2 f_p0 f_p1 f_p2 if stack == `s', absorb(unit pw) vce(cluster kab4)
        foreach v in p6 p7 {
            cap local B_`v' = _b[`v']
            cap local S_`v' = _se[`v']
            if _rc | missing(`S_`v'') | `S_`v'' == 0 {
                local B_`v' = .
                local S_`v' = .
            }
        }
        post `H' (`s') ("`y'") ("pool") (`nT') (`nF') (`nC') (`B_b_p0') (`S_b_p0') (`B_b_p1') (`S_b_p1') (`B_b_p2') (`S_b_p2') ///
            (`B_b_m2') (`S_b_m2') (`B_b_m3') (`S_b_m3') (`prep') (`B_f_p0') (`S_f_p0') (`B_p6') (`S_p6') (`B_p7') (`S_p7') (`N')
    }
    * regresi bertumpuk gabungan (bobot implisit ~ jumlah treated)
    di _n "=== `y' | POOLED stacked: FE unit x stack, pool_g x wave x stack ==="
    reghdfe `y' `bins', absorb(us spw) vce(cluster kab4)
    qui count if year_podes == 2005 & cls >= 2
    local nT = r(N)
    cap test b_m3 b_m2
    local prep = r(p)
    post `H' (0) ("`y'") ("pooled") (`nT') (.) (.) (_b[b_p0]) (_se[b_p0]) (_b[b_p1]) (_se[b_p1]) (_b[b_p2]) (_se[b_p2]) ///
        (_b[b_m2]) (_se[b_m2]) (_b[b_m3]) (_se[b_m3]) (`prep') (_b[f_p0]) (_se[f_p0]) (.) (.) (.) (.) (e(N))
    reghdfe `y' b_m3 b_m2 p6 p7 b_p1 b_p2 f_m3 f_m2 f_p0 f_p1 f_p2, absorb(us spw) vce(cluster kab4)
    test p6 = p7
}
postclose `H'

* ── agregasi per luaran ──────────────────────────────────────────────────────
use "$ROOT/3. temp/79_est.dta", clear
merge m:1 stack using "$ROOT/3. temp/79_epmap.dta", nogen keep(1 3)
gen t0 = b0 / se0
format b0 se0 b1 se1 b2 se2 bm2 sem2 fp0 fse0 p6 se6 p7 se7 %8.4f
format pre_p %5.3f
sort outcome stack
list outcome stack label nT nF b0 se0 b1 se1 bm2 sem2 pre_p fp0 fse0 p6 se6 p7 se7 if fe == "pool", sepby(outcome) noobs
list outcome b0 se0 b1 se1 bm2 sem2 pre_p fp0 fse0 N if fe == "pooled", noobs

foreach y in conflict_gate conflict_desa conflict_warga {
    preserve
        keep if outcome == "`y'" & fe == "pool" & b0 < .
        qui count
        local q = r(N)
        qui sum b0 [aw = nT]
        local bw = r(mean)
        qui sum b0
        local be = r(mean)
        local sd = r(sd)
        local im_t = `be' / (`sd' / sqrt(`q'))
        local im_p = 2 * ttail(`q' - 1, abs(`im_t'))
        qui count if b0 < 0
        local neg = r(N)
        local sign_p = 2 * min(binomial(`q', `neg', 0.5), 1 - binomial(`q', `neg' - 1, 0.5))
        * SE rata-rata tertimbang dengan asumsi independen antar-episode
        gen w = nT / `=r(N)'
        qui sum nT
        replace w = nT / r(sum)
        gen w2se2 = w^2 * se0^2
        qui sum w2se2
        local sew = sqrt(r(sum))
        gen e2 = se0^2 / `q'^2
        qui sum e2
        local see = sqrt(r(sum))
        di _n "=== AGREGAT `y': q = `q' episode ==="
        di "  rata-rata tertimbang n_e : " %8.4f `bw' " (" %6.4f `sew' ")"
        di "  rata-rata setara         : " %8.4f `be' " (" %6.4f `see' ")"
        di "  Ibragimov-Mueller t(" `q'-1 ") = " %6.2f `im_t' "  p = " %5.3f `im_p'
        di "  tanda: " `neg' " dari " `q' " negatif, uji tanda p = " %5.3f `sign_p'
    restore
}
export delimited using "$ROOT/5. output/tables/79_stack_per_event.csv", replace

* forest plot gate
preserve
    keep if outcome == "conflict_gate" & fe == "pool" & b0 < .
    gen lo = b0 - 1.96 * se0
    gen hi = b0 + 1.96 * se0
    gsort -nT
    gen ord = _n
    labmask ord, values(label)
    twoway (rcap lo hi ord, horizontal lcolor(gs8)) (scatter ord b0, mcolor(navy) msymbol(D)), ///
        xline(0, lcolor(red) lpattern(dash)) ylabel(1/`=_N', valuelabel angle(0) labsize(small)) ///
        ytitle("") xtitle("Efek pada gelombang pasca pertama (k = 0), conflict_gate") legend(off) ///
        title("Per episode: DiD vs desa tak pernah terguncang", size(medsmall))
    graph export "$ROOT/5. output/figures/79_forest_gate.png", width(2000) replace
restore
log close
