********************************************************************************
* d19_drdid_v3.do
* Deviation D7 (exploratory, logged before the run): doubly robust DiD (Sant'Anna & Zhao 2020;
* -drdid-, dripw) episode by episode on the PAP v3 tau sample (treated vs same-province felt units,
* clean), with 2005 covariates. Specs: X0 = 2005 socio-economic covariates; X1 = X0 + high seismic-
* hazard zone; X2 = X0 + pre-wave outcome (labelled: conditioning on a pre-period outcome risks
* regression to the mean). Covariates without variation among treated or comparison units of an
* episode are dropped for that episode (rule fixed before the run). Unadjusted DiD on the same
* complete-covariate sample is reported beside. Overlap: logit propensity on X0, by arm.
* Input : 4. cleandata/d18_drdid_input_v3.dta (d18_diagnostik_jel_v3.py)
* Output: 5. output/tables/d19_drdid_v3.csv, d19_overlap_v3.csv
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1/v2_fable"
log using "2. log/d19_drdid_v3.log", replace text

which drdid
use "4. cleandata/d18_drdid_input_v3.dta", clear
keep if x_lengkap == 1          // units with complete 2005 covariates (7,483 of 7,501 unit-episodes)
count
gen long id = uid
reshape long y_, i(id) j(per) string
gen t = (per == "sesudah")
rename y_ y
drop per
local X0 pesisir pertanian multietnis kelurahan perkotaan puskesmas pasar jumlah_sd log_penduduk

tempname H O
postfile `H' long(ep) str12 spek double(att se) long(nT nC) str244 x_dipakai using "5. output/tables/d19_drdid_v3.dta", replace
postfile `O' long(ep) double(pT_min pT_maks pC_maks) long(nC_p995 nC) using "5. output/tables/d19_overlap_v3.dta", replace

levelsof ep, local(eps)
foreach e of local eps {
    preserve
    keep if ep == `e'
    quietly count if D == 1 & t == 0
    local nT = r(N)
    quietly count if D == 0 & t == 0
    local nC = r(N)
    * covariates with variation in both arms
    local Xe ""
    foreach v of local X0 {
        quietly summarize `v' if D == 1 & t == 0
        local s1 = r(sd)
        quietly summarize `v' if D == 0 & t == 0
        local s0 = r(sd)
        if `s1' > 0 & `s0' > 0 & `s1' < . & `s0' < . local Xe `Xe' `v'
    }
    di "== episode `e': nT=`nT' nC=`nC'; X0 used: `Xe'"
    * overlap
    capture noisily logit D `Xe' if t == 0
    if _rc == 0 {
        predict double ps if t == 0, pr
        quietly summarize ps if D == 1
        local a = r(min)
        local b = r(max)
        quietly summarize ps if D == 0
        local c = r(max)
        quietly count if D == 0 & ps > 0.995 & ps < .
        post `O' (`e') (`a') (`b') (`c') (r(N)) (`nC')
        drop ps
    }
    * unadjusted DiD on the same sample
    capture noisily drdid y, ivar(id) time(t) treatment(D) reg
    if _rc == 0 post `H' (`e') ("tanpa X") (el(e(b),1,1)) (sqrt(el(e(V),1,1))) (`nT') (`nC') ("")
    * X0
    capture noisily drdid y `Xe', ivar(id) time(t) treatment(D) dripw
    if _rc == 0 post `H' (`e') ("X0") (el(e(b),1,1)) (sqrt(el(e(V),1,1))) (`nT') (`nC') ("`Xe'")
    else post `H' (`e') ("X0") (.) (.) (`nT') (`nC') ("GAGAL rc=`=_rc'")
    * X1 = X0 + KRB
    local X1 `Xe'
    quietly summarize krb_high if D == 1 & t == 0
    local s1 = r(sd)
    quietly summarize krb_high if D == 0 & t == 0
    if `s1' > 0 & r(sd) > 0 & `s1' < . & r(sd) < . local X1 `Xe' krb_high
    capture noisily drdid y `X1', ivar(id) time(t) treatment(D) dripw
    if _rc == 0 post `H' (`e') ("X1 +KRB") (el(e(b),1,1)) (sqrt(el(e(V),1,1))) (`nT') (`nC') ("`X1'")
    else post `H' (`e') ("X1 +KRB") (.) (.) (`nT') (`nC') ("GAGAL rc=`=_rc'")
    * X2 = X0 + pre-wave outcome
    bysort id (t): gen double y_pra_c = y[1]
    capture noisily drdid y `Xe' y_pra_c, ivar(id) time(t) treatment(D) dripw
    if _rc == 0 post `H' (`e') ("X2 +Y pra") (el(e(b),1,1)) (sqrt(el(e(V),1,1))) (`nT') (`nC') ("`Xe' y_pra")
    else post `H' (`e') ("X2 +Y pra") (.) (.) (`nT') (`nC') ("GAGAL rc=`=_rc'")
    restore
}
postclose `H'
postclose `O'
foreach f in d19_drdid_v3 d19_overlap_v3 {
    use "5. output/tables/`f'.dta", clear
    export delimited using "5. output/tables/`f'.csv", replace
    list, sep(0) abbreviate(16)
}
log close
