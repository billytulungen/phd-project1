********************************************************************************
* 17_local_intensity_nb2005.do
* CONTINUOUS-INTENSITY local design. Within each earthquake's footprint (treated
* MMI>=VI + felt MMI[4,6)), regress the outcome on (continuous mean MMI) x post,
* with event x village and event x wave FE. This uses the full shaking gradient
* rather than the binary threshold, buying power for the rare, definition-
* consistent warga outcome (referee: a harmonized outcome must carry the result).
* Reports composite AND warga, three clusterings, an intensity event study, and a
* last-pre-wave-baseline robustness. Effect scaled to a 2-MMI-point contrast
* (roughly the felt-to-damaging gap) for comparability with the binary estimate.
* Input:  4. cleandata/podes_mmi_p2005_b2005.dta, 3. temp/local_control_stacks.csv
* Output: 2. log/17_local_intensity_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/17_local_intensity_nb2005.log", replace text

di as text "==== Continuous-intensity local design — $S_DATE $S_TIME ===="

import delimited "3. temp/local_control_stacks.csv", clear stringcols(1 3)
replace id_parent_2003 = string(real(id_parent_2003), "%010.0f") if !mi(real(id_parent_2003))
keep event_id e_onset id_parent_2003 mmi
tempfile mem
save `mem'

use "4. cleandata/podes_mmi_p2005_b2005.dta", clear
keep if in_sample == 1
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024
rename id_parent_2005 id_parent_2003
keep id_parent_2003 village_code wave_num conflict_any conflict_warga
tempfile panel
save `panel'

use `mem', clear
joinby id_parent_2003 using `panel'
gen rel = wave_num - e_onset
keep if inrange(rel, -2, 2)
gen byte post = (wave_num >= e_onset)
gen mmipost = mmi * post
egen stack_id = group(event_id)
egen sv = group(stack_id village_code)
egen sw = group(stack_id wave_num)
gen str4 kabu = substr(id_parent_2003, 1, 4)
egen kab_id = group(kabu)
summ mmi, detail
di as text "  MMI range in footprint: min=" %4.1f r(min) " p50=" %4.1f r(p50) " max=" %4.1f r(max)

foreach y in conflict_any conflict_warga {
    di as text ""
    di as text "==== OUTCOME: `y' (per-MMI-point, then scaled to 2 points) ===="
    foreach cl in village_code stack_id kab_id {
        quietly reghdfe `y' mmipost, absorb(sv sw) vce(cluster `cl')
        local b2 = 2*_b[mmipost]
        local p = 2*ttail(e(df_r), abs(_b[mmipost]/_se[mmipost]))
        di as text "  `y' [`cl']: per-MMI=" %8.4f _b[mmipost] " (SE " %6.4f _se[mmipost] ")  x2pts=" %8.4f `b2' "  p=" %6.4f `p' "  N=" e(N)
    }
    * intensity event study (base rel=-1)
    capture drop im_*
    gen im_m2 = mmi*(rel==-2)
    gen im_p0 = mmi*(rel==0)
    gen im_p1 = mmi*(rel==1)
    gen im_p2 = mmi*(rel==2)
    quietly reghdfe `y' im_m2 im_p0 im_p1 im_p2, absorb(sv sw) vce(cluster village_code)
    di as text "  `y' event-study: pre-lead im_m2=" %8.4f _b[im_m2] " (p=" %5.3f 2*ttail(e(df_r),abs(_b[im_m2]/_se[im_m2])) ")  p0=" %7.4f _b[im_p0]
    * last-pre baseline only
    quietly reghdfe `y' mmipost if rel != -2, absorb(sv sw) vce(cluster village_code)
    di as text "  `y' lastpre: per-MMI=" %8.4f _b[mmipost] " x2pts=" %8.4f 2*_b[mmipost] " p=" %6.4f 2*ttail(e(df_r),abs(_b[mmipost]/_se[mmipost]))
    drop im_*
}
di as text "17_local_intensity_nb2005.do DONE $S_DATE $S_TIME"
log close
