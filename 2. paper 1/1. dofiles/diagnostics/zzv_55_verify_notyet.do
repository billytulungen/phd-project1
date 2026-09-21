********************************************************************************
* 55v_verify_notyet.do  -- adversarial verification of 55_composition_notyet_only
* Scratchpad only. Does not touch project outputs.
********************************************************************************
version 19
clear all
* [2026-09-21] crime module is fielded in ALL SEVEN waves; see
* 1. dofiles/auxiliary/crimewaves.do. Override the global to reproduce the
* retired five-wave sample.
if "$CRIMEWAVES" == "" global CRIMEWAVES 2005, 2008, 2011, 2014, 2018, 2021, 2024
set more off
capture log close
local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
local scratch "/private/tmp/claude-501/-Users-billytulungen/63fd8db8-ff9d-484e-b877-8a6c8b714897/scratchpad"
log using "2. log/zzv_55_verify_notyet.log", replace text
di "START $S_DATE $S_TIME"
set seed 42

capture which bacondecomp
di "bacondecomp rc = " _rc
capture which csdid
di "csdid rc = " _rc

* ---------- rebuild sample exactly as 55 ----------
import delimited "3. temp/mech_fresh_p2005.csv", clear stringcols(1)
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
capture confirm variable crime_theft
if _rc gen crime_theft = .
capture confirm variable crime_robbery
if _rc gen crime_robbery = .
capture confirm variable crime_assault
if _rc gen crime_assault = .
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
gen byte D_treat = (wave_num >= g_wave) & g_wave >= 2
merge 1:1 id_parent_2005 year_podes using `crime', keep(master match) nogenerate
keep if inlist(year_podes, $CRIMEWAVES)
rename conflict_any   y1
rename crime_theft    y2
rename crime_robbery  y3
rename crime_assault  y4
rename conflict_warga y5
capture drop prov4
capture drop prov_id
capture drop java
gen str4 prov4 = substr(id_parent_2005, 1, 2)
egen prov_id = group(prov4)
gen byte java = inlist(prov4, "31", "32", "33", "34", "35", "36")
keep id_parent_2005 village_code wave_num D_treat g_wave prov_id java y1 y2 y3 y4 y5
drop if missing(y1) | missing(y2) | missing(y3) | missing(y4) | missing(y5)
di "common sample N = " _N

* ============ T3: selection diagnostics on the common sample =================
di _n "==== T3a: village counts and baseline means by treatment class (wave 2005) ===="
gen byte tclass = .
replace tclass = 0 if g_wave == 0
replace tclass = 2 if g_wave == 2
replace tclass = 3 if g_wave >= 3
label define TC 0 "never" 2 "always2005" 3 "notyet(3-8)"
label values tclass TC
tab tclass if wave_num == 2
di "-- Java share by class (wave 2005 villages) --"
tabstat java if wave_num == 2, by(tclass) stat(mean n)
di "-- baseline 2005 means: y1 communal, y2 theft, y5 warga --"
tabstat y1 y2 y5 if wave_num == 2, by(tclass) stat(mean) format(%9.4f)

* ============ not-yet-only sample ============================================
drop if g_wave == 0
drop if g_wave == 2
di "not-yet-only N = " _N

gen t5 = .
replace t5 = 1 if wave_num == 2
replace t5 = 2 if wave_num == 3
replace t5 = 3 if wave_num == 6
replace t5 = 4 if wave_num == 7
replace t5 = 5 if wave_num == 8
gen gg = .
replace gg = 2 if g_wave == 3
replace gg = 3 if inlist(g_wave, 4, 5, 6)
replace gg = 4 if g_wave == 7
replace gg = 5 if g_wave == 8
gen byte D2 = (t5 >= gg)
assert D2 == D_treat
tab g_wave gg

di _n "==== T3b: cohort sizes (one row per village) ===="
preserve
bysort village_code (t5): keep if _n == 1
tab g_wave
tab gg
di "-- Java share within not-yet-only --"
tabstat java, stat(mean n)
restore

di _n "==== treated share by wave (t5): wave 5 should be 100 percent ===="
tab t5 D_treat, row

bysort village_code: gen nw = _N
gen yd21 = y2 - y1
gen yd25 = y2 - y5

* ============ T-TWFE: replicate B1 per outcome + differenced outcome =========
di _n "==== TWFE replication (per-outcome = stacked B1 point estimates) ===="
reghdfe y1 D_treat, absorb(village_code t5) vce(cluster village_code)
reghdfe y2 D_treat, absorb(village_code t5) vce(cluster village_code)
reghdfe y5 D_treat, absorb(village_code t5) vce(cluster village_code)
di _n "==== TWFE on differenced outcomes = the contrast itself ===="
reghdfe yd21 D_treat, absorb(village_code t5) vce(cluster village_code)
reghdfe yd25 D_treat, absorb(village_code t5) vce(cluster village_code)

di _n "==== TWFE contrast excluding all-treated wave t5==5 ===="
reghdfe yd21 D_treat if t5 < 5, absorb(village_code t5) vce(cluster village_code)
reghdfe yd25 D_treat if t5 < 5, absorb(village_code t5) vce(cluster village_code)

* ============ T4: B2 province x wave, contrast with CI =======================
di _n "==== B2 contrast (village + prov x wave FE) with CI ===="
egen pw = group(prov_id t5)
reghdfe yd21 D_treat, absorb(village_code pw) vce(cluster village_code)
reghdfe yd25 D_treat, absorb(village_code pw) vce(cluster village_code)

di _n "==== 55b absorption replication ===="
quietly summarize D_treat
local v0 = r(Var)
quietly reghdfe D_treat, absorb(village_code t5) residuals(rr1)
quietly summarize rr1
local v1 = r(Var)
quietly reghdfe D_treat, absorb(village_code pw) residuals(rr2)
quietly summarize rr2
local v2 = r(Var)
di "raw var D_treat: " %8.6f `v0'
di "resid village+wave: " %8.6f `v1' " (" %5.1f 100*`v1'/`v0' " pct)"
di "resid village+provwave: " %8.6f `v2' " (" %5.1f 100*`v2'/`v0' " pct)"
di "provwave absorbs additional " %5.1f 100*(1-`v2'/`v1') " pct"
bysort pw: egen pwm = mean(D_treat)
gen byte mixed = (pwm > 0 & pwm < 1)
count if mixed == 0
di "obs in no-variation cells: " r(N) " of " _N
preserve
keep if mixed == 1
bysort village_code (t5): keep if _n == 1
di "villages appearing in at least one mixed prov-wave cell:"
count
restore

* ============ balanced panel for bacon + csdid ===============================
di _n "==== balanced subset ===="
tab nw
keep if nw == 5
quietly levelsof village_code
di "balanced villages = " r(r) "   N = " _N
xtset village_code t5

di _n "==== TWFE on balanced subset (comparability) ===="
reghdfe yd21 D_treat, absorb(village_code t5) vce(cluster village_code)
reghdfe yd25 D_treat, absorb(village_code t5) vce(cluster village_code)
reghdfe y2 D_treat, absorb(village_code t5) vce(cluster village_code)

* ============ T1: Goodman-Bacon decomposition ================================
capture which bacondecomp
if _rc == 0 {
    di _n "==== BACON: contrast yd21 (theft minus communal) ===="
    bacondecomp yd21 D_treat, ddetail
    di _n "==== BACON: contrast yd25 (theft minus warga) ===="
    bacondecomp yd25 D_treat, ddetail
    di _n "==== BACON: theft level y2 ===="
    bacondecomp y2 D_treat, ddetail
    di _n "==== BACON: communal level y1 ===="
    bacondecomp y1 D_treat, ddetail
}
else {
    di "bacondecomp NOT INSTALLED - manual decomposition required"
}

* ============ T2: Callaway-Sant'Anna, not-yet controls =======================
di _n "==== CSDID yd21 (contrast theft-communal), notyet ===="
csdid yd21, ivar(village_code) time(t5) gvar(gg) method(dripw) notyet
csdid_estat simple
csdid_estat group
csdid_estat event
csdid_estat pretrend

di _n "==== CSDID yd25 (contrast theft-warga), notyet ===="
csdid yd25, ivar(village_code) time(t5) gvar(gg) method(dripw) notyet
csdid_estat simple
csdid_estat group
csdid_estat pretrend

di _n "==== CSDID levels: theft y2 ===="
csdid y2, ivar(village_code) time(t5) gvar(gg) method(dripw) notyet
csdid_estat simple
csdid_estat group
csdid_estat pretrend

di _n "==== CSDID levels: communal y1 ===="
csdid y1, ivar(village_code) time(t5) gvar(gg) method(dripw) notyet
csdid_estat simple
csdid_estat pretrend

di _n "==== CSDID levels: warga y5 ===="
csdid y5, ivar(village_code) time(t5) gvar(gg) method(dripw) notyet
csdid_estat simple
csdid_estat pretrend

di "DONE $S_DATE $S_TIME"
log close
