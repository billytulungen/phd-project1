*==============================================================================
* zz_lead_placebo_panel.do
*
* PURPOSE
*   Falsification test for the panel-wide (across-village) earthquake-conflict
*   design: does FUTURE shaking predict conflict that has ALREADY been reported?
*
*   The PODES conflict item refers to a closed 12-month window ending 1 May of
*   the wave year. An earthquake after that date cannot affect conflict reported
*   in that window. A non-zero lead coefficient is therefore direct evidence of
*   confounding, and unlike a pre-trend test it does not rely on a
*   parallel-trends framing.
*
* PREREQUISITES
*   source /Users/billytulungen/gis-env/bin/activate
*   python3 "1. dofiles/diagnostics/zz_build_lead_exposure.py"
*     -> 3. temp/lead_exposure_nb2005.csv
*   3. temp/exposure_windowed_nb2005.csv  (built by the master; note its ID
*     column is NAMED id_parent_2003 but CARRIES 2005 values, per
*     12_reanchor2005/M1_dropin_2005_inputs.do)
*
* OUTPUT
*   2. log/zz_lead_placebo_panel.log
*   5. output/tables/tab_lead_placebo_panel.csv
*
* READ THIS BEFORE INTERPRETING
*   Band naming, all relative to the enumeration date E = 1 May of the wave year:
*     d6_f2  event in (E+12mo, E+24mo]   FUTURE  - must be zero
*     d6_f1  event in (E,      E+12mo]   FUTURE  - must be zero
*     d6_w0  event in (E-12mo, E]        the SAME window the outcome asks about
*     d6_w1  event in (E-24mo, E-12mo]
*     d6_w2  event in (E-36mo, E-24mo]
*     d6_w3  event in (E-48mo, E-36mo]
*==============================================================================

version 19
clear all
set more off
* Akar proyek: hormati variabel lingkungan PROJECT_ROOT bila diset, jika tidak
* pakai jalur penulis. Ditambahkan 2026-08-25 supaya replikator tidak perlu
* menyunting ratusan berkas. CATATAN: Stata membaca env lewat sintaks
* `: environment NAMA`; "$PROJECT_ROOT" adalah makro global Stata, bukan env.
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
cap log close
log using "2. log/zz_lead_placebo_panel.log", replace text

local OUTCOMES conflict_gate conflict_intergroup conflict_desa conflict_warga

*------------------------------------------------------------------ backward bands
import delimited using "3. temp/exposure_windowed_nb2005.csv", clear varnames(1)
* The ID column is named for the 2003 anchor but holds 2005 parent IDs.
tostring id_parent_2003, gen(id_parent_2005) format(%10.0f) force
drop id_parent_2003
keep id_parent_2005 year_podes d6_w0 d6_w1 d6_w2 d6_w3
tempfile back
save `back'

*------------------------------------------------------------------ forward bands
import delimited using "3. temp/lead_exposure_nb2005.csv", clear varnames(1)
tostring id_parent_2005, replace format(%10.0f) force
tempfile fwd
save `fwd'

*------------------------------------------------------------------ panel
use "4. cleandata/analysis_panel_nb2005.dta", clear
merge 1:1 id_parent_2005 year_podes using `back', keep(1 3) gen(_mback)
merge 1:1 id_parent_2005 year_podes using `fwd',  keep(1 3) gen(_mfwd)

* Unmatched village-waves had no event in any band. Zero-fill mirrors the rule in
* 06_build_exposure_windowed_p2005.py:60 and 00b_build_analysis_panel_nb2005.do:95-96.
* NOTE this is the same convention that conflates "outside every footprint" with
* "no ShakeMap exists" -- see research_design/01_measurement_audit.md.
foreach v of varlist d6_w0 d6_w1 d6_w2 d6_w3 d6_f1 d6_f2 {
    replace `v' = 0 if missing(`v')
}
di as txt "  backward merge unmatched: " %5.2f 100*(_mback==1) "%"
qui count if _mback == 1
di as txt "  backward unmatched rows : " r(N)
qui count if _mfwd == 1
di as txt "  forward  unmatched rows : " r(N)

egen vid = group(id_parent_2005)
egen wid = group(year_podes)

* Villages with no backward exposure in this wave, used to rule out the mechanical
* story that lead exposure merely proxies past exposure via aftershock sequences.
gen byte anypast = (d6_w0==1 | d6_w1==1 | d6_w2==1 | d6_w3==1)

* postfile always writes Stata format regardless of extension; export at the end.
tempfile POSTOUT
tempname P
postfile `P' str24 outcome str12 sample str8 term double(b se p) ///
    double jointp long N using `POSTOUT', replace

*------------------------------------------------------------------ estimation
foreach spec in full nopast no2021 {

    if "`spec'" == "full"   local IF ""
    if "`spec'" == "nopast" local IF "if anypast == 0"
    if "`spec'" == "no2021" local IF "if year_podes != 2021"

    if "`spec'" == "nopast" local RHS "d6_f2 d6_f1"
    else                    local RHS "d6_f2 d6_f1 d6_w0 d6_w1 d6_w2 d6_w3"

    di ""
    di as res "==================================================================="
    di as res "SAMPLE: `spec'   RHS: `RHS'"
    di as res "==================================================================="

    foreach y of local OUTCOMES {
        qui reghdfe `y' `RHS' `IF', absorb(vid wid) vce(cluster vid)
        local N = e(N)
        local df = e(df_r)

        qui test d6_f1 d6_f2
        local jp = r(p)

        di as txt "---------- `y'  (N = `N') ----------"
        foreach t of local RHS {
            local b  = _b[`t']
            local se = _se[`t']
            local p  = 2*ttail(`df', abs(`b'/`se'))
            di as txt "   `t' : b = " as res %9.5f `b' ///
               as txt "   se = " as res %8.5f `se' as txt "   p = " as res %6.3f `p'
            post `P' ("`y'") ("`spec'") ("`t'") (`b') (`se') (`p') (`jp') (`N')
        }
        di as txt "   JOINT test of the two FUTURE terms: p = " as res %6.4f `jp'
        if `jp' < 0.05 di as err "   >>> LEAD PLACEBO REJECTS <<<"
    }
}

postclose `P'

use `POSTOUT', clear
order outcome sample term b se p jointp N
export delimited using "5. output/tables/tab_lead_placebo_panel.csv", replace

di ""
di as txt "Table written to 5. output/tables/tab_lead_placebo_panel.csv (`=_N' rows)"
log close
