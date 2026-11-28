* p59_reghdfe.do  (v2_fable; deviation D93; replication check of p59_twfe_2011.py with reghdfe; no new estimand)
* Re-estimates the 6 cells: 3 stocks (mmi, prom, usulan) x 2 specifications (unit + wave; unit + province x wave),
* balanced B11 panel 2011-2024 without pre-2011 PODES data. Exposure: (z - mu) / SD(z), SD over the sample, as p59.
* Input: 3. temp/p59_twfe.dta (from p59_twfe_2011.py; deleted by the caller after the run)
* Output: 5. output/tables/p59_reghdfe.csv; 2. log/p59_reghdfe.log
version 19
clear all
set more off
cd "/Users/billytulungen/PhD Project/2. paper 1/v2_fable"
capture log close
log using "2. log/p59_reghdfe.log", replace text
which reghdfe
tempname H
postfile `H' str8 indeks str16 spek double(b se N nunit nclus) using "3. temp/p59_hasil.dta", replace
use "3. temp/p59_twfe.dta", clear
count
foreach k in mmi prom usulan {
    quietly summarize z_`k'
    gen double zt = (z_`k' - mu_`k') / r(sd)
    reghdfe y zt, absorb(uid wave) vce(cluster kab)
    post `H' ("`k'") ("1_FE") (_b[zt]) (_se[zt]) (e(N)) (e(N_hdfe)) (e(N_clust))
    reghdfe y zt, absorb(uid prov#wave) vce(cluster kab)
    post `H' ("`k'") ("2_ProvGel") (_b[zt]) (_se[zt]) (e(N)) (e(N_hdfe)) (e(N_clust))
    drop zt
}
postclose `H'
use "3. temp/p59_hasil.dta", clear
list, noobs clean
export delimited using "5. output/tables/p59_reghdfe.csv", replace
log close
