********************************************************************************
* diag_windowed_firstexp_nb2005.do
* OPTION B (trial, non-destructive): survey-window-aligned FIRST EXPOSURE.
*
* Problem: the calendar-year first-exposure (08_analysis_csdid/sunab) assigns a
* mid/late-year earthquake to a same-year May survey that PRECEDES it, mis-timing
* t0 and (with the 2008 conflict-definition break) manufacturing a t-1 elevation.
*
* Fix tested here: cohort = first PODES wave whose enumeration (May) is AFTER the
* first MMI>=VI event date -> that wave is the first that can observe post-quake
* conflict; all earlier waves are genuinely pre-quake.
*
* Does NOT touch the verified calendar do-files. Reversible: discard this file.
*
* Parts: A audit (calendar vs windowed cohort shift), B csdid event study,
*        C Sun-Abraham leads (conflict_any + conflict_warga).
* Output: 2. log/diag_windowed_firstexp_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
* Akar proyek: hormati variabel lingkungan PROJECT_ROOT bila diset, jika tidak
* pakai jalur penulis. Ditambahkan 2026-08-25 supaya replikator tidak perlu
* menyunting ratusan berkas. CATATAN: Stata membaca env lewat sintaks
* `: environment NAMA`; "$PROJECT_ROOT" adalah makro global Stata, bukan env.
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/diag_windowed_firstexp_nb2005.log", replace text

di as text "========================================================"
di as text " OPTION B: window-aligned first exposure — nb2005"
di as text " Date: $S_DATE $S_TIME"
di as text "========================================================"

* ── Part 0a: first MMI>=VI event DATE per village (windowed cohort input) ─────
import delimited "4. cleandata/mmi_event_raw.csv", clear varnames(1) stringcols(1)
destring mmi_mean_event, replace force
keep if mmi_mean_event >= 6
gen ev = date(event_date, "YMD")
format ev %td
collapse (min) first_event = ev, by(id_parent_2003)
format first_event %td
* windowed cohort year = first May-enum survey wave AFTER first_event
gen coh_year = .
replace coh_year = 2005 if first_event <= mdy(5,1,2005)
replace coh_year = 2008 if missing(coh_year) & first_event <= mdy(5,1,2008)
replace coh_year = 2011 if missing(coh_year) & first_event <= mdy(5,1,2011)
replace coh_year = 2014 if missing(coh_year) & first_event <= mdy(5,1,2014)
replace coh_year = 2018 if missing(coh_year) & first_event <= mdy(5,1,2018)
replace coh_year = 2021 if missing(coh_year) & first_event <= mdy(5,1,2021)
replace coh_year = 2024 if missing(coh_year) & first_event <= mdy(5,1,2024)
* coh_year missing => first event after May 2024 => never observed in panel
tempfile _win
save `_win'

* ── Part 0b: calendar first-exposure g_year (as current do-files) ────────────
import delimited "4. cleandata/mmi_annual_raster_only.csv", clear varnames(1) stringcols(_all)
destring year d_mmi6, replace force
gen str10 _id = string(real(id_parent_2003), "%010.0f")
replace id_parent_2003 = _id if !missing(real(id_parent_2003))
drop _id
keep if d_mmi6 == 1
collapse (min) g_year_cal = year, by(id_parent_2003)
tempfile _cal
save `_cal'

* ── Part 1: load panel, merge both cohort definitions ────────────────────────
use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
merge m:1 id_parent_2003 using `_win', nogen keepusing(first_event coh_year) keep(master match)
merge m:1 id_parent_2003 using `_cal', nogen keepusing(g_year_cal) keep(master match)
replace g_year_cal = 0 if missing(g_year_cal)
xtset village_code year_podes

gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024

* calendar cohort ordinal (same binning as current do-files)
gen coh_cal = .
replace coh_cal = 1 if g_year_cal > 0    & g_year_cal <= 2002
replace coh_cal = 2 if g_year_cal > 2002 & g_year_cal <= 2005
replace coh_cal = 3 if g_year_cal > 2005 & g_year_cal <= 2008
replace coh_cal = 4 if g_year_cal > 2008 & g_year_cal <= 2011
replace coh_cal = 5 if g_year_cal > 2011 & g_year_cal <= 2014
replace coh_cal = 6 if g_year_cal > 2014 & g_year_cal <= 2018
replace coh_cal = 7 if g_year_cal > 2018 & g_year_cal <= 2021
replace coh_cal = 8 if g_year_cal > 2021 & g_year_cal <= 2024

* windowed cohort ordinal (coh_year -> ordinal)
gen coh_win = .
replace coh_win = 2 if coh_year == 2005
replace coh_win = 3 if coh_year == 2008
replace coh_win = 4 if coh_year == 2011
replace coh_win = 5 if coh_year == 2014
replace coh_win = 6 if coh_year == 2018
replace coh_win = 7 if coh_year == 2021
replace coh_win = 8 if coh_year == 2024

gen byte never_win = missing(coh_win)

* ── Part A: AUDIT — how much does timing shift? (one row per village) ─────────
di as text ""
di as text "── Part A: cohort shift calendar -> windowed (villages, 1 row each) ──"
preserve
    bysort village_code: keep if _n == 1
    gen shift = coh_win - coh_cal if !missing(coh_win) & !missing(coh_cal)
    di as text "  Ever-treated (calendar, coh_cal>0): "
    count if !missing(coh_cal)
    di as text "  Ever-treated (windowed, coh_win>0): "
    count if !missing(coh_win)
    di as text ""
    di as text "  Cohort SHIFT distribution (windowed - calendar; 0 = unchanged):"
    tab shift, missing
    di as text ""
    di as text "  Cross-tab calendar (rows) x windowed (cols) cohort ordinal:"
    tab coh_cal coh_win, missing
restore

* ── Part B: csdid on WINDOWED cohort ─────────────────────────────────────────
* Controls (2026-07-17): pop/n_hh dropped -- absent from raw PODES 2014+ (BPS stopped
* disseminating them), so they were fabricated zeros and are now honestly missing.
* Puskesmas count -> binary pusk_avail: PODES 2008 has no count (r604d_3/e_3 do not
* exist), so L_n_puskesmas alone deletes wave 2011. See session log 2026-07-17.
global ctrl_base "L_any_hh_elec L_rd_asph L_internet L_police L_pusk_avail L_n_schl_prm L_dist_district_cap"

* g_wave for csdid: windowed; always-treated (coh_win<=2) auto-dropped by notyet
gen g_wave = coh_win
replace g_wave = 0 if never_win
* mark coh_win==2 (first observed at wave 2005) as always-treated like calendar
di as text ""
di as text "── Part B: csdid (WINDOWED first exposure), conflict_any ──"
set seed 42
capture noisily csdid conflict_any $ctrl_base, ///
    ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
if _rc {
    di as error "csdid windowed FAILED rc=" _rc
}
else {
    di as text ""
    di as text "  csdid windowed simple ATT:"
    csdid_estat simple
    di as text ""
    di as text "  csdid windowed event study (Pre_avg = parallel trends):"
    csdid_estat event
}

* ── Part C: Sun-Abraham on WINDOWED cohort (drop always-treated coh_win 1,2) ──
drop if inlist(coh_win,1,2)
gen cohort = coh_win
gen rel_time = wave_num - cohort

gen byte g_Tm3 = (rel_time <= -3) & !never_win & !missing(rel_time)
gen byte g_Tm2 = (rel_time == -2) & !never_win
gen byte g_Tp0 = (rel_time == 0)  & !never_win
gen byte g_Tp1 = (rel_time == 1)  & !never_win
gen byte g_Tp2 = (rel_time == 2)  & !never_win
gen byte g_Tp3 = (rel_time >= 3)  & !never_win & !missing(rel_time)

foreach y in conflict_any conflict_warga {
    di as text ""
    di as text "── Part C: Sun-Abraham (WINDOWED), outcome = `y' ──"
    capture noisily eventstudyinteract `y' g_Tm3 g_Tm2 g_Tp0 g_Tp1 g_Tp2 g_Tp3, ///
        cohort(cohort) control_cohort(never_win) ///
        absorb(village_code year_podes) vce(cluster village_code)
    if !_rc {
        mat B = e(b_iw)
        mat V = e(V_iw)
        local nm "g_Tm3 g_Tm2 g_Tp0 g_Tp1 g_Tp2 g_Tp3"
        local i = 1
        foreach n of local nm {
            di as text "    `n' = " %8.4f B[1,`i'] "  SE = " %7.4f sqrt(V[`i',`i']) "  z = " %6.2f B[1,`i']/sqrt(V[`i',`i'])
            local ++i
        }
    }
    else di as error "  SA `y' FAILED rc=" _rc
}

di as text ""
di as text "========================================================"
di as text " DONE: $S_DATE $S_TIME"
di as text " Compare Pre_avg / Tm2 / Tm3 to calendar version:"
di as text "   calendar csdid Pre_avg=+0.0020(p=.74); SA any Tm3=-0.020**,Tm2=-0.013*"
di as text "========================================================"
log close
