********************************************************************************
* zz_audit66_verify.do  (AUDIT ONLY - not part of pipeline)
* Adversarial verification of 66_local_composition_nb2005.do:
*  0. exact rebuild + key/merge diagnostics + identifying-variation map
*  A. reproduce stacked divergence; confirm stack_id survives reshape;
*     wild cluster bootstrap; tests vs 0.0949 / 0.0610; MDE; crossover check
*  B. 2x2 decomposition of the gap vs shock-level +0.0949:
*     {never-treated vs felt[4,6) controls} x {full crime horizon vs [-2,+2]}
*  C. felt-control own theft response vs never-treated (contamination check)
* Output: 2. log/zz_audit66_verify.log
********************************************************************************
version 19
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/zz_audit66_verify.log", replace text
di "zz_audit66_verify START $S_DATE $S_TIME"

*=== membership ================================================================
import delimited "3. temp/local_control_stacks.csv", clear stringcols(1 3)
replace id_parent_2003 = string(real(id_parent_2003), "%010.0f") if !mi(real(id_parent_2003))
duplicates report event_id id_parent_2003
keep event_id e_onset id_parent_2003 treated own_onset
tempfile mem
save `mem'

*=== panel =====================================================================
use "4. cleandata/podes_mmi_p2005_b2005.dta", clear
keep if in_sample == 1
gen wave_num = .
forvalues k = 1/7 {
    local yr : word `k' of 2005 2008 2011 2014 2018 2021 2024
    replace wave_num = `k' + 1 if year_podes == `yr'
}
rename id_parent_2005 id_parent_2003
keep id_parent_2003 village_code wave_num year_podes conflict_warga conflict_any
isid id_parent_2003 year_podes
tempfile panel
save `panel'

*=== crime =====================================================================
import delimited "3. temp/mech_fresh_p2005.csv", clear stringcols(1)
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
rename id_parent_2005 id_parent_2003
keep id_parent_2003 year_podes crime_theft
isid id_parent_2003 year_podes
tempfile crime
save `crime'

*=== never-treated flag (25's definition) =====================================
import delimited "3. temp/event_assignment_nb2005.csv", clear stringcols(1)
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
rename id_parent_2005 id_parent_2003
keep id_parent_2003 first_event_id
duplicates drop
isid id_parent_2003
tempfile assign
save `assign'

use `panel', clear
merge 1:1 id_parent_2003 year_podes using `crime', keep(master match) nogen
merge m:1 id_parent_2003 using `assign', keep(master match) nogen
gen byte nevertreated = missing(first_event_id) | first_event_id == ""
tempfile base
save `base'

keep if !mi(conflict_warga) & !mi(crime_theft)
qui levelsof wave_num
di "AUDIT crime-wave common sample waves present: `r(levels)'"
tempfile basec
save `basec'

*=== STEP 0: exact rebuild of 66 ==============================================
use `base', clear
joinby id_parent_2003 using `mem'
gen rel = wave_num - e_onset
keep if inrange(rel, -2, 2)
gen byte post = (wave_num >= e_onset)
gen byte D = treated * post
egen stack_id = group(event_id)
egen sv = group(stack_id village_code)
egen sw = group(stack_id wave_num)
gen byte miss_th = missing(crime_theft)
di "AUDIT differential crime-missingness by treated (window sample):"
tab treated miss_th, row
keep if !mi(conflict_warga) & !mi(crime_theft)
count
di "AUDIT rebuilt N (expect 88007) = " r(N)
qui su D
di "AUDIT D share (expect .045) = " %6.4f r(mean)

bysort stack_id: egen tpre  = total(treated==1 & post==0)
bysort stack_id: egen tpost = total(treated==1 & post==1)
egen stag = tag(stack_id)
count if stag
di "AUDIT stacks total = " r(N)
count if stag & tpre>0 & tpost>0
di "AUDIT stacks with treated pre AND post cells (identifying) = " r(N)
di "AUDIT onset waves of NON-identifying stacks:"
tab e_onset if stag & !(tpre>0 & tpost>0)
count if treated==1 & !(tpre>0 & tpost>0)
di "AUDIT treated village-waves inside non-identifying stacks = " r(N)
di "AUDIT rel of treated-POST cells by onset (which horizons identify):"
tab e_onset rel if treated==1 & post==1
di "AUDIT rel of treated-PRE cells by onset:"
tab e_onset rel if treated==1 & post==0
tempfile s66
save `s66'

qui reghdfe crime_theft D, absorb(sv sw) vce(cluster stack_id)
di "AUDIT per-outcome theft: b=" %9.5f _b[D] " nclust=" e(N_clust)
gen byte smp = e(sample)
bysort stack_id: egen anysmp = max(smp)
levelsof event_id if stag & anysmp==0
di "AUDIT stack fully dropped as singletons: see levelsof output above"

*=== STEP A: stacked divergence, reshape + inference ==========================
use `s66', clear
keep sv sw stack_id village_code D crime_theft conflict_warga
rename crime_theft    y1
rename conflict_warga y2
gen long _row = _n
qui levelsof stack_id
local npre_r : word count `r(levels)'
reshape long y, i(_row) j(outcome)
qui levelsof stack_id
local npost_r : word count `r(levels)'
di "AUDIT stack_id levels before reshape = `npre_r' ; after = `npost_r'"
egen ov = group(outcome sv)
egen ow = group(outcome sw)

qui reghdfe y ibn.outcome#c.D, absorb(ov ow) vce(cluster village_code)
qui lincom 1.outcome#c.D - 2.outcome#c.D
local dv  = r(estimate)
local sev = r(se)
local dfv = e(df_r)
di "AUDIT divergence vclust = " %9.5f `dv' " (SE " %8.5f `sev' ") p=" %6.4f r(p)
di "AUDIT vclust 95CI = [" %8.5f `dv'-1.96*`sev' ", " %8.5f `dv'+1.96*`sev' "]  MDE80 = " %8.5f 2.8*`sev'
local t95v = (`dv'-0.0949)/`sev'
local t61v = (`dv'-0.0610)/`sev'
di "AUDIT vclust H0 div=0.0949: p=" %6.4f 2*ttail(`dfv',abs(`t95v')) "  ; H0 div=0.0610: p=" %6.4f 2*ttail(`dfv',abs(`t61v'))

qui reghdfe y ibn.outcome#c.D, absorb(ov ow) vce(cluster stack_id)
qui lincom 1.outcome#c.D - 2.outcome#c.D
local de  = r(estimate)
local see = r(se)
local nc  = e(N_clust)
local dfq = `nc' - 1
di "AUDIT divergence eclust = " %9.5f `de' " (SE " %8.5f `see' ") p=" %6.4f r(p) " nclust=" `nc'
di "AUDIT eclust 95CI = [" %8.5f `de'+invt(`dfq',.025)*`see' ", " %8.5f `de'+invt(`dfq',.975)*`see' "]  MDE80 = " %8.5f (invt(`dfq',.975)+0.84)*`see'
local t95 = (`de'-0.0949)/`see'
local t61 = (`de'-0.0610)/`see'
di "AUDIT eclust H0 div=0.0949: t=" %7.3f `t95' " p=" %6.4f 2*ttail(`dfq',abs(`t95'))
di "AUDIT eclust H0 div=0.0610: t=" %7.3f `t61' " p=" %6.4f 2*ttail(`dfq',abs(`t61'))

capture which boottest
if !_rc {
    qui reghdfe y ibn.outcome#c.D, absorb(ov ow) vce(cluster stack_id)
    capture noisily boottest 1.outcome#c.D - 2.outcome#c.D, cluster(stack_id) weighttype(webb) reps(9999) seed(42) nograph
}
else di "AUDIT boottest not installed - skipped"

* crossover-control exclusion
use `s66', clear
gen byte crossover = (treated==0) & own_onset < 99 & (own_onset - e_onset) <= 2
count if crossover
di "AUDIT crossover control village-waves = " r(N)
drop if crossover
keep sv sw stack_id village_code D crime_theft conflict_warga
rename crime_theft y1
rename conflict_warga y2
gen long _row = _n
reshape long y, i(_row) j(outcome)
egen ov = group(outcome sv)
egen ow = group(outcome sw)
qui reghdfe y ibn.outcome#c.D, absorb(ov ow) vce(cluster village_code)
qui lincom 1.outcome#c.D - 2.outcome#c.D
di "AUDIT divergence excl-crossover vclust = " %9.5f r(estimate) " (SE " %8.5f r(se) ") p=" %6.4f r(p)

*=== STEP B: 2x2 per-event decomposition ======================================
use `mem', clear
qui levelsof event_id, local(EVS)

forvalues v = 1/4 {
    tempname PB
    tempfile res`v'
    postfile `PB' str24 evid double eonset double d_e double bt double bw double n_treat using `res`v'', replace
    foreach e of local EVS {
        use `mem', clear
        qui keep if event_id == "`e'"
        local oy = e_onset[1]
        qui keep id_parent_2003 treated
        tempfile mids
        qui save `mids', replace
        use `basec', clear
        if inlist(`v',1,2) {
            * never-treated controls + this event's treated villages
            qui merge m:1 id_parent_2003 using `mids', keep(master match)
            qui replace treated = 0 if _merge == 1
            qui drop if treated == 0 & !nevertreated
            qui drop if treated == 0 & _merge == 3   // stack's felt controls out
            qui drop _merge
        }
        else {
            * stack members only (treated + felt controls) = 66's groups
            qui merge m:1 id_parent_2003 using `mids', keep(match) nogen
        }
        if inlist(`v',2,4) qui keep if inrange(wave_num - `oy', -2, 2)
        qui gen byte post = (wave_num >= `oy')
        qui gen byte D = treated * post
        qui egen _tv = tag(id_parent_2003) if treated==1
        qui count if _tv==1
        local nt = r(N)
        if `nt' == 0 continue
        capture qui reghdfe crime_theft D, absorb(village_code wave_num) vce(cluster village_code)
        if _rc continue
        if _se[D] == 0 | missing(_se[D]) continue
        local bt = _b[D]
        capture qui reghdfe conflict_warga D, absorb(village_code wave_num) vce(cluster village_code)
        if _rc continue
        if _se[D] == 0 | missing(_se[D]) continue
        local bw = _b[D]
        post `PB' ("`e'") (`oy') (`bt'-`bw') (`bt') (`bw') (`nt')
    }
    postclose `PB'
}

di _n "AUDIT ==== 2x2 decomposition (per-event DiDs, D_e = b_theft - b_warga) ===="
local lab1 "never-ctrl full-horizon (paper analogue)"
local lab2 "never-ctrl [-2,+2] window"
local lab3 "felt-ctrl  full-horizon"
local lab4 "felt-ctrl  [-2,+2] window (66 analogue)"
forvalues v = 1/4 {
    use `res`v'', clear
    qui count
    local ne = r(N)
    qui su d_e [aw=n_treat]
    local wtd = r(mean)
    qui su d_e
    local eq   = r(mean)
    local eqse = r(sd)/sqrt(`ne')
    qui count if d_e > 0
    local npos = r(N)
    di "AUDIT V`v' `lab`v'': events=" `ne' "  treated-wtd D_e=" %8.4f `wtd' "  equal-event=" %8.4f `eq' " (SE " %6.4f `eqse' ")  positive=" `npos' "/" `ne'
    qui su bt [aw=n_treat]
    local btw = r(mean)
    qui su bw [aw=n_treat]
    di "AUDIT V`v'   components treated-wtd: theft=" %8.4f `btw' "  warga=" %8.4f r(mean)
}

*=== STEP C: felt controls' own theft response vs never-treated ===============
tempname PC
tempfile resC
postfile `PC' str24 evid double bfull double bwin double n_felt using `resC', replace
foreach e of local EVS {
    use `mem', clear
    qui keep if event_id == "`e'" & treated == 0
    if _N == 0 continue
    local oy = e_onset[1]
    qui keep id_parent_2003
    tempfile fids
    qui save `fids', replace
    use `basec', clear
    qui merge m:1 id_parent_2003 using `fids', keep(master match)
    qui gen byte felt = _merge == 3
    qui drop _merge
    qui keep if felt == 1 | nevertreated
    qui drop if felt == 0 & !nevertreated
    qui gen byte post = (wave_num >= `oy')
    qui gen byte Df = felt * post
    qui egen _fv = tag(id_parent_2003) if felt==1
    qui count if _fv==1
    local nf = r(N)
    capture qui reghdfe crime_theft Df, absorb(village_code wave_num) vce(cluster village_code)
    if _rc continue
    if _se[Df]==0 | missing(_se[Df]) continue
    local bfull = _b[Df]
    qui keep if inrange(wave_num - `oy', -2, 2)
    local bwin = .
    capture qui reghdfe crime_theft Df, absorb(village_code wave_num) vce(cluster village_code)
    if !_rc & _se[Df]>0 & !missing(_se[Df]) local bwin = _b[Df]
    post `PC' ("`e'") (`bfull') (`bwin') (`nf')
}
postclose `PC'
use `resC', clear
qui count
local ne = r(N)
qui su bfull [aw=n_felt]
di "AUDIT feltctrl own theft vs never (FULL horizon): events=" `ne' "  felt-wtd b=" %8.4f r(mean)
qui su bfull
di "AUDIT   equal-event b=" %8.4f r(mean) " (SE " %6.4f r(sd)/sqrt(`ne') ")"
qui su bwin [aw=n_felt]
di "AUDIT feltctrl own theft vs never ([-2,+2] window): felt-wtd b=" %8.4f r(mean)
qui su bwin
di "AUDIT   equal-event b=" %8.4f r(mean)

di _n "zz_audit66_verify DONE $S_DATE $S_TIME"
log close
