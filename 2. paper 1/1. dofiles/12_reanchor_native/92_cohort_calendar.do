********************************************************************************
* 92_cohort_calendar.do
* The finding the pooled ATT hides: cohort effects flip sign by CALENDAR wave.
*
* Usage: do "1. dofiles/12_reanchor_native/92_cohort_calendar.do"
*
* WHAT THE AUDIT FOUND. Reading the CS(2021) group-level tables of all three
* rebuilt versions and mapping each g-index back to the calendar wave it denotes:
*
*   first exposed at the 2018 wave : +0.0248*** (v2003) +0.0267** (v2008) +0.0308** (v2011)
*   first exposed at the 2021 wave : -0.0466*** (v2003) -0.0473*** (v2008) -0.0319*** (v2011)
*
* Both signs replicate across three anchors built on different boundary vintages
* and different samples. The pooled negative ATT is a weighted average of two
* opposite, individually significant cohort effects, and the negative one is
* measured across the COVID-era collapse in recorded conflict (the gate falls
* from 0.0402 at the 2018 wave to 0.0197 at 2021). An effect whose sign tracks
* the calendar wave in which it is MEASURED rather than the timing of exposure is
* the signature of period-shock confounding, not of a stable causal effect.
*
* This file makes that object reportable rather than buried, and asks the two
* questions that decide how much of the headline survives:
*   A. per-version cohort ATTs labelled by calendar wave, all in one table
*   B. does any pooled negative effect survive dropping the 2021 wave? the 2024
*      wave? both? If the answer is no, the pooled estimate is the COVID cell.
*
* Dropping a wave is not a neutral robustness check here: it removes a cohort
* from identification as well as a period, so the columns are reported side by
* side with their N and cohort counts rather than as one "preferred" number.
*
* Output: 5. output/tables/tab_cohort_calendar.csv
*         5. output/tables/tab_drop_period.csv
********************************************************************************
version 19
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
log using "2. log/92_cohort_calendar.log", replace text

local ANCHORS  "2003 2005 2008 2011"
local OUTCOMES "conflict_gate conflict_communal"
local ALLWAVES "2003 2005 2008 2011 2014 2018 2021 2024"

tempname C
postfile `C' str8 anchor str20 outcome int coh_wave double(att se p n_vill) ///
    using "3. temp/_cohort_calendar.dta", replace

tempname D
postfile `D' str8 anchor str20 outcome str16 sample double(b se p n_obs n_vill) ///
    using "3. temp/_drop_period.dta", replace

foreach A of local ANCHORS {

    local PANEL "4. cleandata/analysis_panel_v`A'.dta"
    capture confirm file "`PANEL'"
    if _rc {
        di as text _newline "[v`A'] not built — skipped"
        continue
    }

    * wave index -> calendar wave, for this version
    local WAVES ""
    foreach w of local ALLWAVES {
        if `w' >= `A' local WAVES "`WAVES' `w'"
    }

    di as text _newline(2) _dup(78) "="
    di as text "VERSION `A'   waves:`WAVES'"
    di as text _dup(78) "="

    foreach Y of local OUTCOMES {

        use "`PANEL'", clear
        keep if in_sample == 1
        capture confirm variable `Y'
        if _rc continue
        qui count if !mi(`Y')
        if r(N) == 0 continue
        capture unab BXW : bxw_*
        if _rc local BXW ""

        * ── A. cohort ATTs, labelled by the calendar wave they denote ─────────
        di as text _newline "  == [A] cohort ATTs — `Y' =="
        capture noisily csdid `Y', ivar(village_code) time(wave_num) gvar(g_wave) ///
            method(dripw) notyet long2
        if !_rc {
            capture noisily estat group
            if !_rc {
                matrix G = r(table)
                local names : colnames G
                foreach nm of local names {
                    * csdid names these Gk where k is the cohort's wave index
                    if substr("`nm'", 1, 1) != "G" continue
                    local gi = real(substr("`nm'", 2, .))
                    if mi(`gi') continue
                    * index 2 is the first panel wave, so word (gi-1) of WAVES
                    local pos = `gi' - 1
                    if `pos' < 1 continue
                    local cw : word `pos' of `WAVES'
                    if "`cw'" == "" continue
                    qui levelsof village_code if g_wave == `gi', local(gv)
                    local ngv : word count `gv'
                    local b  = G[1, colnumb(G, "`nm'")]
                    local se = G[2, colnumb(G, "`nm'")]
                    local p  = G[4, colnumb(G, "`nm'")]
                    di as text "    cohort wave `cw' (g=`gi'): " %9.5f `b' ///
                        " (" %7.5f `se' ")  p=" %6.4f `p' "  villages=" `ngv'
                    post `C' ("`A'") ("`Y'") (`cw') (`b') (`se') (`p') (`ngv')
                }
            }
        }

        * ── B. does the pooled effect survive dropping the COVID wave? ────────
        di as text _newline "  == [B] drop-period tests — `Y' =="
        foreach DROP in none 2021 2024 both {
            use "`PANEL'", clear
            keep if in_sample == 1
            capture unab BXW : bxw_*
            if _rc local BXW ""
            if "`DROP'" == "2021" drop if year_podes == 2021
            if "`DROP'" == "2024" drop if year_podes == 2024
            if "`DROP'" == "both" drop if inlist(year_podes, 2021, 2024)

            qui count if !mi(`Y')
            if r(N) == 0 continue
            qui reghdfe `Y' D_treat `BXW', absorb(village_code wave_num) vce(cluster village_code)
            local b = _b[D_treat]
            local se = _se[D_treat]
            local pv = 2*ttail(e(df_r), abs(`b'/`se'))
            qui levelsof village_code, local(vv)
            local nv : word count `vv'
            di as text "    drop=`DROP': " %9.5f `b' " (" %7.5f `se' ")  p=" %6.4f `pv' ///
                "  N=" e(N)
            post `D' ("`A'") ("`Y'") ("`DROP'") (`b') (`se') (`pv') (e(N)) (`nv')
        }
    }
}

postclose `C'
postclose `D'

di as text _newline(2) _dup(78) "="
di as text "COHORT ATT BY CALENDAR WAVE"
di as text _dup(78) "="
use "3. temp/_cohort_calendar.dta", clear
if _N > 0 {
    gen str3 sig = cond(p<0.01,"***", cond(p<0.05,"**", cond(p<0.10,"*","")))
    sort outcome coh_wave anchor
    list outcome coh_wave anchor att se p sig n_vill, noobs sepby(outcome coh_wave) abbrev(10)
    export delimited using "5. output/tables/tab_cohort_calendar.csv", replace
}

di as text _newline(2) _dup(78) "="
di as text "POOLED EFFECT, DROPPING LATE WAVES"
di as text _dup(78) "="
use "3. temp/_drop_period.dta", clear
if _N > 0 {
    sort outcome anchor sample
    list outcome anchor sample b se p n_obs, noobs sepby(outcome anchor) abbrev(10)
    export delimited using "5. output/tables/tab_drop_period.csv", replace
}

di as text _newline "Saved: 5. output/tables/tab_cohort_calendar.csv"
di as text "       5. output/tables/tab_drop_period.csv"
di as text _newline "==== 92_cohort_calendar DONE  $S_DATE $S_TIME ===="
log close
