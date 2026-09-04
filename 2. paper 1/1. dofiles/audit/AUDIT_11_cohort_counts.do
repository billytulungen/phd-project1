version 19
clear all
set more off
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
capture log close
log using "2. log/AUDIT_11_cohort_counts.log", replace text
use "4. cleandata/analysis_panel_nb2005.dta", clear
keep if in_sample == 1
gen wave_num = .
forvalues i = 1/7 {
    local yr : word `i' of 2005 2008 2011 2014 2018 2021 2024
    replace wave_num = `i' + 1 if year_podes == `yr'
}
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
keep village_code g_wave
duplicates drop
qui count
di as text "  AUDIT cohort_villages_total = " r(N)
qui count if g_wave > 0
di as text "  AUDIT cohort_ever_exposed = " r(N)
qui count if g_wave == 2
di as text "  AUDIT cohort_always_treated = " r(N)
qui count if g_wave >= 3
di as text "  AUDIT cohort_identified = " r(N)
qui count if g_wave == 0
di as text "  AUDIT cohort_never = " r(N)
log close
