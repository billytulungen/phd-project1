********************************************************************************
* 93_pretrend_levels.do
* Is the t-2 violation an ELEVATION at t-2, or a DIP at t-1?
*
* Usage: do "1. dofiles/12_reanchor_native/93_pretrend_levels.do"
*
* WHY THIS IS THE QUESTION. Sun-Abraham, the CS lead coefficients and the dCdH
* placebo all reject parallel trends the same way in every version: g_Tm2 is
* positive and significant while g_Tm3 sits at zero. That is a SPIKE, not a
* trend, and every one of those estimators normalises to the period before
* treatment. Against a t-1 reference, "positive at t-2" is observationally
* identical to two very different worlds:
*
*   (a) conflict is genuinely ELEVATED at t-2 and falls back on its own. Then
*       part of the measured post-treatment decline is mean reversion and the
*       effect is OVERSTATED.
*   (b) conflict DIPS at t-1, the reference period itself. Then every other
*       coefficient is measured against an artificially low base and the effect
*       is UNDERSTATED.
*
* The bias runs in opposite directions, so nothing can be concluded from the
* coefficients alone. Only the RAW LEVELS distinguish them, which is what this
* file tabulates: the outcome level of the treated cohorts at each event time,
* next to the level of villages not yet treated in the same calendar wave.
*
* READING THE OUTPUT. Compare the treated level at rel = -3, -2, -1.
*   level(-2) clearly above BOTH level(-3) and level(-1)  -> spike, case (a)
*   level(-1) clearly below BOTH level(-3) and level(-2)  -> dip, case (b)
*   both moving together with the control column          -> a period effect,
*                                                            not a pre-trend
* The control column is what separates the third possibility from the first two:
* if not-yet-treated villages move in step, the swing is calendar time, not
* anything about the treated group.
*
* Output: 5. output/tables/tab_pretrend_levels.csv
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
log using "2. log/93_pretrend_levels.log", replace text

local ANCHORS  "2003 2005 2008 2011"
local OUTCOMES "conflict_gate conflict_communal"

tempname L
postfile `L' str8 anchor str20 outcome int rel ///
    double(m_treat n_treat m_ctrl n_ctrl diff) ///
    using "3. temp/_pretrend_levels.dta", replace

foreach A of local ANCHORS {

    local PANEL "4. cleandata/analysis_panel_v`A'.dta"
    capture confirm file "`PANEL'"
    if _rc {
        di as text _newline "[v`A'] not built — skipped"
        continue
    }

    di as text _newline(2) _dup(78) "="
    di as text "VERSION `A'"
    di as text _dup(78) "="

    foreach Y of local OUTCOMES {

        use "`PANEL'", clear
        keep if in_sample == 1
        capture confirm variable `Y'
        if _rc continue
        qui count if !mi(`Y')
        if r(N) == 0 continue

        * Event time. Only villages treated INSIDE the panel have one; cohort 2
        * (already treated at the anchor wave) has no pre-period and is excluded,
        * exactly as `notyet` excludes it in the estimators.
        gen int rel = wave_num - g_wave if g_wave > 2 & !mi(g_wave)

        di as text _newline "  ---- `Y' ----"
        di as text "   rel   treated mean      N        not-yet mean      N        diff"

        forvalues r = -4/3 {
            * treated cohorts at this event time
            qui summ `Y' if rel == `r'
            if r(N) == 0 continue
            local mt = r(mean)
            local nt = r(N)

            * Not-yet-treated benchmark: villages whose own first exposure is
            * still ahead of them, observed in the SAME calendar waves as the
            * treated cells above. Restricting to the same waves is what makes
            * the two columns comparable; a raw never-treated mean would mix
            * different calendar periods and hide exactly the period effect we
            * are trying to detect.
            qui levelsof wave_num if rel == `r', local(wv)
            local wcond ""
            foreach w of local wv {
                local wcond "`wcond' | wave_num == `w'"
            }
            local wcond = substr("`wcond'", 3, .)
            qui summ `Y' if (g_wave == 0 | wave_num < g_wave) & (`wcond')
            local mc = r(mean)
            local nc = r(N)

            local df = `mt' - `mc'
            di as text "  " %4.0f `r' "   " %10.5f `mt' "  " %8.0f `nt' ///
                "     " %10.5f `mc' "  " %8.0f `nc' "   " %9.5f `df'
            post `L' ("`A'") ("`Y'") (`r') (`mt') (`nt') (`mc') (`nc') (`df')
        }
    }
}

postclose `L'

* ── verdict per version-outcome ──────────────────────────────────────────────
use "3. temp/_pretrend_levels.dta", clear
if _N == 0 {
    di as error "no rows produced"
    log close
    exit 459
}

di as text _newline(2) _dup(78) "="
di as text "VERDICT: spike at t-2, or dip at t-1?"
di as text _dup(78) "="
di as text "  Compares the treated level at rel -3, -2, -1 and the same three"
di as text "  cells of the not-yet-treated column."
di as text ""

levelsof anchor, local(AA)
foreach a of local AA {
    levelsof outcome if anchor == "`a'", local(YY)
    foreach y of local YY {
        qui summ m_treat if anchor=="`a'" & outcome=="`y'" & rel==-3
        local t3 = r(mean)
        qui summ m_treat if anchor=="`a'" & outcome=="`y'" & rel==-2
        local t2 = r(mean)
        qui summ m_treat if anchor=="`a'" & outcome=="`y'" & rel==-1
        local t1 = r(mean)
        qui summ m_ctrl if anchor=="`a'" & outcome=="`y'" & rel==-2
        local c2 = r(mean)
        qui summ m_ctrl if anchor=="`a'" & outcome=="`y'" & rel==-1
        local c1 = r(mean)
        if mi(`t3') | mi(`t2') | mi(`t1') continue

        local verdict "ambiguous"
        if (`t2' > `t3') & (`t2' > `t1') local verdict "SPIKE at t-2 (effect likely OVERSTATED)"
        if (`t1' < `t3') & (`t1' < `t2') local verdict "DIP at t-1 (effect likely UNDERSTATED)"
        * if the control column moves the same way, it is calendar time
        if (`c2' > `c1') & (`t2' > `t1') local verdict "`verdict' -- but control moves the SAME way: period effect"

        di as text "  v`a' `y':"
        di as text "     treated  t-3=" %7.5f `t3' "  t-2=" %7.5f `t2' "  t-1=" %7.5f `t1'
        di as text "     not-yet            t-2=" %7.5f `c2' "  t-1=" %7.5f `c1'
        di as text "     -> `verdict'"
        di as text ""
    }
}

export delimited using "5. output/tables/tab_pretrend_levels.csv", replace
di as text _newline "Saved: 5. output/tables/tab_pretrend_levels.csv"
di as text "==== 93_pretrend_levels DONE  $S_DATE $S_TIME ===="
log close
