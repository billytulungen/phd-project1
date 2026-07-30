********************************************************************************
* diag_block0_anchors.do
* Do the paper's PANEL-DEPENDENT anchors still hold after the data-layer rebuild?
* Only specs that do NOT use $ctrl_base can be tested now (ctrl_base is broken
* until Phase 3). Those are exactly the paper's most-repeated anchors:
*   -0.0111  absorbing D_treat, no controls  (main.tex 1404,1498,1542,2713,2744,2966)
*   296,093  total in-sample observations    (main.tex 637)
*   42,299   in-sample villages              (main.tex 1769, 2430, 2706)
* Spec replicated from 14_spatial_randomization_nb2005.do:59-64 (the file that
* defines the -0.0111 the placebo passage compares against).
* Output: 2. log/diag_block0_anchors.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/diag_block0_anchors.log", replace text

di as text "==== paper anchors vs rebuilt panel — $S_DATE $S_TIME ===="

use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
count
di as text "  in_sample obs = " r(N) "        PAPER (L637) claims 296,093"
quietly levelsof village_code, local(vc)
di as text "  in_sample villages = " `: word count `vc'' "   PAPER (L1769/2430/2706) claims 42,299"

gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024

merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
rename g_wave real_g

* EXACT spec of 14_spatial_randomization_nb2005.do:61-62 (the -0.0111 anchor)
gen byte D_treat = (wave_num >= real_g) & !missing(real_g) & real_g >= 2
reghdfe conflict_any D_treat, absorb(village_code wave_num) vce(cluster village_code)
di as text ""
di as text "  ===================================================================="
di as text "  ANCHOR: absorbing D_treat, no controls"
di as text "    NEW  = " %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  N=" e(N)
di as text "    PAPER = -0.0111 (appears 6x: L1404,1498,1542,2713,2744,2966)"
di as text "    placebo run this morning had -0.011143, SE 0.002570, N=296,093"
di as text "  ===================================================================="

* warga, same spec (paper's co-primary outcome)
reghdfe conflict_warga D_treat, absorb(village_code wave_num) vce(cluster village_code)
di as text "  warga, no controls = " %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  N=" e(N)

di as text _newline "==== diag_block0_anchors.do DONE $S_DATE $S_TIME ===="
log close
