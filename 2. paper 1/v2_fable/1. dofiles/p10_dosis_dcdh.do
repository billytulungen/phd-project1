********************************************************************************
* p10_dosis_dcdh.do
* Deviation D49: DOSE (continuous) treatment for "ide 3 v3" (market access, p08/p09). No binary treatment.
*   TWFE (unit + wave FE, kabupaten clusters): y on C_sd (cumulative dose), Cx_sd (C - muC, Borusyak-Hull
*     recentered), C_sd + muC_sd (BH control), MAx_sd (discounted market access, recentered).
*   de Chaisemartin-D'Haultfoeuille with a continuous dose: did_multiplegt_dyn y uid t C_sd, continuous(1),
*     effects(3) placebo(2), kabupaten clusters; non-normalized, normalized (per 1 SD of dose), with controls(muC_sd)
*     (BH expected dose as a time-varying control), and a cluster bootstrap (100 reps) of the non-normalized run.
* Args  : set (B05 | B08 | B11)  src (p09 = v3 dose | p12 = v4 ground-motion dose, deviation D51)
* Output: 5. output/tables/p10/p10_<set>.dta ; log 2. log/p10/p10_<set>.log
********************************************************************************
version 19
clear all
unicode encoding set "utf-8"
set more off
capture log close
args set src
if "`set'" == "" local set B11
if "`src'" == "" local src p09                     // p09 = ide 3 v3 dose; p12 = v4 (Zhao 2006 + ps2ff + Vs30, D51)
local tag = cond("`src'" == "p09", "", "v4_")
cd "/Users/billytulungen/PhD Project/2. paper 1/v2_fable"
capture mkdir "5. output/tables/p10"
capture mkdir "2. log/p10"
log using "2. log/p10/p10_`tag'`set'.log", replace text
set seed 20261116
which did_multiplegt_dyn
use "4. cleandata/`src'_dosis_krb_`set'.dta", clear
xtset uid t
count
summarize y C C_sd Cx_sd muC_sd MAx_sd
tempname H
postfile `H' str4 set str24 est str16 koef double(b se) long(N) using "5. output/tables/p10/p10_`tag'`set'.dta", replace

foreach x in C_sd Cx_sd MAx_sd {
    reghdfe y `x', absorb(uid t) vce(cluster kabn)
    post `H' ("`set'") ("TWFE `x'") ("`x'") (_b[`x']) (_se[`x']) (e(N))
}
reghdfe y C_sd muC_sd, absorb(uid t) vce(cluster kabn)
post `H' ("`set'") ("TWFE C_sd + muC") ("C_sd") (_b[C_sd]) (_se[C_sd]) (e(N))
post `H' ("`set'") ("TWFE C_sd + muC") ("muC_sd") (_b[muC_sd]) (_se[muC_sd]) (e(N))

capture program drop simpan
program define simpan
    args H set est
    tempname bb VV
    matrix `bb' = e(b)
    matrix `VV' = e(V)
    local nm : colnames `bb'
    local k = 0
    foreach c of local nm {
        local ++k
        post `H' ("`set'") ("`est'") ("`c'") (`bb'[1, `k']) (sqrt(`VV'[`k', `k'])) (.)
    }
    capture post `H' ("`set'") ("`est'") ("Av_tot_eff") (e(Av_tot_effect)) (e(se_avg_total_effect)) (e(N_avg_total_effect))
    capture post `H' ("`set'") ("`est'") ("p_joint_placebo") (e(p_jointplacebo)) (.) (.)
end

local E = cond("`set'" == "B11", 2, 3)
foreach v in dasar norm kontrol boot {
    local opt ""
    if "`v'" == "norm"    local opt "normalized"
    if "`v'" == "kontrol" local opt "controls(muC_sd)"
    if "`v'" == "boot"    local opt "bootstrap(100, 20261116)"
    ereturn clear
    capture noisily did_multiplegt_dyn y uid t C_sd, effects(`E') placebo(2) continuous(1) cluster(kabn) `opt' graph_off
    if _rc == 0 & "`e(cmd)'" != "" {
        simpan `H' `set' "dCdH dosis `v'"
        di "dCdH `v': switchers effect 1 = " e(N_switchers_effect_1)
        capture post `H' ("`set'") ("dCdH dosis `v'") ("n_switch_eff1") (e(N_switchers_effect_1)) (.) (.)
    }
    else {
        post `H' ("`set'") ("dCdH dosis `v'") ("GAGAL_rc`=_rc'") (.) (.) (.)
        di as error "FAILED: dCdH `v' rc=" _rc
    }
}
postclose `H'
use "5. output/tables/p10/p10_`tag'`set'.dta", clear
list, sep(0) noobs abbreviate(24)
log close
