********************************************************************************
* d37_csdid_att_v4.do
* D21 (logged 09:49 before the run): overall ATT (estat simple) and event study of the d30 csdid specification
* (province dummies, long2, method(reg), never-treated and not-yet-treated, kabupaten clusters as in d30), FE design,
* A1 population; all cells and without Sumatera Barat cohort-2011 switchers (= overlap rule).
* Kabupaten clusters are NOT at the level of assignment (earthquake); reported only to explain the d30 numbers.
* Output: 5. output/tables/d37_csdid_att_v4.dta ; log 2. log/d37_csdid_att_v4.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1/v2_fable"
log using "2. log/d37_csdid_att_v4.log", replace text
which csdid
tempname H
postfile `H' str12 sel str8 pembanding str20 koef double(b se p) long(N) ///
    using "5. output/tables/d37_csdid_att_v4.dta", replace

use uid t prov kabn y_fe G_fe using "4. cleandata/d10_panel_paparan_v3_vi.dta", clear
rename (y_fe G_fe) (y G)
merge m:1 uid using "4. cleandata/d21b_krb_satuan_v3.dta", keepusing(krb_sedang_tinggi) assert(match) nogen
keep if krb_sedang_tinggi == 1          // A1 population: KRB class 3-4
drop krb_sedang_tinggi
quietly tab prov, gen(pv_)
local PV ""
foreach v of varlist pv_* {
    local PV `PV' `v'
}
local PV : list PV - pv_1
tab G if t == 1

foreach s in semua overlap {
    preserve
    if "`s'" == "overlap" {
        assert prov != . 
        count if prov == 3 & G == 3 & t == 1   // prov 3 = adm1 ID13 (Sumatera Barat), G 3 = 2011
        drop if prov == 3 & G == 3       // overlap rule: Sumatera Barat cohort 2011 (t = 3) has 11 comparators
    }
    foreach c in never notyet {
        local nyo = cond("`c'" == "notyet", "notyet", "")
        di _n "==== csdid `s', comparison `c' ===="
        quietly csdid y `PV', ivar(uid) time(t) gvar(G) `nyo' long2 method(reg) cluster(kabn)
        local NN = e(N)
        estat simple
        post `H' ("`s'") ("`c'") ("ATT") (r(b)[1,1]) (sqrt(r(V)[1,1])) (2*normal(-abs(r(b)[1,1]/sqrt(r(V)[1,1])))) (`NN')
        estat event, window(-4 2)
        tempname bb VV
        matrix `bb' = r(b)
        matrix `VV' = r(V)
        local nm : colnames `bb'
        local j = 0
        foreach cn of local nm {
            local ++j
            local z = `bb'[1, `j'] / sqrt(`VV'[`j', `j'])
            post `H' ("`s'") ("`c'") ("`cn'") (`bb'[1, `j']) (sqrt(`VV'[`j', `j'])) (2*normal(-abs(`z'))) (`NN')
        }
    }
    restore
}
postclose `H'
use "5. output/tables/d37_csdid_att_v4.dta", clear
list, sepby(sel pembanding) noobs
log close
