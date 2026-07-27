********************************************************************************
* diag_prov13_cohort_scope_nb2005.do
* SCOPING the West Sumatra (province 13) coverage defect.
*
* Established already: province 13 retains only 292 distinct villages in the
* analysis panel against 5,818 for Aceh and 4,169 for North Sumatra
* (diag_prov13_coverage_nb2005.do). The mechanical cause is the PODES 2011 nagari
* branch renaming `year` to `year_2011` via
* `foreach v of varlist type-conflict_intergroup`.
*
* Why the scope matters rather than the count alone. The bug sits in the 2011
* nagari branch. Wave 2011 is the wave that defines cohort G4, because the Padang
* earthquake of September 2009 falls between the 2008 and 2011 enumerations and
* window-aligned first exposure therefore assigns it to 2011. main.tex describes
* G4 as primarily Padang-exposed villages, and Padang is in province 13. So the
* defect may be concentrated exactly where a headline cohort is identified, which
* would make it an internal-validity problem rather than a coverage footnote.
*
* This file answers three questions and estimates nothing:
*   1. How is each treatment cohort distributed across provinces, and how much of
*      G4 comes from province 13?
*   2. What share of province 13's surviving villages are ever treated?
*   3. Is province 13's missingness concentrated in the 2011 wave?
*
* Read-only. Output: 2. log/diag_prov13_cohort_scope_nb2005.log
********************************************************************************
version 19
clear all
unicode encoding set "utf-8"
set more off
capture log close

if "$root" == "" {
    global root "/Users/billytulungen/PhD Project/2. paper 1"
}
cd "$root"
log using "2. log/diag_prov13_cohort_scope_nb2005.log", replace text

di as text "============================================================"
di as text " Province 13 defect: cohort scope"
di as text " Date: $S_DATE $S_TIME"
di as text "============================================================"

use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)

gen str2 prov = substr(id_parent_2003, 1, 2)
destring prov, gen(prov_num) force
egen byte tag_vill = tag(id_parent_2003)

di as text ""
di as text "==== Q1: cohort by province (one row per village) ===="
di as text "  g_wave 0 = never treated, 2 = always treated (dropped by notyet)"
tabulate prov_num g_wave if tag_vill == 1, row

di as text ""
di as text "==== Q1b: province composition WITHIN each cohort ===="
tabulate g_wave prov_num if tag_vill == 1, row nofreq

di as text ""
di as text "==== Q2: province 13 treatment status ===="
count if prov_num == 13 & tag_vill == 1
di as text "  province 13 villages in sample: " r(N)
count if prov_num == 13 & tag_vill == 1 & g_wave > 2
di as text "  of which estimable ever-treated (g_wave 3-8): " r(N)
count if prov_num == 13 & tag_vill == 1 & g_wave == 4
di as text "  of which cohort G4: " r(N)

di as text ""
di as text "==== Q2b: total G4 size, and province-13 share of it ===="
count if tag_vill == 1 & g_wave == 4
local g4tot = r(N)
di as text "  total G4 villages: `g4tot'"
count if tag_vill == 1 & g_wave == 4 & prov_num == 13
di as text "  G4 villages in province 13: " r(N)
if `g4tot' > 0 di as text "  province-13 share of G4: " %5.1f 100*r(N)/`g4tot' " percent"

di as text ""
di as text "==== Q3: is province 13 missingness concentrated in 2011? ===="
di as text "  rows per wave, province 13:"
tabulate year_podes if prov_num == 13
di as text ""
di as text "  for contrast, rows per wave, province 11 (Aceh):"
tabulate year_podes if prov_num == 11

di as text ""
di as text "============================================================"
di as text " DONE: $S_DATE $S_TIME"
di as text "============================================================"
log close
