********************************************************************************
* d30_csdid_provinsi_v3.do
* D9 addendum (logged before the run): Callaway-Sant'Anna (csdid, long2, outcome regression) on the A1 main
* specification (KRB class 3-4, treatment = first wave seeing MMI >= VI) with province controls, so that the
* comparison is within province: (a) province dummies; (b) province x wave dummies (generated). csdid evaluates
* covariates at the base period of each 2x2 comparison, so (b) should reduce to (a). Never-treated and
* not-yet-treated comparisons. Event-time aggregation (estat event).
* Args  : des (fe|ab)
* Input : 4. cleandata/d10_panel_paparan_v3_vi.dta, d21b_krb_satuan_v3.dta
* Output: 5. output/tables/d30_csdid_provinsi_<des>.dta ; log 2. log/d30_csdid_provinsi_<des>.log
********************************************************************************
version 19
clear all
unicode encoding set "utf-8"
set more off
capture log close
args des
if "`des'" == "" local des fe
cd "/Users/billytulungen/PhD Project/2. paper 1/v2_fable"
log using "2. log/d30_csdid_provinsi_`des'.log", replace text
which csdid
tempname H
postfile `H' str4 desain str8 kontrol str12 pembanding str20 koef double(b se) long(N) ///
    using "5. output/tables/d30_csdid_provinsi_`des'.dta", replace

use uid t prov kabn y_`des' G_`des' using "4. cleandata/d10_panel_paparan_v3_vi.dta", clear
rename (y_`des' G_`des') (y G)
merge m:1 uid using "4. cleandata/d21b_krb_satuan_v3.dta", keepusing(krb_sedang_tinggi) assert(match) nogen
keep if krb_sedang_tinggi == 1          // A1 population: KRB class 3-4
drop krb_sedang_tinggi
count
* (a) province dummies (time-invariant)
quietly tab prov, gen(pv_)
local PV ""
foreach v of varlist pv_* {
    local PV `PV' `v'
}
local PV : list PV - pv_1               // base province
* (b) province x wave dummies
egen int pw = group(prov t)
quietly tab pw, gen(pw_)
local PW ""
foreach v of varlist pw_* {
    local PW `PW' `v'
}
local PW : list PW - pw_1
local nPV : word count `PV'
local nPW : word count `PW'
di "province dummies: `nPV'; province x wave dummies: `nPW'"

foreach k in prov provwave {
    local X = cond("`k'" == "prov", "PV", "PW")
    foreach c in never notyet {
        local nyo = cond("`c'" == "notyet", "notyet", "")
        di _n "==== csdid, controls `k', comparison `c' ===="
        if "`X'" == "PV" capture noisily csdid y `PV', ivar(uid) time(t) gvar(G) `nyo' long2 method(reg) cluster(kabn)
        if "`X'" == "PW" capture noisily csdid y `PW', ivar(uid) time(t) gvar(G) `nyo' long2 method(reg) cluster(kabn)
        if _rc {
            post `H' ("`des'") ("`k'") ("`c'") ("GAGAL_rc`=_rc'") (.) (.) (.)
            continue
        }
        local NN = e(N)
        capture noisily estat event, window(-4 2)
        if _rc {
            post `H' ("`des'") ("`k'") ("`c'") ("GAGAL_event_rc`=_rc'") (.) (.) (.)
            continue
        }
        tempname bb VV
        matrix `bb' = r(b)
        matrix `VV' = r(V)
        local nm : colnames `bb'
        local j = 0
        foreach cn of local nm {
            local ++j
            post `H' ("`des'") ("`k'") ("`c'") ("`cn'") (`bb'[1, `j']) (sqrt(`VV'[`j', `j'])) (`NN')
        }
    }
}
postclose `H'
log close
