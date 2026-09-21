********************************************************************************
* 22_honestdid_gate_nb2005.do
* -> 5. output/tables/tab_honestdid_gate_nb2005.tex
*
* WHY (2026-09-21). Section 5.1 now rests on the definition-stable mass-brawl
* gate, and the paper states in its own words that the HonestDiD bounds, "not the
* pre-trend tests", are the binding constraint. HonestDiD had never been run on
* the gate. Claiming the gate is better identified on the strength of a passing
* pre-trend test, while leaving the paper's own stated binding constraint
* unmeasured on that outcome, is not a claim the paper is entitled to make.
*
* Mirrors 36_honestdid_preferred_nb2005.do exactly, changing only the outcome,
* so the two are comparable coefficient by coefficient.
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/22_honestdid_gate_nb2005.log", replace text
di as text "==== 22_honestdid_gate  $S_DATE $S_TIME ===="

use "4. cleandata/analysis_panel_nb2005.dta", clear
keep if in_sample == 1
capture confirm variable conflict_gate
if _rc {
    di as error "  conflict_gate not in analysis_panel_nb2005.dta"
    exit 111
}
gen wave_num = .
forvalues i = 1/7 {
    local yr : word `i' of 2005 2008 2011 2014 2018 2021 2024
    replace wave_num = `i' + 1 if year_podes == `yr'
}
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen str2 prov2 = substr(id_parent_2003,1,2)
egen prov = group(prov2)
gen byte always = (g_wave == 2)
gen rel = wave_num - g_wave if g_wave > 0
foreach k in 4 3 2 {
    gen byte lead`k' = (rel == -`k') if !mi(rel)
    replace lead`k' = 0 if mi(lead`k')
}
foreach k in 0 1 2 3 4 {
    gen byte lag`k' = (rel == `k') if !mi(rel)
    replace lag`k' = 0 if mi(lag`k')
}
gen byte leadfar = (rel <= -5) if !mi(rel)
replace leadfar = 0 if mi(leadfar)
gen byte lagfar  = (rel >= 5)  if !mi(rel)
replace lagfar  = 0 if mi(lagfar)

drop if always == 1
egen provwave = group(prov wave_num)
reghdfe conflict_gate leadfar lead4 lead3 lead2 lag0 lag1 lag2 lag3 lag4 lagfar, ///
    absorb(village_code provwave) vce(cluster village_code)

di as result _n "==== event-study vector, gate, preferred specification ===="
foreach v in leadfar lead4 lead3 lead2 lag0 lag1 lag2 lag3 lag4 lagfar {
    di as text "  RESULT gate `v' = " %9.5f _b[`v'] " (" %8.5f _se[`v'] ")"
}

di as result _n "==== YARDSTICK relative-magnitudes ===="
local p4 = _b[lead4]
local p3 = _b[lead3]
local p2 = _b[lead2]
local d1 = abs(`p3' - `p4')
local d2 = abs(`p2' - `p3')
local d3 = abs(0     - `p2')
local mx = max(`d1',`d2',`d3')
global YARD = `mx'
global LAG0 = _b[lag0]
global RATIO = `mx'/abs(_b[lag0])
di as text "  RESULT gate yardstick (max consecutive lead deviation) = " %7.5f `mx'
di as text "  RESULT gate lag0 = " %8.5f _b[lag0]
di as text "  RESULT gate yardstick/effect ratio = " %6.3f ${RATIO}

capture which honestdid
if _rc {
    di as error "  honestdid not installed"
    exit 111
}
di as result _n "==== (A) HonestDiD RM, target = first post period (lag0) ===="
capture noisily honestdid, pre(1/4) post(5/9) mvec(0(0.25)2)
if _rc di as error "  honestdid (A) failed rc=" _rc

di as result _n "==== (B) HonestDiD RM, target = aggregated ATT (uniform l_vec) ===="
matrix lvec = J(5, 1, 1/5)
capture noisily honestdid, pre(1/4) post(5/9) l_vec(lvec) mvec(0(0.25)2)
if _rc di as error "  honestdid (B) failed rc=" _rc

di as text _n "22_honestdid_gate_nb2005.do DONE $S_DATE $S_TIME"
log close
