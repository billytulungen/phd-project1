********************************************************************************
* diag_g6_count_verify.do
* FACTUAL verification of the paper's claim "G6 ... (591 villages)".
* G6 = windowed first-exposure cohort g_wave==6 (Pidie Jaya Dec 2016 -> 2018 wave).
* Reports unique-village cohort sizes, and the Aceh (province 11) share of G6,
* in the in_sample (KRB Med/High) estimation set and overall.
* (Brace-free.) Output: 2. log/diag_g6_count_verify.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/diag_g6_count_verify.log", replace text

di as text "==== G6 COUNT VERIFICATION — $S_DATE $S_TIME ===="

use "4. cleandata/podes_mmi_native_b2005.dta", clear
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen prov = real(substr(id_parent_2003,1,2))

* one row per village (g_wave is village-level, time-invariant)
bysort village_code (year_podes): keep if _n == 1

di as text " "
di as text "==== cohort sizes (unique villages), FULL set ===="
tab g_wave
di as text " "
di as text "==== cohort sizes (unique villages), in_sample==1 (KRB Med/High) ===="
tab g_wave if in_sample == 1

di as text " "
di as text "==== G6 (g_wave==6) breakdown ===="
count if g_wave==6
di as result "  G6 total (all)         = " r(N)
count if g_wave==6 & in_sample==1
di as result "  G6 in_sample==1        = " r(N)
count if g_wave==6 & in_sample==1 & prov==11
di as result "  G6 in_sample & Aceh(11)= " r(N)
count if g_wave==6 & in_sample==1 & prov!=11
di as result "  G6 in_sample & non-Aceh= " r(N)
count if g_wave==6 & prov==11
di as result "  G6 all & Aceh(11)      = " r(N)

di as text " "
di as text "==== which provinces make up G6 in_sample? ===="
tab prov if g_wave==6 & in_sample==1, sort

di as text " "
di as text "==== DONE $S_DATE $S_TIME ===="
log close
