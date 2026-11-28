/*
q16b_dcdh.do  (v2_fable; deviation D134 (C), logged BEFORE this code; EXPLORATORY)
de Chaisemartin-D'Haultfoeuille intertemporal event-study estimator (did_multiplegt_dyn) for a binary, non-absorbing
treatment: D_it = 1{a unit-quake pair in the window since the previous enumeration with predicted rock PGA >= 0.115 g
(~ MMI VI, Worden et al. 2012)}. Identification: parallel trends among units with the same treatment path
(not random timing), so it complements the Borusyak-Hull design. Outcome: mass fight x 100.
Specs: (a) effects(2) placebo(2), cluster district; (b) as (a) with trends_nonparam(prov).
Input : 4. cleandata/q16_dcdh.dta (restricted; written by q16_desain_kausal.py)
Output: 5. output/tables/q16_4_dcdh.csv ; log 2. log/q16b_dcdh.log
Usage : stata-mp -b do "1. dofiles/q16b_dcdh.do"  [arg: smoke]
*/
version 19
clear all
set more off
local V2 "/Users/billytulungen/PhD Project/2. paper 1/v2_fable"
local suf ""
if "`1'" == "smoke" local suf "_smoke"
capture log close
log using "`V2'/2. log/q16b_dcdh`suf'.log", replace text
use "`V2'/4. cleandata/q16_dcdh`suf'.dta", clear
describe, short
tab wave D

tempname H
postfile `H' str20 spek str12 jenis int l double b se lo hi double n_switch double p_joint_placebo double p_joint_effects using "`V2'/3. temp/q16_dcdh`suf'.dta", replace
foreach s in dasar provtren {
    local opt ""
    if "`s'" == "provtren" local opt "trends_nonparam(prov)"
    did_multiplegt_dyn y unit t D, effects(2) placebo(2) cluster(kab) `opt' graph_off
    local pjp = e(p_jointplacebo)
    local pje = e(p_jointeffects)
    forvalues l = 1/2 {
        capture scalar bb = e(Effect_`l')
        if _rc == 0 {
            post `H' ("`s'") ("efek") (`l') (e(Effect_`l')) (e(se_effect_`l')) (e(Effect_`l') - 1.96*e(se_effect_`l')) (e(Effect_`l') + 1.96*e(se_effect_`l')) (e(N_switchers_effect_`l')) (`pjp') (`pje')
        }
        capture scalar bb = e(Placebo_`l')
        if _rc == 0 {
            post `H' ("`s'") ("plasebo") (`l') (e(Placebo_`l')) (e(se_placebo_`l')) (e(Placebo_`l') - 1.96*e(se_placebo_`l')) (e(Placebo_`l') + 1.96*e(se_placebo_`l')) (e(N_switchers_placebo_`l')) (`pjp') (`pje')
        }
    }
    capture scalar bb = e(Av_tot_effect)
    if _rc == 0 post `H' ("`s'") ("rata_total") (0) (e(Av_tot_effect)) (e(se_avg_total_effect)) (e(Av_tot_effect) - 1.96*e(se_avg_total_effect)) (e(Av_tot_effect) + 1.96*e(se_avg_total_effect)) (.) (`pjp') (`pje')
}
postclose `H'
use "`V2'/3. temp/q16_dcdh`suf'.dta", clear
list, noobs
if "`suf'" == "" export delimited using "`V2'/5. output/tables/q16_4_dcdh.csv", replace
log close
