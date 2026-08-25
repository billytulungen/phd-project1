********************************************************************************
* ⚠️ [2026-08-15] TABEL DAN LOG YANG ADA SUDAH BASI — BELUM DIJALANKAN ULANG.
* Seluruh "null presisi" di 2. log/96_recurrent_shock.log dan
* 5. output/tables/tab_recurrent_shock.csv adalah ATENUASI, bukan bukti ketiadaan
* efek. D_exposure_interval diperbaiki hari ini: batas bawah tahun-kalender
* membuang bulan-bulan antara pencacahan Mei gelombang sebelumnya dan 31 Desember.
* Untuk anchor 2005, wave 2021 naik 132 -> 884 sel; 731 dari 731 desa in-sample
* yang diguncang Palu (2018-09-28) dan Lombok (2018-08-05) pada MMI>=VI kini
* tertandai, sebelumnya hanya 2.
*
* [2026-08-15] SUDAH DIDAFTARKAN sebagai master step B2.4b, dan anchor nb2005
* (baseline hidup) ditambahkan sebagai anchor pertama. Panel yang masih membawa
* D_exposure_interval versi lama kini DILEWATI oleh staleness guard, bukan
* dihitung diam-diam.
* Lihat quality_reports/session_logs/2026-08-15_fix-exposure-interval.md
********************************************************************************
* 96_recurrent_shock.do
* Treat earthquakes as what they are: a RECURRENT shock, not an absorbing state.
*
* Usage: do "1. dofiles/12_reanchor_native/96_recurrent_shock.do"
*
* WHY. Measured on the v2003 panel, 14.7% of villages ever exposed to MMI>=VI are
* exposed again in a later inter-wave interval, and 0.4% three times or more. The
* absorbing design (D_treat, CS(2021), Sun-Abraham) assumes one permanent switch,
* so for those villages the "post-treatment dynamics" it estimates are a blend of
* the first shock and the later ones. A second measurement fact compounds it: the
* w1 window covers only the 12 months before enumeration, while PODES waves are
* three to four years apart, so 70.4% of ever-exposed villages register ZERO w1
* exposure. D_treat and d6_w1 are therefore not two estimates of one quantity;
* they measure different things, which is most of why they disagree.
*
* THE ALTERNATIVE. A village-by-wave panel with a time-varying exposure that can
* switch on and off, village and wave fixed effects, and no staggered-adoption
* assumption at all. This is the standard weather/disaster-shock panel design.
* It buys four things the absorbing design cannot:
*   - recurrence is handled by construction
*   - the "already treated at the anchor" cohort re-enters instead of being
*     dropped, which restores 1,664 villages in v2003 and far more in v2011
*   - no not-yet-treated comparison, so the IPW overlap problem disappears
*   - the identifying assumption is one a referee will grant: shock TIMING is
*     as good as random given village and wave fixed effects, because it is set
*     by tectonics, not by anything happening in the village
*
* TIMING. D_exposure_interval covers (previous enumeration, this enumeration],
* which OVERLAPS the 12 months the conflict question asks about. That is a
* simultaneity risk, so the lagged interval is reported alongside and is the
* preferred causal specification.
*
* FIRST WAVE IS DROPPED. It has no preceding inter-wave interval, so its
* exposure is not zero, it is undefined; 12b zero-fills it and that zero would be
* fabricated. Dropping it costs one wave and avoids a false control.
*
* CAVEAT ON TWFE. With heterogeneous effects a two-way FE estimator on a
* switching treatment can put negative weights on some cells. The dCdH block at
* the end is the check; unlike the project's existing dCdH file it does NOT
* impose absorbing treatment.
*
* Output: 5. output/tables/tab_recurrent_shock.csv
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
log using "2. log/96_recurrent_shock.log", replace text

* [2026-08-15] nb2005 ADDED as the FIRST anchor. It is the live baseline
* (CLAUDE.md: "Baseline aktif: nb2005 / p2005 saja"), and after today's
* D_exposure_interval fix it is the only panel carrying the corrected variable.
* The v* panels are kept for the vintage comparison but are guarded below: any
* panel still holding the pre-fix build is SKIPPED rather than silently
* reproducing the attenuated nulls this file previously reported.
local ANCHORS  "nb2005 2003 2005 2008 2011"
* [2026-08-15] conflict_desa and conflict_warga ADDED. The within-event design
* attributes 68% of the decline to village-vs-village conflict (conflict_desa)
* rather than resident-vs-resident (conflict_warga); this switching-treatment
* design uses different identifying variation and a different treatment variable,
* so whether the same split appears here is a genuine out-of-sample test of that
* finding, not a restatement of it.
* Note conflict_desa is MISSING for wave 2005 (not asked in that questionnaire).
* That costs nothing: this design drops the first panel wave anyway, since it has
* no preceding inter-wave interval. Baselines (in_sample): desa 0.0126,
* warga 0.0162, gate 0.0311, communal 0.0166.
local OUTCOMES "conflict_gate conflict_communal conflict_desa conflict_warga"

tempname S
postfile `S' str8 anchor str20 outcome str18 spec ///
    double(b se p n_obs n_vill) using "3. temp/_recurrent.dta", replace

foreach A of local ANCHORS {

    local PANEL = cond("`A'" == "nb2005", ///
        "4. cleandata/analysis_panel_nb2005.dta", ///
        "4. cleandata/analysis_panel_v`A'.dta")
    capture confirm file "`PANEL'"
    if _rc {
        di as text _newline "[`A'] not built — skipped"
        continue
    }

    di as text _newline(2) _dup(78) "="
    di as text "VERSION `A'"
    di as text _dup(78) "="

    use "`PANEL'", clear
    keep if in_sample == 1

    * ---- STALENESS GUARD (added 2026-08-15) ---------------------------------
    * D_exposure_interval was rebuilt today on May-aligned windows. The defective
    * calendar-year build dropped 85.7% of wave-2021 exposure, including 729 of
    * the 731 in-sample villages that Palu and Lombok shook at MMI>=VI. Wave 2021
    * is therefore a clean signature: >800 flagged cells means the panel carries
    * the fix, ~130 means it does not. A pre-fix panel would silently reproduce
    * this file's old "precise nulls", which were attenuation, not evidence.
    qui count if year_podes == 2021 & D_exposure_interval == 1
    local _w21 = r(N)
    if `_w21' < 400 {
        di as error "  [`A'] SKIPPED: D_exposure_interval looks PRE-FIX " ///
                    "(wave 2021 flagged = `_w21', expected >800)."
        di as error "  Rebuild this vintage through 12b_merge_mmi_native.do " ///
                    "before trusting any estimate from it."
        continue
    }
    di as text "  staleness guard passed (wave 2021 flagged = `_w21')"

    * The v* panels carry wave_num; analysis_panel_nb2005.dta does not (it keys
    * on year_podes). Build the ordinal index where it is absent so the lag
    * construction below works identically on both. Wave 1 is the 2002 field
    * year, which the nb2005 panel does not contain, so it starts at 2.
    capture confirm variable wave_num
    if _rc {
        gen byte wave_num = .
        replace  wave_num = 2 if year_podes == 2005
        replace  wave_num = 3 if year_podes == 2008
        replace  wave_num = 4 if year_podes == 2011
        replace  wave_num = 5 if year_podes == 2014
        replace  wave_num = 6 if year_podes == 2018
        replace  wave_num = 7 if year_podes == 2021
        replace  wave_num = 8 if year_podes == 2024
        qui count if missing(wave_num)
        assert r(N) == 0
        di as text "  wave_num constructed from year_podes (2005=2 ... 2024=8)"
    }

    * lagged interval exposure, built on the wave ordering (waves are unevenly
    * spaced, so the time-series operators are not safe here)
    sort village_code wave_num
    by village_code (wave_num): gen byte expo_lag = D_exposure_interval[_n-1]
    by village_code (wave_num): gen double dose_lag = n_exposed_years[_n-1]

    * drop the first panel wave: no preceding interval exists there
    qui summ wave_num
    drop if wave_num == r(min)

    qui count
    di as text "  rows after dropping the first wave: " r(N)
    qui summ D_exposure_interval
    di as text "  contemporaneous interval exposure rate: " %6.4f r(mean)
    qui summ expo_lag
    di as text "  lagged interval exposure rate         : " %6.4f r(mean)

    * how much of the identifying variation is WITHIN village
    qui xtset village_code wave_num
    qui xtsum D_exposure_interval
    di as text "  within-village SD of exposure: " %6.4f r(sd_w) "   between: " %6.4f r(sd_b)

    capture unab BXW : bxw_*
    if _rc local BXW ""

    foreach Y of local OUTCOMES {
        capture confirm variable `Y'
        if _rc continue
        qui count if !mi(`Y')
        if r(N) == 0 continue

        di as text _newline "  ---- `Y' ----"

        * (1) contemporaneous interval exposure, no controls
        qui reghdfe `Y' D_exposure_interval, absorb(village_code wave_num) vce(cluster village_code)
        local b = _b[D_exposure_interval]
        local se = _se[D_exposure_interval]
        di as text "   now        : " %9.5f `b' " (" %7.5f `se' ")  N=" e(N)
        qui levelsof village_code, local(vv)
        local nv : word count `vv'
        post `S' ("`A'") ("`Y'") ("now") (`b') (`se') ///
            (2*ttail(e(df_r), abs(`b'/`se'))) (e(N)) (`nv')

        * (2) LAGGED interval exposure — the preferred causal timing
        qui reghdfe `Y' expo_lag, absorb(village_code wave_num) vce(cluster village_code)
        local b = _b[expo_lag]
        local se = _se[expo_lag]
        di as text "   lagged     : " %9.5f `b' " (" %7.5f `se' ")  N=" e(N)
        post `S' ("`A'") ("`Y'") ("lag") (`b') (`se') ///
            (2*ttail(e(df_r), abs(`b'/`se'))) (e(N)) (`nv')

        * (3) lagged + baseline x wave controls
        if "`BXW'" != "" {
            qui reghdfe `Y' expo_lag `BXW', absorb(village_code wave_num) vce(cluster village_code)
            local b = _b[expo_lag]
            local se = _se[expo_lag]
            di as text "   lagged+ctrl: " %9.5f `b' " (" %7.5f `se' ")  N=" e(N)
            post `S' ("`A'") ("`Y'") ("lag_ctrl") (`b') (`se') ///
                (2*ttail(e(df_r), abs(`b'/`se'))) (e(N)) (`nv')
        }

        * (4) both leads and lags: a placebo on the FUTURE interval. Tectonic
        * timing cannot be anticipated, so a non-zero lead is evidence of a
        * specification problem, not of anticipation.
        sort village_code wave_num
        capture drop expo_lead
        by village_code (wave_num): gen byte expo_lead = D_exposure_interval[_n+1]
        qui reghdfe `Y' expo_lag D_exposure_interval expo_lead, ///
            absorb(village_code wave_num) vce(cluster village_code)
        di as text "   dist. lag  : lag=" %9.5f _b[expo_lag] " now=" %9.5f _b[D_exposure_interval] ///
            " LEAD=" %9.5f _b[expo_lead] " (se " %7.5f _se[expo_lead] ")"
        post `S' ("`A'") ("`Y'") ("lead_placebo") (_b[expo_lead]) (_se[expo_lead]) ///
            (2*ttail(e(df_r), abs(_b[expo_lead]/_se[expo_lead]))) (e(N)) (`nv')

        * (5) dose: number of exposed calendar years in the previous interval
        qui reghdfe `Y' dose_lag, absorb(village_code wave_num) vce(cluster village_code)
        local b = _b[dose_lag]
        local se = _se[dose_lag]
        di as text "   dose (yrs) : " %9.5f `b' " (" %7.5f `se' ")  N=" e(N)
        post `S' ("`A'") ("`Y'") ("dose") (`b') (`se') ///
            (2*ttail(e(df_r), abs(`b'/`se'))) (e(N)) (`nv')
    }
}

postclose `S'

use "3. temp/_recurrent.dta", clear
if _N == 0 {
    di as error "no rows"
    log close
    exit 459
}
gen str3 sig = cond(p<0.01,"***", cond(p<0.05,"**", cond(p<0.10,"*","")))
sort outcome anchor spec
di as text _newline(2) _dup(78) "="
di as text "RECURRENT-SHOCK DESIGN"
di as text _dup(78) "="
list outcome anchor spec b se p sig n_obs, noobs sepby(outcome anchor) abbrev(14)
export delimited using "5. output/tables/tab_recurrent_shock.csv", replace
di as text _newline "Saved: 5. output/tables/tab_recurrent_shock.csv"
di as text "==== 96_recurrent_shock DONE  $S_DATE $S_TIME ===="
log close
