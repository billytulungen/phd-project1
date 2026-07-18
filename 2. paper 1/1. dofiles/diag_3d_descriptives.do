********************************************************************************
* diag_3d_descriptives.do
* Authoritative descriptive stats for the 3d paper-number sweep, computed on the
* rebuilt panel. The paper cites: in_sample obs, in-sample villages, the count and
* share of villages EVER reporting conflict, and the baseline conflict rate.
* Output: 2. log/diag_3d_descriptives.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/diag_3d_descriptives.log", replace text

di as text "==== 3d descriptives on rebuilt panel — $S_DATE $S_TIME ===="

use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
count
di as text "  in_sample obs = " r(N) "   (paper: 296,093 -> expect 296,079)"
quietly levelsof village_code, local(vc)
di as text "  in_sample villages = " `: word count `vc'' "   (paper: 42,299)"

* ever-conflict villages (conflict_any ever == 1 within village)
bysort village_code: egen _ever = max(conflict_any)
preserve
    bysort village_code: keep if _n == 1
    count
    local nvill = r(N)
    count if _ever == 1
    local never = r(N)
    di as text "  villages ever reporting conflict_any = " `never' " / " `nvill' ///
               "  (" %4.1f 100*`never'/`nvill' " percent)   (paper: 5,923 / 14 percent)"
restore

* baseline conflict rate (mean conflict_any over in-sample village-waves)
quietly summarize conflict_any
di as text "  baseline conflict_any rate = " %6.4f r(mean) "  (paper baseline ~0.0255)"
quietly summarize conflict_warga
di as text "  baseline conflict_warga rate = " %6.4f r(mean)

* pre-treatment rate among ever-treated (the 4.8% the master header cites)
capture confirm variable g_wave
di as text _newline "==== diag_3d_descriptives.do DONE $S_DATE $S_TIME ===="
log close
