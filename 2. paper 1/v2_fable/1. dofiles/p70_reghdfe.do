* p70_reghdfe.do  (v2_fable; deviation D101 (rerun of D99 under enumeration schedule v2); replication check of p70_twfe_f_s.py with reghdfe; no new estimand; EXPLORATORY)
* Re-estimates models (a) F, S, FxS and (b) F, S x 2 specifications (unit + wave; unit + province x wave),
* balanced B11 panel 2011-2024. Regressors xF, xS, xFS are the recentred, scaled regressors written by p68.
* Input: 3. temp/p70_twfe.dta (from p70_twfe_f_s.py; deleted by the caller after the run)
* Output: 5. output/tables/p70_reghdfe.csv; 2. log/p70_reghdfe.log
version 19
clear all
set more off
cd "/Users/billytulungen/PhD Project/2. paper 1/v2_fable"
capture log close
log using "2. log/p70_reghdfe.log", replace text
which reghdfe
tempname H
postfile `H' str24 model str16 spek str12 koef double(b se N nunit nclus) using "3. temp/p70_hasil.dta", replace
use "3. temp/p70_twfe.dta", clear
count
foreach m in a b {
    if "`m'" == "a" local X xF xS xFS
    if "`m'" == "b" local X xF xS
    if "`m'" == "a" local nm a_F_S_FxS
    if "`m'" == "b" local nm b_F_S
    reghdfe y `X', absorb(uid wave) vce(cluster kab)
    foreach v of local X {
        post `H' ("`nm'") ("1_FE") ("`v'") (_b[`v']) (_se[`v']) (e(N)) (e(N_hdfe)) (e(N_clust))
    }
    reghdfe y `X', absorb(uid prov#wave) vce(cluster kab)
    foreach v of local X {
        post `H' ("`nm'") ("2_ProvGel") ("`v'") (_b[`v']) (_se[`v']) (e(N)) (e(N_hdfe)) (e(N_clust))
    }
}
postclose `H'
use "3. temp/p70_hasil.dta", clear
list, noobs clean
export delimited using "5. output/tables/p70_reghdfe.csv", replace
log close
