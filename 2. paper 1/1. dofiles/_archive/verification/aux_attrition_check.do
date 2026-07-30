version 19
unicode encoding set "utf-8"
set more off
capture log close
log using "2. log/aux_attrition_check.log", replace text

cd "/Users/billytulungen/PhD Project/2. paper 1"

di as text _newline(2) _dup(70) "="
di as text "ATTRITION & MATCH RATE DIAGNOSTICS — BASELINE 2003"
di as text _dup(70) "="

* ==============================================================================
* PART A: Overall panel structure — baseline 2003
* ==============================================================================

use "4. cleandata/podes_mmi_b2003.dta", clear

di as text _newline "--- PART A: Overall panel structure ---"
xtset village_code year_podes
qui bysort village_code: gen _nwaves = _N
qui bysort village_code: gen _tag = (_n == 1)

di as text "Total obs              : " _N
quietly count if _tag == 1
di as text "Total unique villages  : " r(N)
quietly count if in_sample == 1 & _tag == 1
di as text "In-sample villages (KRB >= 3): " r(N)
quietly count if in_sample == 0 & _tag == 1
di as text "Out-of-sample villages: " r(N)
quietly count if missing(in_sample) & _tag == 1
di as text "KRB missing (in_sample=.): " r(N)

di as text _newline "Wave distribution:"
tab year_podes

di as text _newline "Waves per village (full vs. unbalanced):"
tab _nwaves if _tag == 1

drop _tag _nwaves


* ==============================================================================
* PART B: KRB attrition — PODES 2003 wave only
*   Attrition = villages present in PODES 2003 wave but excluded by KRB restriction
* ==============================================================================

di as text _newline(2) _dup(70) "-"
di as text "PART B: KRB Restriction — Attrition from PODES 2003 wave"
di as text _dup(70) "-"

keep if year_podes == 2002    // PODES 2003 wave stored as year_podes=2002 (Aug 2002 field)

qui count
local n_total_2003 = r(N)
qui count if in_sample == 1
local n_insample_2003 = r(N)
qui count if in_sample == 0
local n_outsample_2003 = r(N)
qui count if missing(in_sample)
local n_missing_2003 = r(N)

local pct_in  = `n_insample_2003'  / `n_total_2003' * 100
local pct_out = `n_outsample_2003' / `n_total_2003' * 100
local pct_mis = `n_missing_2003'   / `n_total_2003' * 100

di as text ""
di as text "PODES 2003 wave (field year 2002):"
di as text "  Total villages in wave     : " `n_total_2003'
di as text "  in_sample == 1 (KRB >= 3) : " `n_insample_2003' " (" %5.1f `pct_in'  "%)"
di as text "  in_sample == 0 (KRB < 3)  : " `n_outsample_2003' " (" %5.1f `pct_out' "%)"
di as text "  in_sample missing          : " `n_missing_2003'   " (" %5.1f `pct_mis' "%)"
di as text ""
di as text "  ATTRITION RATE (KRB restriction): " %5.1f `pct_out' "% of PODES 2003 villages excluded"


* ==============================================================================
* PART C: KRB attrition by PROVINCE — which provinces drop the most
* ==============================================================================

di as text _newline(2) _dup(70) "-"
di as text "PART C: KRB Attrition by Province (PODES 2003 wave)"
di as text _dup(70) "-"

* Summarise by province: total, in-sample, out-of-sample, % dropped
preserve
    gen byte _out = (in_sample == 0)
    gen byte _in  = (in_sample == 1)
    gen byte _mis = missing(in_sample)

    collapse (count) n_total = village_code ///
             (sum)   n_in    = _in ///
                     n_out   = _out ///
                     n_mis   = _mis, ///
        by(prov_id_2003)

    gen pct_in  = n_in  / n_total * 100
    gen pct_out = n_out / n_total * 100

    sort pct_out

    * Show all provinces, sorted by highest drop rate
    di as text ""
    di as text "  prov_id | n_total | n_in | n_out | n_missing | pct_in | pct_dropped"
    di as text "  " _dup(68) "-"
    forval i = 1 / `=_N' {
        local pid = prov_id_2003[`i']
        local nt  = n_total[`i']
        local ni  = n_in[`i']
        local no  = n_out[`i']
        local nm  = n_mis[`i']
        local pi  = pct_in[`i']
        local po  = pct_out[`i']
        di as text "  " %4.0f `pid' "      | " %7.0f `nt' " | " %4.0f `ni' " | " ///
            %5.0f `no' " | " %9.0f `nm' " | " %6.1f `pi' "% | " %6.1f `po' "%"
    }
restore


* ==============================================================================
* PART D: Drop concentration — top 10 provinces by absolute number dropped
* ==============================================================================

di as text _newline(2) _dup(70) "-"
di as text "PART D: Top 10 Provinces by Number of Villages Dropped (KRB < 3)"
di as text _dup(70) "-"

preserve
    gen byte _out = (in_sample == 0)
    gen byte _in  = (in_sample == 1)

    collapse (count) n_total = village_code ///
             (sum)   n_in = _in n_out = _out, ///
        by(prov_id_2003)

    gen pct_out = n_out / n_total * 100
    gsort -n_out

    di as text ""
    di as text "  Rank | prov_id | n_dropped | n_total | pct_dropped"
    di as text "  " _dup(50) "-"
    local rank = 1
    forval i = 1 / `=min(_N, 10)' {
        local pid = prov_id_2003[`i']
        local no  = n_out[`i']
        local nt  = n_total[`i']
        local po  = pct_out[`i']
        di as text "  " %4.0f `rank' " | " %7.0f `pid' " | " %9.0f `no' " | " ///
            %7.0f `nt' " | " %6.1f `po' "%"
        local ++rank
    }
restore


* ==============================================================================
* PART E: MMI match rate — how many PODES 2003 (in-sample) villages
*         have non-missing L1/L2/L3 treatment
* ==============================================================================

di as text _newline(2) _dup(70) "-"
di as text "PART E: MMI Treatment Match Rate (in-sample villages, PODES 2003 wave)"
di as text _dup(70) "-"

keep if in_sample == 1

qui count
local n_in = r(N)

foreach lag in 1 2 3 {
    qui count if !missing(L`lag'_mmi_mean)
    local n_nonmis = r(N)
    qui count if missing(L`lag'_mmi_mean)
    local n_mis = r(N)
    local pct_match = `n_nonmis' / `n_in' * 100
    local pct_miss  = `n_mis'    / `n_in' * 100
    di as text "  L`lag'_mmi_mean: matched=" `n_nonmis' " (" %5.1f `pct_match' "%)  " ///
        "missing=" `n_mis' " (" %5.1f `pct_miss' "%)"
}

di as text ""
di as text "  NOTE: L3 missing for PODES 2003 wave is expected."
di as text "  field_year=2002 → L3 lookup year=1999, outside USGS ShakeMap coverage (2000–2024)."

di as text ""
di as text "  Treatment shares (in-sample, PODES 2003 wave):"
foreach lag in 1 2 3 {
    qui sum L`lag'_D_mmi6 if !missing(L`lag'_D_mmi6)
    di as text "  L`lag'_D_mmi6 = 1: " %5.1f r(mean)*100 "% of non-missing obs (N=" r(N) ")"
}


* ==============================================================================
* PART F: Conflict outcome — PODES 2003 wave, in-sample
* ==============================================================================

di as text _newline(2) _dup(70) "-"
di as text "PART F: Conflict outcome — PODES 2003 wave, in-sample"
di as text _dup(70) "-"

qui sum conflict_any if !missing(conflict_any)
di as text "  conflict_any: mean=" %6.4f r(mean) "  N=" r(N) "  missing=" `n_in' - r(N)

di as text _newline(2) _dup(70) "="
di as text "DIAGNOSTICS COMPLETE  $S_DATE  $S_TIME"
di as text _dup(70) "="

log close
