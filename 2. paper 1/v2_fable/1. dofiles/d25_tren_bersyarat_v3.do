********************************************************************************
* d25_tren_bersyarat_v3.do
* Deviation D9(e) (logged before the run): conditional parallel trends for the A1 main specification
* (KRB class 3-4, treatment = first wave seeing MMI >= VI, unit + province x wave FE). TWFE fully dynamic
* event study and Sun-Abraham IW with 2005 covariates interacted with wave dummies:
*   X0 = socio-economic 2005 covariates (multi-ethnic, coastal, agriculture main income, kelurahan, urban,
*        puskesmas, market, number of primary schools, log population, member villages);
*   X1 = X0 + 2005 conflict and crime (mass fight = outcome, theft, assault).
* All three columns (none, X0, X1) on the same sample: units with complete 2005 covariates.
* Args : des (fe|ab)  epout (0 = full; e > 0 = drop treated units of episode e, jackknife replicate)
* Input: 4. cleandata/d10_panel_paparan_v3_vi.dta, d21b_krb_satuan_v3.dta, d24_kovariat2005_v3.dta
* Output: 5. output/tables/d25/d25_<des>_<epout>.dta ; log 2. log/d25/d25_<des>_<epout>.log
********************************************************************************
version 19
clear all
unicode encoding set "utf-8"
set more off
capture log close
args des epout
if "`des'" == "" local des fe
if "`epout'" == "" local epout 0
cd "/Users/billytulungen/PhD Project/2. paper 1/v2_fable"
capture mkdir "5. output/tables/d25"
capture mkdir "2. log/d25"
log using "2. log/d25/d25_`des'_`epout'.log", replace text
which reghdfe
which eventstudyinteract

tempname H
postfile `H' str4 desain long epout str20 est str4 spek str32 koef double(b se) long(N) ///
    using "5. output/tables/d25/d25_`des'_`epout'.dta", replace

use uid t prov kabn y_`des' d_`des' G_`des' ep_`des' using "4. cleandata/d10_panel_paparan_v3_vi.dta", clear
rename (y_`des' d_`des' G_`des' ep_`des') (y d G ep)
merge m:1 uid using "4. cleandata/d21b_krb_satuan_v3.dta", keepusing(krb_sedang_tinggi) assert(match) nogen
keep if krb_sedang_tinggi == 1          // A1 population: KRB class 3-4
drop krb_sedang_tinggi
merge m:1 uid using "4. cleandata/d24_kovariat2005_v3.dta", assert(match) nogen
local X0 multi_ethnic coastal agri_main st_kel urban fac_pusk fac_market fac_sd_n log_pop n_vil
local X1 `X0' conf_any crime_theft crime_assault
egen byte nmiss = rowmiss(`X1')
count if t == 1 & nmiss > 0
di "dropping " r(N) " units without complete 2005 covariates (same sample for all columns)"
drop if nmiss > 0                       // same-sample rule: unadjusted, X0, X1 on one sample
drop nmiss
if `epout' > 0 {
    count if ep == `epout' & t == 1
    di "jackknife: dropping " r(N) " treated units of episode `epout'"
    drop if ep == `epout'
}
xtset uid t
count
count if !missing(y)
gen rel = t - G if G > 0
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
gen Gc = G if G > 0
gen byte never = (G == 0)
* covariate x wave interactions (wave 1 = reference)
foreach s in X0 X1 {
    local C`s' ""
}
foreach v of local X1 {
    forvalues k = 2/7 {
        gen double `v'_t`k' = `v' * (t == `k')
    }
}
foreach v of local X0 {
    forvalues k = 2/7 {
        local CX0 `CX0' `v'_t`k'
    }
}
local CX1 `CX0'
foreach v in conf_any crime_theft crime_assault {
    forvalues k = 2/7 {
        local CX1 `CX1' `v'_t`k'
    }
}
foreach s in TP X0 X1 {
    local cov ""
    if "`s'" == "X0" local cov `CX0'           // explicit branches: nested `CX`s'' expanded to "" here
    if "`s'" == "X1" local cov `CX1'
    local ncov : word count `cov'
    di "spec `s': `ncov' covariate x wave terms"
    capture noisily reghdfe y `RD' `cov', absorb(uid prov#t) vce(cluster kabn)
    if _rc == 0 {
        foreach c of local RD {
            post `H' ("`des'") (`epout') ("TWFE ES") ("`s'") ("`c'") (_b[`c']) (_se[`c']) (e(N))
        }
    }
    else post `H' ("`des'") (`epout') ("TWFE ES") ("`s'") ("GAGAL_rc`=_rc'") (.) (.) (.)
    local copt ""
    if "`s'" != "TP" local copt covariates(`cov')
    capture noisily eventstudyinteract y `RD', cohort(Gc) control_cohort(never) absorb(uid prov#t) `copt' vce(cluster kabn)
    if _rc == 0 {
        tempname bb VV
        matrix `bb' = e(b_iw)
        matrix `VV' = e(V_iw)
        local nm : colnames `bb'
        local j = 0
        foreach c of local nm {
            local ++j
            post `H' ("`des'") (`epout') ("Sun-Abraham") ("`s'") ("`c'") (`bb'[1, `j']) (sqrt(`VV'[`j', `j'])) (e(N))
        }
    }
    else post `H' ("`des'") (`epout') ("Sun-Abraham") ("`s'") ("GAGAL_rc`=_rc'") (.) (.) (.)
}
postclose `H'
log close
