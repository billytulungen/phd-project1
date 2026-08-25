* [2026-07-28] $ctrl_base diganti kontrol BASELINE (bad-control fix);
* sumber data -> analysis_panel_nb2005.dta. Lihat
* quality_reports/2026-07-28_primary_spec_RESOLUTION.md
********************************************************************************
* 08_analysis_csdid_nb2005.do
* CS(2021) staggered DiD — nb2005 baseline (PRIMARY staggered estimator)
*
* Treatment: WINDOW-ALIGNED FIRST EXPOSURE to MMI>=VI (absorbing).
*   Cohort g_wave from 08_build_firstexp_windowed_nb2005.do:
*   first PODES wave whose May enumeration is AFTER the first MMI>=VI event.
*   (Corrects calendar-year mis-timing that manufactured a spurious t-1 pre-trend;
*    see diag_windowed_firstexp_nb2005.do and diag_tm1_bump_nb2005.do.)
*   g_wave = 2 (first observed at wave 2005) = always-treated -> dropped by notyet.
*
* Outcomes (reported side by side):
*   conflict_warga  = PRIMARY (definition-consistent across all 8 waves)
*   conflict_any    = composite (definition changes at 2008; comparability caveat)
*
* Estimator: csdid (dripw), time=wave_num, gvar=g_wave, notyet control,
*   analytical influence-function SEs. wave_num grid 2..8 (regular).
*
* Output: 5. output/tables/tab_csdid_agg_nb2005.csv (both outcomes)
*         5. output/figures/fig_eventstudy_csdid_warga_nb2005.pdf (warga outcome)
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
log using "2. log/08_analysis_csdid_nb2005.log", replace text

di as text "========================================================"
di as text " CS(2021) csdid — nb2005 (WINDOW-ALIGNED FIRST EXPOSURE)"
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
global ctrl_bxw "bxw_any_hh_elec_3 bxw_any_hh_elec_4 bxw_any_hh_elec_5 bxw_any_hh_elec_6 bxw_any_hh_elec_7 bxw_any_hh_elec_8 bxw_rd_asph_3 bxw_rd_asph_4 bxw_rd_asph_5 bxw_rd_asph_6 bxw_rd_asph_7 bxw_rd_asph_8 bxw_internet_3 bxw_internet_4 bxw_internet_5 bxw_internet_6 bxw_internet_7 bxw_internet_8 bxw_police_3 bxw_police_4 bxw_police_5 bxw_police_6 bxw_police_7 bxw_police_8 bxw_pusk_avail_3 bxw_pusk_avail_4 bxw_pusk_avail_5 bxw_pusk_avail_6 bxw_pusk_avail_7 bxw_pusk_avail_8 bxw_n_schl_prm_3 bxw_n_schl_prm_4 bxw_n_schl_prm_5 bxw_n_schl_prm_6 bxw_n_schl_prm_7 bxw_n_schl_prm_8 bxw_dist_district_cap_3 bxw_dist_district_cap_4 bxw_dist_district_cap_5 bxw_dist_district_cap_6 bxw_dist_district_cap_7 bxw_dist_district_cap_8"


* ── Dependency: windowed cohort (run 08_build_firstexp_windowed_nb2005.do first) ──
capture confirm file "3. temp/firstexp_windowed_nb2005.dta"
if _rc {
    di as error "Missing 3. temp/firstexp_windowed_nb2005.dta"
    di as error "Run 08_build_firstexp_windowed_nb2005.do first."
    log close
    exit 601
}

* ── Load panel + merge window-aligned cohort ─────────────────────────────────
use "4. cleandata/analysis_panel_nb2005.dta", clear
keep if in_sample == 1
di as text "N in_sample: " _N

merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)   // never treated in panel
label var g_wave "Window-aligned first-exposure wave (0=never; 2=always-treated)"

xtset village_code year_podes
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024
label var wave_num "PODES wave ordinal (2=2005 ... 8=2024)"

di as text ""
di as text "g_wave distribution (0=never, 2=always-treated dropped, 3-8=cohorts):"
tab g_wave, missing
count if g_wave > 2 & year_podes == 2005
di as text "Estimable ever-treated villages (cohorts 3-8): " r(N)

* ── TWFE benchmark (absorbing D_treat) ───────────────────────────────────────
gen byte D_treat = (wave_num >= g_wave & g_wave > 0)
di as text ""
di as text "TWFE benchmark (D_treat absorbing, window-aligned):"
reghdfe conflict_warga D_treat $ctrl_bxw, absorb(village_code year_podes) vce(cluster village_code)
di as text "  [conflict_warga] TWFE D_treat: b=" %7.4f _b[D_treat] "  SE=" %7.4f _se[D_treat]

* ── Results storage ──────────────────────────────────────────────────────────
tempname pf
postfile `pf' str14 outcome str10 stat double b se z p using "3. temp/csdid_agg_win_nb2005.dta", replace

* ── Loop over outcomes: conflict_warga (primary), conflict_any ───────────────
foreach y in conflict_warga conflict_any {
    di as text ""
    di as text "════════════════════════════════════════════════════════"
    di as text " csdid — outcome = `y'  " cond("`y'"=="conflict_warga","(PRIMARY)","(composite)")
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
    if "`y'" == "conflict_warga" {
        capture csdid_plot, ///
            title("CS(2021): First Earthquake Exposure (MMI>=VI) on Conflict") ///
            subtitle("Window-aligned first exposure; outcome = warga conflict") ///
            xtitle("Waves relative to first exposure") ytitle("ATT") ///
            yline(0, lcolor(gray) lpattern(dash)) legend(off)
        if _rc == 0 {
            * Renamed 2026-07-20: this block plots the WARGA outcome, but it was
            * writing fig_eventstudy_csdid_nb2005.pdf, the same filename that
            * 10_eventstudy_estcomp_figs_nb2005.do writes for the COMPOSITE outcome.
            * Whichever step ran last silently won. The paper's caption says
            * composite, and B6.1 does run after this step, so the rendered figure
            * happened to be right; the collision was still a live hazard.
            graph export "5. output/figures/fig_eventstudy_csdid_warga_nb2005.pdf", replace
            di as text "  Saved figure: fig_eventstudy_csdid_warga_nb2005.pdf"
        }
    }
}

postclose `pf'
use "3. temp/csdid_agg_win_nb2005.dta", clear
export delimited using "5. output/tables/tab_csdid_agg_nb2005.csv", replace
di as text ""
di as text "Saved: 5. output/tables/tab_csdid_agg_nb2005.csv"

di as text ""
di as text "========================================================"
di as text " DONE: $S_DATE $S_TIME"
di as text "========================================================"
log close
