* p77a_reghdfe.do  (v2_fable; deviation D108/D108a part 0f; independent replication of M1 and M2 with reghdfe; EXPLORATORY)
* Input: 3. temp/p77_m1.dta (from p77a_audit_dgp.py: internal ids, y, recentred scaled G, N, L; deleted by the caller)
* Output: 5. output/tables/p77_0f_reghdfe.csv; 2. log/p77a_reghdfe.log
version 19
clear all
set more off
cd "/Users/billytulungen/PhD Project/2. paper 1/v2_fable"
capture log close
log using "2. log/p77a_reghdfe.log", replace text
which reghdfe
tempname H
postfile `H' str12 model str16 spek str8 koef double(b se N nclus) using "3. temp/p77_hasil.dta", replace
use "3. temp/p77_m1.dta", clear
count
tab y
foreach m in M1 M2 {
    if "`m'" == "M1" local X xG
    if "`m'" == "M2" local X xN xL
    reghdfe y `X', absorb(uid wave) vce(cluster kab)
    foreach v of local X {
        post `H' ("`m'") ("1_FE") ("`v'") (_b[`v']) (_se[`v']) (e(N)) (e(N_clust))
    }
    reghdfe y `X', absorb(uid prov#wave) vce(cluster kab)
    foreach v of local X {
        post `H' ("`m'") ("2_ProvGel") ("`v'") (_b[`v']) (_se[`v']) (e(N)) (e(N_clust))
    }
}
postclose `H'
use "3. temp/p77_hasil.dta", clear
list, noobs clean
export delimited using "5. output/tables/p77_0f_reghdfe.csv", replace
log close
