********************************************************************************
* 52_reversion_matched_composition_nb2005.do
* PRICE THE REVERTING BRANCH for the differenced outcome (theft - communal).
*
* PROBLEM. Theft's CS Pre_avg is -0.043 (p=0.04). If that deviation is a
* transitory dip that REVERTS at exposure, reversion mechanically supplies part
* of the measured +0.073 gap. The paper subtracts the AVERAGE per-wave short
* difference, but reversion returns the CUMULATED displacement at the last
* recorded pre-wave, which can be larger. The lead structure cannot price a dip
* at the reference wave (39_diffoutcome_eventstudy: near leads null, rejection
* driven by the rel=-6 endpoint bin).
*
* DESIGN. Cohort-stacked EXACT MATCHING on the full recorded pre-exposure joint
* outcome path, extending the logic of 22_local_matched to the common-sample
* differenced outcome. For each cohort g, treated villages are compared only to
* clean controls (never-treated, or treated after g with own-post waves dropped)
* with the IDENTICAL recorded (theft, communal) sequence over every crime wave
* before g. Reversion operating through the recorded history is then equal by
* construction between treated and control. Identifying assumption traded:
* parallel trends in the difference is REPLACED by unconfoundedness conditional
* on cohort and the recorded outcome history (selection-on-history). The
* unmatched DiD on the identical support is reported alongside as the other
* endpoint of a Ding-Li-style bracket.
*
* PARTS.
*   1  Matched ATT on d_tc = theft - communal (cells: joint theft+communal path)
*      + unmatched benchmark on the same support and on the full stacked sample.
*   2  Components (theft alone, communal alone) and d_tw = theft - warga on
*      cells built from the (theft, warga) path.
*   3  Recorded cumulated pre displacement at the last recorded pre-wave
*      (anchored at earlier recorded pre-waves; stacks with >=2 pre-waves) and
*      the corrected full-reversion bound tau_DiD + displacement.
*   4  Per-cohort matched estimates (the contrast is carried by g=3,4,7).
*
* This test CANNOT price a deviation arising AFTER a village's last recorded
* pre-wave (the 2011/2014 crime-module gap; the up-to-3-year window between the
* last pre-wave and the quake) and reverting after exposure. Reported as is.
*
* Input:  4. cleandata/podes_mmi_p2005_b2005.dta, 3. temp/mech_fresh_p2005.csv,
*         3. temp/firstexp_windowed_p2005.dta
* Output: 2. log/52_reversion_matched_composition_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
* [2026-09-21] crime module is fielded in ALL SEVEN waves; see
* 1. dofiles/auxiliary/crimewaves.do. Override the global to reproduce the
* retired five-wave sample.
if "$CRIMEWAVES" == "" global CRIMEWAVES 2005, 2008, 2011, 2014, 2018, 2021, 2024
set more off
capture log close
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/52_reversion_matched_composition_nb2005.log", replace text

di as text "==== Reverting-branch price: path-matched composition — $S_DATE $S_TIME ===="

* ---------- crime outcomes (identical to 15_common_sample) ----------
import delimited "3. temp/mech_fresh_p2005.csv", clear stringcols(1)
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
foreach v in crime_theft crime_robbery crime_assault {
    capture confirm variable `v'
    if _rc gen `v' = .
}
keep id_parent_2005 year_podes crime_theft crime_robbery crime_assault
tempfile crime
save `crime'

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
merge m:1 id_parent_2005 using "3. temp/firstexp_windowed_p2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
merge 1:1 id_parent_2005 year_podes using `crime', keep(master match) nogenerate

* common sample exactly as in 15_common_sample_mechanism
keep if inlist(year_podes, $CRIMEWAVES)
rename conflict_any   y1
rename crime_theft    y2
rename crime_robbery  y3
rename crime_assault  y4
rename conflict_warga y5
drop if missing(y1) | missing(y2) | missing(y3) | missing(y4) | missing(y5)
drop if g_wave == 2                       // always-treated: no recorded pre-path
keep id_parent_2005 village_code wave_num g_wave y1 y2 y5
gen d_tc = y2 - y1
gen d_tw = y2 - y5

* ---------- village-level wide pre-paths ----------
preserve
    keep village_code wave_num y1 y2 y5
    rename (y1 y2 y5) (y1w y2w y5w)
    reshape wide y1w y2w y5w, i(village_code) j(wave_num)
    tempfile paths
    save `paths'
restore
merge m:1 village_code using `paths', nogenerate

* recorded crime waves strictly before cohort g (wave_num scale: 2 3 6 7 8)
local prewaves3 "2"
local prewaves4 "2 3"
local prewaves5 "2 3"
local prewaves6 "2 3"
local prewaves7 "2 3 6"
local prewaves8 "2 3 6 7"
local lastpre3 = 2
local lastpre4 = 3
local lastpre5 = 3
local lastpre6 = 3
local lastpre7 = 6
local lastpre8 = 7

* ---------- build cohort stacks ----------
tempfile base stacked
save `base'
local nstacks = 0
forvalues g = 3/8 {
    use `base', clear
    keep if g_wave == `g' | g_wave == 0 | g_wave > `g'
    * clean controls: later-treated villages contribute only their own pre-waves
    drop if g_wave > `g' & wave_num >= g_wave
    gen byte treat_s = (g_wave == `g')
    quietly count if treat_s == 1
    if r(N) == 0 continue

    * complete recorded pre-path required, on each matching basis
    gen byte okA = 1                       // basis A: (theft, communal) path
    gen byte okB = 1                       // basis B: (theft, warga)    path
    gen str20 pathA = ""
    gen str20 pathB = ""
    foreach w of local prewaves`g' {
        replace okA = 0 if missing(y2w`w') | missing(y1w`w')
        replace okB = 0 if missing(y2w`w') | missing(y5w`w')
        replace pathA = pathA + string(y2w`w') + string(y1w`w')
        replace pathB = pathB + string(y2w`w') + string(y5w`w')
    }

    * common support: cell must contain >=1 treated and >=1 control village
    egen byte hasT_A = max(treat_s * okA), by(pathA)
    egen byte hasC_A = max((1 - treat_s) * okA), by(pathA)
    gen  byte supA   = okA & hasT_A & hasC_A
    egen byte hasT_B = max(treat_s * okB), by(pathB)
    egen byte hasC_B = max((1 - treat_s) * okB), by(pathB)
    gen  byte supB   = okB & hasT_B & hasC_B
    drop hasT_A hasC_A hasT_B hasC_B

    quietly levelsof village_code if treat_s == 1 & okA
    local nT_ok = r(r)
    quietly levelsof village_code if treat_s == 1 & supA
    local nT_sup = r(r)
    di as text "  stack g=`g': treated villages with complete path = `nT_ok'," ///
        " on common support = `nT_sup'"

    gen int  stack     = `g'
    gen byte D_s       = treat_s * (wave_num >= `g')
    gen byte prewin    = (wave_num < `g')
    gen byte lastpre_s = treat_s * (wave_num == `lastpre`g'')

    if `nstacks' == 0 save `stacked', replace
    else {
        append using `stacked'
        save `stacked', replace
    }
    local ++nstacks
}

use `stacked', clear
egen vs_id = group(stack village_code)          // village-in-stack FE
egen swFE  = group(stack wave_num)              // stack x wave FE (unmatched)
egen cwA   = group(stack pathA wave_num) if supA   // cell x wave FE, basis A
egen cwB   = group(stack pathB wave_num) if supB   // cell x wave FE, basis B

* ==============================================================
* PART 1: headline — theft minus communal, matched vs unmatched
* ==============================================================
di as text _newline "==== PART 1: d_tc = theft - communal ===="

reghdfe d_tc D_s if supA, absorb(vs_id cwA) vce(cluster village_code)
di as text "  RESULT dtc_MATCHED: b=" %8.4f _b[D_s] "  se=" %7.4f _se[D_s] ///
    "  p=" %6.4f 2*ttail(e(df_r), abs(_b[D_s]/_se[D_s])) "  N=" e(N)
scalar tau_match = _b[D_s]
scalar se_match  = _se[D_s]

reghdfe d_tc D_s if supA, absorb(vs_id swFE) vce(cluster village_code)
di as text "  RESULT dtc_DID_same_support: b=" %8.4f _b[D_s] "  se=" %7.4f _se[D_s] ///
    "  p=" %6.4f 2*ttail(e(df_r), abs(_b[D_s]/_se[D_s])) "  N=" e(N)
scalar tau_did = _b[D_s]

reghdfe d_tc D_s, absorb(vs_id swFE) vce(cluster village_code)
di as text "  RESULT dtc_DID_full_stack (continuity with +0.073): b=" %8.4f _b[D_s] ///
    "  se=" %7.4f _se[D_s] "  N=" e(N)

di as text "  BRACKET (Ding-Li, heuristic): [" %8.4f tau_match ", " %8.4f tau_did "]"

* ==============================================================
* PART 2: components and the warga-anchored difference
* ==============================================================
di as text _newline "==== PART 2: components (basis-A cells) and d_tw (basis-B cells) ===="
foreach y in y2 y1 y5 {
    reghdfe `y' D_s if supA, absorb(vs_id cwA) vce(cluster village_code)
    di as text "  RESULT `y'_MATCHED_A: b=" %8.4f _b[D_s] "  se=" %7.4f _se[D_s] ///
        "  p=" %6.4f 2*ttail(e(df_r), abs(_b[D_s]/_se[D_s]))
}
reghdfe d_tw D_s if supB, absorb(vs_id cwB) vce(cluster village_code)
di as text "  RESULT dtw_MATCHED: b=" %8.4f _b[D_s] "  se=" %7.4f _se[D_s] ///
    "  p=" %6.4f 2*ttail(e(df_r), abs(_b[D_s]/_se[D_s]))
reghdfe d_tw D_s if supB, absorb(vs_id swFE) vce(cluster village_code)
di as text "  RESULT dtw_DID_same_support: b=" %8.4f _b[D_s] "  se=" %7.4f _se[D_s]

* ==============================================================
* PART 3: recorded cumulated pre displacement + corrected bound
* (stacks with >=2 recorded pre-waves; anchor = earlier pre-waves;
*  g=3 cannot contribute — its only pre-wave is the reference)
* ==============================================================
di as text _newline "==== PART 3: displacement at last recorded pre-wave (unmatched) ===="
reghdfe d_tc lastpre_s if prewin & stack >= 4, absorb(vs_id swFE) vce(cluster village_code)
di as text "  RESULT predisp_dtc: b=" %8.4f _b[lastpre_s] "  se=" %7.4f _se[lastpre_s]
scalar predisp = _b[lastpre_s]
reghdfe y2 lastpre_s if prewin & stack >= 4, absorb(vs_id swFE) vce(cluster village_code)
di as text "  RESULT predisp_theft: b=" %8.4f _b[lastpre_s] "  se=" %7.4f _se[lastpre_s]
di as text "  HEURISTIC full-reversion bound on the gap: tau_DiD + predisp = " ///
    %8.4f (tau_did + predisp) "  (valid only under full reversion of the" ///
    " RECORDED displacement; excludes g=3)"

* ==============================================================
* PART 4: per-cohort matched estimates
* ==============================================================
di as text _newline "==== PART 4: matched d_tc by cohort ===="
forvalues g = 3/8 {
    capture noisily reghdfe d_tc D_s if supA & stack == `g', ///
        absorb(vs_id cwA) vce(cluster village_code)
    if !_rc di as text "  RESULT dtc_MATCHED_g`g': b=" %8.4f _b[D_s] ///
        "  se=" %7.4f _se[D_s] "  N=" e(N)
}

di as text _newline "52_reversion_matched_composition_nb2005.do DONE $S_DATE $S_TIME"
log close
