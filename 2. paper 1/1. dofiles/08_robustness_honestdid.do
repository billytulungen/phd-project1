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
log using "2. log/08_robustness_honestdid.log", replace text

* ==============================================================================
* 08_robustness_honestdid.do
* Purpose : HonestDiD sensitivity analysis (Rambachan & Roth 2023)
*
* Baselines:
*   nb2005  podes_mmi_native_b2005.dta  ← PRIMARY
*   nb2008  podes_mmi_native_b2008.dta
*   nb2011  podes_mmi_native_b2011.dta
*   b2003   podes_mmi_b2003.dta
*
* Methods (per baseline):
*   DeltaSD: Smoothness Deviation (FLCI) — M = max slope change
*   DeltaRM: Relative Magnitudes (C-LF)  — M-bar = ratio to pre-trend
*
* Event study: km3 km2 [ref=km1] kp0 kp1 kp2 kp3 kp4
*   pre(1/2) = indices of km3, km2
*   post(3/7) = indices of kp0-kp4
*
* Output (per baseline):
*   5. output/figures/fig_honestdid_sd_{tag}.{pdf,png}
*   5. output/figures/fig_honestdid_rm_{tag}.{pdf,png}
*   2. log/08_robustness_honestdid.log
* ==============================================================================

di as text _dup(60) "="
di as text "08_robustness_honestdid.do  START  $S_DATE  $S_TIME"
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

capture mkdir "5. output/figures"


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
    clonevar W2_D = L3_D_mmi6

    bysort id_parent_2003 (year_podes): gen wave_num = _n
    gen _fw = wave_num if W2_D == 1         // FIRST treatment wave ordinal
    bysort id_parent_2003: egen fwn = min(_fw)
    replace fwn = 9999 if missing(fwn)
    drop _fw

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

    * Event study regression — k=-1 is reference; never-treated (k=.) serve as controls
    qui reghdfe conflict_any km3 km2 kp0 kp1 kp2 kp3 kp4 $ctrl, ///
        absorb(village_code year_podes) vce(cluster village_code)

    di as text "Event Study (Spec A):"
    di as text "  Pre:  km3=" %7.4f _b[km3] "  km2=" %7.4f _b[km2]
    di as text "  Post: kp0=" %7.4f _b[kp0] "  kp1=" %7.4f _b[kp1]
    local ci_lo = _b[kp0] - 1.96 * _se[kp0]
    local ci_hi = _b[kp0] + 1.96 * _se[kp0]
    di as text "  Standard 95% CI [kp0]: [" %7.4f `ci_lo' ", " %7.4f `ci_hi' "]"

    * ── HonestDiD: Smoothness Deviation (DeltaSD) ────────────────────────────
    di as text _newline "--- DeltaSD (Smoothness Deviation, FLCI) ---"
    honestdid, pre(1/2) post(3/7) delta(sd) mvec(0(0.01)0.05) alpha(0.05) ///
        coefplot ///
        xtitle("M (max slope change)", size(small)) ///
        ytitle("95% Robust CI: P(Conflict)", size(small)) ///
        title("DeltaSD — `tag'  (`label_`tag'')", size(medsmall)) ///
        yline(0, lcolor(black) lwidth(thin))
    graph export "5. output/figures/fig_honestdid_sd_`tag'.pdf", replace
    graph export "5. output/figures/fig_honestdid_sd_`tag'.png", replace width(1600)
    di as text "  Exported: fig_honestdid_sd_`tag'.pdf/png"

    * ── HonestDiD: Relative Magnitudes (DeltaRM) ─────────────────────────────
    di as text _newline "--- DeltaRM (Relative Magnitudes, C-LF) ---"
    honestdid, pre(1/2) post(3/7) delta(rm) mvec(0(0.25)2) alpha(0.05) ///
        coefplot ///
        xtitle("M-bar (relative magnitude bound)", size(small)) ///
        ytitle("95% Robust CI: P(Conflict)", size(small)) ///
        title("DeltaRM — `tag'  (`label_`tag'')", size(medsmall)) ///
        yline(0, lcolor(black) lwidth(thin))
    graph export "5. output/figures/fig_honestdid_rm_`tag'.pdf", replace
    graph export "5. output/figures/fig_honestdid_rm_`tag'.png", replace width(1600)
    di as text "  Exported: fig_honestdid_rm_`tag'.pdf/png"

    drop wave_num fwn k km3 km2 kp0 kp1 kp2 kp3 kp4
}

di as text _newline _dup(60) "="
di as text "08_robustness_honestdid.do  END  $S_DATE  $S_TIME"
di as text _dup(60) "="
di as text ""
di as text "Outputs: fig_honestdid_{sd,rm}_{nb2005,nb2008,nb2011,b2003}.{pdf,png}"

log close
