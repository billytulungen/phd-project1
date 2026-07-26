********************************************************************************
* diag_g3_missing_nb2005.do
* Why does the g_wave=3 cohort (first exposure at wave 3 = PODES 2008) never
* appear as an ATT(g,t) block in csdid's printed output, even though tab g_wave
* shows 4,578 observations with g_wave==3? Checks: (a) how many DISTINCT
* villages have g_wave==3, (b) whether they are observed at wave_num==2 (their
* only possible base period, since wave_num==2 is the first wave in the panel
* and the g_wave==2 cohort is dropped as always-treated), (c) what csdid itself
* reports as the estimated group list via e(glist)/e(gvalues) after estimation.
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
log using "2. log/diag_g3_missing_nb2005.log", replace text

global ctrl_base "L_any_hh_elec L_rd_asph L_internet L_police L_pusk_avail L_n_schl_prm L_dist_district_cap"

use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
xtset village_code year_podes
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024

di as text "Distinct villages with g_wave==3:"
preserve
keep if g_wave==3
contract village_code
di as text "  N distinct villages g_wave==3: " _N
restore

di as text ""
di as text "wave_num coverage for g_wave==3 villages (should show wave_num==2 present as base):"
tab wave_num if g_wave==3

di as text ""
di as text "Are there non-missing $ctrl_base values at wave_num==2 for g_wave==3 villages?"
foreach v of global ctrl_base {
    count if g_wave==3 & wave_num==2 & missing(`v')
    di as text "  missing `v' at wave2 for g3 villages: " r(N) " of " _N
}
count if g_wave==3 & wave_num==2
di as text "  N obs g3 at wave_num==2: " r(N)

di as text ""
di as text "Run csdid and inspect e(glist)/stored group results directly:"
set seed 42
csdid conflict_any $ctrl_base, ivar(village_code) time(wave_num) gvar(g_wave) ///
    method(dripw) notyet long2
di as text "e(glist): " e(glist)
ereturn list

log close
