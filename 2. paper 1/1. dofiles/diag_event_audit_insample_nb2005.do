********************************************************************************
* diag_event_audit_insample_nb2005.do
* Provenance for the in-sample figures quoted in the tab_event_audit note.
*
* Created 2026-07-19. The note states "(e.g. 439 of Padang's 852 are in-sample)"
* and "3,502 staggered-treated villages in-sample", but no do-file computed the
* per-event in-sample breakdown: the event_summary CSV is built by
* gis/10_build_event_assignment.py under ALL native-2005 boundaries, with no KRB
* hazard-zone restriction. This file supplies the missing Stata-side step so both
* figures are reproducible from a log.
*
* Input:  3. temp/event_assignment_nb2005.csv (village -> first event, all boundaries; keyed id_parent_2005)
*         4. cleandata/podes_mmi_native_b2005.dta (for in_sample)
* Output: 2. log/diag_event_audit_insample_nb2005.log
*         5. output/tables/tab_event_audit_insample_nb2005.csv
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/diag_event_audit_insample_nb2005.log", replace text

di as text "==== Event audit: in-sample breakdown — $S_DATE $S_TIME ===="

* ---- village-level in_sample flag (one row per village) ----
use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
* the panel stores this key under its legacy name id_parent_2003; it IS the
* native-2005 parent id (see 16_local_stacked_nb2005.do:29), which is how the
* event_assignment CSV names it. Rename so both sides agree.
rename id_parent_2003 id_parent_2005
bysort id_parent_2005: keep if _n == 1
keep id_parent_2005
* normalise the key to the zero-padded 10-char string form used across the project
capture confirm string variable id_parent_2005
if _rc tostring id_parent_2005, replace format(%010.0f)
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
gen byte in_sample_v = 1
tempfile insamp
save `insamp'
di as text "  in-sample villages: " _N

* ---- village -> first event assignment (all native-2005 boundaries) ----
import delimited "3. temp/event_assignment_nb2005.csv", clear stringcols(_all)
describe, short
di as text "  assignment rows (all boundaries): " _N

* keep the identifiers we need; the file is village x first-event
capture confirm variable id_parent_2005
if _rc {
    di as error "  id_parent_2005 not found — inspect the CSV layout before trusting this file"
    log close
    exit 111
}

destring onset_wave, replace force
* onset_wave carries a 99 sentinel = first exposure AFTER the last PODES wave.
* Those villages are never-treated within the panel window, so every staggered
* count below uses inrange(3,8), never "> 2". Filtering on "> 2" silently adds
* the sentinel and inflates the totals to 88 events / 4,477 villages.
count if onset_wave == 99
di as text "  post-2024 sentinel (onset_wave==99) villages, excluded = " r(N)
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
merge m:1 id_parent_2005 using `insamp', keep(master match) nogenerate
replace in_sample_v = 0 if missing(in_sample_v)

* ---- headline reconciliation ----
di as text ""
di as text "==== TOTALS ===="
count if inrange(onset_wave, 3, 8)
di as text "  staggered-treated, ALL boundaries      = " r(N)
count if inrange(onset_wave, 3, 8) & in_sample_v == 1
di as text "  staggered-treated, IN-SAMPLE           = " r(N)
count if onset_wave == 2
di as text "  always-treated (pre-2005), ALL bounds   = " r(N)
count if onset_wave == 2 & in_sample_v == 1
di as text "  always-treated (pre-2005), IN-SAMPLE    = " r(N)

* ---- per-event breakdown, largest first ----
di as text ""
di as text "==== PER-EVENT: first-treated villages, all vs in-sample ===="
preserve
    keep if inrange(onset_wave, 3, 8)
    gen byte one = 1
    collapse (sum) n_all = one (sum) n_insample = in_sample_v, by(first_event_id onset_wave)
    gsort -n_all
    format n_all n_insample %9.0fc
    list first_event_id onset_wave n_all n_insample in 1/15, noobs clean
    count if n_insample >= 20
    di as text "  events with >=20 IN-SAMPLE first-treated villages = " r(N)
    export delimited using "5. output/tables/tab_event_audit_insample_nb2005.csv", replace
    di as text "  Saved: 5. output/tables/tab_event_audit_insample_nb2005.csv"
restore

* ---- reconcile against the cohort the REGRESSIONS actually use ----------------
* The CSV is a GIS-side product (gis/10_build_event_assignment.py). The estimation
* instead uses g_wave from firstexp_windowed_nb2005.dta. These must agree; if they
* do not, the regressions are authoritative and the gap needs explaining.
di as text ""
di as text "==== RECONCILE: CSV onset_wave vs estimation g_wave ===="
rename id_parent_2005 id_parent_2003
merge 1:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
count if in_sample_v == 1 & inrange(onset_wave, 3, 8)
di as text "  in-sample, CSV says staggered      = " r(N)
count if in_sample_v == 1 & g_wave > 2
di as text "  in-sample, g_wave says staggered   = " r(N)
count if in_sample_v == 1 & onset_wave != g_wave & !missing(onset_wave)
di as text "  in-sample villages where they DISAGREE = " r(N)
list id_parent_2003 first_event_id onset_wave g_wave ///
    if in_sample_v == 1 & onset_wave != g_wave & !missing(onset_wave), noobs clean

di as text ""
di as text "diag_event_audit_insample_nb2005.do DONE $S_DATE $S_TIME"
log close
