********************************************************************************
* 12d_build_firstexp_p2005.do
* Window-aligned FIRST-EXPOSURE cohort at NATIVE 2005 boundaries (id_parent_2005).
* Fully-native analogue of 08_build_firstexp_windowed_nb2005.do (which is 2003).
* Cohort year = first PODES wave whose May enumeration is AFTER the village's
* first native MMI>=VI event date.
*
* Input:  3. temp/mmi_event_native_b2005.csv (id_parent_2005, event_date, mmi_mean_event)
* Output: 3. temp/firstexp_windowed_p2005.dta  (id_parent_2005, first_event, coh_year, g_wave)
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
log using "2. log/12d_build_firstexp_p2005.log", replace text

di as text "==== Build native-2005 window-aligned first-exposure cohort ===="

import delimited "3. temp/mmi_event_native_b2005.csv", clear varnames(1) stringcols(1)
destring mmi_mean_event, replace force
di as text "Event rows loaded: " _N
keep if mmi_mean_event >= 6
di as text "Rows with MMI>=VI: " _N
gen ev = date(event_date, "YMD")
format ev %td
count if missing(ev)
di as text "Missing event dates: " r(N)
* zero-pad key to match panel
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
collapse (min) first_event = ev, by(id_parent_2005)
format first_event %td
di as text "Village-parents (2005) with >=1 MMI>=VI event: " _N

gen coh_year = .
replace coh_year = 2005 if first_event <= mdy(5,1,2005)
replace coh_year = 2008 if missing(coh_year) & first_event <= mdy(5,1,2008)
replace coh_year = 2011 if missing(coh_year) & first_event <= mdy(5,1,2011)
replace coh_year = 2014 if missing(coh_year) & first_event <= mdy(5,1,2014)
replace coh_year = 2018 if missing(coh_year) & first_event <= mdy(5,1,2018)
replace coh_year = 2021 if missing(coh_year) & first_event <= mdy(5,1,2021)
replace coh_year = 2024 if missing(coh_year) & first_event <= mdy(5,1,2024)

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
label var first_event "Date of first native MMI>=VI event"

di as text ""
di as text "Cohort year distribution (2005 parents):"
tab coh_year, missing
di as text "g_wave distribution:"
tab g_wave, missing

keep id_parent_2005 first_event coh_year g_wave
save "3. temp/firstexp_windowed_p2005.dta", replace
di as text "Saved: 3. temp/firstexp_windowed_p2005.dta  (N=" _N ")"
log close
