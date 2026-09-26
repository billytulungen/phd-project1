********************************************************************************
* 110b_markov_summary_nb2005.do   (baru, 2026-09-26)
* Ringkasan simulasi Markov (110): rata-rata, SD, kuantil 2,5 dan 97,5 per
* varian (a: probabilitas bersama; b: per kelompok), dan pangsa undian yang
* lebih negatif dari estimasi gempa sungguhan (dari 3. temp/placebo1000_real.dta).
* Output: 3. temp/markov_draws.dta, 2. log/110b_markov_summary_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/110b_markov_summary_nb2005.log", replace text

use "3. temp/placebo1000_real.dta", clear
local rg = real_gate[1]
local ra = real_any[1]
clear
forvalues k = 1/4 {
    append using "3. temp/markov_chunk_`k'.dta"
}
save "3. temp/markov_draws.dta", replace
foreach v in a b {
    foreach y in b_gate b_any {
        local real = cond("`y'" == "b_gate", `rg', `ra')
        quietly summarize `y' if variant == "`v'"
        local m = r(mean)
        local sd = r(sd)
        local n = r(N)
        _pctile `y' if variant == "`v'", percentiles(2.5 97.5)
        local q1 = r(r1)
        local q2 = r(r2)
        quietly count if variant == "`v'" & `y' <= `real'
        local pr = r(N) / `n'
        di as text "  RESULT markov `v' `y': mean " %8.4f `m' "  sd " %6.4f `sd' "  q2.5 " %8.4f `q1' "  q97.5 " %8.4f `q2' "  share<=real " %5.3f `pr' "  N " `n'
    }
}
log close
