********************************************************************************
* 94b_rollout_plots.do
* DiD checklist items 1 and 3, as PLOTS: treatment rollout, and the outcome path
* of each cohort along calendar time.
*
* Usage: do "1. dofiles/12_reanchor_native/94b_rollout_plots.do"
*
* WHY A SEPARATE FILE. 94_rollout_cohorts.do produces items 1, 3 and 5 together,
* but item 5 runs csdid with long2 on four anchors and the full file takes about
* two hours (10:04:47 to 12:04:22 on 12 Aug 2026). Items 1 and 3 are simple
* tabulations that take seconds. Splitting them means the rollout evidence can be
* rebuilt and re-plotted without paying for the event study again. 94 keeps its
* own corrected copy of the item-1 grid so the pipeline stays self-contained; this
* file is the fast path and the only producer of the figures.
*
* WHAT WAS WRONG WITH THE OLD ARTIFACT. tab_rollout.csv carried cal_wave = 0 on
* every row and an entirely empty treated_share column, because the post command
* hardcoded both. It also contained every row twice. So the artifact meant to
* answer item 1, "plot the treatment rollout", could not: it held no calendar
* dimension and no treatment shares. Both are fixed here, and a duplicates check
* now guards the output.
*
* WHAT THE PLOTS ARE FOR. Item 1 exists so that a degenerate rollout is visible
* rather than inferred. In this project it is degenerate: for the 2005 anchor
* 9,856 of roughly 13,000 ever-exposed villages are in the FIRST cohort, which
* CS(2021) then drops as always-treated, and the identifying cohorts number 880,
* 1,145, 37, 203, 721 and 221. A cohort of 37 villages carrying part of a
* headline is the kind of fact a table hides and a picture does not. Item 3
* separates cohort composition from dynamics, which an event-time plot cannot do
* because every event-time cell mixes cohorts with calendar waves; that
* separation is what exposed the sign flip between the 2018 and 2021 cohorts.
*
* Output: 5. output/tables/tab_rollout_grid.csv
*         5. output/tables/tab_cohort_paths_v94b.csv
*         5. output/figures/fig_rollout_grid.pdf
*         5. output/figures/fig_cohortpath_conflict_gate.pdf
*         5. output/figures/fig_cohortpath_conflict_communal.pdf
*         5. output/figures/fig_cohort_sizes.pdf
*         2. log/94b_rollout_plots.log
********************************************************************************
version 19
clear all
unicode encoding set "utf-8"
set more off
capture log close
* Akar proyek: hormati variabel lingkungan PROJECT_ROOT bila diset, jika tidak
* pakai jalur penulis. Ditambahkan 2026-08-25 supaya replikator tidak perlu
* menyunting ratusan berkas. CATATAN: Stata membaca env lewat sintaks
* `: environment NAMA`; "$PROJECT_ROOT" adalah makro global Stata, bukan env.
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/94b_rollout_plots.log", replace text

di as text _dup(78) "="
di as text "Checklist items 1 and 3: rollout and cohort paths   $S_DATE $S_TIME"
di as text _dup(78) "="

local ANCHORS  "2003 2005 2008 2011"
local OUTCOMES "conflict_gate conflict_communal"
local ALLWAVES "2003 2005 2008 2011 2014 2018 2021 2024"

tempname R
postfile `R' str8 anchor int coh_wave int cal_wave double(n_vill treated_share) ///
    using "3. temp/_rollout_grid.dta", replace

tempname P
postfile `P' str8 anchor str20 outcome int coh_wave int cal_wave ///
    double(mean_y n_obs) using "3. temp/_cohort_paths_v94b.dta", replace

foreach A of local ANCHORS {

    local PANEL "4. cleandata/analysis_panel_v`A'.dta"
    capture confirm file "`PANEL'"
    if _rc {
        di as text _newline "[v`A'] not built - skipped"
        continue
    }

    local WAVES ""
    foreach w of local ALLWAVES {
        if `w' >= `A' local WAVES "`WAVES' `w'"
    }

    di as text _newline(2) _dup(78) "="
    di as text "VERSION `A'   waves:`WAVES'"
    di as text _dup(78) "="

    use "`PANEL'", clear
    keep if in_sample == 1

    * ---- item 1: cohort x calendar-wave grid of treated shares ---------------
    di as text _newline "  == [1] ROLLOUT GRID =="
    preserve
        bysort village_code: keep if _n == 1
        di as text "  villages per cohort (g_wave):"
        tab g_wave
    restore

    levelsof g_wave, local(GG)
    foreach g of local GG {
        local cw = 0
        if `g' >= 2 {
            local pos = `g' - 1
            local cw : word `pos' of `WAVES'
            if "`cw'" == "" local cw = 0
        }
        foreach w of local WAVES {
            qui count if g_wave == `g' & year_podes == `w'
            local ncell = r(N)
            if `ncell' == 0 continue
            qui summarize D_treat if g_wave == `g' & year_podes == `w'
            post `R' ("`A'") (`cw') (`w') (`ncell') (r(mean))
        }
    }

    * ---- item 3: outcome path of each cohort along calendar time -------------
    foreach Y of local OUTCOMES {
        capture confirm variable `Y'
        if _rc continue
        qui count if !mi(`Y')
        if r(N) == 0 continue

        di as text _newline "  == [3] `Y' cohort paths =="
        levelsof g_wave, local(GG)
        foreach g of local GG {
            local cw = 0
            if `g' >= 2 {
                local pos = `g' - 1
                local cw : word `pos' of `WAVES'
                if "`cw'" == "" local cw = 0
            }
            foreach w of local WAVES {
                qui summarize `Y' if g_wave == `g' & year_podes == `w'
                if r(N) > 0  post `P' ("`A'") ("`Y'") (`cw') (`w') (r(mean)) (r(N))
            }
        }
    }
}

postclose `R'
postclose `P'

* ---- export, with the duplicate guard the old artifact lacked ---------------
use "3. temp/_rollout_grid.dta", clear
di as text _newline "  rollout grid rows: " _N
quietly duplicates report anchor coh_wave cal_wave
di as text "  duplicate (anchor, cohort, calendar wave) keys: " r(unique_value) " unique of " r(N)
if r(unique_value) != r(N) {
    di as error "  DUPLICATE KEYS PRESENT - investigate before using this table"
}
export delimited using "5. output/tables/tab_rollout_grid.csv", replace
di as text "  Saved: 5. output/tables/tab_rollout_grid.csv"

use "3. temp/_cohort_paths_v94b.dta", clear
export delimited using "5. output/tables/tab_cohort_paths_v94b.csv", replace
di as text "  Saved: 5. output/tables/tab_cohort_paths_v94b.csv  (`=_N' rows)"

* ============================================================================
* FIGURE, item 1: panelView-style rollout grid
* ============================================================================
use "3. temp/_rollout_grid.dta", clear
gen byte treated = treated_share >= 0.5
encode anchor, gen(anch)

* cohort 0 is the never-exposed group; place it at the bottom of the axis and
* label it explicitly rather than letting it read as calendar year zero.
gen coh_plot = coh_wave
replace coh_plot = 2000 if coh_wave == 0

label define COH 2000 "never" 2003 "2003" 2005 "2005" 2008 "2008" 2011 "2011" ///
    2014 "2014" 2018 "2018" 2021 "2021" 2024 "2024", replace
label values coh_plot COH

twoway (scatter coh_plot cal_wave if treated == 0, msymbol(S) msize(*2.2) ///
            mcolor(gs13) mlcolor(gs9) mlwidth(vthin))                      ///
       (scatter coh_plot cal_wave if treated == 1, msymbol(S) msize(*2.2) ///
            mcolor(navy) mlcolor(navy)),                                   ///
    by(anch, cols(2) title("Treatment rollout: cohort x calendar wave", size(medium)) ///
        note("Filled = treated in that wave. Cohort 'never' = not exposed inside the panel window." ///
             "Source: 94b_rollout_plots.do on analysis_panel_v{anchor}.dta, in_sample==1.", size(vsmall))) ///
    ylabel(2000 2003 2005 2008 2011 2014 2018 2021 2024, valuelabel angle(0) labsize(vsmall)) ///
    xlabel(2003 2005 2008 2011 2014 2018 2021 2024, angle(45) labsize(vsmall))                ///
    ytitle("First-exposure cohort", size(small)) xtitle("Calendar wave", size(small))          ///
    legend(order(1 "not treated" 2 "treated") rows(1) size(vsmall))                            ///
    graphregion(color(white)) plotregion(color(white))

graph export "5. output/figures/fig_rollout_grid.pdf", replace
di as text _newline "  Saved: 5. output/figures/fig_rollout_grid.pdf"

* ============================================================================
* FIGURE, item 3: cohort outcome paths along calendar time
* ============================================================================
foreach Y of local OUTCOMES {
    use "3. temp/_cohort_paths_v94b.dta", clear
    keep if outcome == "`Y'"
    quietly count
    if r(N) == 0 continue

    encode anchor, gen(anch)
    * one line per cohort; cohort 0 (never exposed) is the reference path
    quietly levelsof coh_wave, local(CW)
    separate mean_y, by(coh_wave) veryshortlabel

    local plotcmd ""
    local legorder ""
    local i = 0
    foreach c of local CW {
        local ++i
        capture confirm variable mean_y`c'
        if _rc continue
        local lbl = cond(`c' == 0, "never", "`c'")
        if `c' == 0 {
            local plotcmd `plotcmd' (line mean_y`c' cal_wave, sort lcolor(black) lwidth(medthick) lpattern(dash))
        }
        else {
            local plotcmd `plotcmd' (line mean_y`c' cal_wave, sort lwidth(medium))
        }
        local legorder `legorder' `i' "`lbl'"
    }

    twoway `plotcmd', ///
        by(anch, cols(2) title("Cohort outcome paths: `Y'", size(medsmall)) ///
            note("Dashed black = never exposed inside the panel window. The 2014 cohort swings" ///
                 "wildly because it holds only 25-47 villages; see fig_cohort_sizes.pdf." ///
                 "Source: 94b_rollout_plots.do on analysis_panel_v{anchor}.dta, in_sample==1.", size(vsmall))) ///
        xlabel(2003 2005 2008 2011 2014 2018 2021 2024, angle(45) labsize(vsmall)) ///
        ylabel(, labsize(vsmall) angle(0))                                          ///
        ytitle("Mean outcome", size(small)) xtitle("Calendar wave", size(small))     ///
        legend(order(`legorder') rows(2) size(vsmall) title("First-exposure cohort", size(vsmall))) ///
        graphregion(color(white)) plotregion(color(white))

    graph export "5. output/figures/fig_cohortpath_`Y'.pdf", replace
    di as text "  Saved: 5. output/figures/fig_cohortpath_`Y'.pdf"
}

* ============================================================================
* FIGURE, item 2 made visual: how many villages each cohort actually holds
* ============================================================================
* Item 2 asks for the counts and they exist in the log, but the counts ARE the
* story here and a table buries them. On a log scale the gap between the first
* cohort and the identifying cohorts is about two orders of magnitude, which is
* also why the 2014 cohort path in the previous figure is unreadable noise: it
* is a mean over 25-47 villages plotted beside means over thousands.
use "3. temp/_rollout_grid.dta", clear
collapse (max) n_vill, by(anchor coh_wave)
gen coh_plot = coh_wave
replace coh_plot = 2000 if coh_wave == 0
label define COH2 2000 "never" 2003 "2003" 2005 "2005" 2008 "2008" 2011 "2011" ///
    2014 "2014" 2018 "2018" 2021 "2021" 2024 "2024", replace
label values coh_plot COH2
encode anchor, gen(anch)

di as text _newline "  cohort sizes (village-wave cells at the cohort's own wave), by anchor:"
list anchor coh_wave n_vill, noobs sepby(anchor)

* graph hbar with over() collapsed every category onto one row once yscale(log)
* was applied, so this uses twoway bar on an explicit cohort index instead, which
* keeps full control of both axes. base(10) is needed because a bar cannot start
* at zero on a log scale.
egen ci = group(coh_plot), label
quietly summarize ci
local cimax = r(max)

twoway (bar n_vill ci, base(10) barwidth(0.65) color(navy)), ///
    by(anch, cols(2) title("Villages per first-exposure cohort", size(medsmall)) ///
        note("Log scale. The identifying cohorts are roughly two orders of magnitude" ///
             "smaller than the first cohort, which CS(2021) drops as always-treated." ///
             "Source: 94b_rollout_plots.do on analysis_panel_v{anchor}.dta, in_sample==1.", size(vsmall))) ///
    yscale(log) ylabel(10 100 1000 10000 30000, labsize(vsmall) angle(0))   ///
    xlabel(1(1)`cimax', valuelabel angle(45) labsize(vsmall)) xtitle("First-exposure cohort", size(small)) ///
    ytitle("Villages (log scale)", size(small))                             ///
    graphregion(color(white)) plotregion(color(white))

graph export "5. output/figures/fig_cohort_sizes.pdf", replace
di as text "  Saved: 5. output/figures/fig_cohort_sizes.pdf"

di as text _newline(2) _dup(78) "="
di as text "READ THE ROLLOUT FIGURE FIRST. Checklist item 1 exists to make a"
di as text "degenerate rollout visible. If almost all treated mass sits in the"
di as text "earliest cohort, a staggered estimator that drops the always-treated is"
di as text "identifying from whatever little is left, and the cohort sizes in the"
di as text "log above say how little."
di as text _dup(78) "="
di as text "==== 94b_rollout_plots DONE  $S_DATE $S_TIME ===="
log close
