********************************************************************************
* zz_fix_exposure_interval.do
* Rebuild inter-wave exposure on May-aligned windows, then re-run the episodic
* specification on a treatment variable that is not missing Palu and Lombok.
*
* Usage: do "1. dofiles/diagnostics/zz_fix_exposure_interval.do"
*
* THE DEFECT BEING FIXED. gis/04_mmi_merge.do block B3c builds D_exposure_interval
* with calendar-year arithmetic:
*     keep if _eq_year > _prev_fy & _eq_year <= _wave_year - 1
* PODES is enumerated in May, so the lower bound discards the seven months between
* the previous wave's enumeration and 31 December of that same calendar year, even
* though those months belong to the interval. Verified in
* zz_verify_exposure_interval.do: of 7,807 true village-event exposures inside an
* inter-wave interval, 1,451 are lost to that lower bound. Wave 7 loses 919 of
* them, because its interval (May 2018, May 2021] contains Palu (2018-09-28) and
* Lombok (2018-08-05). Of the 731 in-sample villages those two shook at MMI>=VI,
* 688 are never flagged in any wave.
*
* WHAT IS NOT A DEFECT. The upper bound `<= _wave_year - 1` is deliberate and
* documented: it keeps the earthquake window from overlapping the 12-month conflict
* recall window. Only 313 exposures are lost that way and the exclusion is correct.
* The rebuild below preserves that property rather than removing it.
*
* THE REBUILD. 06_build_exposure_windowed_*.py already emits May-aligned 12-month
* bins w0..w3, where wk = (E - k - 1, E - k] and E is the wave's own enumeration
* date. The interval for wave t, excluding the recall year, is the union of w1
* through w_k where k is the inter-wave gap in years minus one:
*     2008, 2011, 2014, 2021, 2024  (3-year gaps): w1, w2
*     2018                          (4-year gap):  w1, w2, w3
* For wave 2021 that puts Palu and Lombok in w2, recovering them, while w0
* (May 2020 - May 2021) stays excluded so the no-overlap property survives.
*
* Then the episodic specification is re-run on both the old and the rebuilt
* variable, side by side, so the attenuation can be read off directly rather than
* asserted.
*
* Output: 5. output/tables/tab_exposure_interval_fixed.csv
*         5. output/tables/tab_recurrent_shock_fixed.csv
*         2. log/zz_fix_exposure_interval.log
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
log using "2. log/zz_fix_exposure_interval.log", replace text

di as text _dup(78) "="
di as text "Rebuild D_exposure_interval on May-aligned windows   $S_DATE $S_TIME"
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

* ---- 2. merge to the panel and compare against the old variable -------------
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

di as text _newline(2) _dup(78) "="
di as text "OLD vs REBUILT interval exposure (in_sample, waves 3-8)"
di as text _dup(78) "="
tabulate D_exposure_interval D_int_fix if wave_num >= 3, missing

di as text _newline "  exposure rate by wave, old vs rebuilt:"
preserve
    keep if wave_num >= 3
    * n_cell counts on village_code, not wave_num: a by() variable cannot also be
    * a collapse target (r(198))
    collapse (sum) n_old = D_exposure_interval (sum) n_fix = D_int_fix (count) n_cell = village_code, ///
        by(wave_num year_podes)
    gen double gain = n_fix - n_old
    list wave_num year_podes n_old n_fix gain n_cell, noobs sep(0)
    export delimited using "5. output/tables/tab_exposure_interval_fixed.csv", replace
restore

* villages recovered
preserve
    keep if wave_num >= 3
    bysort village_code: egen byte ever_old = max(D_exposure_interval)
    bysort village_code: egen byte ever_fix = max(D_int_fix)
    bysort village_code: keep if _n == 1
    di as text _newline "  villages ever exposed in an interval, old vs rebuilt:"
    tabulate ever_old ever_fix
restore

* ---- 3. re-run the episodic specification on both -------------------------
* lagged interval exposure, on the wave ordering (waves are unevenly spaced, so
* the lag is built by wave position, not by calendar year)
xtset village_code wave_num
sort village_code wave_num
by village_code: gen byte fix_lag  = D_int_fix[_n-1]
by village_code: gen byte old_lag  = D_exposure_interval[_n-1]
by village_code: gen byte fix_lead = D_int_fix[_n+1]

* drop the first panel wave: no preceding interval exists there, and zero-filling
* it would fabricate a control observation
drop if wave_num == 2

capture confirm variable conflict_ws
if _rc  gen byte conflict_ws = (conflict_warga == 1 | conflict_suku == 1) if !missing(conflict_warga)

tempname R
postfile `R' str20 outcome str8 version str14 spec double(b se t p) long n_obs ///
    using "3. temp/_recurrent_fixed.dta", replace

di as text _newline(2) _dup(78) "="
di as text "EPISODIC SPECIFICATION: old variable vs rebuilt"
di as text _dup(78) "="

capture program drop _ep
program define _ep
    args y ver spec tv R
    quietly reghdfe `y' `tv', absorb(village_code wave_num) vce(cluster village_code)
    local b = _b[`tv']
    local se = _se[`tv']
    local t = `b'/`se'
    local p = 2*ttail(e(df_r), abs(`t'))
    local star = cond(`p'<0.01,"***", cond(`p'<0.05,"**", cond(`p'<0.10,"*","")))
    di as text "    " %-8s "`ver'" %-14s "`spec'" " b=" %10.7f `b' " (" %9.7f `se' ")" ///
        "  p=" %6.4f `p' "  `star'   N=" e(N)
    post `R' ("`y'") ("`ver'") ("`spec'") (`b') (`se') (`t') (`p') (e(N))
end

foreach y in conflict_gate conflict_intergroup conflict_desa conflict_warga {
    capture confirm variable `y'
    if _rc continue
    di as text _newline _dup(78) "-"
    di as text "OUTCOME = `y'"
    di as text _dup(78) "-"
    _ep `y' "old" "now"          D_exposure_interval `R'
    _ep `y' "FIXED" "now"        D_int_fix           `R'
    _ep `y' "old" "lag"          old_lag             `R'
    _ep `y' "FIXED" "lag"        fix_lag             `R'
    _ep `y' "FIXED" "lead_plac"  fix_lead            `R'
}

postclose `R'
use "3. temp/_recurrent_fixed.dta", clear
gen str3 sig = cond(p<0.01,"***", cond(p<0.05,"**", cond(p<0.10,"*","")))
order outcome version spec b se t p sig n_obs
export delimited using "5. output/tables/tab_recurrent_shock_fixed.csv", replace
di as text _newline "Saved: 5. output/tables/tab_recurrent_shock_fixed.csv"

di as text _newline(2) _dup(78) "="
di as text "HOW TO READ THIS"
di as text "  'lag' is the causally clean timing: the exposure interval sits entirely"
di as text "  before the conflict recall window. 'now' overlaps it and carries a"
di as text "  simultaneity problem, which is why the old variable's only significant"
di as text "  result appeared there."
di as text "  Compare old vs FIXED on the lag row. If FIXED moves away from zero, the"
di as text "  old precise null was attenuation from dropped exposure, not evidence."
di as text _dup(78) "="
di as text "==== zz_fix_exposure_interval DONE  $S_DATE $S_TIME ===="
log close
