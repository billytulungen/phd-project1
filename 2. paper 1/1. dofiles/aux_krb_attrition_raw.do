version 19
set more off
capture log close
log using "2. log/aux_krb_attrition_raw.log", replace text

cd "/Users/billytulungen/PhD Project/2. paper 1"

di _dup(70) "="
di "KRB ATTRITION: RAW PODES 2003 vs BALANCED PANEL"
di _dup(70) "="

* ==============================================================================
* PART A: Raw PODES 2003 (N=68,816) — KRB distribution
*
* Strategy: krb_desa_raw.csv already has 68,816 rows keyed by id_parent_2003,
* which corresponds 1:1 with raw PODES 2003 village boundaries.
* Merge via podes2003_iddesa_gab.dta (iddesa_gab = id_parent_2003 equivalent).
* ==============================================================================

di _newline "--- PART A: Raw PODES 2003 — merge with KRB ---"

* Load raw PODES 2003 village IDs
use "00. rawdata/PODES/PODES 2003/podes2003_iddesa_gab.dta", clear
di "Raw PODES 2003 villages: " _N
rename iddesa_gab id_parent_2003

* Merge with KRB
merge 1:1 id_parent_2003 using "3. temp/_krb_raw_temp.dta", nogen
* (use temp file created below — build it first)

* Actually: load KRB CSV, save as temp, then merge
preserve
    import delimited "4. cleandata/krb_desa_raw.csv", ///
        clear varnames(1) stringcols(_all)
    destring krb_kelas_num, replace force
    gen byte in_krb_sample = (krb_kelas_num >= 3) if !missing(krb_kelas_num)
    keep id_parent_2003 krb_kelas_num in_krb_sample
    save "3. temp/_krb_raw_temp.dta", replace
restore

* Re-load and merge
use "00. rawdata/PODES/PODES 2003/podes2003_iddesa_gab.dta", clear
rename iddesa_gab id_parent_2003
merge 1:1 id_parent_2003 using "3. temp/_krb_raw_temp.dta"

di _newline "Merge status (raw PODES 2003 × KRB):"
tab _merge

* Count by KRB class
di _newline "KRB class distribution — Raw PODES 2003 (N=68,816):"
tab krb_kelas_num, missing

qui count
local n_raw = r(N)
qui count if in_krb_sample == 1
local n_raw_in = r(N)
qui count if in_krb_sample == 0
local n_raw_out = r(N)
qui count if missing(in_krb_sample)
local n_raw_mis = r(N)

local pct_raw_in  = `n_raw_in'  / `n_raw' * 100
local pct_raw_out = `n_raw_out' / `n_raw' * 100
local pct_raw_mis = `n_raw_mis' / `n_raw' * 100

di _newline "Summary — Raw PODES 2003:"
di "  Total villages (raw)       : " `n_raw'
di "  KRB kelas_num >= 3 (in)    : " `n_raw_in'  " (" %5.1f `pct_raw_in'  "%)"
di "  KRB kelas_num < 3  (out)   : " `n_raw_out' " (" %5.1f `pct_raw_out' "%)"
di "  KRB missing                : " `n_raw_mis' " (" %5.1f `pct_raw_mis' "%)"

* ==============================================================================
* PART B: Balanced panel (N=55,468) — KRB distribution
* ==============================================================================

di _newline(2) _dup(70) "-"
di "PART B: Balanced Panel — KRB distribution"
di _dup(70) "-"

use "4. cleandata/podes_mmi_b2003.dta", clear
keep if year_podes == 2003

qui count
local n_bal = r(N)
qui count if in_sample == 1
local n_bal_in = r(N)
qui count if in_sample == 0
local n_bal_out = r(N)
qui count if missing(in_sample)
local n_bal_mis = r(N)

local pct_bal_in  = `n_bal_in'  / `n_bal' * 100
local pct_bal_out = `n_bal_out' / `n_bal' * 100
local pct_bal_mis = `n_bal_mis' / `n_bal' * 100

di _newline "Summary — Balanced Panel (PODES 2003 wave):"
di "  Total villages (balanced)  : " `n_bal'
di "  in_sample == 1 (KRB >= 3)  : " `n_bal_in'  " (" %5.1f `pct_bal_in'  "%)"
di "  in_sample == 0 (KRB < 3)   : " `n_bal_out' " (" %5.1f `pct_bal_out' "%)"
di "  KRB missing                : " `n_bal_mis' " (" %5.1f `pct_bal_mis' "%)"

* ==============================================================================
* PART C: Comparison — attrition decomposition
* ==============================================================================

di _newline(2) _dup(70) "="
di "PART C: ATTRITION DECOMPOSITION"
di _dup(70) "="

* Loss from raw → balanced (cleaning attrition)
local loss_clean    = `n_raw'    - `n_bal'
local loss_clean_in = `n_raw_in' - `n_bal_in'    // loss of KRB>=3 villages in cleaning

* Loss from balanced → in-sample (KRB restriction)
local loss_krb = `n_bal_out' + `n_bal_mis'

* Total loss from raw to final analysis sample
local loss_total = `n_raw' - `n_bal_in'

local pct_clean    = `loss_clean'    / `n_raw' * 100
local pct_clean_in = `loss_clean_in' / `n_raw_in' * 100
local pct_krb      = `n_bal_out'     / `n_raw' * 100
local pct_total    = `loss_total'    / `n_raw' * 100

di _newline "Stage 1 — Cleaning & harmonization (raw → balanced panel):"
di "  Raw PODES 2003              : " `n_raw'
di "  Balanced panel              : " `n_bal'
di "  Villages lost               : " `loss_clean' " (" %5.1f `pct_clean' "% of raw)"
di ""
di "  Of KRB>=3 villages (raw→bal):"
di "    Raw KRB>=3                : " `n_raw_in'
di "    Balanced KRB>=3           : " `n_bal_in'
di "    KRB>=3 villages lost in cleaning: " `loss_clean_in' " (" %5.1f `pct_clean_in' "% of raw KRB>=3)"

di _newline "Stage 2 — KRB sample restriction (balanced → in-sample):"
di "  Balanced KRB>=3 (in_sample=1): " `n_bal_in'
di "  Dropped (KRB<3 or missing)  : " `n_bal_out' + `n_bal_mis' " (" %5.1f `pct_krb' "% of raw)"

di _newline "Total attrition (raw PODES 2003 → final analysis sample):"
di "  Raw PODES 2003              : " `n_raw'
di "  Final in-sample (KRB>=3)    : " `n_bal_in'
di "  Total loss                  : " `loss_total'
di "  ATTRITION RATE              : " %5.1f `pct_total' "%"

di _newline _dup(70) "="
di "DONE  $S_DATE  $S_TIME"
di _dup(70) "="

log close
