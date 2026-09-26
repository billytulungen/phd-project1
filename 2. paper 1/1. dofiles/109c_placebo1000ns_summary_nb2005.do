********************************************************************************
* 109c_placebo1000ns_summary_nb2005.do   (baru, 2026-09-26)
* Menggabungkan 10 blok plasebo tanpa strata provinsi dari 109b, menghitung rata-rata, SD, kuantil
* 2,5 dan 97,5, persentil estimasi gempa sungguhan dalam sebaran plasebo, dan
* menggambar sebarannya.
* Output: 3. temp/placebo1000_draws.dta
*         2. log/109c_placebo1000ns_summary_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/109c_placebo1000ns_summary_nb2005.log", replace text

use "3. temp/placebo1000ns_real.dta", clear
local rg = real_gate[1]
local ra = real_any[1]

clear
forvalues k = 1/10 {
    append using "3. temp/placebo1000ns_chunk_`k'.dta"
}
di as text "  RESULT undian = " _N
save "3. temp/placebo1000ns_draws.dta", replace

foreach v in b_gate b_any {
    local real = cond("`v'" == "b_gate", `rg', `ra')
    quietly summarize `v'
    local m = r(mean)
    local sd = r(sd)
    _pctile `v', percentiles(2.5 5 95 97.5)
    local q1 = r(r1)
    local q2 = r(r2)
    local q3 = r(r3)
    local q4 = r(r4)
    quietly count if `v' <= `real'
    local pr = r(N) / _N
    quietly count if `v' < 0
    local neg = r(N)
    di as text "  RESULT p1000 `v': mean " %8.4f `m' "  sd " %6.4f `sd' "  q2.5 " %8.4f `q1' "  q5 " %8.4f `q2' "  q95 " %8.4f `q3' "  q97.5 " %8.4f `q4'
    di as text "  RESULT p1000 `v': real " %8.4f `real' "  share of draws <= real " %5.3f `pr' "  negative " `neg' "/" _N
}
quietly summarize n_fake
di as text "  RESULT p1000 n_fake mean = " %8.1f r(mean) "  min " r(min) "  max " r(max)

log close
