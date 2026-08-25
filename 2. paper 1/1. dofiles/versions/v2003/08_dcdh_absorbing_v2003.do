********************************************************************************
* GENERATED FILE - do not edit by hand.
* Source   : 1. dofiles/08_dcdh_absorbing_nb2005.do
* Generator: 1. dofiles/12_reanchor_native/make_version_dofiles.py
* Version  : baseline anchor 2003 (waves 2003 2005 2008 2011 2014 2018 2021 2024)
*
* wave_num, g_wave and D_treat are NOT rebuilt here: they are carried by
* 4. cleandata/analysis_panel_v2003.dta, which is the only artifact that knows
* this version's anchor year. $ctrl_bxw is read off the panel with `unab`.
*
* The merge key is still named id_parent_2003 for compatibility with the 2005-era
* battery, but it HOLDS 2003 values. Check anchor_year, never the variable name.
*
* OUTCOMES: this version estimates conflict_communal (primary) and conflict_gate,
* replacing the source file's conflict_warga and conflict_any. Some inherited
* prose may still read as if describing the old pair.
********************************************************************************
********************************************************************************
* 08_dcdh_absorbing_v2003.do
* dCdH (did_multiplegt_dyn) on the ABSORBING window-aligned FIRST-EXPOSURE design
* — same treatment as csdid/Sun-Abraham — to complete the estimator battery.
* (Separate from 08_robustness_dcdh_dinterval_v2003.do, which uses the
*  non-absorbing D_interval switching treatment.)
* Both outcomes. Output: 2. log/08_dcdh_absorbing_v2003.log
********************************************************************************
version 19
unicode encoding set "utf-8"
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
log using "2. log/08_dcdh_absorbing_v2003.log", replace text

di as text "========================================================"
di as text " dCdH on ABSORBING first exposure (windowed) — v2003"
di as text " Date: $S_DATE $S_TIME"
di as text "========================================================"

capture confirm file "3. temp/firstexp_windowed_p2003.dta"
if _rc {
    di as error "Run 08_build_firstexp_windowed_p2003.do first."
    exit 601
}

use "4. cleandata/podes_mmi_p2003_b2003.dta", clear
* [version build] build the baseline-x-wave control list from what this
* version's panel actually carries (7 controls x however many waves).
capture unab _bxw_list : bxw_*
if _rc == 0 {
    if "$ctrl_bxw"  == "" global ctrl_bxw  "`_bxw_list'"
    if "$ctrl_base" == "" global ctrl_base "`_bxw_list'"
}
di as text "[version build] baseline x wave controls: " wordcount("$ctrl_bxw")
keep if in_sample == 1
* [version build] g_wave is already in the version analysis panel; files
* that loaded the raw MMI panel still need the merge, on the anchor key.
capture confirm variable g_wave
if _rc {
    merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_p2003.dta", ///
        keepusing(g_wave) keep(master match) nogenerate
    replace g_wave = 0 if missing(g_wave)
}
xtset village_code year_podes
* [version build] wave_num comes from the version analysis panel when that
* is what was loaded; rebuilt here from this version's wave list otherwise.
capture confirm variable wave_num
if _rc {
    gen wave_num = .
    replace wave_num = 2 if year_podes == 2003
    replace wave_num = 3 if year_podes == 2005
    replace wave_num = 4 if year_podes == 2008
    replace wave_num = 5 if year_podes == 2011
    replace wave_num = 6 if year_podes == 2014
    replace wave_num = 7 if year_podes == 2018
    replace wave_num = 8 if year_podes == 2021
    replace wave_num = 9 if year_podes == 2024
    label var wave_num "PODES wave index (2 = 2003 ... 9 = 2024)"
}

* absorbing treatment from first-exposure wave; drop always-treated (g_wave==2)
drop if g_wave == 2
* [version build] D_treat is precomputed in the version analysis panel;
* rebuilt here for files that loaded the raw MMI panel instead.
capture confirm variable D_treat
if _rc gen byte D_treat = (wave_num >= g_wave & g_wave > 0)

foreach y in conflict_communal conflict_gate {
    di as text ""
    di as text "════════════════════════════════════════════════════════"
    di as text " dCdH (absorbing) — outcome = `y'"
    di as text "════════════════════════════════════════════════════════"
    capture noisily did_multiplegt_dyn `y' village_code wave_num D_treat, ///
        effects(3) placebo(2) cluster(village_code) graph_off
    if _rc {
        di as error "  dCdH absorbing `y' FAILED rc=" _rc
        continue
    }
    mat b = e(b)
    mat V = e(V)
    di as text ""
    di as text "  Effect_1 = " %8.4f b[1,1] "  SE = " %7.4f sqrt(V[1,1])
    di as text "  Effect_2 = " %8.4f b[1,2] "  SE = " %7.4f sqrt(V[2,2])
    di as text "  Effect_3 = " %8.4f b[1,3] "  SE = " %7.4f sqrt(V[3,3])
    di as text "  Placebo_1 = " %8.4f b[1,4] "  SE = " %7.4f sqrt(V[4,4])
    di as text "  Placebo_2 = " %8.4f b[1,5] "  SE = " %7.4f sqrt(V[5,5])
    capture di as text "  Effects joint p = " %6.4f e(p_jointeffects)
    capture di as text "  Placebo joint p = " %6.4f e(p_jointplacebo)
    capture di as text "  N switchers (Effect_1) = " e(N_switchers_effect_1)

    * ── Event-study figure (added 2026-07-20) ────────────────────────────────
    * The paper's Appendix "Event Study Figures" pairs the CS(2021) panel with a
    * dCdH panel, but NOTHING in the pipeline produced fig_eventstudy_dcdh_v2003.pdf:
    * the file in 5. output/figures was dated 12 May, predating the data-layer fix,
    * and its only mention anywhere was a comment in the DEPRECATED 00_master.do.
    * Built here from e(b)/e(V) so the panel is reproducible and matches the run.
    if "`y'" == "conflict_gate" {
        preserve
            clear
            set obs 6
            gen double rel = .
            gen double coef = .
            gen double se = .
            * placebos sit before treatment, effects after; rel = 0 is the
            * normalised reference period (coefficient identically zero).
            replace rel = -2 in 1
            replace rel = -1 in 2
            replace rel =  0 in 3
            replace rel =  1 in 4
            replace rel =  2 in 5
            replace rel =  3 in 6
            replace coef = b[1,5] in 1
            replace coef = b[1,4] in 2
            replace coef = 0      in 3
            replace coef = b[1,1] in 4
            replace coef = b[1,2] in 5
            replace coef = b[1,3] in 6
            replace se = sqrt(V[5,5]) in 1
            replace se = sqrt(V[4,4]) in 2
            replace se = 0            in 3
            replace se = sqrt(V[1,1]) in 4
            replace se = sqrt(V[2,2]) in 5
            replace se = sqrt(V[3,3]) in 6
            gen double lo = coef - 1.96*se
            gen double hi = coef + 1.96*se

            twoway (rcap hi lo rel, lcolor(navy)) ///
                   (scatter coef rel, mcolor(navy) msymbol(O)), ///
                xtitle("PODES waves relative to first MMI{&ge}VI exposure") ///
                ytitle("Effect on P(mass brawl, gate)") ///
                title("dCdH Event Study: Mass Brawl (gate item)") ///
                subtitle("v2003 primary baseline; absorbing window-aligned first exposure") ///
                note("did_multiplegt_dyn, village-clustered SEs, 95% CI." ///
                     "Period 0 is the normalised reference; placebos left of the dashed line.") ///
                yline(0, lcolor(gs8) lpattern(solid)) ///
                xline(-0.5, lcolor(red) lpattern(dash)) ///
                xlabel(-2(1)3) legend(off) ///
                graphregion(color(white)) bgcolor(white)
            graph export "5. output/figures/fig_eventstudy_dcdh_v2003.pdf", replace
            di as text "  Saved: fig_eventstudy_dcdh_v2003.pdf"
        restore
    }
}

di as text ""
di as text "========================================================"
di as text " DONE: $S_DATE $S_TIME"
di as text "========================================================"
log close
