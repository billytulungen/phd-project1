********************************************************************************
* 08_g6_geographic_check_nb2005.do
* Geographic check: Are G6 villages concentrated in Pilkada/Pilpres 2014
* conflict hotspots? Tests whether pre-trend failure is plausibly electoral.
*
* G6 = villages first exposed to MMI>=VI in wave 6 (2018–2020 interval)
* Pre-trend failure: conflict spike at wave 4 (2014)
*
* Output: 5. output/tables/tab_g6_geographic_check_nb2005.tex
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/08_g6_geographic_check_nb2005.log", replace text

di as text "========================================================"
di as text " G6 Geographic Check — Pilkada 2014 Hypothesis"
di as text " Date: $S_DATE $S_TIME"
di as text "========================================================"

* ── Load and setup ────────────────────────────────────────────────────────────
use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1

xtset village_code year_podes
bysort id_parent_2003 (year_podes): gen wave_num = _n

merge m:1 id_parent_2003 year_podes using "3. temp/D_interval_nb2005_temp.dta", ///
    keepusing(D_interval) keep(1 3) nogenerate
replace D_interval = 0 if missing(D_interval)

gen     _g_tmp      = wave_num if D_interval == 1
bysort village_code: egen g_year_wave = min(_g_tmp)
replace g_year_wave = 0 if missing(g_year_wave)
drop _g_tmp

* ── Extract province code from id_parent_2003 ────────────────────────────────
* id_parent_2003 is 10-digit string: PP.KK.CCC.DDDD
* PP = province (2 digits), KK = kabupaten (2 digits)
gen kode_prov = substr(id_parent_2003, 1, 2)
gen kode_kab  = substr(id_parent_2003, 1, 4)

* Province labels (major ones)
gen prov_name = ""
replace prov_name = "Aceh"          if kode_prov == "11"
replace prov_name = "N. Sumatra"    if kode_prov == "12"
replace prov_name = "W. Sumatra"    if kode_prov == "13"
replace prov_name = "Riau"          if kode_prov == "14"
replace prov_name = "Jambi"         if kode_prov == "15"
replace prov_name = "S. Sumatra"    if kode_prov == "16"
replace prov_name = "Bengkulu"      if kode_prov == "17"
replace prov_name = "Lampung"       if kode_prov == "18"
replace prov_name = "Bangka-Belitung" if kode_prov == "19"
replace prov_name = "Kepri"         if kode_prov == "21"
replace prov_name = "DKI Jakarta"   if kode_prov == "31"
replace prov_name = "West Java"     if kode_prov == "32"
replace prov_name = "Central Java"  if kode_prov == "33"
replace prov_name = "DI Yogyakarta" if kode_prov == "34"
replace prov_name = "East Java"     if kode_prov == "35"
replace prov_name = "Banten"        if kode_prov == "36"
replace prov_name = "Bali"          if kode_prov == "51"
replace prov_name = "NTB"           if kode_prov == "52"
replace prov_name = "NTT"           if kode_prov == "53"
replace prov_name = "W. Kalimantan" if kode_prov == "61"
replace prov_name = "C. Kalimantan" if kode_prov == "62"
replace prov_name = "S. Kalimantan" if kode_prov == "63"
replace prov_name = "E. Kalimantan" if kode_prov == "64"
replace prov_name = "N. Kalimantan" if kode_prov == "65"
replace prov_name = "N. Sulawesi"   if kode_prov == "71"
replace prov_name = "C. Sulawesi"   if kode_prov == "72"
replace prov_name = "S. Sulawesi"   if kode_prov == "73"
replace prov_name = "SE. Sulawesi"  if kode_prov == "74"
replace prov_name = "Gorontalo"     if kode_prov == "75"
replace prov_name = "W. Sulawesi"   if kode_prov == "76"
replace prov_name = "Maluku"        if kode_prov == "81"
replace prov_name = "N. Maluku"     if kode_prov == "82"
replace prov_name = "W. Papua"      if kode_prov == "91"
replace prov_name = "Papua"         if kode_prov == "94"
replace prov_name = "Other"         if missing(prov_name)

* ── ANALYSIS 1: Distribution of G6 villages by province ──────────────────────
di as text ""
di as text "=== ANALYSIS 1: Province distribution of G6 vs other cohorts ==="
di as text "(Cross-section: one obs per village, at wave 2005)"

preserve
keep if wave_num == 1  // cross-section: one row per village

di as text ""
di as text "G6 villages (g_year_wave == 6) by province:"
tab prov_name if g_year_wave == 6, sort missing

di as text ""
di as text "All ever-treated (g_year_wave > 0) by province:"
tab kode_prov if g_year_wave > 0, sort missing

di as text ""
di as text "Share G6 among ever-treated by province:"
foreach prov in "32" "33" "35" "36" "73" "74" "72" "12" {
    count if kode_prov == "`prov'" & g_year_wave > 0 & g_year_wave != 1
    local n_ever = r(N)
    count if kode_prov == "`prov'" & g_year_wave == 6
    local n_g6 = r(N)
    if `n_ever' > 0 {
        local share = `n_g6' / `n_ever' * 100
        di as text "  Province `prov': G6=" `n_g6' " / ever-treated=" `n_ever' " (" %5.1f `share' "%)"
    }
}

restore

* ── ANALYSIS 2: Conflict rates by cohort × wave ───────────────────────────────
di as text ""
di as text "=== ANALYSIS 2: Mean conflict_any by cohort × wave ==="
di as text "(Tests whether G6 has elevated conflict at wave 4 = 2014)"

* Collapse to cohort × wave means
preserve
gen cohort_label = "Never (g=0)"     if g_year_wave == 0
replace cohort_label = "Always (g=1)" if g_year_wave == 1
replace cohort_label = "G3"           if g_year_wave == 3
replace cohort_label = "G4"           if g_year_wave == 4
replace cohort_label = "G5"           if g_year_wave == 5
replace cohort_label = "G6"           if g_year_wave == 6
replace cohort_label = "G7"           if g_year_wave == 7

collapse (mean) mean_conflict=conflict_any (count) n_villages=village_code, ///
    by(cohort_label g_year_wave wave_num year_podes)

sort g_year_wave wave_num

di as text ""
di as text "Mean conflict_any by cohort and wave:"
list cohort_label year_podes mean_conflict n_villages, sep(7) noobs

di as text ""
di as text "Focus: Wave 4 (2014) conflict rates by cohort:"
list cohort_label mean_conflict n_villages if wave_num == 4, noobs

di as text ""
di as text "G6 relative to never-treated at wave 4 (2014):"
sum mean_conflict if wave_num == 4 & cohort_label == "G6"
local g6_wave4 = r(mean)
sum mean_conflict if wave_num == 4 & cohort_label == "Never (g=0)"
local never_wave4 = r(mean)
di as text "  G6 at wave 4:    " %7.4f `g6_wave4'
di as text "  Never at wave 4: " %7.4f `never_wave4'
di as text "  Difference:      " %7.4f `g6_wave4' - `never_wave4'

restore

* ── ANALYSIS 3: Simple regression test ───────────────────────────────────────
di as text ""
di as text "=== ANALYSIS 3: Regression test — G6 × wave4 interaction ==="
di as text "(Does G6 have significantly higher conflict at wave 4 than others?)"

gen byte is_g6    = (g_year_wave == 6)
gen byte is_wave4 = (wave_num == 4)
gen byte g6_wave4_interact = is_g6 * is_wave4

reghdfe conflict_any g6_wave4_interact is_g6 is_wave4, ///
    absorb(village_code year_podes) vce(cluster village_code)

di as text ""
di as text "Key coefficient: g6_wave4_interact"
di as text "  β = " %7.4f _b[g6_wave4_interact] "  SE = " %7.4f _se[g6_wave4_interact]
local pval = 2 * (1 - normal(abs(_b[g6_wave4_interact] / _se[g6_wave4_interact])))
di as text "  z = " %7.3f _b[g6_wave4_interact] / _se[g6_wave4_interact]
di as text "  p = " %7.4f `pval'
di as text ""
di as text "Interpretation:"
di as text "  If β significantly > 0 → G6 villages had disproportionately"
di as text "  high conflict in 2014 (before treatment), consistent with"
di as text "  Pilkada/Pilpres 2014 hypothesis."

di as text ""
di as text "========================================================"
di as text " DONE: $S_DATE $S_TIME"
di as text "========================================================"

log close
