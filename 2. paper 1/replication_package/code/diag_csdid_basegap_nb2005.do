********************************************************************************
* diag_csdid_basegap_nb2005.do
* DIAGNOSTIC: does the CS event-study vector we feed to pretrends and honestdid
* use SHORT or LONG pre-treatment gaps?
*
* Why this matters. csdid's help (lines 203-206) states that by default the
* pre-treatment ATTs use T-1 as base and T as post, i.e. SHORT period-to-period
* gaps, and that the LONG version (option long2) is "the closest to standard
* event study effects". Both pretrends (Roth 2022) and honestdid
* (Rambachan & Roth 2023) assume an event-study vector of deviations from a
* single omitted reference period. Feeding short-gap coefficients to either
* package misstates the object they model.
*
* Corroborating hint: our current runs report a non-zero Tm1 (composite -0.0384),
* but in a standard event study normalised at g-1 the t-1 coefficient IS the
* reference and would be exactly zero.
*
* This file estimates the same specification twice, default vs long2, and prints
* both event studies side by side. Composite outcome only; that is enough to
* settle which convention is in force.
*
* Output: 2. log/diag_csdid_basegap_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close

if "$root" == "" {
    global root "/Users/billytulungen/PhD Project/2. paper 1"
}
cd "$root"
log using "2. log/diag_csdid_basegap_nb2005.log", replace text

di as text "============================================================"
di as text " csdid base-period diagnostic: default vs long2"
di as text " Date: $S_DATE $S_TIME"
di as text "============================================================"

global ctrl_base "L_any_hh_elec L_rd_asph L_internet L_police L_pusk_avail L_n_schl_prm L_dist_district_cap"

use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024
xtset village_code year_podes
tempfile panel
save `panel', replace

di as text ""
di as text "════════ (A) DEFAULT (short pre-treatment gaps) ════════"
set seed 42
csdid conflict_any $ctrl_base, ivar(village_code) time(wave_num) ///
    gvar(g_wave) method(dripw) notyet
csdid_estat event, window(-3 3)
matrix bA = r(bb)
matrix list bA

use `panel', clear
di as text ""
di as text "════════ (B) long2 (long gaps, standard event study) ════════"
set seed 42
csdid conflict_any $ctrl_base, ivar(village_code) time(wave_num) ///
    gvar(g_wave) method(dripw) notyet long2
csdid_estat event, window(-3 3)
matrix bB = r(bb)
matrix list bB

di as text ""
di as text "If the pre-treatment entries differ between (A) and (B), then the"
di as text "default is SHORT gaps and every pretrends/honestdid run built on the"
di as text "default vector used the wrong event-study object."

di as text ""
di as text "============================================================"
di as text " DONE: $S_DATE $S_TIME"
di as text "============================================================"
log close
