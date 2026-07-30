********************************************************************************
* diag_block0_pre.do
* Block0 pre-fix diagnostics. Resolves the two items the layout audit could not
* settle from documentation alone, BEFORE any cleaning code is written:
*   (A) 2008 n_schl_prm share-zero = 0.399 although r601b_2/b_3 are the correct
*       SD variables. Hypothesis: r601b_3 (SD swasta) is ~36% missing; the sum
*       pub+prv propagates missing; collapse (sum) then turns missing into 0.
*   (B) 2018 n_puskesmas share-zero = exactly 1.000. The k3-as-count bug alone
*       predicts ~0.945 (villages with exactly 1 facility should carry a km
*       distance, not 0), so something ELSE zeroes it. Locate that step.
* Also: decompose which $ctrl_base members actually drive listwise deletion.
* Read-only. Aggregate output only (no IDs, no microdata values exported).
* Output: 2. log/diag_block0_pre.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/diag_block0_pre.log", replace text

di as text "==== Block0 pre-fix diagnostics — $S_DATE $S_TIME ===="

********************************************************************************
* (A) 2008 n_schl_prm: is the 0.399 a missing-propagation artifact?
********************************************************************************
di as text _newline "==================== (A) 2008 SD schools ===================="
use "00. rawdata/PODES/PODES 2008/podes08.dta", clear
di as text "  podes08.dta N = " _N

di as text _newline "-- r601b_2 (SD negeri) / r601b_3 (SD swasta): missingness --"
count
local tot = r(N)
count if mi(r601b_2)
di as text "  missing r601b_2 (SD negeri)  = " r(N) "  (" %5.3f r(N)/`tot' ")"
count if mi(r601b_3)
di as text "  missing r601b_3 (SD swasta)  = " r(N) "  (" %5.3f r(N)/`tot' ")"
count if mi(r601b_2) & mi(r601b_3)
di as text "  missing BOTH                 = " r(N) "  (" %5.3f r(N)/`tot' ")"
count if !mi(r601b_2) & mi(r601b_3)
di as text "  negeri present, swasta MISSING = " r(N) "  (" %5.3f r(N)/`tot' ")"
count if r601b_2 == 0 & !mi(r601b_2)
di as text "  r601b_2 == 0 (genuine zero)  = " r(N)
count if r601b_3 == 0 & !mi(r601b_3)
di as text "  r601b_3 == 0 (genuine zero)  = " r(N)

di as text _newline "-- KEY TEST: does the sum propagate missing? --"
gen _prm_sum = r601b_2 + r601b_3
count if mi(_prm_sum)
local nmiss = r(N)
di as text "  missing (r601b_2 + r601b_3)  = `nmiss'  (" %5.3f `nmiss'/`tot' ")"
di as text "  --> if this ~= 0.36, the 0.399 panel share-zero is EXPLAINED:"
di as text "      missing sum -> collapse (sum) -> 0"

di as text _newline "-- what the sum looks like when non-missing --"
summarize _prm_sum, detail

di as text _newline "-- ALTERNATIVE: treat missing swasta as zero (skip pattern?) --"
gen _prm_alt = r601b_2 + cond(mi(r601b_3), 0, r601b_3) if !mi(r601b_2)
count if mi(_prm_alt)
di as text "  missing under alt rule       = " r(N)
summarize _prm_alt

di as text _newline "-- is missing swasta associated with zero negeri? (skip-logic tell) --"
gen byte _sw_miss = mi(r601b_3)
tabulate _sw_miss if !mi(r601b_2), missing
di as text "  mean r601b_2 by swasta-missing:"
tabstat r601b_2, by(_sw_miss) statistics(n mean min max)

********************************************************************************
* (B) 2018 n_puskesmas: where exactly does it become all-zero?
********************************************************************************
di as text _newline "==================== (B) 2018 puskesmas ===================="
use "00. rawdata/PODES/PODES 2018/podes18.dta", clear
di as text "  podes18.dta N = " _N

di as text _newline "-- k2 vs k3 ranges (k2 should be COUNT, k3 should be DISTANCE km) --"
summarize r704ck2 r704ck3 r704dk2 r704dk3 r704ek2 r704ek3

di as text _newline "-- how often does the buggy gate (k2 == 1) even fire? --"
foreach x in c d e {
    count if r704`x'k2 == 1
    di as text "  r704`x'k2 == 1 (gate fires) = " r(N)
}

di as text _newline "-- reproduce CURRENT (buggy) construction --"
foreach x in c d e {
    gen n_pusk_`x'_bug = 0
    replace n_pusk_`x'_bug = r704`x'k3 if r704`x'k2 == 1
}
gen n_pusk_bug = n_pusk_c_bug + n_pusk_d_bug + n_pusk_e_bug
count if n_pusk_bug == 0
di as text "  BUGGY n_puskesmas == 0       = " r(N) "  (" %5.3f r(N)/_N ")"
di as text "  --> if this is ~0.945 NOT 1.000, the zeroing happens LATER (Stage 1)"
summarize n_pusk_bug

di as text _newline "-- reproduce CORRECT construction (k2 = count) --"
gen n_pusk_fix = r704ck2 + r704dk2 + r704ek2
count if n_pusk_fix == 0
di as text "  FIXED n_puskesmas == 0       = " r(N) "  (" %5.3f r(N)/_N ")"
summarize n_pusk_fix
di as text "  --> expect mean ~0.5, matching 2014 (0.50) and 2021 (0.51)"

********************************************************************************
* (B2) Where does 2018 n_puskesmas die? Check the preaggregate.
********************************************************************************
di as text _newline "============ (B2) preaggregate: is 2018 pusk 0 or missing? ============"
capture confirm file "3. temp/podes_full_preaggregate.dta"
if _rc {
    di as error "  podes_full_preaggregate.dta NOT FOUND — skipping"
}
else {
    use year_podes n_puskesmas n_schl_prm pop n_hh using "3. temp/podes_full_preaggregate.dta", clear
    di as text "  preaggregate N = " _N
    di as text _newline "-- n_puskesmas by wave: N, missing, mean, share-zero --"
    levelsof year_podes, local(yrs)
    foreach y of local yrs {
        quietly count if year_podes == `y'
        local n = r(N)
        quietly count if year_podes == `y' & mi(n_puskesmas)
        local nm = r(N)
        quietly count if year_podes == `y' & n_puskesmas == 0
        local nz = r(N)
        quietly summarize n_puskesmas if year_podes == `y'
        di as text "  `y': N=`n'  missing=`nm' (" %5.3f `nm'/`n' ")  zero=`nz' (" %5.3f `nz'/`n' ")  mean=" %8.3f r(mean)
    }
    di as text _newline "-- pop by wave (expect: real 2005/08/11, ALL-MISSING 2014+ at preaggregate) --"
    foreach y of local yrs {
        quietly count if year_podes == `y'
        local n = r(N)
        quietly count if year_podes == `y' & mi(pop)
        local nm = r(N)
        quietly summarize pop if year_podes == `y'
        di as text "  `y': missing=`nm' (" %5.3f `nm'/`n' ")  mean=" %10.2f r(mean)
    }
    di as text "  --> pop MISSING here but ZERO in the panel confirms collapse(sum) as the culprit"
}

********************************************************************************
* (C) Which controls actually drive listwise deletion?
********************************************************************************
di as text _newline "==================== (C) listwise deletion ===================="
* Controls (2026-07-17): pop/n_hh dropped -- absent from raw PODES 2014+ (BPS stopped
* disseminating them), so they were fabricated zeros and are now honestly missing.
* Puskesmas count -> binary pusk_avail: PODES 2008 has no count (r604d_3/e_3 do not
* exist), so L_n_puskesmas alone deletes wave 2011. See session log 2026-07-17.
global ctrl_base "L_any_hh_elec L_rd_asph L_internet L_police L_pusk_avail L_n_schl_prm L_dist_district_cap"
use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024
di as text "  in_sample N = " _N

di as text _newline "-- misstable on estimation waves (wave_num >= 3) --"
misstable summarize $ctrl_base if wave_num >= 3

di as text _newline "-- per-control missing count, estimation waves --"
foreach v of global ctrl_base {
    quietly count if mi(`v') & wave_num >= 3
    di as text "  `v' missing = " r(N)
}
di as text _newline "-- how many obs lost if ALL 9 required? --"
quietly count if wave_num >= 3
di as text "  wave>=3 total        = " r(N)
quietly count if wave_num >= 3 & !mi(L_pop) & !mi(L_n_hh) & !mi(L_any_hh_elec) & !mi(L_rd_asph) & !mi(L_internet) & !mi(L_police) & !mi(L_n_puskesmas) & !mi(L_n_schl_prm) & !mi(L_dist_district_cap)
di as text "  complete on all 9    = " r(N)
quietly count if wave_num >= 3 & !mi(L_any_hh_elec) & !mi(L_rd_asph) & !mi(L_internet) & !mi(L_police) & !mi(L_n_puskesmas) & !mi(L_n_schl_prm) & !mi(L_dist_district_cap)
di as text "  complete WITHOUT pop/n_hh = " r(N)
di as text "  --> if identical, dropping L_pop/L_n_hh costs ZERO obs (as predicted)"

di as text _newline "==== diag_block0_pre.do DONE $S_DATE $S_TIME ===="
log close
