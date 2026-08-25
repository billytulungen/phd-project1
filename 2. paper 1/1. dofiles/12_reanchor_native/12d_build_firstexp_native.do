********************************************************************************
* 12d_build_firstexp_native.do
* Year-generic window-aligned FIRST-EXPOSURE cohort at native anchor boundaries.
*
* Usage: do "1. dofiles/12_reanchor_native/12d_build_firstexp_native.do" 2008
*
* Cohort year = the first PODES wave whose enumeration date falls AFTER the
* village's first native MMI>=VI event. Enumeration is May for every wave except
* PODES 2003, which was fielded in August 2002; using the wave LABEL instead of
* the enumeration date would misassign cohorts at that wave.
*
* NOTE ON COHORT VALIDITY. The event file spans 1990-2024 by design. Under
* Callaway-Sant'Anna the cohort is the identifying structure, so a truncated
* event history would relabel a village first exposed in 1994 as first exposed
* in 2004 and quietly contaminate the not-yet-treated comparison group. For a
* later anchor this matters more, not less: more villages are already exposed
* before the panel starts and must be recognised as such.
*
* Input:  3. temp/mmi_event_native_b<ANCHOR>.csv
* Output: 3. temp/firstexp_windowed_p<ANCHOR>.dta
********************************************************************************
version 19
clear all                        // must precede `unicode encoding set`: with data
unicode encoding set "utf-8"     // still in memory that command fails with r(4)
set more off
capture log close
* Akar proyek: hormati variabel lingkungan PROJECT_ROOT bila diset, jika tidak
* pakai jalur penulis. Ditambahkan 2026-08-25 supaya replikator tidak perlu
* menyunting ratusan berkas. CATATAN: Stata membaca env lewat sintaks
* `: environment NAMA`; "$PROJECT_ROOT" adalah makro global Stata, bukan env.
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
args ANCHOR
if !inlist("`ANCHOR'", "2003", "2005", "2008", "2011") {
    di as error "12d_build_firstexp_native.do requires an anchor year (2003/2005/2008/2011)"
    exit 198
}

log using "2. log/12d_build_firstexp_p`ANCHOR'.log", replace text

local KEY "id_parent_`ANCHOR'"
local FIRSTWAVE = `ANCHOR'

local ALLWAVES "2003 2005 2008 2011 2014 2018 2021 2024"
local WAVES ""
foreach w of local ALLWAVES {
    if `w' >= `FIRSTWAVE' local WAVES "`WAVES' `w'"
}

di as text "==== Native-`ANCHOR' window-aligned first-exposure cohort ===="
di as text "  waves:`WAVES'"

import delimited "3. temp/mmi_event_native_b`ANCHOR'.csv", clear varnames(1) stringcols(1)
destring mmi_mean_event, replace force
di as text "Event rows loaded: " _N
keep if mmi_mean_event >= 6
di as text "Rows with MMI>=VI: " _N
gen ev = date(event_date, "YMD")
format ev %td
count if missing(ev)
di as text "Missing event dates: " r(N)
replace `KEY' = string(real(`KEY'), "%010.0f") if !mi(real(`KEY'))
collapse (min) first_event = ev, by(`KEY')
format first_event %td
di as text "Village-parents (`ANCHOR') with >=1 MMI>=VI event: " _N

* Enumeration DATE per wave label. Wave 2003 was fielded in August 2002, so its
* date is neither May nor the label year; deriving it from the label would shift
* that cohort boundary by nine months and misassign every village first hit
* between May 2002 and August 2002.
*
* WAVE INDEXING STARTS AT 2, NOT 1, IN EVERY VERSION. The 2005-era battery was
* written against a panel whose first wave was index 2 (it inherited the numbering
* of the 8-wave 2003-anchored panel), so dozens of Tier-B literals read
* `g_wave > 2`, `cohort == 2`, `bxw_*_3` ... Keeping every version's first panel
* wave at index 2 makes those literals mean the same thing everywhere. The offset
* is arbitrary for estimation: relative time is wave_num - g_wave, invariant to a
* common shift.
gen coh_year = .
gen g_wave   = .
local i = 1
foreach w of local WAVES {
    local i = `i' + 1
    local mm = cond(`w' == 2003, 8, 5)
    local yy = cond(`w' == 2003, 2002, `w')
    replace coh_year = `w'  if missing(coh_year) & first_event <= mdy(`mm', 1, `yy')
    replace g_wave   = `i'  if coh_year == `w' & missing(g_wave)
}
label var g_wave      "Window-aligned first-exposure wave index (2..`i'; missing = never/post-2024)"
label var coh_year    "First survey wave-year observing exposure"
label var first_event "Date of first native MMI>=VI event"

di as text ""
di as text "Cohort year distribution (`ANCHOR' parents):"
tab coh_year, missing
di as text "g_wave distribution:"
tab g_wave, missing

* Villages first exposed before the panel opens fall in cohort 2, the anchor
* wave itself: already treated when the panel starts, so they carry no clean
* pre-period of their own.
qui count if g_wave == 2
di as text "Already exposed at or before the anchor wave (cohort 2): " r(N)

keep `KEY' first_event coh_year g_wave
save "3. temp/firstexp_windowed_p`ANCHOR'.dta", replace
di as text "Saved: 3. temp/firstexp_windowed_p`ANCHOR'.dta  (N=" _N ")"
log close
