********************************************************************************
* p18_twfe_promotor.do
* D56: continuous TWFE, promotor's original exposure (since 2000 and since 1990), balanced high-hazard panels
* Output: 5. output/tables/p18_twfe_promotor.csv
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1/v2_fable"
log using "2. log/p18_twfe_promotor.log", replace text
which reghdfe
tempname H
postfile `H' str4 set str6 versi str2 spek str8 koef double(b se) long(N n_kab) double(rerata_y sd_x) ///
    using "5. output/tables/p18_twfe_promotor.dta", replace
foreach s in B05 B08 B11 {
    use "4. cleandata/p18_twfe_promotor_`s'.dta", clear
    egen long pt = group(prov t)
    summarize y, meanonly
    local my = r(mean)
    foreach v in 2000 1990 {
        if "`v'" == "2000" {
            local G gempa_sd
            local B0 baru_sd
            local BF baru_F1_sd
            local B1 baru_L1_sd
            local B2 baru_L2_sd
            summarize sd_gempa, meanonly
            local sg = r(mean)
            summarize sd_baru, meanonly
            local sb = r(mean)
        }
        else {
            local G g90_sd
            local B0 b90_sd
            local BF b90_F1_sd
            local B1 b90_L1_sd
            local B2 b90_L2_sd
            summarize sd_g90, meanonly
            local sg = r(mean)
            summarize sd_b90, meanonly
            local sb = r(mean)
        }
        foreach spek in N P {
            local A uid t
            if "`spek'" == "P" local A uid pt
            reghdfe y `G', absorb(`A') vce(cluster kabn)
            post `H' ("`s'") ("`v'") ("`spek'") ("statis") (_b[`G']) (_se[`G']) (e(N)) (e(N_clust)) (`my') (`sg')
            reghdfe y `BF' `B0' `B1' `B2', absorb(`A') vce(cluster kabn)
            foreach k in F1 L0 L1 L2 {
                if "`k'" == "F1" local x `BF'
                if "`k'" == "L0" local x `B0'
                if "`k'" == "L1" local x `B1'
                if "`k'" == "L2" local x `B2'
                post `H' ("`s'") ("`v'") ("`spek'") ("`k'") (_b[`x']) (_se[`x']) (e(N)) (e(N_clust)) (`my') (`sb')
            }
        }
    }
}
postclose `H'
use "5. output/tables/p18_twfe_promotor.dta", clear
gen lo = b - invttail(n_kab - 1, 0.025) * se
gen hi = b + invttail(n_kab - 1, 0.025) * se
gen pct_dasar = 100 * b / rerata_y
format b se lo hi pct_dasar %8.3f
list set versi spek koef b se lo hi pct_dasar N n_kab, sepby(set versi spek) noobs
export delimited using "5. output/tables/p18_twfe_promotor.csv", replace
log close
