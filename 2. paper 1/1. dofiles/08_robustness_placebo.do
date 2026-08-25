version 19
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
log using "2. log/08_robustness_placebo.log", replace text

* ==============================================================================
* 08_robustness_placebo.do
* Purpose : TWFE robustness variants + Province×Wave FE + event study
*
* Specs (per baseline):
*   A. TWFE: village FE + wave FE
*   B. Triple DiD: Province × Wave FE (absorbs regional time trends)
*   C. dCdH variants (nb2011 only — feasible N ~200k):
*      C1. Main (conservative SE)
*      C2. same_switchers
*      C3. trends_nonparam(prov_id_2003)
*      C4. less_conservative_se
*   D. Event study ± 3 waves, Spec A and Spec B
*
* Baselines:
*   nb2005  podes_mmi_native_b2005.dta  ← PRIMARY
*   nb2008  podes_mmi_native_b2008.dta
*   nb2011  podes_mmi_native_b2011.dta
*   b2003   podes_mmi_b2003.dta
*
* Output (per baseline):
*   5. output/tables/tab_fe_robustness_{tag}.tex
*   2. log/08_robustness_placebo.log
* ==============================================================================

di as text _dup(60) "="
di as text "08_robustness_placebo.do  START  $S_DATE  $S_TIME"
di as text _dup(60) "="

* ═══ DEPRECATED 2026-07-17 — DO NOT RUN ═══════════════════════════════════
* This file's control set still contains L_pop / L_n_hh / L_n_puskesmas. After the
* data-layer fix those are honestly MISSING for the waves BPS never collected them
* (they were fabricated zeros before, and a zero never listwise-deletes). Running
* this file would silently estimate on roughly a third of the intended sample and
* still write a clean log. It is NOT called by 00_master_paper1_nb2005.do and feeds
* no paper table. To revive it, port the control set to the Phase-3 definition:
*   L_any_hh_elec L_rd_asph L_internet L_police L_pusk_avail L_n_schl_prm L_dist_district_cap
* See quality_reports/session_logs/2026-07-17_block0-datalayer.md
error 601
* ══════════════════════════════════════════════════════════════════════════

global ctrl "L_pop L_rd_asph L_any_hh_elec L_n_schl_prm L_dist_district_cap"

* ── Baseline definitions ──────────────────────────────────────────────────────
local b_tags  "nb2005 nb2008 nb2011 b2003"
if "$B_TAGS_ACTIVE" != "" local b_tags "$B_TAGS_ACTIVE"   // override from 00_master.do
local file_nb2005 "4. cleandata/podes_mmi_native_b2005.dta"
local file_nb2008 "4. cleandata/podes_mmi_native_b2008.dta"
local file_nb2011 "4. cleandata/podes_mmi_native_b2011.dta"
local file_b2003  "4. cleandata/podes_mmi_b2003.dta"
local label_nb2005 "Native 2005 (PRIMARY)"
local label_nb2008 "Native 2008"
local label_nb2011 "Native 2011"
local label_b2003  "id\_parent\_2003, 8 waves"

capture mkdir "5. output/tables"


* ==============================================================================
* MAIN LOOP
* ==============================================================================

foreach tag of local b_tags {

    local bfile "`file_`tag''"
    capture confirm file "`bfile'"
    if _rc != 0 {
        di as text _newline "  [`tag'] `bfile' not found — skipping"
        continue
    }

    di as text _newline _dup(60) "-"
    di as text "BASELINE: `tag'  (`label_`tag'')"
    di as text _dup(60) "-"

    use "`bfile'", clear
    keep if in_sample == 1
    clonevar W2_D   = L3_D_mmi6
    clonevar W1_D   = L2_D_mmi6
    clonevar W2_mmi = L3_mmi_mean

    bysort id_parent_2003 (year_podes): gen wave_num = _n
    label var wave_num "Survey wave ordinal (evenly spaced)"

    * ── A: MAIN TWFE ──────────────────────────────────────────────────────────
    qui reghdfe conflict_any W2_D $ctrl, ///
        absorb(village_code year_podes) vce(cluster village_code)
    est store m_main_`tag'
    di as text "A. TWFE: b=" %7.4f _b[W2_D] "  SE=" %7.4f _se[W2_D] "  N=" e(N)

    * ── B: Province × Wave FE ─────────────────────────────────────────────────
    capture reghdfe conflict_any W2_D $ctrl, ///
        absorb(village_code i.prov_id_2003#i.year_podes) vce(cluster village_code)
    if !_rc {
        est store m_pxw_`tag'
        di as text "B. PROV×WAVE: b=" %7.4f _b[W2_D] "  SE=" %7.4f _se[W2_D] "  N=" e(N)
    }
    else di as text "B. PROV×WAVE: failed (rc=" _rc ")"

    * ── C: dCdH variants (nb2011 only) ───────────────────────────────────────
    gen _fw = year_podes if W2_D == 1       // FIRST treatment calendar year
    bysort id_parent_2003: egen gvar = min(_fw)
    replace gvar = 0 if missing(gvar)
    drop _fw
    gen byte excl_2008 = (gvar == 2008)
    di as text "C. gvar distribution:"
    tab gvar

    if "`tag'" == "nb2011" {
        * C1. Main — conservative SE
        di as text "C1. dCdH nb2011 main:"
        capture did_multiplegt_dyn conflict_any village_code wave_num W2_D ///
            if !excl_2008, effects(3) placebo(2) controls($ctrl) ///
            cluster(village_code) graph_off
        if !_rc {
            mat dcdh_b = e(b)
            di as text "  E1=" %7.4f dcdh_b[1,1] "  E2=" %7.4f dcdh_b[1,2] ///
                       "  E3=" %7.4f dcdh_b[1,3]
            di as text "  P1=" %7.4f dcdh_b[1,4] "  P2=" %7.4f dcdh_b[1,5]
        }
        else di as text "  C1 failed (rc=" _rc ")"

        * C2. same_switchers
        di as text "C2. dCdH nb2011 same_switchers:"
        capture did_multiplegt_dyn conflict_any village_code wave_num W2_D ///
            if !excl_2008, effects(3) placebo(2) controls($ctrl) ///
            cluster(village_code) graph_off same_switchers
        if !_rc {
            capture mat _sw = e(b_hat)
            if _rc capture mat _sw = e(b)
            if !_rc di as text "  E1=" %7.4f _sw[1,1] "  E2=" %7.4f _sw[1,2]
        }
        else di as text "  C2 same_switchers failed (rc=" _rc ")"

        * C3. trends_nonparam(prov_id_2003)
        di as text "C3. dCdH nb2011 trends_nonparam:"
        capture did_multiplegt_dyn conflict_any village_code wave_num W2_D ///
            if !excl_2008, effects(3) placebo(2) controls($ctrl) ///
            cluster(village_code) graph_off trends_nonparam(prov_id_2003)
        if !_rc {
            capture mat _tnp = e(b_hat)
            if _rc capture mat _tnp = e(b)
            if !_rc di as text "  E1=" %7.4f _tnp[1,1] "  E2=" %7.4f _tnp[1,2]
        }
        else di as text "  C3 trends_nonparam failed (rc=" _rc ")"

        * C4. less_conservative_se
        di as text "C4. dCdH nb2011 less_conservative_se:"
        capture did_multiplegt_dyn conflict_any village_code wave_num W2_D ///
            if !excl_2008, effects(3) placebo(2) controls($ctrl) ///
            cluster(village_code) graph_off less_conservative_se
        if !_rc {
            capture mat _lc = e(b_hat)
            if _rc capture mat _lc = e(b)
            if !_rc di as text "  E1=" %7.4f _lc[1,1] "  E2=" %7.4f _lc[1,2]
        }
        else di as text "  C4 less_conservative_se failed (rc=" _rc ")"
    }
    else di as text "C. dCdH variants: skipped for `tag' (see nb2011)"

    * ── D: Event Study (Spec A + Spec B) ─────────────────────────────────────
    di as text "D. Event study:"

    gen _fw2 = wave_num if W2_D == 1        // FIRST treatment wave ordinal
    bysort id_parent_2003: egen fwn = min(_fw2)
    replace fwn = 9999 if missing(fwn)
    drop _fw2

    gen k = wave_num - fwn if fwn != 9999
    replace k = -3 if !missing(k) & k < -3
    replace k =  4 if !missing(k) & k >  4

    gen byte km3 = (k == -3) & !missing(k)
    gen byte km2 = (k == -2) & !missing(k)
    gen byte kp0 = (k ==  0) & !missing(k)
    gen byte kp1 = (k ==  1) & !missing(k)
    gen byte kp2 = (k ==  2) & !missing(k)
    gen byte kp3 = (k ==  3) & !missing(k)
    gen byte kp4 = (k ==  4) & !missing(k)

    * Spec A: village + wave FE — include never-treated (k=.) as control group
    capture qui reghdfe conflict_any km3 km2 kp0 kp1 kp2 kp3 kp4 $ctrl, ///
        absorb(village_code year_podes) vce(cluster village_code)
    if !_rc {
        est store evA_`tag'
        di as text "  Spec A: km3=" %7.4f _b[km3] "  km2=" %7.4f _b[km2] ///
                   "  kp0=" %7.4f _b[kp0]
    }
    else di as text "  Spec A failed (rc=" _rc ")"

    * Spec B: village + province × wave FE — include never-treated as control group
    capture qui reghdfe conflict_any km3 km2 kp0 kp1 kp2 kp3 kp4 $ctrl, ///
        absorb(village_code i.prov_id_2003#i.year_podes) vce(cluster village_code)
    if !_rc {
        est store evB_`tag'
        di as text "  Spec B: km3=" %7.4f _b[km3] "  km2=" %7.4f _b[km2] ///
                   "  kp0=" %7.4f _b[kp0]
    }
    else di as text "  Spec B failed (rc=" _rc ")"

    * ── Export table per baseline ─────────────────────────────────────────────
    capture estimates dir m_main_`tag'
    if _rc == 0 {
        capture esttab m_main_`tag' m_pxw_`tag' ///
            using "5. output/tables/tab_fe_robustness_`tag'.tex", replace ///
            booktabs label keep(W2_D) ///
            b(4) se(4) star(* 0.1 ** 0.05 *** 0.01) ///
            mtitles("Village+Wave FE" "Village+Prov$\times$Wave FE") ///
            stats(N r2_within, fmt(%9.0fc %9.3f) labels("N" "Within R$^2$")) ///
            nonotes addnotes( ///
                "Clustered SE at village. KRB Medium/High sample." ///
                "Baseline: `label_`tag''." ///
                "Province$\times$Wave FE absorbs regional time trends (incl. Aceh, Poso)." ///
                "* p$<$0.1 ** p$<$0.05 *** p$<$0.01")
        if !_rc di as text "  Exported: tab_fe_robustness_`tag'.tex"
    }

    drop gvar excl_2008 wave_num fwn k km3 km2 kp0 kp1 kp2 kp3 kp4
}

di as text _newline _dup(60) "="
di as text "08_robustness_placebo.do  END  $S_DATE  $S_TIME"
di as text _dup(60) "="

log close
