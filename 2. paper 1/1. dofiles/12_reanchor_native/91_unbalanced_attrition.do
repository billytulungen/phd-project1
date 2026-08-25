********************************************************************************
* 91_unbalanced_attrition.do
* Is the result an artefact of requiring villages to appear in EVERY wave?
*
* Usage: do "1. dofiles/12_reanchor_native/91_unbalanced_attrition.do"
*
* THE REFEREE'S QUESTION. Each version keeps only villages observed in all of
* its waves, so v2003 demands eight appearances and v2011 only five. Retention
* therefore differs a lot by version (87.7% for v2003 against 97.7% for v2011).
* If the villages that drop out differ systematically in exposure, the balanced
* estimates are conditioned on a post-treatment outcome and the comparison
* across versions confounds attrition with the anchor choice.
*
* WHAT THIS FILE DOES, per version:
*   1. rebuilds the estimation ingredients on the UNBALANCED panel, which holds
*      every village that appears in at least one wave;
*   2. re-estimates the same specifications and puts them next to the balanced
*      ones, so the two are read on the same page;
*   3. tests attrition selectivity directly: is dropping out related to ever
*      being exposed, and does the treated share differ between the villages
*      that stay and the ones that go?
*
* Note on exposure variables. The unbalanced panel does not carry the MMI lags,
* which are built in 12b for the balanced panel only. That is not a limitation
* here: the absorbing treatment D_treat needs only the first-exposure cohort
* (firstexp) and the wave index, both of which are available for every village.
* The lag-based specifications stay balanced-only and are not the subject of
* this check.
*
* Output: 5. output/tables/tab_unbalanced_attrition.csv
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
log using "2. log/91_unbalanced_attrition.log", replace text

local ANCHORS "2003 2005 2008 2011"
local OUTCOMES "conflict_gate conflict_communal"

tempname P
postfile `P' str8 anchor str12 sample str20 outcome ///
    double(b se p n_obs n_vill) using "3. temp/_unbal.dta", replace

tempname Q
postfile `Q' str8 anchor double(n_vill_unbal n_vill_bal retention ///
    treatshare_bal treatshare_dropped diff_p) using "3. temp/_attrition.dta", replace

foreach A of local ANCHORS {

    local UNB "4. cleandata/podes_panel_p`A'_unbalanced.dta"
    local BAL "4. cleandata/analysis_panel_v`A'.dta"
    capture confirm file "`UNB'"
    if _rc {
        di as error _newline "[v`A'] `UNB' missing — skipped"
        continue
    }
    capture confirm file "`BAL'"
    if _rc {
        di as error _newline "[v`A'] `BAL' missing — skipped"
        continue
    }

    di as text _newline(2) _dup(78) "="
    di as text "VERSION `A'"
    di as text _dup(78) "="

    local KEY "id_parent_`A'"

    * ── baseline controls, derived for EVERY village, not borrowed ─────────────
    * Borrowing b0_* from the balanced panel silently defeats the whole exercise:
    * villages outside the balanced set get no baseline, so the controlled
    * regression drops them and collapses back to the balanced sample. (That is
    * exactly what happened on the first run: unbal_ctrl came out identical to
    * bal_ctrl down to the last digit.) So rebuild the baseline the way 00b does,
    * from podes_panel_harmonized through the anchor bridge, which covers every
    * village the crosswalk knows about.
    local PREWAVE = cond(`A' == 2008, 2005, cond(`A' == 2011, 2008, 2002))
    preserve
        import delimited "3. temp/chain_crosswalk_to_`A'.csv", clear stringcols(_all)
        keep id_parent_2003 `KEY'
        drop if mi(id_parent_2003) | mi(`KEY')
        duplicates drop
        tempfile bridge
        qui save `bridge'

        use "4. cleandata/podes_panel_harmonized.dta", clear
        keep if year_podes == `PREWAVE'
        keep id_parent_2003 any_hh_elec rd_asph internet police pusk_avail ///
             n_schl_prm dist_district_cap
        collapse (mean) any_hh_elec rd_asph internet police pusk_avail ///
             n_schl_prm dist_district_cap, by(id_parent_2003)
        tempfile cpre
        qui save `cpre'

        use `bridge', clear
        merge m:1 id_parent_2003 using `cpre', keep(master match) nogenerate
        collapse (mean) any_hh_elec rd_asph internet police pusk_avail ///
             n_schl_prm dist_district_cap, by(`KEY')
        foreach v in any_hh_elec rd_asph internet police pusk_avail ///
                     n_schl_prm dist_district_cap {
            rename `v' b0_`v'
        }
        tempfile b0
        qui save `b0'
    restore

    * ── the set of villages that survive into the balanced panel ───────────────
    preserve
        use "`BAL'", clear
        keep `KEY'
        duplicates drop `KEY', force
        gen byte in_balanced = 1
        tempfile balset
        qui save `balset'
        qui count
        local nbal = r(N)
    restore

    * ── build the unbalanced estimation panel ──────────────────────────────────
    use "`UNB'", clear
    qui count
    di as text "  unbalanced rows: " r(N)

    * in_sample from the native KRB join
    preserve
        import delimited "4. cleandata/krb_flag_native_b`A'.csv", clear ///
            stringcols(1) varnames(1)
        destring in_sample, replace force
        keep `KEY' in_sample
        replace `KEY' = string(real(`KEY'), "%010.0f") if !mi(real(`KEY'))
        duplicates drop `KEY', force
        tempfile krb
        qui save `krb'
    restore
    merge m:1 `KEY' using `krb', keep(master match) nogenerate

    * first-exposure cohort
    merge m:1 `KEY' using "3. temp/firstexp_windowed_p`A'.dta", ///
        keepusing(g_wave) keep(master match) nogenerate
    replace g_wave = 0 if mi(g_wave)

    * wave index, same convention as 00b (first panel wave = 2)
    local ALLWAVES "2003 2005 2008 2011 2014 2018 2021 2024"
    gen wave_num = .
    local i = 1
    foreach w of local ALLWAVES {
        if `w' >= `A' {
            local i = `i' + 1
            qui replace wave_num = `i' if year_podes == `w'
        }
    }
    drop if mi(wave_num)
    gen byte D_treat = (wave_num >= g_wave & g_wave > 0)

    merge m:1 `KEY' using `b0', keep(master match) nogenerate
    merge m:1 `KEY' using `balset', keep(master match) nogenerate
    replace in_balanced = 0 if mi(in_balanced)

    egen village_code = group(`KEY')

    * baseline x wave, built the same way 00b does
    local CTRL "any_hh_elec rd_asph internet police pusk_avail n_schl_prm dist_district_cap"
    local LASTW = `i'
    local BXW ""
    foreach v of local CTRL {
        capture confirm variable b0_`v'
        if _rc continue
        forvalues w = 3/`LASTW' {
            qui gen double bxw_`v'_`w' = b0_`v' * (wave_num == `w')
            local BXW "`BXW' bxw_`v'_`w'"
        }
    }

    keep if in_sample == 1
    qui count
    di as text "  unbalanced, in_sample rows: " r(N)

    * ── attrition selectivity, at village level ────────────────────────────────
    preserve
        bysort `KEY': keep if _n == 1
        qui count
        local nunb = r(N)
        gen byte ever_exposed = (g_wave > 0 & !mi(g_wave))
        qui summ ever_exposed if in_balanced == 1
        local ts_bal = r(mean)
        qui summ ever_exposed if in_balanced == 0
        local ts_drop = r(mean)
        qui ttest ever_exposed, by(in_balanced)
        local pdiff = r(p)
        di as text "  villages (unbalanced, in_sample): " `nunb'
        di as text "  ever-exposed share, kept    : " %6.4f `ts_bal'
        di as text "  ever-exposed share, dropped : " %6.4f `ts_drop'
        di as text "  difference p-value          : " %6.4f `pdiff'
        post `Q' ("`A'") (`nunb') (`nbal') (`nbal'/`nunb') ///
                 (`ts_bal') (`ts_drop') (`pdiff')
    restore

    * ── estimates on the UNBALANCED panel ──────────────────────────────────────
    foreach y of local OUTCOMES {
        capture confirm variable `y'
        if _rc continue
        qui count if !mi(`y')
        if r(N) == 0 continue

        di as text _newline "  -- [`y'] UNBALANCED --"
        qui reghdfe `y' D_treat, absorb(village_code wave_num) vce(cluster village_code)
        di as text "     m0  b=" %9.5f _b[D_treat] " se=" %8.5f _se[D_treat] " N=" e(N)
        post `P' ("`A'") ("unbalanced") ("`y'") (_b[D_treat]) (_se[D_treat]) ///
            (2*ttail(e(df_r), abs(_b[D_treat]/_se[D_treat]))) (e(N)) (`nunb')

        if "`BXW'" != "" {
            qui reghdfe `y' D_treat `BXW', absorb(village_code wave_num) vce(cluster village_code)
            di as text "     m0c b=" %9.5f _b[D_treat] " se=" %8.5f _se[D_treat] " N=" e(N)
            post `P' ("`A'") ("unbal_ctrl") ("`y'") (_b[D_treat]) (_se[D_treat]) ///
                (2*ttail(e(df_r), abs(_b[D_treat]/_se[D_treat]))) (e(N)) (`nunb')
        }
    }

    * ── the same specifications on the BALANCED panel, for the side-by-side ────
    use "`BAL'", clear
    keep if in_sample == 1
    capture unab BXWB : bxw_*
    if _rc local BXWB ""
    foreach y of local OUTCOMES {
        capture confirm variable `y'
        if _rc continue
        qui count if !mi(`y')
        if r(N) == 0 continue
        di as text _newline "  -- [`y'] BALANCED --"
        qui reghdfe `y' D_treat, absorb(village_code wave_num) vce(cluster village_code)
        di as text "     m0  b=" %9.5f _b[D_treat] " se=" %8.5f _se[D_treat] " N=" e(N)
        post `P' ("`A'") ("balanced") ("`y'") (_b[D_treat]) (_se[D_treat]) ///
            (2*ttail(e(df_r), abs(_b[D_treat]/_se[D_treat]))) (e(N)) (`nbal')
        if "`BXWB'" != "" {
            qui reghdfe `y' D_treat `BXWB', absorb(village_code wave_num) vce(cluster village_code)
            di as text "     m0c b=" %9.5f _b[D_treat] " se=" %8.5f _se[D_treat] " N=" e(N)
            post `P' ("`A'") ("bal_ctrl") ("`y'") (_b[D_treat]) (_se[D_treat]) ///
                (2*ttail(e(df_r), abs(_b[D_treat]/_se[D_treat]))) (e(N)) (`nbal')
        }
    }
}

postclose `P'
postclose `Q'

di as text _newline(2) _dup(78) "="
di as text "ATTRITION SELECTIVITY"
di as text _dup(78) "="
use "3. temp/_attrition.dta", clear
list, noobs abbrev(18)
export delimited using "5. output/tables/tab_attrition_selectivity.csv", replace

di as text _newline(2) _dup(78) "="
di as text "BALANCED vs UNBALANCED ESTIMATES"
di as text _dup(78) "="
use "3. temp/_unbal.dta", clear
gen byte ord = cond(sample=="balanced",1, cond(sample=="unbalanced",2, cond(sample=="bal_ctrl",3,4)))
sort outcome anchor ord
list anchor sample outcome b se p n_obs n_vill, noobs sepby(outcome anchor) abbrev(12)
export delimited using "5. output/tables/tab_unbalanced_attrition.csv", replace

di as text _newline "Saved: 5. output/tables/tab_unbalanced_attrition.csv"
di as text "       5. output/tables/tab_attrition_selectivity.csv"
di as text _newline "==== 91_unbalanced_attrition DONE  $S_DATE $S_TIME ===="
log close
