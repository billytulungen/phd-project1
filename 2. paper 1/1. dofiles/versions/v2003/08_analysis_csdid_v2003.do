********************************************************************************
* GENERATED FILE - do not edit by hand.
* Source   : 1. dofiles/08_analysis_csdid_nb2005.do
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
* [2026-07-28] $ctrl_base diganti kontrol BASELINE (bad-control fix);
* sumber data -> analysis_panel_v2003.dta. Lihat
* quality_reports/2026-07-28_primary_spec_RESOLUTION.md
********************************************************************************
* 08_analysis_csdid_v2003.do
* CS(2021) staggered DiD — v2003 baseline (PRIMARY staggered estimator)
*
* Treatment: WINDOW-ALIGNED FIRST EXPOSURE to MMI>=VI (absorbing).
*   Cohort g_wave from 08_build_firstexp_windowed_p2003.do:
*   first PODES wave whose May enumeration is AFTER the first MMI>=VI event.
*   (Corrects calendar-year mis-timing that manufactured a spurious t-1 pre-trend;
*    see diag_windowed_firstexp_v2003.do and diag_tm1_bump_v2003.do.)
*   g_wave = 2 (first observed at wave 2005) = always-treated -> dropped by notyet.
*
* Outcomes (reported side by side):
*   conflict_communal  = PRIMARY (definition-consistent across all 8 waves)
*   conflict_gate    = mass-brawl gate (bare mass-brawl gate; missing at wave 2002)
*
* Estimator: csdid (dripw), time=wave_num, gvar=g_wave, notyet control,
*   analytical influence-function SEs. wave_num grid 2..8 (regular).
*
* Output: 5. output/tables/tab_csdid_agg_v2003.csv (both outcomes)
*         5. output/figures/fig_eventstudy_csdid_warga_v2003.pdf (warga outcome)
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
log using "2. log/08_analysis_csdid_v2003.log", replace text

di as text "========================================================"
di as text " CS(2021) csdid — v2003 (WINDOW-ALIGNED FIRST EXPOSURE)"
di as text " Date: $S_DATE $S_TIME"
di as text "========================================================"

* Controls (2026-07-17): pop/n_hh dropped -- absent from raw PODES 2014+ (BPS stopped
* disseminating them), so they were fabricated zeros and are now honestly missing.
* Puskesmas count -> binary pusk_avail: PODES 2008 has no count (r604d_3/e_3 do not
* exist), so L_n_puskesmas alone deletes wave 2011. See session log 2026-07-17.
global ctrl_base "b0_any_hh_elec b0_rd_asph b0_internet b0_police b0_pusk_avail b0_n_schl_prm b0_dist_district_cap"
* [2026-07-28 fix] $ctrl_base holds LEVEL baseline covariates for csdid.
* Those are time-invariant, so inside reghdfe with absorb(village_code ...)
* they are collinear with the village FE and are SILENTLY DROPPED -- a
* "Controls: Yes" table row would then be false. reghdfe must use the
* baseline x wave interactions instead.
* [version build] the baseline-x-wave list has as many entries as this
* version has waves, so ctrl_bxw is filled in right after the panel loads,
* with `unab`, instead of being hardcoded to the 8-wave 2005 names.
global ctrl_bxw ""


* ── Dependency: windowed cohort (run 08_build_firstexp_windowed_p2003.do first) ──
capture confirm file "3. temp/firstexp_windowed_p2003.dta"
if _rc {
    di as error "Missing 3. temp/firstexp_windowed_p2003.dta"
    di as error "Run 08_build_firstexp_windowed_p2003.do first."
    log close
    exit 601
}

* ── Load panel + merge window-aligned cohort ─────────────────────────────────
use "4. cleandata/analysis_panel_v2003.dta", clear
* [version build] build the baseline-x-wave control list from what this
* version's panel actually carries (7 controls x however many waves).
capture unab _bxw_list : bxw_*
if _rc == 0 {
    if "$ctrl_bxw"  == "" global ctrl_bxw  "`_bxw_list'"
    if "$ctrl_base" == "" global ctrl_base "`_bxw_list'"
}
di as text "[version build] baseline x wave controls: " wordcount("$ctrl_bxw")
keep if in_sample == 1
di as text "N in_sample: " _N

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

di as text ""
di as text "g_wave distribution (0=never, 2=always-treated dropped, 3-8=cohorts):"
tab g_wave, missing
count if g_wave > 2 & wave_num == 2
di as text "Estimable ever-treated villages (cohorts 3-8): " r(N)

* ── TWFE benchmark (absorbing D_treat) ───────────────────────────────────────
* [version build] D_treat is precomputed in the version analysis panel;
* rebuilt here for files that loaded the raw MMI panel instead.
capture confirm variable D_treat
if _rc gen byte D_treat = (wave_num >= g_wave & g_wave > 0)
di as text ""
di as text "TWFE benchmark (D_treat absorbing, window-aligned):"
reghdfe conflict_communal D_treat $ctrl_bxw, absorb(village_code year_podes) vce(cluster village_code)
di as text "  [conflict_communal] TWFE D_treat: b=" %7.4f _b[D_treat] "  SE=" %7.4f _se[D_treat]

* ── Results storage ──────────────────────────────────────────────────────────
tempname pf
postfile `pf' str14 outcome str10 stat double b se z p using "3. temp/csdid_agg_win_v2003.dta", replace

* ── Loop over outcomes: conflict_communal (primary), conflict_gate ───────────────
foreach y in conflict_communal conflict_gate {
    di as text ""
    di as text "════════════════════════════════════════════════════════"
    di as text " csdid — outcome = `y'  " cond("`y'"=="conflict_communal","(PRIMARY)","(gate)")
    di as text "════════════════════════════════════════════════════════"
    set seed 42
    * long2 added 2026-08-06, completing Stage 1 of the csdid long2 migration
    * approved 2026-07-25 ([[project_long2_migration]]). Without it csdid uses
    * short gaps and reports a non-zero t-1, so `estat pretrend` tests the wrong
    * quantity -- see _archive/verification/verif_C_csdid_postfix.do:9-10. The
    * migration named this file, 11_export_staggered_windowed and
    * 10_eventstudy_estcomp_figs as "the three do-files producing the paper's
    * primary pre-trend evidence", but Stage 1 never landed: before today no live
    * do-file in the repo used long2 at all. On the same panel the joint Wald went
    * p=0.007 without long2 versus p=0.216 with it (2026-07-26), so this option
    * decides whether the paper's parallel-trends evidence rejects or not.
    * `notyet` is retained deliberately: the task was to add long2, not to change
    * the control group.
    capture noisily csdid `y' $ctrl_base, ///
        ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet long2
    if _rc {
        di as error "csdid `y' FAILED (rc=" _rc ")"
        continue
    }
    di as text "  N = " e(N) "   Control: " e(control_group)

    di as text ""
    di as text "  ── Overall ATT (simple) ──"
    csdid_estat simple
    mat T = r(table)
    post `pf' ("`y'") ("ATT") (T[1,1]) (T[2,1]) (T[3,1]) (T[4,1])

    di as text ""
    di as text "  ── Event study (Pre_avg = parallel-trends test) ──"
    csdid_estat event
    mat E = r(table)
    local ecn : colnames E
    local j = 1
    foreach cn of local ecn {
        post `pf' ("`y'") ("`cn'") (E[1,`j']) (E[2,`j']) (E[3,`j']) (E[4,`j'])
        local ++j
    }

    di as text ""
    di as text "  ── By cohort (group) ──"
    csdid_estat group

    * event-study figure for the primary outcome
    if "`y'" == "conflict_communal" {
        capture csdid_plot, ///
            title("CS(2021): First Earthquake Exposure (MMI>=VI) on Conflict") ///
            subtitle("Window-aligned first exposure; outcome = communal conflict (warga or suku)") ///
            xtitle("Waves relative to first exposure") ytitle("ATT") ///
            yline(0, lcolor(gray) lpattern(dash)) legend(off)
        if _rc == 0 {
            * Renamed 2026-07-20: this block plots the WARGA outcome, but it was
            * writing fig_eventstudy_csdid_v2003.pdf, the same filename that
            * 10_eventstudy_estcomp_figs_v2003.do writes for the COMPOSITE outcome.
            * Whichever step ran last silently won. The paper's caption says
            * composite, and B6.1 does run after this step, so the rendered figure
            * happened to be right; the collision was still a live hazard.
            graph export "5. output/figures/fig_eventstudy_csdid_warga_v2003.pdf", replace
            di as text "  Saved figure: fig_eventstudy_csdid_warga_v2003.pdf"
        }
    }
}

postclose `pf'
use "3. temp/csdid_agg_win_v2003.dta", clear
export delimited using "5. output/tables/tab_csdid_agg_v2003.csv", replace
di as text ""
di as text "Saved: 5. output/tables/tab_csdid_agg_v2003.csv"

di as text ""
di as text "========================================================"
di as text " DONE: $S_DATE $S_TIME"
di as text "========================================================"
log close
