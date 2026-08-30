version 19
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/44c_footprint_detail.log", replace text
di "44c START $S_DATE $S_TIME"

use "3. temp/stacked_event_specific_lowthr.dta", clear
rename evid event_id
merge 1:1 event_id using "3. temp/event_footprint_nb2005.dta", keep(match) nogenerate
gen double prec  = 1/(se_event^2)
gen double lfoot = ln(footprint)
gen double tstat = b_event/se_event
gen byte major   = n_treat_event >= 150

di _n "==== A. gradien jejak DI DALAM 19 gempa paper ===="
regress b_event lfoot [aw=prec] if n_treat_event>=20, robust
regress b_event lfoot if n_treat_event>=20, robust

di _n "==== B. kontras major/minor di dalam 19 gempa ===="
foreach g in 1 0 {
    quietly summarize b_event if n_treat_event>=20 & major==`g'
    di as text "  major==`g': n=" r(N) "  mean=" %8.4f r(mean) "  min=" %8.4f r(min)
}

di _n "==== C. enam gempa besar, satu per satu ===="
gsort -footprint
list event_id event_date footprint n_treat_event b_event se_event tstat if major, noobs

di _n "==== D. apakah kontras bertahan tanpa gempa terkuat? ===="
quietly summarize b_event if major
local worst = r(min)
quietly summarize b_event if major & b_event > `worst'
di as text "  lima besar sisanya: n=" r(N) "  mean=" %8.4f r(mean)

di _n "==== E. gradien setelah membuang enam gempa besar ===="
quietly regress b_event lfoot [aw=prec] if !major, robust
di as text "  slope=" %8.4f _b[lfoot] " (" %6.4f _se[lfoot] ")  n=" e(N)

di _n "44c DONE $S_DATE $S_TIME"
log close
