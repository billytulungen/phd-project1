********************************************************************************
* zz_persistence_test.do
* Separating a fresh shock from a lingering one, instead of inferring it from a
* gap between two designs that measure different things.
*
* Usage: do "1. dofiles/diagnostics/zz_persistence_test.do"
*
* THE POINT. Absorbing and episodic are not two estimators of one parameter, they
* define different treatments and carry different control groups. In the episodic
* design a village shaken in an EARLIER interval and not in the current one serves
* as a CONTROL. If earthquake effects linger, those controls are contaminated and
* the episodic estimate differences the persistent component away, understating
* the total effect. In the absorbing design the same village stays treated
* forever, so persistence is counted but repeat shocks are absorbed into one
* undifferentiated "post" state.
*
* So the gap between the two designs is not noise to be reconciled: it is
* information about persistence. This file measures that directly rather than
* reading it off a comparison of incomparable numbers.
*
* FOUR SPECIFICATIONS, all on the causally clean LAG timing (exposure interval
* sits entirely before the conflict recall window), village and wave FE, clustered
* on village:
*   S1 baseline        every village-wave cell
*   S2 clean controls  drop CONTROL cells belonging to villages with earlier
*                      exposure; treated cells all retained. If |b| grows, the
*                      controls were contaminated.
*   S3 not-yet-exposed keep only cells with no prior exposure at all, so treated
*                      cells are first exposures. Conditions only on the past.
*   S4 direct          y = b*exposed_last_interval + g*exposed_earlier + FE.
*                      g IS the persistence estimate: a negative, significant g
*                      means the effect outlives the interval it started in, and
*                      then S1 is a lower bound on the total effect.
*
* S4 is the specification that answers the question; S2 and S3 are the sample-based
* cross-checks. All use the REBUILT interval variable from zz_fix_exposure_interval.do,
* since the shipped D_exposure_interval drops 94% of the Palu and Lombok villages.
*
* Output: 5. output/tables/tab_persistence_test.csv
*         2. log/zz_persistence_test.log
********************************************************************************
version 19
clear all
unicode encoding set "utf-8"
set more off
capture log close
* Akar proyek: hormati variabel lingkungan PROJECT_ROOT bila diset, jika tidak
* pakai jalur penulis. Ditambahkan 2026-08-25 supaya replikator tidak perlu
* menyunting ratusan berkas. CATATAN: Stata membaca env lewat sintaks
* `: environment NAMA`; "$PROJECT_ROOT" adalah makro global Stata, bukan env.
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/zz_persistence_test.log", replace text

di as text _dup(78) "="
di as text "Persistence test: is the episodic control group contaminated?  $S_DATE $S_TIME"
di as text _dup(78) "="

* ---- 1. rebuild the interval from w1..w_k ----------------------------------
import delimited "3. temp/exposure_windowed_nb2005.csv", clear varnames(1) stringcols(1)
destring year_podes d6_w0 d6_w1 d6_w2 d6_w3, replace force
quietly count
di as text "  windowed exposure rows: " r(N)

* union of w1..w_k, k = inter-wave gap in years - 1; the 4-year gap 2014->2018
* is the only wave needing w3
gen byte D_int_fix = .
replace D_int_fix = max(d6_w1, d6_w2)          if inlist(year_podes, 2008, 2011, 2014, 2021, 2024)
replace D_int_fix = max(d6_w1, d6_w2, d6_w3)   if year_podes == 2018
* wave 2005 is the first panel wave: no preceding interval exists, so this is
* undefined rather than zero
replace D_int_fix = . if year_podes == 2005

di as text _newline "  rebuilt interval exposure rate by wave:"
tabulate year_podes D_int_fix, row missing

keep id_parent_2003 year_podes D_int_fix
tempfile fixint
save `fixint'


* ---- 2. merge to the panel, build lag and prior-exposure ------------------
use "4. cleandata/analysis_panel_nb2005.dta", clear
keep if in_sample == 1
merge m:1 id_parent_2003 year_podes using `fixint', keep(master match) nogenerate

gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024

capture confirm variable conflict_ws
if _rc  gen byte conflict_ws = (conflict_warga == 1 | conflict_suku == 1) if !missing(conflict_warga)

* wave 2 has no preceding interval, so D_int_fix is undefined there, not zero
drop if wave_num == 2

sort village_code wave_num
* exposure in the PREVIOUS interval = the treatment on the clean lag timing
by village_code: gen byte treat = D_int_fix[_n-1]
* cumulative exposure history, and "exposed in some interval BEFORE the previous"
by village_code: gen int cum = sum(D_int_fix)
by village_code: gen byte prior = (cum[_n-2] >= 1) if _n >= 3
replace prior = 0 if missing(prior) & !missing(treat)

* the lag timing is only defined from wave 4 on
gen byte esamp = !missing(treat) & !missing(prior)

quietly count if esamp
di as text _newline "  cells on the clean lag timing: " r(N)
quietly count if esamp & treat == 1
di as text "    treated (exposed in previous interval): " r(N)
quietly count if esamp & treat == 0 & prior == 1
di as text "    CONTROLS with earlier exposure (contaminated): " r(N)
quietly count if esamp & treat == 0 & prior == 0
di as text "    clean controls (no exposure history): " r(N)

* ---- 3. the four specifications --------------------------------------------
tempname R
postfile `R' str20 outcome str14 spec str8 term double(b se t p) long n_obs ///
    using "3. temp/_persistence.dta", replace

capture program drop _rep
program define _rep
    args tag term R y
    local b  = _b[`term']
    local se = _se[`term']
    local t  = `b'/`se'
    local p  = 2*ttail(e(df_r), abs(`t'))
    local star = cond(`p'<0.01,"***", cond(`p'<0.05,"**", cond(`p'<0.10,"*","")))
    di as text "    " %-16s "`tag'" %-8s "`term'" " b=" %10.7f `b' " (" %9.7f `se' ")" ///
        "  p=" %6.4f `p' "  `star'   N=" e(N)
    post `R' ("`y'") ("`tag'") ("`term'") (`b') (`se') (`t') (`p') (e(N))
end

di as text _newline(2) _dup(78) "="
di as text "PERSISTENCE TEST (clean lag timing, village + wave FE, cluster village)"
di as text _dup(78) "="

foreach y in conflict_gate conflict_intergroup conflict_desa conflict_warga {
    capture confirm variable `y'
    if _rc continue
    di as text _newline _dup(78) "-"
    di as text "OUTCOME = `y'"
    di as text _dup(78) "-"

    quietly reghdfe `y' treat if esamp, absorb(village_code wave_num) vce(cluster village_code)
    _rep "S1 baseline" treat `R' "`y'"

    quietly reghdfe `y' treat if esamp & !(treat == 0 & prior == 1), ///
        absorb(village_code wave_num) vce(cluster village_code)
    _rep "S2 cleanctrl" treat `R' "`y'"

    quietly reghdfe `y' treat if esamp & prior == 0, ///
        absorb(village_code wave_num) vce(cluster village_code)
    _rep "S3 notyet" treat `R' "`y'"

    quietly reghdfe `y' treat prior if esamp, absorb(village_code wave_num) vce(cluster village_code)
    _rep "S4 direct" treat `R' "`y'"
    _rep "S4 direct" prior `R' "`y'"
}

postclose `R'
use "3. temp/_persistence.dta", clear
gen str3 sig = cond(p<0.01,"***", cond(p<0.05,"**", cond(p<0.10,"*","")))
order outcome spec term b se t p sig n_obs
export delimited using "5. output/tables/tab_persistence_test.csv", replace
di as text _newline "Saved: 5. output/tables/tab_persistence_test.csv"

di as text _newline(2) _dup(78) "="
di as text "HOW TO READ THIS"
di as text "  S4's 'prior' coefficient is the persistence estimate."
di as text "    prior significantly NEGATIVE -> the effect outlives its own interval."
di as text "      Then episodic S1 understates the total effect and the absorbing"
di as text "      estimand is the one that captures it."
di as text "    prior indistinguishable from zero -> the effect is transient."
di as text "      Then episodic is the right estimand and absorbing double counts."
di as text "  S2 and S3 should move |b| in the same direction as a negative prior."
di as text _dup(78) "="
di as text "==== zz_persistence_test DONE  $S_DATE $S_TIME ===="
log close
