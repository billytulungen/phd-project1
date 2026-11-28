* p52_reghdfe.do  (v2_fable; replication check requested by Billy 22 Nov 2026; no new estimand)
* Re-estimates with reghdfe the point estimates and district-clustered SEs of
*   PODES B11: p41 (D83 set C) and p49 (C00) specifications; K0 SNPK kecamatan: p47 main, province x year, snpk9800.
* Exposure: recentred index (G - mu) / SD(G), SD over each estimation sample (singletons excluded), as in p41/p47/p49.
* Input: 3. temp/p52_podes.dta, 3. temp/p52_k0.dta (from p52_reghdfe_ekspor.py; deleted by the caller after the run)
* Output: 5. output/tables/p52_reghdfe.csv; 2. log/p52_reghdfe.log
version 19
clear all
set more off
cd "/Users/billytulungen/PhD Project/2. paper 1/v2_fable"
capture log close
log using "2. log/p52_reghdfe.log", replace text
tempname H
postfile `H' str24 spek double(b se N nunit nclus) using "3. temp/p52_hasil.dta", replace

* ---------------- PODES B11
use "3. temp/p52_podes.dta", clear
count
foreach smp in 41 49 {
    preserve
    if `smp' == 49 keep if s49 == 1
    quietly summarize G
    gen double zt = (G - mu) / r(sd)
    if `smp' == 41 local C c.k05#i.wave c.k08#i.wave c.log_pop#i.wave c.urban#i.wave
    else local C c.k00#i.wave c.lpop00#i.wave c.urb00#i.wave
    local tag = cond(`smp' == 41, "C", "C00")
    reghdfe y zt, absorb(uid wave) vce(cluster kab)
    post `H' ("p`smp'_B11_N") (_b[zt]) (_se[zt]) (e(N)) (e(N_hdfe)) (e(N_clust))
    reghdfe y zt, absorb(uid wave `C') vce(cluster kab)
    post `H' ("p`smp'_B11_N_`tag'") (_b[zt]) (_se[zt]) (e(N)) (e(N_hdfe)) (e(N_clust))
    reghdfe y zt, absorb(uid prov#wave `C') vce(cluster kab)
    post `H' ("p`smp'_B11_P_`tag'") (_b[zt]) (_se[zt]) (e(N)) (e(N_hdfe)) (e(N_clust))
    reghdfe y zt if wave != 2021, absorb(uid wave `C') vce(cluster kab)
    post `H' ("p`smp'_B11_N_`tag'_tanpa2021") (_b[zt]) (_se[zt]) (e(N)) (e(N_hdfe)) (e(N_clust))
    restore
}

* ---------------- K0 SNPK kecamatan
use "3. temp/p52_k0.dta", clear
bysort kec: gen int nk = _N
count if nk == 1
drop if nk == 1
quietly summarize z
gen double zt = (z - mu) / r(sd)
reghdfe y zt, absorb(kec tahun) vce(cluster kab4)
post `H' ("K0_utama") (_b[zt]) (_se[zt]) (e(N)) (.) (e(N_clust))
reghdfe y zt, absorb(kec prov2#tahun) vce(cluster kab4)
post `H' ("K0_prov_tahun") (_b[zt]) (_se[zt]) (e(N)) (.) (e(N_clust))
keep if !missing(pre9800)
drop nk zt
bysort kec: gen int nk = _N
drop if nk == 1
quietly summarize z
gen double zt = (z - mu) / r(sd)
reghdfe y zt, absorb(kec tahun c.pre9800#i.tahun) vce(cluster kab4)
post `H' ("K0_snpk9800") (_b[zt]) (_se[zt]) (e(N)) (.) (e(N_clust))
postclose `H'
use "3. temp/p52_hasil.dta", clear
list, noobs clean
export delimited using "5. output/tables/p52_reghdfe.csv", replace
log close
