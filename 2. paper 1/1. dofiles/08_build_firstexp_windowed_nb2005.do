********************************************************************************
* 08_build_firstexp_windowed_nb2005.do
* Single source of truth for the STAGGERED-DiD treatment timing (nb2005).
*
* Window-aligned FIRST EXPOSURE cohort:
*   cohort year = the first PODES wave whose May enumeration falls AFTER the
*   village's first MMI>=VI event date. That wave is the first that can observe
*   post-earthquake conflict; every earlier wave is genuinely pre-exposure.
*
*   This corrects the calendar-year assignment, which placed mid/late-year
*   quakes into a same-year May survey that PRECEDED them (mis-timing t0 by one
*   wave for ~21% of ever-treated villages) and, combined with the 2008 conflict-
*   definition change, manufactured a spurious t-1 pre-trend.
*
* Consumed by: 08_analysis_csdid_nb2005.do, 08_analysis_sunab_nb2005.do
* Output: 3. temp/firstexp_windowed_nb2005.dta
*         (id_parent_2003, first_event, coh_year, g_wave  — one row per parent)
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
log using "2. log/08_build_firstexp_windowed_nb2005.log", replace text

di as text "========================================================"
di as text " Build window-aligned first-exposure cohort — nb2005"
di as text " Date: $S_DATE $S_TIME"
di as text "========================================================"

* ── First MMI>=VI event date per village-parent ──────────────────────────────
import delimited "4. cleandata/mmi_event_raw.csv", clear varnames(1) stringcols(1)
destring mmi_mean_event, replace force
di as text "Event rows loaded: " _N
keep if mmi_mean_event >= 6
di as text "Rows with MMI>=VI: " _N
gen ev = date(event_date, "YMD")
format ev %td
count if missing(ev)
di as text "Missing event dates: " r(N)
collapse (min) first_event = ev, by(id_parent_2003)
format first_event %td
di as text "Village-parents with >=1 MMI>=VI event: " _N

* ── Cohort year = first May-enumerated wave AFTER first_event ─────────────────
gen coh_year = .
replace coh_year = 2005 if first_event <= mdy(5,1,2005)
replace coh_year = 2008 if missing(coh_year) & first_event <= mdy(5,1,2008)
replace coh_year = 2011 if missing(coh_year) & first_event <= mdy(5,1,2011)
replace coh_year = 2014 if missing(coh_year) & first_event <= mdy(5,1,2014)
replace coh_year = 2018 if missing(coh_year) & first_event <= mdy(5,1,2018)
replace coh_year = 2021 if missing(coh_year) & first_event <= mdy(5,1,2021)
replace coh_year = 2024 if missing(coh_year) & first_event <= mdy(5,1,2024)
* coh_year missing => first event after May 2024 => never observed in panel

* ── Ordinal g_wave (matches wave_num grid: 2005=2 ... 2024=8) ─────────────────
gen g_wave = .
replace g_wave = 2 if coh_year == 2005
replace g_wave = 3 if coh_year == 2008
replace g_wave = 4 if coh_year == 2011
replace g_wave = 5 if coh_year == 2014
replace g_wave = 6 if coh_year == 2018
replace g_wave = 7 if coh_year == 2021
replace g_wave = 8 if coh_year == 2024
label var g_wave "Window-aligned first-exposure wave (2..8; missing=never/post-2024)"
label var coh_year "First survey wave-year observing exposure"
label var first_event "Date of first MMI>=VI event"

di as text ""
di as text "Cohort year distribution (village-parents):"
tab coh_year, missing
di as text ""
di as text "g_wave distribution:"
tab g_wave, missing

keep id_parent_2003 first_event coh_year g_wave
save "3. temp/firstexp_windowed_nb2005.dta", replace
di as text ""
di as text "Saved: 3. temp/firstexp_windowed_nb2005.dta  (N=" _N ")"
di as text "========================================================"
di as text " DONE: $S_DATE $S_TIME"
di as text "========================================================"
log close
