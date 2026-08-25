********************************************************************************
* zz_v2003_break_test.do
* Is v2003's POSITIVE communal effect real, or the 2002 questionnaire break?
*
* THE PUZZLE. On the 2003 anchor, CS(2021) gives conflict_communal ATT = +0.0072
* (p=0.001) while conflict_gate gives -0.0148 (p=0.003). Same villages, same
* treatment, opposite signs.
*
* THE SUSPECT. conflict_communal at wave 2003 is 0.0398 against 0.0183 at 2005,
* a fall of more than half. That is a definitional break, not a behavioural one:
*   - the 2003 gate v1703 asks about "konflik" generally, not "perkelahian massal"
*   - subtypes come from v1704a, a SINGLE-CHOICE "most frequent type" item, so a
*     village with several co-occurring types reports one
*   - from 2008 the subtypes are per-type counts, so co-occurrence is captured
* Cohort 3, first exposed by May 2005, is the December 2004 Aceh earthquake and
* holds 16.9% of all rows. Its treatment timing sits exactly on the break. A
* wave FE absorbs the level shift for everyone, but not a shift that lines up
* with when a large cohort switches from untreated to treated.
*
* THE TEST. Re-estimate communal with wave 2003 dropped. If the positive sign is
* the break, it should weaken sharply or reverse toward the other versions'
* negative estimates. If it survives on 2005-2024 alone, the break is not the
* explanation and the positive result has to be taken seriously.
*
* Column 4 is the reference point: the same 2005-2024 window but on 2005
* boundaries, which is what v2005 estimates. Comparing columns 3 and 4 isolates
* the boundary vintage from the sample window.
*
* Output: 5. output/tables/tab_v2003_break_test.csv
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
log using "2. log/zz_v2003_break_test.log", replace text

di _dup(78) "="
di "v2003 definitional-break test   $S_DATE $S_TIME"
di _dup(78) "="

tempname P
postfile `P' str28 spec str20 outcome double(b se p n_obs) ///
    using "3. temp/_v2003_break.dta", replace

* ── A. v2003, full 8 waves ───────────────────────────────────────────────────
use "4. cleandata/analysis_panel_v2003.dta", clear
keep if in_sample == 1
capture unab BXW : bxw_*
if _rc local BXW ""

foreach y in conflict_communal conflict_gate {
    di as text _newline "== [A] v2003 all waves — `y' =="
    qui reghdfe `y' D_treat `BXW', absorb(village_code wave_num) vce(cluster village_code)
    di "   TWFE b=" %9.5f _b[D_treat] " se=" %8.5f _se[D_treat] " N=" e(N)
    post `P' ("A_v2003_allwaves") ("`y'") (_b[D_treat]) (_se[D_treat]) ///
             (2*ttail(e(df_r), abs(_b[D_treat]/_se[D_treat]))) (e(N))
}

* ── B. v2003, wave 2003 dropped ──────────────────────────────────────────────
* The anchor wave goes, so wave_num now starts at 3. Relative time is unaffected
* (it is wave_num - g_wave), and cohort 2 villages simply have no pre-period.
preserve
    drop if year_podes == 2003
    foreach y in conflict_communal conflict_gate {
        di as text _newline "== [B] v2003 DROP wave 2003 — `y' =="
        qui reghdfe `y' D_treat `BXW', absorb(village_code wave_num) vce(cluster village_code)
        di "   TWFE b=" %9.5f _b[D_treat] " se=" %8.5f _se[D_treat] " N=" e(N)
        post `P' ("B_v2003_drop2003") ("`y'") (_b[D_treat]) (_se[D_treat]) ///
                 (2*ttail(e(df_r), abs(_b[D_treat]/_se[D_treat]))) (e(N))

        di as text "   CS(2021), not-yet-treated:"
        capture noisily csdid `y', ivar(village_code) time(wave_num) gvar(g_wave) ///
            method(dripw) notyet long2
        if !_rc {
            capture noisily estat simple
            if !_rc {
                matrix T = r(table)
                di "   CS ATT=" %9.5f T[1,1] " se=" %8.5f T[2,1] " p=" %6.4f T[4,1]
                post `P' ("B_v2003_drop2003_CS") ("`y'") (T[1,1]) (T[2,1]) (T[4,1]) (e(N))
            }
            capture noisily estat pretrend
            if !_rc di "   pre-trend chi2(" r(df) ")=" %7.3f r(chi2) " p=" %6.4f r(p)
        }
    }
restore

* ── C. wave-by-wave outcome levels, to show the break plainly ────────────────
di as text _newline "== [C] outcome means by wave (in_sample) =="
tabstat conflict_communal conflict_gate conflict_any, by(year_podes) ///
    stat(mean n) format(%9.4f)

* ── D. the same window on 2005 boundaries, for contrast ──────────────────────
capture confirm file "4. cleandata/analysis_panel_v2005.dta"
if !_rc {
    use "4. cleandata/analysis_panel_v2005.dta", clear
    keep if in_sample == 1
    capture unab BXW5 : bxw_*
    if _rc local BXW5 ""
    foreach y in conflict_communal conflict_gate {
        capture confirm variable `y'
        if _rc continue
        di as text _newline "== [D] v2005 (2005 bdry, 2005-2024) — `y' =="
        qui reghdfe `y' D_treat `BXW5', absorb(village_code wave_num) vce(cluster village_code)
        di "   TWFE b=" %9.5f _b[D_treat] " se=" %8.5f _se[D_treat] " N=" e(N)
        post `P' ("D_v2005_reference") ("`y'") (_b[D_treat]) (_se[D_treat]) ///
                 (2*ttail(e(df_r), abs(_b[D_treat]/_se[D_treat]))) (e(N))
    }
}
else di as text _newline "[D] analysis_panel_v2005.dta not built yet — reference column skipped"

postclose `P'

use "3. temp/_v2003_break.dta", clear
list, noobs sepby(spec) abbrev(20)
export delimited using "5. output/tables/tab_v2003_break_test.csv", replace
di as text _newline "Saved: 5. output/tables/tab_v2003_break_test.csv"
log close
