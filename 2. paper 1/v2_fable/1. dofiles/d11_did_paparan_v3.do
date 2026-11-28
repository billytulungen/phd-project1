********************************************************************************
* d11_did_paparan_v3.do
* Deviation D3 (exploratory, logged before the run): DiD estimators matched to three
* exposure definitions built by d10_paparan_alternatif_v3.py -- first exposure (FE),
* absorbing (AB), non-absorbing (NA, NA-R). Every shock is placed against the PODES
* enumeration dates in d10 (rules in quality_reports/plans/2026-11-13_paparan_alternatif_did.md).
*   FE, AB : did_multiplegt_dyn (main: trends_nonparam(prov) = same-province comparisons),
*            csdid (not-yet-treated, national), did_imputation (unit + wave; unit + prov x wave)
*   NA, NA-R: did_multiplegt_dyn only (built for non-absorbing treatments)
*   Jackknife: dCdH main FE and AB, dropping the treated units of one first-shock episode at a time
* Time index t = 1..7 is the PODES wave order (2005..2024), not calendar years; effect l
* (dCdH Effect_l, csdid Tp(l-1), BJS tau(l-1)) = l-th wave from the first wave that sees the shock.
* Inference: clusters = kabupaten 2005 (kabn).
* Output: 5. output/tables/d11_did_paparan_v3.csv, d11_jackknife_v3.csv
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1/v2_fable"
log using "2. log/d11_did_paparan_v3.log", replace text

which did_multiplegt_dyn
which csdid
which did_imputation
timer clear

tempname H
postfile `H' str12 desain str60 spek str20 koef double(b se) long(N) using "5. output/tables/d11_hasil_v3.dta", replace

capture program drop simpan
program define simpan
    args H desain spek
    tempname bb VV
    matrix `bb' = e(b)
    matrix `VV' = e(V)
    local nm : colnames `bb'
    local k = 0
    foreach c of local nm {
        local ++k
        local s = sqrt(`VV'[`k', `k'])
        local n = cond(missing(e(N)), ., e(N))
        post `H' ("`desain'") ("`spek'") ("`c'") (`bb'[1, `k']) (`s') (`n')
    }
end

use "4. cleandata/d10_panel_paparan_v3.dta", clear
xtset uid t
count
foreach d in fe ab {
    di "== `d': units by first treated period (1..7 = 2005..2024; 0 = never) among units with outcome"
    tab G_`d' if !missing(y_`d') & t == 1, missing
}
tab d_na if !missing(y_na)
tab d_nr if !missing(y_nr)

* ---------- FE and AB: dCdH ----------
foreach d in fe ab {
    foreach tr in prov nasional {
        local opt = cond("`tr'" == "prov", "trends_nonparam(prov)", "")
        timer on 1
        did_multiplegt_dyn y_`d' uid t d_`d', effects(3) placebo(2) cluster(kabn) `opt' graph_off
        timer off 1
        simpan `H' "`d'" "dCdH `tr'"
    }
}
timer list 1

* ---------- FE and AB: Callaway-Sant'Anna (not yet treated, national) ----------
foreach d in fe ab {
    timer on 2
    capture noisily csdid y_`d', ivar(uid) time(t) gvar(G_`d') notyet method(reg) cluster(kabn)
    if _rc == 0 {
        estat event, window(-3 2) post
        simpan `H' "`d'" "CS notyet nasional"
    }
    timer off 2
}
timer list 2

* ---------- FE and AB: Borusyak-Jaravel-Spiess imputation ----------
foreach d in fe ab {
    gen Ei_`d' = G_`d' if G_`d' > 0
    timer on 3
    did_imputation y_`d' uid t Ei_`d', fe(uid t) horizons(0/2) pretrends(2) cluster(kabn) minn(0) autosample
    simpan `H' "`d'" "BJS unit+wave"
    did_imputation y_`d' uid t Ei_`d', fe(uid prov#t) horizons(0/2) pretrends(2) cluster(kabn) minn(0) autosample
    simpan `H' "`d'" "BJS unit+prov x wave"
    timer off 3
}
timer list 3

* ---------- NA and NA-R: dCdH (non-absorbing) ----------
foreach d in na nr {
    foreach tr in prov nasional {
        local opt = cond("`tr'" == "prov", "trends_nonparam(prov)", "")
        did_multiplegt_dyn y_`d' uid t d_`d', effects(3) placebo(2) cluster(kabn) `opt' graph_off
        simpan `H' "`d'" "dCdH `tr'"
    }
}
postclose `H'

* ---------- jackknife over first-shock episodes: dCdH main (same province) ----------
tempname J
postfile `J' str4 desain long(ep_out) str20 koef double(b) using "5. output/tables/d11_jackknife_v3.dta", replace
foreach d in fe ab {
    levelsof ep_`d' if ep_`d' > 0, local(eps)
    foreach e of local eps {
        preserve
        drop if ep_`d' == `e'      // leave out every treated unit whose defining shock is episode `e'
        quietly did_multiplegt_dyn y_`d' uid t d_`d', effects(3) placebo(2) cluster(kabn) trends_nonparam(prov) graph_off
        tempname bb
        matrix `bb' = e(b)
        local nm : colnames `bb'
        local k = 0
        foreach c of local nm {
            local ++k
            post `J' ("`d'") (`e') ("`c'") (`bb'[1, `k'])
        }
        restore
        di "jackknife `d' without episode `e' done"
    }
}
postclose `J'

foreach f in d11_hasil_v3 d11_jackknife_v3 {
    use "5. output/tables/`f'.dta", clear
    export delimited using "5. output/tables/`f'.csv", replace
    list, sep(0) abbreviate(20)
}
log close
