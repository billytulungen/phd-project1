********************************************************************************
* d21_estimator_lengkap_v3.do
* Deviation D8 (exploratory, logged before the run): every main DiD estimator on the same
* exposure panel (d10_panel_paparan_v3.dta), the same horizons and the same inference, so that
* differences between rows come from the estimator (weights, comparison group), not the data.
*   Designs : fe (first exposure, censored) or ab (absorbing); treatment = first wave seeing >= VII.
*   Compare : N = unit + wave FE (national); P = unit + province x wave FE (same province).
*   Estimators (N and P unless noted):
*     TWFE static and fully dynamic event study (reghdfe; all relative-time dummies, ref -1)
*     Sun & Abraham IW (eventstudyinteract; control cohort = never shaken >= VII)
*     Wooldridge ETWFE (reghdfe on cohort x wave cells of treated post obs; aggregated by obs)
*     Gardner two-stage (manual; stage 1 on untreated obs, keepsingletons)
*     Borusyak-Jaravel-Spiess imputation (did_imputation)
*     Callaway-Sant'Anna (csdid long2, notyet and never; N only -- P version = dCdH P)
*     de Chaisemartin-D'Haultfoeuille (did_multiplegt_dyn; P = trends_nonparam(prov))
*     Stacked DiD, Wing-Freedman-Hollingsworth (2024) weights, clean controls G = 0 or G > g+2,
*       window [g-3, g+2]; FE sub x unit and sub x wave (N) or sub x prov x wave (P)
*     LP-DiD (lpdid, rw = equally weighted; P adds absorb(prov x wave))
*   Diagnostics (full sample only): twowayfeweights feTR (N, and P with prov x wave cell controls),
*     bacondecomp on the balanced panel (N).
* Event time: l = t - G (0 = first wave that sees the shock); leads k = -2, -3 against k = -1.
* Args    : des (fe|ab)  epout (0 = full sample; e > 0 = drop the treated units whose defining shock
*           is episode e, for the leave-one-earthquake-out jackknife)  smp (all | krb; krb = deviation D8b:
*           units whose member villages are mostly in KRB hazard class >= 3, from d21b_krb_satuan_v3.py)
*           thr (7 | 6; 6 = deviation D8c, treatment = shaking >= VI, panel d10_panel_paparan_v3_vi.dta)
* Output  : 5. output/tables/d21/d21_<des>_<epout>[_krb].dta ; log 2. log/d21/d21_<des>_<epout>[_krb].log
********************************************************************************
version 19
clear all
unicode encoding set "utf-8"
set more off
capture log close
args des epout smp thr
if "`des'" == "" local des ab
if "`epout'" == "" local epout 0
if "`smp'" == "" local smp all
if "`thr'" == "" local thr 7
local vsfx = cond("`thr'" == "6", "_vi", "")   // D8c: treatment threshold MMI >= VI (panel from d10 with D10_THR=6)
local sfx = cond("`smp'" == "krb", "_krb", "") + "`vsfx'"
cd "/Users/billytulungen/PhD Project/2. paper 1/v2_fable"
capture mkdir "5. output/tables/d21"
capture mkdir "2. log/d21"
log using "2. log/d21/d21_`des'_`epout'`sfx'.log", replace text
set seed 20261114
di "design `des', episode left out `epout', sample `smp', threshold MMI >= `thr'"
which reghdfe
which eventstudyinteract
which did_imputation
which csdid
which did_multiplegt_dyn
which lpdid
which twowayfeweights
which bacondecomp

tempname H
postfile `H' str4 desain long epout str20 est str2 spek str32 koef double(b se) long(N) ///
    using "5. output/tables/d21/d21_`des'_`epout'`sfx'.dta", replace

capture program drop simpan
program define simpan
    * post every coefficient of matrix bm (row vector) with s.e. from the diagonal of Vm
    args H des epout est spek bm Vm n
    local nm : colnames `bm'
    local k = 0
    foreach c of local nm {
        local ++k
        local s = sqrt(`Vm'[`k', `k'])
        post `H' ("`des'") (`epout') ("`est'") ("`spek'") ("`c'") (`bm'[1, `k']) (`s') (`n')
    }
end
capture program drop gagal
program define gagal
    args H des epout est spek rc
    post `H' ("`des'") (`epout') ("`est'") ("`spek'") ("GAGAL_rc`rc'") (.) (.) (.)
    di as error "FAILED: `est' `spek' rc=`rc'"
end

use uid t prov kabn y_`des' d_`des' G_`des' ep_`des' using "4. cleandata/d10_panel_paparan_v3`vsfx'.dta", clear
rename (y_`des' d_`des' G_`des' ep_`des') (y d G ep)
if "`smp'" == "krb" {
    merge m:1 uid using "4. cleandata/d21b_krb_satuan_v3.dta", keepusing(krb_sedang_tinggi) assert(match) nogen
    count if t == 1 & krb_sedang_tinggi != 1
    di "KRB sample: dropping " r(N) " units outside KRB class >= 3 (low class or no class)"
    keep if krb_sedang_tinggi == 1      // D8b: population = medium/high earthquake hazard zones
    drop krb_sedang_tinggi
}
if `epout' > 0 {
    count if ep == `epout' & t == 1
    di "jackknife: dropping " r(N) " treated units of episode `epout'"
    drop if ep == `epout'      // all treated units whose defining shock is this episode
}
xtset uid t
count
count if !missing(y)
tab G if t == 1
egen long pt = group(prov t)
gen rel = t - G if G > 0
* relative-time dummies (never-treated = 0), reference k = -1
local RD ""
forvalues k = 6(-1)2 {
    gen byte F`k' = (rel == -`k')
    quietly count if F`k' == 1 & !missing(y)
    if r(N) > 0 local RD `RD' F`k'
}
forvalues k = 0/5 {
    gen byte L`k' = (rel == `k')
    quietly count if L`k' == 1 & !missing(y)
    if r(N) > 0 local RD `RD' L`k'
}
di "relative-time dummies with data: `RD'"
gen Gc = G if G > 0
gen byte never = (G == 0)
gen Ei = G if G > 0
local A_N uid t
local A_P uid prov#t
timer clear

foreach s in N P {
    local A `A_`s''
    di _n "==================== comparison `s': absorb(`A') ===================="

    * ---- 1. TWFE static ----
    timer on 1
    capture noisily reghdfe y d, absorb(`A') vce(cluster kabn)
    if _rc == 0 post `H' ("`des'") (`epout') ("TWFE statis") ("`s'") ("statis") (_b[d]) (_se[d]) (e(N))
    else gagal `H' `des' `epout' "TWFE statis" `s' _rc

    * ---- 2. TWFE fully dynamic event study ----
    capture noisily reghdfe y `RD', absorb(`A') vce(cluster kabn)
    if _rc == 0 {
        tempname bb VV
        matrix `bb' = e(b)
        matrix `VV' = e(V)
        simpan `H' `des' `epout' "TWFE ES" `s' `bb' `VV' e(N)
    }
    else gagal `H' `des' `epout' "TWFE ES" `s' _rc
    timer off 1

    * ---- 3. Sun & Abraham IW ----
    timer on 2
    capture noisily eventstudyinteract y `RD', cohort(Gc) control_cohort(never) absorb(`A') vce(cluster kabn)
    if _rc == 0 {
        tempname bb VV
        matrix `bb' = e(b_iw)
        matrix `VV' = e(V_iw)
        simpan `H' `des' `epout' "Sun-Abraham" `s' `bb' `VV' e(N)
    }
    else gagal `H' `des' `epout' "Sun-Abraham" `s' _rc
    timer off 2

    * ---- 4. Wooldridge ETWFE: treated post cells (cohort x wave) ----
    timer on 3
    capture drop cell
    capture drop c_*
    gen int cell = cond(G > 0 & t >= G, G * 10 + t, 0)
    quietly levelsof cell if cell > 0 & !missing(y), local(cells)
    local CV ""
    foreach c of local cells {
        gen byte c_`c' = (cell == `c')
        local CV `CV' c_`c'
    }
    capture noisily reghdfe y `CV', absorb(`A') vce(cluster kabn)
    if _rc == 0 {
        local NE = e(N)
        tempvar es nU
        gen byte `es' = e(sample)
        * weights count only treated obs of units with >= 1 untreated observed outcome (their effect is identified;
        * same sample rule as BJS autosample), so ETWFE aggregates the same cells as the imputation estimator
        bysort uid: egen `nU' = total(d == 0 & !missing(y) & `es')
        sort uid t
        foreach h in 0 1 2 3 4 5 statis {
            local ex ""
            local tot = 0
            local nomit = 0
            foreach c of local cells {
                local g = floor(`c' / 10)
                local tt = `c' - 10 * `g'
                if "`h'" != "statis" {
                    if `tt' - `g' != `h' continue
                }
                if _se[c_`c'] == 0 {
                    local ++nomit
                    continue
                }
                quietly count if cell == `c' & `es' & `nU' > 0
                local n = r(N)
                if `n' == 0 continue
                local ex `ex' + `n' * _b[c_`c']
                local tot = `tot' + `n'
            }
            if `tot' > 0 {
                quietly lincom (0 `ex') / `tot'
                local kn = cond("`h'" == "statis", "statis", "l`h'")
                post `H' ("`des'") (`epout') ("ETWFE Wooldridge") ("`s'") ("`kn'") (r(estimate)) (r(se)) (`NE')
                if `nomit' > 0 di "ETWFE `s' h=`h': `nomit' cell(s) omitted (collinear with FE)"
            }
        }
    }
    else gagal `H' `des' `epout' "ETWFE Wooldridge" `s' _rc
    timer off 3

    * ---- 5. Gardner two-stage ----
    timer on 4
    capture drop fu ft ytil
    local sec = cond("`s'" == "N", "t", "prov#t")
    capture noisily reghdfe y if d == 0, absorb(fu=uid ft=`sec') keepsingletons
    if _rc == 0 {
        local cons = _b[_cons]
        bysort uid (fu): replace fu = fu[1] if missing(fu)
        if "`s'" == "N" bysort t (ft): replace ft = ft[1] if missing(ft)
        else bysort prov t (ft): replace ft = ft[1] if missing(ft)
        gen double ytil = y - (`cons' + fu + ft) if d == 1
        foreach h in 0 1 2 3 4 5 statis {
            if "`h'" == "statis" quietly summarize ytil if d == 1
            else quietly summarize ytil if d == 1 & rel == `h'
            local kn = cond("`h'" == "statis", "statis", "l`h'")
            if r(N) > 0 post `H' ("`des'") (`epout') ("Gardner 2S") ("`s'") ("`kn'") (r(mean)) (.) (r(N))
        }
        sort uid t
    }
    else gagal `H' `des' `epout' "Gardner 2S" `s' _rc
    timer off 4

    * ---- 6. BJS imputation ----
    timer on 5
    local fe = cond("`s'" == "N", "uid t", "uid prov#t")
    capture noisily did_imputation y uid t Ei, fe(`fe') horizons(0/2) pretrends(2) cluster(kabn) minn(0) autosample
    if _rc == 0 {
        tempname bb VV
        matrix `bb' = e(b)
        matrix `VV' = e(V)
        simpan `H' `des' `epout' "BJS" `s' `bb' `VV' e(N)
    }
    else gagal `H' `des' `epout' "BJS" `s' _rc
    timer off 5

    * ---- 7. Callaway-Sant'Anna (national only) ----
    if "`s'" == "N" {
        timer on 6
        foreach cg in notyet never {
            local nyo = cond("`cg'" == "notyet", "notyet", "")
            capture noisily csdid y, ivar(uid) time(t) gvar(G) `nyo' long2 method(reg) cluster(kabn)
            if _rc == 0 {
                estimates store CS
                capture noisily estat simple, post
                if _rc == 0 {
                    tempname bb VV
                    matrix `bb' = e(b)
                    matrix `VV' = e(V)
                    simpan `H' `des' `epout' "CS `cg'" `s' `bb' `VV' .
                }
                estimates restore CS
                capture noisily estat event, window(-3 2) post
                if _rc == 0 {
                    tempname bb VV
                    matrix `bb' = e(b)
                    matrix `VV' = e(V)
                    simpan `H' `des' `epout' "CS `cg'" `s' `bb' `VV' .
                }
                else gagal `H' `des' `epout' "CS `cg'" `s' _rc
            }
            else gagal `H' `des' `epout' "CS `cg'" `s' _rc
        }
        timer off 6
    }

    * ---- 8. dCdH ----
    timer on 7
    local opt = cond("`s'" == "P", "trends_nonparam(prov)", "")
    ereturn clear
    capture noisily did_multiplegt_dyn y uid t d, effects(3) placebo(2) cluster(kabn) `opt' graph_off
    if _rc == 0 & "`e(cmd)'" != "" {
        tempname bb VV
        matrix `bb' = e(b)
        matrix `VV' = e(V)
        simpan `H' `des' `epout' "dCdH" `s' `bb' `VV' .
    }
    else gagal `H' `des' `epout' "dCdH" `s' _rc
    timer off 7

    * ---- 9. LP-DiD (equally weighted) ----
    timer on 8
    local ab = cond("`s'" == "P", "absorb(pt)", "")
    capture noisily lpdid y, unit(uid) time(t) treat(d) pre_window(3) post_window(2) rw cluster(kabn) `ab' nograph
    if _rc == 0 {
        tempname R
        matrix `R' = e(results)
        local rn : rownames `R'
        local k = 0
        foreach r of local rn {
            local ++k
            post `H' ("`des'") (`epout') ("LP-DiD") ("`s'") ("`r'") (`R'[`k', 1]) (`R'[`k', 2]) (`R'[`k', 7])
        }
    }
    else gagal `H' `des' `epout' "LP-DiD" `s' _rc
    timer off 8
}

* ---- 10. Stacked DiD (Wing, Freedman & Hollingsworth 2024 corrective weights) ----
timer on 9
preserve
keep uid t prov kabn y G
drop if missing(y)
tempfile base stk
save `base'
quietly levelsof G if G > 0, local(cohorts)
local first = 1
foreach g of local cohorts {
    use `base', clear
    keep if G == `g' | G == 0 | G > `g' + 2          // treated cohort g + clean controls untreated through g+2
    keep if inrange(t, `g' - 3, `g' + 2)             // event window [-3, +2]
    gen sub = `g'
    gen rel = t - `g'
    gen byte Tr = (G == `g')
    if `first' == 0 append using `stk'
    save `stk', replace
    local first = 0
}
use `stk', clear
bysort sub uid: gen byte f1 = (_n == 1)
egen double nD = total(f1 * Tr), by(sub)
egen double nC = total(f1 * (1 - Tr)), by(sub)
egen double ND = total(f1 * Tr)
egen double NC = total(f1 * (1 - Tr))
gen double Q = cond(Tr, 1, (nD / ND) / (nC / NC))
tab sub Tr if f1
egen long su = group(sub uid)
egen long st = group(sub t)
egen long spt = group(sub prov t)
foreach k in 3 2 {
    gen byte Rm`k' = Tr * (rel == -`k')
}
foreach k in 0 1 2 {
    gen byte R`k' = Tr * (rel == `k')
}
gen byte post = Tr * (rel >= 0)
foreach s in N P {
    local A = cond("`s'" == "N", "su st", "su spt")
    capture noisily reghdfe y Rm3 Rm2 R0 R1 R2 [aw = Q], absorb(`A') vce(cluster kabn)
    if _rc == 0 {
        tempname bb VV
        matrix `bb' = e(b)
        matrix `VV' = e(V)
        simpan `H' `des' `epout' "Stacked WFH" `s' `bb' `VV' e(N)
    }
    else gagal `H' `des' `epout' "Stacked WFH" `s' _rc
    capture noisily reghdfe y post [aw = Q], absorb(`A') vce(cluster kabn)
    if _rc == 0 post `H' ("`des'") (`epout') ("Stacked WFH") ("`s'") ("statis") (_b[post]) (_se[post]) (e(N))
}
restore
timer off 9

* ---- 11. Diagnostics (full sample only) ----
if `epout' == 0 {
    timer on 10
    capture noisily twowayfeweights y uid t d, type(feTR) summary_measures
    if _rc == 0 {
        tempname M
        matrix `M' = e(M)
        post `H' ("`des'") (0) ("TWFE bobot") ("N") ("n_positif") (`M'[1, 1]) (.) (.)
        post `H' ("`des'") (0) ("TWFE bobot") ("N") ("n_negatif") (`M'[2, 1]) (.) (.)
        post `H' ("`des'") (0) ("TWFE bobot") ("N") ("jumlah_positif") (`M'[1, 2]) (.) (.)
        post `H' ("`des'") (0) ("TWFE bobot") ("N") ("jumlah_negatif") (`M'[2, 2]) (.) (.)
        post `H' ("`des'") (0) ("TWFE bobot") ("N") ("beta") (e(beta)) (.) (.)
        post `H' ("`des'") (0) ("TWFE bobot") ("N") ("sigma_min_nol") (e(lb_se_te)) (.) (.)
        capture post `H' ("`des'") (0) ("TWFE bobot") ("N") ("sigma_min_tanda") (e(lb_se_te2)) (.) (.)
    }
    else gagal `H' `des' 0 "TWFE bobot" N _rc
    quietly tab pt, gen(PT_)
    capture noisily twowayfeweights y uid t d, type(feTR) summary_measures controls(PT_*)
    if _rc == 0 {
        tempname M
        matrix `M' = e(M)
        post `H' ("`des'") (0) ("TWFE bobot") ("P") ("n_positif") (`M'[1, 1]) (.) (.)
        post `H' ("`des'") (0) ("TWFE bobot") ("P") ("n_negatif") (`M'[2, 1]) (.) (.)
        post `H' ("`des'") (0) ("TWFE bobot") ("P") ("jumlah_positif") (`M'[1, 2]) (.) (.)
        post `H' ("`des'") (0) ("TWFE bobot") ("P") ("jumlah_negatif") (`M'[2, 2]) (.) (.)
        post `H' ("`des'") (0) ("TWFE bobot") ("P") ("beta") (e(beta)) (.) (.)
        post `H' ("`des'") (0) ("TWFE bobot") ("P") ("sigma_min_nol") (e(lb_se_te)) (.) (.)
        capture post `H' ("`des'") (0) ("TWFE bobot") ("P") ("sigma_min_tanda") (e(lb_se_te2)) (.) (.)
    }
    else gagal `H' `des' 0 "TWFE bobot" P _rc
    drop PT_*
    preserve
    bysort uid: egen nobs = count(y)
    keep if nobs == 7                                  // bacondecomp needs a strongly balanced panel
    count if t == 1
    xtset uid t
    capture noisily bacondecomp y d, ddetail nograph
    if _rc == 0 {
        tempname S
        matrix `S' = e(sumdd)
        matrix list `S'
        local rn : rownames `S'
        local k = 0
        foreach r of local rn {
            local ++k
            post `H' ("`des'") (0) ("Bacon") ("N") ("`r'_beta") (`S'[`k', 1]) (.) (.)
            post `H' ("`des'") (0) ("Bacon") ("N") ("`r'_bobot") (`S'[`k', 2]) (.) (.)
        }
        post `H' ("`des'") (0) ("Bacon") ("N") ("dd_total") (_b[d]) (_se[d]) (.)
    }
    else gagal `H' `des' 0 "Bacon" N _rc
    restore
    timer off 10
}
postclose `H'
timer list
use "5. output/tables/d21/d21_`des'_`epout'`sfx'.dta", clear
list, sep(0) abbreviate(20) noobs
log close
