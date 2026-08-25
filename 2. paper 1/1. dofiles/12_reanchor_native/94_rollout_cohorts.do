********************************************************************************
* 94_rollout_cohorts.do
* DiD checklist items 1, 3 and 5: rollout, outcome paths by cohort, and the
* event study estimated WITHOUT covariates.
*
* Usage: do "1. dofiles/12_reanchor_native/94_rollout_cohorts.do"
*
* WHY THESE THREE TOGETHER. The cohort decomposition showed that the effect flips
* sign by the CALENDAR wave of first exposure: positive for the 2018 cohort,
* negative for 2021, replicated across four anchors. An event-time table cannot
* say whether that is composition or dynamics, because every event-time cell
* mixes cohorts and calendar waves. Laying the outcome path of each cohort along
* CALENDAR time separates the two, which is exactly what checklist item 3 is for.
*
* Item 5 matters for a different reason. Our CS and Sun-Abraham runs all carry
* baseline-x-wave covariates, so every parallel-trends verdict we have is a
* CONDITIONAL one. The checklist asks for the unconditional event study first,
* because covariates can both fix and manufacture a pre-trend, and you cannot
* tell which without seeing both.
*
* Output: 5. output/tables/tab_rollout.csv
*         5. output/tables/tab_cohort_paths.csv
*         5. output/tables/tab_uncond_eventstudy.csv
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
log using "2. log/94_rollout_cohorts.log", replace text

local ANCHORS  "2003 2005 2008 2011"
local OUTCOMES "conflict_gate conflict_communal"
local ALLWAVES "2003 2005 2008 2011 2014 2018 2021 2024"

tempname R
postfile `R' str8 anchor int coh_wave int cal_wave double(n_vill treated_share) ///
    using "3. temp/_rollout.dta", replace

tempname P
postfile `P' str8 anchor str20 outcome int coh_wave int cal_wave ///
    double(mean_y n_obs) using "3. temp/_cohort_paths.dta", replace

tempname E
postfile `E' str8 anchor str20 outcome str12 spec int rel double(b se) ///
    using "3. temp/_uncond_es.dta", replace

foreach A of local ANCHORS {

    local PANEL "4. cleandata/analysis_panel_v`A'.dta"
    capture confirm file "`PANEL'"
    if _rc {
        di as text _newline "[v`A'] not built — skipped"
        continue
    }

    local WAVES ""
    foreach w of local ALLWAVES {
        if `w' >= `A' local WAVES "`WAVES' `w'"
    }

    di as text _newline(2) _dup(78) "="
    di as text "VERSION `A'   waves:`WAVES'"
    di as text _dup(78) "="

    * ── item 1: rollout ──────────────────────────────────────────────────────
    * Who is treated, when. Printed as a cohort x calendar-wave grid of treated
    * shares, which is the table a panelView plot draws.
    use "`PANEL'", clear
    keep if in_sample == 1

    di as text _newline "  == [1] ROLLOUT: villages per cohort =="
    * BUGFIX 2026-08-12. This block used to post (`cw') (0) (`ng') (.), i.e. it
    * hardcoded cal_wave to 0 and never computed treated_share, so tab_rollout.csv
    * carried a constant-zero calendar column and an entirely empty treated-share
    * column. Checklist item 1 asks for the cohort x calendar-wave grid of treated
    * shares, which is precisely the object those two fields were meant to hold,
    * so the artifact could not answer the item it was written for. It now posts
    * one row per (cohort, calendar wave) with the actual treated share.
    preserve
        bysort village_code: keep if _n == 1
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

    di as text _newline "  treated share by calendar wave:"
    tabstat D_treat, by(year_podes) stat(mean n) format(%9.4f)

    * ── item 3: outcome path of each cohort along CALENDAR time ──────────────
    foreach Y of local OUTCOMES {
        capture confirm variable `Y'
        if _rc continue
        qui count if !mi(`Y')
        if r(N) == 0 continue

        di as text _newline "  == [3] `Y': cohort paths along calendar time =="
        di as text "   cohort |" _continue
        foreach w of local WAVES {
            di as text %9.0f `w' _continue
        }
        di as text ""

        levelsof g_wave, local(GG)
        foreach g of local GG {
            local cw = 0
            if `g' >= 2 {
                local pos = `g' - 1
                local cw : word `pos' of `WAVES'
                if "`cw'" == "" local cw = 0
            }
            di as text "   " %6.0f `cw' " |" _continue
            foreach w of local WAVES {
                qui summ `Y' if g_wave == `g' & year_podes == `w'
                if r(N) > 0 {
                    di as text %9.4f r(mean) _continue
                    post `P' ("`A'") ("`Y'") (`cw') (`w') (r(mean)) (r(N))
                }
                else di as text "        ." _continue
            }
            di as text ""
        }
        di as text "   (cohort 0 = never exposed in this window)"
    }

    * ── item 5: event study WITHOUT covariates ───────────────────────────────
    foreach Y of local OUTCOMES {
        capture confirm variable `Y'
        if _rc continue
        qui count if !mi(`Y')
        if r(N) == 0 continue

        di as text _newline "  == [5] `Y': CS event study, NO covariates =="
        capture noisily csdid `Y', ivar(village_code) time(wave_num) gvar(g_wave) ///
            method(dripw) notyet long2
        if !_rc {
            capture noisily estat event, window(-4 3)
            if !_rc {
                matrix EV = r(table)
                local cn : colnames EV
                foreach nm of local cn {
                    local r = .
                    if regexm("`nm'", "^Tm([0-9]+)$") local r = -real(regexs(1))
                    if regexm("`nm'", "^Tp([0-9]+)$") local r =  real(regexs(1))
                    if mi(`r') continue
                    local b  = EV[1, colnumb(EV, "`nm'")]
                    local se = EV[2, colnumb(EV, "`nm'")]
                    di as text "     rel " %3.0f `r' ": " %9.5f `b' " (" %7.5f `se' ")"
                    post `E' ("`A'") ("`Y'") ("uncond") (`r') (`b') (`se')
                }
            }
        }
        else di as error "     csdid (uncond) failed rc=" _rc
    }
}

postclose `R'
postclose `P'
postclose `E'

foreach f in _rollout _cohort_paths _uncond_es {
    use "3. temp/`f'.dta", clear
    if _N > 0 {
        local out = subinstr("`f'", "_", "", 1)
        export delimited using "5. output/tables/tab_`out'.csv", replace
        di as text "Saved: 5. output/tables/tab_`out'.csv  (`=_N' rows)"
    }
}

di as text _newline "==== 94_rollout_cohorts DONE  $S_DATE $S_TIME ===="
log close
