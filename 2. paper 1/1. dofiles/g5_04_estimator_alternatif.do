********************************************************************************
* g5_04_estimator_alternatif.do
* EKSPLORATIF (log_deviasi.md, 8 Nov 2026, E13-E22): estimator alternatif untuk
* desain global (regresi tumpukan, PPML, dosis) dan Indonesia (regresi tumpukan,
* studi peristiwa tumpukan, CS, BJS, dCdH, Sun-Abraham pada panel staggered).
* Output: 5. output/tables/g5_04_estimator_alternatif.csv
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/g5_04_estimator_alternatif.log", replace text

tempname H
postfile `H' str40 estimand double(b se lo hi p) long(N nclust) str80 catatan ///
    using "3. temp/g5_04_hasil.dta", replace

program define simpan
    args H nama b se lo hi p N nc cat
    post `H' ("`nama'") (`b') (`se') (`lo') (`hi') (`p') (`N') (`nc') ("`cat'")
end

********************************************************************************
* GLOBAL
********************************************************************************
use "4. cleandata/global_tumpukan.dta", clear
encode ctry, gen(ctryn)
egen cs = group(seq cell)
egen sp = group(seq post)
gen TP = T*post
preserve
keep if inlist(band, "C", "VII", "VIII") & both == 1

* E13 weighted stacked regression (replicates tau), clustered by sequence
reghdfe y TP [aw = w_eq], absorb(cs sp) vce(cluster seq)
local b = _b[TP]
local se = _se[TP]
simpan `H' "E13_global_tumpukan_bobot_klaster_urutan" `b' `se' `=`b'-invttail(e(df_r),.025)*`se'' ///
    `=`b'+invttail(e(df_r),.025)*`se'' `=2*ttail(e(df_r),abs(`b'/`se'))' `e(N)' `e(N_clust)' "w_eq; cluster seq"
reghdfe y TP [aw = w_eq], absorb(cs sp) vce(cluster ctryn)
local b = _b[TP]
local se = _se[TP]
simpan `H' "E13_global_tumpukan_bobot_klaster_negara" `b' `se' `=`b'-invttail(e(df_r),.025)*`se'' ///
    `=`b'+invttail(e(df_r),.025)*`se'' `=2*ttail(e(df_r),abs(`b'/`se'))' `e(N)' `e(N_clust)' "w_eq; cluster country"
* boottest needs a single absorbed FE: the two-period stacked regression equals a first-difference regression
* of (y_post - y_pre) on T with sequence FE (same coefficient), on which the wild cluster bootstrap is run.
tempfile cur
save `cur'
keep seq cell T ctryn w_eq post y
reshape wide y, i(seq cell) j(post)
gen dy = y1 - y0
reghdfe dy T [aw = w_eq], absorb(seq) vce(cluster ctryn)
local bd = _b[T]
capture noisily boottest T, cluster(ctryn) weighttype(webb) reps(9999) seed(20261108) nograph
if _rc == 0 {
    matrix CI = r(CI)
    simpan `H' "E13_global_wcb_negara" `bd' . `=CI[1,1]' `=CI[1,2]' `r(p)' `e(N)' `e(N_clust)' "wild cluster bootstrap, Webb, country; FD form"
}
else simpan `H' "E13_global_wcb_negara" . . . . . . . "boottest gagal: rc `=_rc'"
use `cur', clear

* E14 unweighted (each cell equal)
reghdfe y TP, absorb(cs sp) vce(cluster seq)
local b = _b[TP]
local se = _se[TP]
simpan `H' "E14_global_tumpukan_tanpa_bobot" `b' `se' `=`b'-invttail(e(df_r),.025)*`se'' ///
    `=`b'+invttail(e(df_r),.025)*`se'' `=2*ttail(e(df_r),abs(`b'/`se'))' `e(N)' `e(N_clust)' "cell-weighted; cluster seq"

* E15 PPML on event counts (IRR - 1 reported with delta-method bounds on exp scale)
capture noisily ppmlhdfe n TP, absorb(cs sp) vce(cluster seq)
if _rc == 0 {
    local b = _b[TP]
    local se = _se[TP]
    simpan `H' "E15_global_ppml_jumlah_kejadian" `=exp(`b')-1' `se' `=exp(`b'-1.959964*`se')-1' ///
        `=exp(`b'+1.959964*`se')-1' `=2*normal(-abs(`b'/`se'))' `e(N)' `e(N_clust)' "IRR-1; log coef se; cluster seq"
}
else simpan `H' "E15_global_ppml_jumlah_kejadian" . . . . . . . "ppmlhdfe gagal"
restore

* E16 continuous dose: all footprint cells (C, VI, VII, VIII) in sequences with T and C
preserve
keep if both == 1
gen MP = mmi*post
reghdfe y MP, absorb(cs sp) vce(cluster seq)
local b = _b[MP]
local se = _se[MP]
simpan `H' "E16_global_dosis_mmi_per_unit" `b' `se' `=`b'-invttail(e(df_r),.025)*`se'' ///
    `=`b'+invttail(e(df_r),.025)*`se'' `=2*ttail(e(df_r),abs(`b'/`se'))' `e(N)' `e(N_clust)' "per 1 MMI unit; cluster seq"
restore

********************************************************************************
* INDONESIA: stacked episodes
********************************************************************************
use "4. cleandata/indonesia_tumpukan.dta", clear
encode kab, gen(kabn)
egen ue = group(unit ep)
egen ew = group(ep rel)
preserve
keep if keep_pair == 1 & inlist(rel, -1, 0)
gen post = rel == 0
gen TP = T*post
reghdfe conf_any TP [aw = w_eq], absorb(ue ew) vce(cluster ep)
local b = _b[TP]
local se = _se[TP]
local N = e(N)
simpan `H' "E17_indonesia_tumpukan_klaster_episode" `b' `se' `=`b'-invttail(e(df_r),.025)*`se'' ///
    `=`b'+invttail(e(df_r),.025)*`se'' `=2*ttail(e(df_r),abs(`b'/`se'))' `N' `e(N_clust)' "w_eq; cluster episode (8)"
tempfile cur2
save `cur2'
keep ep unit T w_eq post conf_any kabn
reshape wide conf_any, i(ep unit) j(post)
gen dy = conf_any1 - conf_any0
reghdfe dy T [aw = w_eq], absorb(ep) vce(cluster ep)
local bd = _b[T]
capture noisily boottest T, cluster(ep) weighttype(webb) reps(9999) seed(20261108) nograph
if _rc == 0 {
    matrix CI = r(CI)
    simpan `H' "E17_indonesia_wcb_episode" `bd' . `=CI[1,1]' `=CI[1,2]' `r(p)' `e(N)' 8 "wild cluster bootstrap, Webb, episode; FD form"
}
else simpan `H' "E17_indonesia_wcb_episode" . . . . . . . "boottest gagal: rc `=_rc'"
use `cur2', clear
reghdfe conf_any TP [aw = w_eq], absorb(ue ew) vce(cluster kabn)
local b = _b[TP]
local se = _se[TP]
simpan `H' "E17_indonesia_tumpukan_klaster_kab" `b' `se' `=`b'-invttail(e(df_r),.025)*`se'' ///
    `=`b'+invttail(e(df_r),.025)*`se'' `=2*ttail(e(df_r),abs(`b'/`se'))' `e(N)' `e(N_clust)' "w_eq; cluster kabupaten"
restore

* E18 stacked event study (relative waves -2, 0, +1; reference -1), cluster kabupaten
preserve
keep if keep_es == 1
foreach k in m2 p0 p1 {
    local r = cond("`k'" == "m2", -2, cond("`k'" == "p0", 0, 1))
    gen T_`k' = T*(rel == `r')
}
reghdfe conf_any T_m2 T_p0 T_p1, absorb(ue ew) vce(cluster kabn)
foreach k in m2 p0 p1 {
    local b = _b[T_`k']
    local se = _se[T_`k']
    simpan `H' "E18_indonesia_es_`k'" `b' `se' `=`b'-invttail(e(df_r),.025)*`se'' ///
        `=`b'+invttail(e(df_r),.025)*`se'' `=2*ttail(e(df_r),abs(`b'/`se'))' `e(N)' `e(N_clust)' "unweighted; cluster kab"
}
restore

********************************************************************************
* INDONESIA: staggered panel, heterogeneity-robust estimators
********************************************************************************
use "4. cleandata/indonesia_staggered.dta", clear
drop if missing(kab) | kab == ""   // 0.27%: units without a 2005 code for the kabupaten cluster
encode unit_id, gen(id)
encode kab, gen(kabn)
xtset id t
count
tab g if t == 1

* E19 Callaway-Sant'Anna, doubly robust, never-treated controls
capture noisily csdid conf_any, ivar(id) time(t) gvar(g) method(dripw) vce(cluster kabn)
if _rc == 0 {
    estat simple
    matrix R = r(table)
    simpan `H' "E19_CS_never_simple" `=R[1,1]' `=R[2,1]' `=R[5,1]' `=R[6,1]' `=R[4,1]' . . "csdid dripw, never-treated, cluster kab"
    estat event, window(-3 2)
    matrix R = r(table)
    local cn : colnames R
    local j = 0
    foreach c of local cn {
        local ++j
        simpan `H' "E19_CS_never_ev_`c'" `=R[1,`j']' `=R[2,`j']' `=R[5,`j']' `=R[6,`j']' `=R[4,`j']' . . "event"
    }
}
else simpan `H' "E19_CS_never_simple" . . . . . . . "csdid gagal"
capture noisily csdid conf_any, ivar(id) time(t) gvar(g) method(dripw) notyet vce(cluster kabn)
if _rc == 0 {
    estat simple
    matrix R = r(table)
    simpan `H' "E19_CS_notyet_simple" `=R[1,1]' `=R[2,1]' `=R[5,1]' `=R[6,1]' `=R[4,1]' . . "csdid dripw, not-yet-treated, cluster kab"
}

* E20 Borusyak-Jaravel-Spiess imputation
gen gbjs = g if g > 0
capture noisily did_imputation conf_any id t gbjs, horizons(0/2) pretrends(2) cluster(kabn) autosample
if _rc == 0 {
    matrix B = e(b)
    matrix V = e(V)
    local cn : colnames B
    local j = 0
    foreach c of local cn {
        local ++j
        local b = B[1,`j']
        local se = sqrt(V[`j',`j'])
        simpan `H' "E20_BJS_`c'" `b' `se' `=`b'-1.959964*`se'' `=`b'+1.959964*`se'' `=2*normal(-abs(`b'/`se'))' `e(N)' . "did_imputation, cluster kab"
    }
}
else simpan `H' "E20_BJS" . . . . . . . "did_imputation gagal"
capture noisily did_imputation conf_any id t gbjs, cluster(kabn) autosample
if _rc == 0 {
    local b = _b[tau]
    local se = _se[tau]
    simpan `H' "E20_BJS_rata_rata" `b' `se' `=`b'-1.959964*`se'' `=`b'+1.959964*`se'' `=2*normal(-abs(`b'/`se'))' `e(N)' . "average over all post periods"
}

* E21 de Chaisemartin-D'Haultfoeuille
capture noisily did_multiplegt_dyn conf_any id t D, effects(3) placebo(2) cluster(kabn) graph_off
if _rc == 0 {
    matrix E = e(estimates)
    matrix VV = e(variances)
    local rn : rownames E
    local j = 0
    foreach r of local rn {
        local ++j
        local b = E[`j',1]
        local se = sqrt(VV[`j',1])
        simpan `H' "E21_dCdH_`r'" `b' `se' `=`b'-1.959964*`se'' `=`b'+1.959964*`se'' `=2*normal(-abs(`b'/`se'))' . . "did_multiplegt_dyn, cluster kab"
    }
}
else simpan `H' "E21_dCdH" . . . . . . . "did_multiplegt_dyn gagal: rc `=_rc'"

* E22 Sun-Abraham interaction-weighted event study, never-treated control cohort
gen never = g == 0
gen rel = t - g if g > 0
forvalues k = 5(-1)2 {
    gen L`k' = rel == -`k'
}
forvalues k = 0/5 {
    gen F`k' = rel == `k'
}
local dums ""
foreach v of varlist L5 L4 L3 L2 F0 F1 F2 F3 F4 F5 {
    quietly summarize `v'
    if r(max) == 1 local dums "`dums' `v'"
}
capture noisily eventstudyinteract conf_any `dums', cohort(g) control_cohort(never) absorb(i.id i.t) vce(cluster kabn)
if _rc == 0 {
    matrix B = e(b_iw)
    matrix V = e(V_iw)
    local cn : colnames B
    local j = 0
    foreach c of local cn {
        local ++j
        local b = B[1,`j']
        local se = sqrt(V[`j',`j'])
        simpan `H' "E22_SA_`c'" `b' `se' `=`b'-1.959964*`se'' `=`b'+1.959964*`se'' `=2*normal(-abs(`b'/`se'))' . . "eventstudyinteract, cluster kab"
    }
}
else simpan `H' "E22_SA" . . . . . . . "eventstudyinteract gagal: rc `=_rc'"

postclose `H'
use "3. temp/g5_04_hasil.dta", clear
export delimited using "5. output/tables/g5_04_estimator_alternatif.csv", replace
list, clean noobs
log close
