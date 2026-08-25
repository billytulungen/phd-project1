********************************************************************************
* zz_verify_exposure_interval.do
* Does D_exposure_interval capture every MMI>=VI event between two enumerations?
*
* Usage: do "1. dofiles/diagnostics/zz_verify_exposure_interval.do"
*
* WHY. The episodic specification rests entirely on D_exposure_interval, and the
* panel shows only 4,893 of 43,351 in-sample villages ever switching it on, with
* 295 switching twice and none three times. That is thin next to the roughly
* 15,693 ever-exposed villages the project reports after the ShakeMap decade fix.
* Most of the gap should be pre-2005 exposure, which lands in the anchor cohort
* rather than in any inter-wave interval, but "should be" is not a verification.
* If events are instead being dropped, the episodic null is an artifact of
* treatment misclassification, which attenuates toward zero, and the whole
* absorbing-versus-episodic reading changes.
*
* HOW. The interval for wave w is (enumeration of wave w-1, enumeration of wave
* w]. Enumeration dates come from the panel's own conflict_end, documented as the
* wave enumeration date, rather than being assumed to be 1 May. Village-event MMI
* readings are rebuilt from 3. temp/mmi_event_native_b2005.csv, restricted to
* mmi_mean_event >= 6, dated by the event's own date, and assigned to whichever
* interval contains that date. The rebuild is then compared cell by cell against
* D_exposure_interval.
*
* Disagreements are classified, not just counted, because the two directions mean
* different things: an exposure present in the raw file but absent from the panel
* is a DROPPED event, while the reverse means the panel flags exposure the raw
* MMI file does not support.
*
* Output: 5. output/tables/tab_verify_exposure_interval.csv
*         2. log/zz_verify_exposure_interval.log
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
log using "2. log/zz_verify_exposure_interval.log", replace text

di as text _dup(78) "="
di as text "Verify D_exposure_interval against raw village-event MMI   $S_DATE $S_TIME"
di as text _dup(78) "="

* ---- 1. enumeration dates, straight from the panel --------------------------
use "4. cleandata/analysis_panel_nb2005.dta", clear
keep if in_sample == 1
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024

di as text _newline "  conflict reporting window per wave:"
preserve
    collapse (min) cs_min = conflict_start (max) cs_max = conflict_start ///
             (min) ce_min = conflict_end   (max) ce_max = conflict_end, by(wave_num year_podes)
    format cs_min cs_max ce_min ce_max %td
    list wave_num year_podes cs_min cs_max ce_min ce_max, noobs sep(0)
    quietly count if ce_min != ce_max
    di as text "  waves where conflict_end is NOT constant within the wave: " r(N)
    * carry the enumeration dates out as LOCALS, so loading other datasets later
    * cannot wipe them
    forvalues w = 2/8 {
        quietly summarize ce_max if wave_num == `w', meanonly
        global ENUM`w' = r(max)
    }
restore

foreach w of numlist 2/8 {
    di as text "    enum date wave `w' = " %td ${ENUM`w'}
}

keep id_parent_2003 village_code wave_num D_exposure_interval
tempfile panelint
save `panelint'
quietly count
di as text "  panel village-wave cells (in_sample): " r(N)

* ---- 2. rebuild interval exposure from the raw village-event file -----------
import delimited "3. temp/mmi_event_native_b2005.csv", clear varnames(1) stringcols(1)
destring mmi_mean_event, replace force
drop if missing(mmi_mean_event)
quietly count
di as text _newline "  raw village-event MMI rows: " r(N)

keep if mmi_mean_event >= 6
quietly count
di as text "  ... of which MMI>=VI: " r(N)

replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
rename id_parent_2005 id_parent_2003
gen edate = date(event_date, "YMD")
format edate %td
quietly count if missing(edate)
di as text "  rows with unparseable event_date: " r(N)
drop if missing(edate)

gen int eyr = year(edate)
di as text _newline "  MMI>=VI village-event rows by event year:"
tabulate eyr

* assign to the interval (enum[w-1], enum[w]] that contains the event date
gen int wave_hit = .
forvalues w = 3/8 {
    local lo = ${ENUM`=`w'-1'}
    local hi = ${ENUM`w'}
    quietly replace wave_hit = `w' if edate > `lo' & edate <= `hi'
}
gen byte pre_anchor  = edate <= ${ENUM2}
gen byte post_last   = edate >  ${ENUM8}

di as text _newline "  MMI>=VI village-event rows by placement:"
quietly count if pre_anchor
di as text "    at or before the wave-2 enumeration (anchor cohort, NOT an interval): " r(N)
quietly count if post_last
di as text "    after the wave-8 enumeration (outside the panel):                     " r(N)
quietly count if !missing(wave_hit)
di as text "    inside an inter-wave interval (waves 3-8):                            " r(N)
quietly count if missing(wave_hit) & !pre_anchor & !post_last
di as text "    UNPLACED (should be zero):                                            " r(N)

* collapse to village x wave
keep if !missing(wave_hit)
gen byte expo_raw = 1
collapse (max) expo_raw, by(id_parent_2003 wave_hit)
rename wave_hit wave_num
tempfile rawint
save `rawint'

quietly count
di as text _newline "  rebuilt village-wave exposure cells: " r(N)
preserve
    bysort id_parent_2003: keep if _n == 1
    quietly count
    di as text "  distinct villages ever exposed in an interval (rebuild): " r(N)
restore

* ---- 3. compare with the panel ---------------------------------------------
use `panelint', clear
merge 1:1 id_parent_2003 wave_num using `rawint', keep(master match) nogenerate
replace expo_raw = 0 if missing(expo_raw)
replace D_exposure_interval = 0 if missing(D_exposure_interval)

di as text _newline(2) _dup(78) "="
di as text "CELL-BY-CELL COMPARISON  (village x wave, in_sample, waves 2-8)"
di as text _dup(78) "="
tabulate D_exposure_interval expo_raw, missing

gen byte disagree = D_exposure_interval != expo_raw
gen byte dropped  = (expo_raw == 1 & D_exposure_interval == 0)
gen byte extra    = (expo_raw == 0 & D_exposure_interval == 1)

quietly count
local ncell = r(N)
quietly count if disagree
di as text _newline "  disagreeing cells: " r(N) " of `ncell'  = " %6.3f 100*r(N)/`ncell' "%"
quietly count if dropped
di as text "    raw says exposed, panel says NOT (dropped exposure): " r(N)
quietly count if extra
di as text "    panel says exposed, raw says NOT (unsupported flag): " r(N)

di as text _newline "  disagreements by wave:"
tabulate wave_num dropped, row
di as text _newline "  unsupported flags by wave:"
tabulate wave_num extra, row

* villages ever exposed, both definitions
preserve
    bysort id_parent_2003: egen byte ever_panel = max(D_exposure_interval)
    bysort id_parent_2003: egen byte ever_raw   = max(expo_raw)
    bysort id_parent_2003: keep if _n == 1
    di as text _newline "  villages ever exposed in an interval:"
    tabulate ever_panel ever_raw
restore

* ---- 4. export the reconciliation ------------------------------------------
preserve
    collapse (sum) n_panel = D_exposure_interval (sum) n_raw = expo_raw ///
             (sum) n_dropped = dropped (sum) n_extra = extra, by(wave_num)
    list, noobs sep(0)
    export delimited using "5. output/tables/tab_verify_exposure_interval.csv", replace
    di as text _newline "Saved: 5. output/tables/tab_verify_exposure_interval.csv"
restore

di as text _newline(2) _dup(78) "="
di as text "HOW TO READ THIS"
di as text "  'dropped' cells are MMI>=VI events the raw file places inside an"
di as text "  inter-wave interval but the panel does not flag. Those are genuine"
di as text "  treatment misclassification and attenuate the episodic estimate"
di as text "  toward zero. 'extra' cells are the opposite and point at a coding"
di as text "  or vintage difference rather than a missing event."
di as text _dup(78) "="
di as text "==== zz_verify_exposure_interval DONE  $S_DATE $S_TIME ===="
log close
