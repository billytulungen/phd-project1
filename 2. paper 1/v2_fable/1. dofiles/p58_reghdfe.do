* p58_reghdfe.do  (v2_fable; deviation D92; replication check of p58_twfe_tiga_indeks.py with reghdfe; no new estimand)
* Re-estimates the point estimates and district-clustered SEs of the 27 cells: 3 panels (B05, B08, B11) x 3 stocks
* (mmi, prom, usulan) x 3 specifications (unit + wave; + C00 x wave; unit + province x wave + C00 x wave).
* Exposure: (z - mu) / SD(z), SD over the estimation sample of the panel, as in p58.
* Input: 3. temp/p58_twfe.dta (from p58_twfe_tiga_indeks.py; deleted by the caller after the run)
* Output: 5. output/tables/p58_reghdfe.csv; 2. log/p58_reghdfe.log
version 19
clear all
set more off
cd "/Users/billytulungen/PhD Project/2. paper 1/v2_fable"
capture log close
log using "2. log/p58_reghdfe.log", replace text
which reghdfe
tempname H
postfile `H' str4 panel str8 indeks str16 spek double(b se N nunit nclus) using "3. temp/p58_hasil.dta", replace
use "3. temp/p58_twfe.dta", clear
count
local C c.k00#i.wave c.lpop00#i.wave c.urb00#i.wave
foreach base in 2005 2008 2011 {
    local pn = "B" + substr("`base'", 3, 2)
    foreach k in mmi prom usulan {
        preserve
        keep if wave >= `base'      // panel `pn': waves from `base' onward
        quietly summarize z_`k'
        gen double zt = (z_`k' - mu_`k') / r(sd)
        reghdfe y zt, absorb(uid wave) vce(cluster kab)
        post `H' ("`pn'") ("`k'") ("1_FE") (_b[zt]) (_se[zt]) (e(N)) (e(N_hdfe)) (e(N_clust))
        reghdfe y zt, absorb(uid wave `C') vce(cluster kab)
        post `H' ("`pn'") ("`k'") ("2_FE_C00") (_b[zt]) (_se[zt]) (e(N)) (e(N_hdfe)) (e(N_clust))
        reghdfe y zt, absorb(uid prov#wave `C') vce(cluster kab)
        post `H' ("`pn'") ("`k'") ("3_ProvGel_C00") (_b[zt]) (_se[zt]) (e(N)) (e(N_hdfe)) (e(N_clust))
        restore
    }
}
postclose `H'
use "3. temp/p58_hasil.dta", clear
list, noobs clean
export delimited using "5. output/tables/p58_reghdfe.csv", replace
log close
