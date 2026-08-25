********************************************************************************
* 90_crossversion_compare.do
* One exhibit comparing every baseline version that exists on disk.
*
* Usage: do "1. dofiles/12_reanchor_native/90_crossversion_compare.do"
*
* This is deliberately SELF-CONTAINED: it re-estimates the headline specification
* itself rather than scraping whatever the per-version batteries happened to
* write. That way the four columns are guaranteed to be the same specification on
* the same outcomes, which is the only thing that makes them comparable, and the
* table cannot go stale when one version is re-run and another is not.
*
* For each version and each of the two primary outcomes it reports:
*   baseline mean at the first panel wave
*   TWFE without controls              (m0)
*   TWFE with baseline x wave controls (m0c)
*   CS(2021) simple aggregate ATT, not-yet-treated controls, long2
*   the joint Wald pre-trend test and its degrees of freedom
*   N, villages, ever-treated villages
*
* WHAT THE COLUMNS DO AND DO NOT ISOLATE. The versions differ in three things at
* once: the sample window, the boundary vintage the village unit is built on, and
* the quality of exposure measurement. USGS ShakeMap coverage of M>=5.5 events
* runs 41-68% per year before 2013 and 100% after, so the earlier-anchored
* versions carry more measurement error in treatment. A difference across columns
* is therefore NOT a clean test of "does the baseline choice matter".
*
* SE note: csdid runs with analytical influence-function SEs here (no bootstrap)
* so the comparison is cheap enough to re-run whenever a version changes. The
* per-version battery carries the bootstrapped version.
*
* Output: 5. output/tables/tab_crossversion_compare.csv
*         5. output/tables/tab_crossversion_compare.tex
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
log using "2. log/90_crossversion_compare.log", replace text

local ANCHORS "2003 2005 2008 2011"
local OUTCOMES "conflict_gate conflict_communal"

tempname MEMH
postfile `MEMH' str8 anchor str20 outcome double(base_mean m0_b m0_se m0c_b m0c_se ///
    cs_att cs_se cs_p pre_chi2 pre_df pre_p n_obs n_vill n_treatvill) ///
    using "3. temp/_crossversion_results.dta", replace

foreach A of local ANCHORS {

    * All four columns read the panel built by the SAME native chain. Pointing
    * v2005 at the legacy analysis_panel_nb2005.dta was a defect: that file carries
    * neither conflict_communal nor wave_num/g_wave/D_treat, so the fallback fired
    * and merged the firstexp file on id_parent_2003 while it is keyed
    * id_parent_2005 -> r(111), uncaptured, and the do-file died at the v2005
    * column before postclose. No cross-version table could ever be produced.
    local PANEL "4. cleandata/analysis_panel_v`A'.dta"

    capture confirm file "`PANEL'"
    if _rc {
        di as text _newline "[v`A'] `PANEL' not built yet — skipped"
        continue
    }

    di as text _newline(2) _dup(78) "="
    di as text "VERSION `A'   (`PANEL')"
    di as text _dup(78) "="

    use "`PANEL'", clear
    keep if in_sample == 1

    * ── wave arithmetic ──────────────────────────────────────────────────────
    * The native versions carry wave_num, g_wave and D_treat from 00b. The 2005
    * panel drops them (its Tier-B files each rebuild them), so rebuild here.
    capture confirm variable wave_num
    if _rc {
        * Wave LABELS, not field years: the panels label the first wave 2003.
        local ALLWAVES "2003 2005 2008 2011 2014 2018 2021 2024"
        gen wave_num = .
        local i = 1
        foreach w of local ALLWAVES {
            if `w' >= `A' {
                local i = `i' + 1
                replace wave_num = `i' if year_podes == `w'
            }
        }
        di as text "  wave_num rebuilt (2..`i')"
    }
    capture confirm variable g_wave
    if _rc {
        * The firstexp files are keyed on the NATIVE anchor id, never on the
        * id_parent_2003 alias.
        merge m:1 id_parent_`A' using "3. temp/firstexp_windowed_p`A'.dta", ///
            keepusing(g_wave) keep(master match) nogenerate
        replace g_wave = 0 if missing(g_wave)
        di as text "  g_wave merged from 3. temp/firstexp_windowed_p`A'.dta"
    }
    capture confirm variable D_treat
    if _rc {
        gen byte D_treat = (wave_num >= g_wave & g_wave > 0)
        di as text "  D_treat rebuilt"
    }

    * baseline x wave controls, however many this version has
    capture unab BXW : bxw_*
    if _rc local BXW ""
    di as text "  baseline x wave controls: " wordcount("`BXW'")

    qui summ wave_num
    local w1 = r(min)
    qui levelsof village_code, local(vv)
    local n_vill : word count `vv'
    qui count if D_treat == 1
    qui levelsof village_code if g_wave > 0 & !mi(g_wave), local(tv)
    local n_tv : word count `tv'

    foreach Y of local OUTCOMES {

        capture confirm variable `Y'
        if _rc {
            di as error "  [`Y'] not in this panel — skipped"
            continue
        }
        qui count if !mi(`Y')
        if r(N) == 0 {
            di as error "  [`Y'] all missing in this panel — skipped"
            continue
        }

        di as text _newline "  ---- outcome: `Y' ----"

        * baseline mean at the first panel wave
        qui summ `Y' if wave_num == `w1'
        local bm = r(mean)
        di as text "   baseline mean (wave `w1'): " %6.4f `bm'

        * TWFE, no controls
        qui reghdfe `Y' D_treat, absorb(village_code wave_num) vce(cluster village_code)
        local m0b  = _b[D_treat]
        local m0se = _se[D_treat]
        local nobs = e(N)
        di as text "   m0  : " %9.5f `m0b' " (" %7.5f `m0se' ")   N=" `nobs'

        * TWFE, baseline x wave controls
        local m0cb = .
        local m0cse = .
        if "`BXW'" != "" {
            qui reghdfe `Y' D_treat `BXW', absorb(village_code wave_num) vce(cluster village_code)
            local m0cb  = _b[D_treat]
            local m0cse = _se[D_treat]
            di as text "   m0c : " %9.5f `m0cb' " (" %7.5f `m0cse' ")   N=" e(N)
        }

        * CS(2021): not-yet-treated controls, long2 so pre-trends are testable
        local csatt = .
        local csse  = .
        local csp   = .
        local pchi  = .
        local pdf   = .
        local pp    = .
        capture noisily csdid `Y', ivar(village_code) time(wave_num) gvar(g_wave) ///
            method(dripw) notyet long2
        if !_rc {
            capture noisily estat simple
            if !_rc {
                matrix b = r(table)
                local csatt = b[1,1]
                local csse  = b[2,1]
                local csp   = b[4,1]
                di as text "   CS ATT: " %9.5f `csatt' " (" %7.5f `csse' ")  p=" %5.3f `csp'
            }
            * joint Wald on the pre-treatment event-study coefficients
            capture noisily estat pretrend
            if !_rc {
                local pchi = r(chi2)
                local pdf  = r(df)
                local pp   = r(p)
                di as text "   pre-trend joint Wald: chi2(" `pdf' ") = " %7.3f `pchi' "  p=" %6.4f `pp'
            }
            else di as error "   estat pretrend unavailable (rc=" _rc ")"
        }
        else di as error "   csdid failed (rc=" _rc ")"

        post `MEMH' ("`A'") ("`Y'") (`bm') (`m0b') (`m0se') (`m0cb') (`m0cse') ///
            (`csatt') (`csse') (`csp') (`pchi') (`pdf') (`pp') ///
            (`nobs') (`n_vill') (`n_tv')
    }
}

postclose `MEMH'

* ── assemble the exhibit ─────────────────────────────────────────────────────
use "3. temp/_crossversion_results.dta", clear
if _N == 0 {
    di as error "No version produced results — nothing to export."
    log close
    exit 459
}

gen str12 anchor_lbl = "v" + anchor
order anchor_lbl outcome base_mean m0_b m0_se m0c_b m0c_se cs_att cs_se cs_p ///
      pre_chi2 pre_df pre_p n_obs n_vill n_treatvill
sort outcome anchor

* effect relative to the base rate: the number a reader actually needs
gen double m0c_rel = 100 * m0c_b / base_mean
gen double cs_rel  = 100 * cs_att / base_mean
label var m0c_rel "TWFE effect as % of the baseline rate"
label var cs_rel  "CS ATT as % of the baseline rate"

list anchor_lbl outcome base_mean m0_b m0c_b cs_att cs_p pre_p n_obs, ///
    sepby(outcome) noobs abbrev(12)

export delimited using "5. output/tables/tab_crossversion_compare.csv", replace
di as text _newline "Saved: 5. output/tables/tab_crossversion_compare.csv"

di as text _newline "==== 90_crossversion_compare DONE  $S_DATE $S_TIME ===="
log close
