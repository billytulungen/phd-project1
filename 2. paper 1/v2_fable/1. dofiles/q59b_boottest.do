********************************************************************************
* q59b_boottest.do  (v2_fable; deviation D219, logged before this code)
* Restricted wild cluster bootstrap by district for the main specification (unit + province x wave FE, ln pop 2010
* x wave; areg with unit FE absorbed and province x wave dummies, as boottest needs): WCR-C (boottest default) and WCR-S (boottest, jk), Webb weights, 9,999 replications, seed 42.
* Input : 3. temp/q59_panel_{PU040,PU025}.dta (q59_inferensi_klaster.py). Gate: b = q59_hasil.csv (= q40).
* Output: 5. output/tables/q59/q59b_boottest.csv
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1/v2_fable"
log using "2. log/q59b_boottest.log", replace text
which boottest

import delimited using "5. output/tables/q59/q59_hasil.csv", clear varnames(1)
tempfile ref
keep populasi indeks b
save `ref'

tempname fh
file open `fh' using "5. output/tables/q59/q59b_boottest.csv", write replace
file write `fh' "populasi,indeks,b,p_wcr_c,p_wcr_s,G" _n

foreach pop in PU040 PU025 {
    use "3. temp/q59_panel_`pop'.dta", clear
    foreach w in 2014 2018 2021 2024 {
        gen double lp_`w' = lnpop * (wave == `w')
    }
    foreach k in mmi pga {
        local K = cond("`k'" == "mmi", "MMI_SM", "PGA_SM")
        areg y g_`k' lp_2014 lp_2018 lp_2021 lp_2024 i.pw, absorb(uid) vce(cluster kabn)   // boottest: one absorbed FE only
        local b = _b[g_`k']
        local G = e(N_clust)
        preserve
        use `ref', clear
        quietly summarize b if populasi == "`pop'" & indeks == "`K'"
        local bref = r(mean)
        restore
        display "GATE `pop' `K': b " %12.8f `b' " vs q59 " %12.8f `bref'
        assert abs(`b' - `bref') < 1e-6
        boottest g_`k', reps(9999) weighttype(webb) seed(42) noci
        local pc = r(p)
        boottest g_`k', reps(9999) weighttype(webb) seed(42) jk noci
        local ps = r(p)
        display "RESULT `pop' `K': b " %9.4f `b' "  p WCR-C " %6.4f `pc' "  p WCR-S " %6.4f `ps' "  G " `G'
        file write `fh' "`pop',`K'," %12.8f (`b') "," %8.6f (`pc') "," %8.6f (`ps') ",`G'" _n
    }
}
file close `fh'
log close
