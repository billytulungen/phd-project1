********************************************************************************
* GENERATED FILE - do not edit by hand.
* Source   : 1. dofiles/06_analysis_main_windowed_nb2005.do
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
* 06_analysis_main_windowed_v2003.do
* Main TWFE-LPM on SURVEY-WINDOW-ALIGNED exposure (May-to-May windows from event
* dates; see gis/06_build_exposure_windowed.py). Replaces the calendar-year
* L_mmi/L_D_mmi6 main table so the whole paper uses one timing convention.
*   w1 = 12-month window fully BEFORE the conflict reference window (primary)
*   w0 = contemporaneous (overlaps conflict window); w2, w3 = further lags
* Columns: (1) continuous mmi_w1  (2) D6_w1  (3) DL D6 w1-w3
*          (4) D5_w1  (5) D7_w1   (6) D6_w0 + D6_w1
* Outcome: conflict_gate (warga reported in log for text).
* Output: 5. output/tables/tab_main_windowed_v2003.tex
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
log using "2. log/06_analysis_main_windowed_v2003.log", replace text

di as text "==== Main TWFE, survey-windowed exposure — v2003 ===="
di as text " Date: $S_DATE $S_TIME"

* Controls (2026-07-17): pop/n_hh dropped -- absent from raw PODES 2014+ (BPS stopped
* disseminating them), so they were fabricated zeros and are now honestly missing.
* Puskesmas count -> binary pusk_avail: PODES 2008 has no count (r604d_3/e_3 do not
* exist), so L_n_puskesmas alone deletes wave 2011. See session log 2026-07-17.
* [version build] the baseline-x-wave list has as many entries as this
* version has waves, so ctrl_base is filled in right after the panel loads,
* with `unab`, instead of being hardcoded to the 8-wave 2005 names.
global ctrl_base ""

* [version build] windowed exposure is already in the version analysis panel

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
* [version build] exposure columns come from the panel; zero-filled there
confirm variable d6_w1
* Backslash tunggal, bukan ganda. Stata menyimpan backslash secara literal, jadi
* "\\(" menghasilkan "\\(" di .tex -- dan di dalam tabular LaTeX "\\" adalah
* pemutus baris, sehingga label pecah dan tabel rusak. Itulah sebabnya tabel di
* 6. paper/ selama ini harus dipoles tangan. Diperbaiki 2026-07-28.
label var mmi_w1 "MMI (max, window \(t{-}1\))"
label var d6_w1  "MMI\(\geq\)VI (window \(t{-}1\))"
label var d6_w2  "MMI\(\geq\)VI (window \(t{-}2\))"
label var d6_w3  "MMI\(\geq\)VI (window \(t{-}3\))"
label var d6_w0  "MMI\(\geq\)VI (contemporaneous)"
label var d5_w1  "MMI\(\geq\)V (window \(t{-}1\))"
label var d7_w1  "MMI\(\geq\)VII (window \(t{-}1\))"
quietly summarize conflict_gate
local base_any = r(mean)
di as text "  baseline conflict_gate = " %6.4f `base_any' "   N in_sample = " _N

* ── [2026-08-05] D_treat leads the table ──────────────────────────────────────
* CLAUDE.md has designated the absorbing D_treat the primary specification since
* the 2026-07-27 nagari fix, but this table opened with the episodic d6_w1. That
* mattered once inference was done properly: D_treat survives kabupaten (t=-2.59)
* and even province clustering (t=-2.29, 28 clusters), while d6_w1 does not
* (t=-1.64, p=0.102). D_treat is also the specification that survives dropping
* Aceh, Nias, the whole 2004-05 cohort and all of Sumatra, whereas d6_w1 collapses
* without Aceh. The strongest and most robust estimate should be read first.
* [version build] g_wave is already in the version analysis panel; files
* that loaded the raw MMI panel still need the merge, on the anchor key.
capture confirm variable g_wave
if _rc {
    merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_p2003.dta", ///
        keepusing(g_wave) keep(master match) nogenerate
    replace g_wave = 0 if missing(g_wave)
}
* [version build] D_treat is precomputed in the version analysis panel;
* rebuilt here for files that loaded the raw MMI panel instead.
capture confirm variable D_treat
if _rc gen byte D_treat = (wave_num >= g_wave & g_wave > 0)

eststo clear
eststo m0:  reghdfe conflict_gate D_treat, absorb(village_code wave_num) vce(cluster village_code)
eststo m0c: reghdfe conflict_gate D_treat $ctrl_base, absorb(village_code wave_num) vce(cluster village_code)
eststo m1: reghdfe conflict_gate mmi_w1 $ctrl_base, absorb(village_code wave_num) vce(cluster village_code)
eststo m2: reghdfe conflict_gate d6_w1 $ctrl_base, absorb(village_code wave_num) vce(cluster village_code)
eststo m3: reghdfe conflict_gate d6_w1 d6_w2 d6_w3 $ctrl_base, absorb(village_code wave_num) vce(cluster village_code)
eststo m4: reghdfe conflict_gate d5_w1 $ctrl_base, absorb(village_code wave_num) vce(cluster village_code)
eststo m5: reghdfe conflict_gate d7_w1 $ctrl_base, absorb(village_code wave_num) vce(cluster village_code)
eststo m6: reghdfe conflict_gate d6_w0 d6_w1 $ctrl_base, absorb(village_code wave_num) vce(cluster village_code)

di as text " "
di as text "==== key coefficients (echo) ===="
estimates restore m1
di as text "  (1) mmi_w1: " %8.5f _b[mmi_w1] " (" %7.5f _se[mmi_w1] ")  N=" e(N)
estimates restore m2
di as text "  (2) d6_w1:  " %8.4f _b[d6_w1] " (" %7.4f _se[d6_w1] ")"
estimates restore m3
di as text "  (3) DL: w1=" %8.4f _b[d6_w1] " (" %6.4f _se[d6_w1] ")  w2=" %8.4f _b[d6_w2] " (" %6.4f _se[d6_w2] ")  w3=" %8.4f _b[d6_w3] " (" %6.4f _se[d6_w3] ")"
estimates restore m4
di as text "  (4) d5_w1:  " %8.4f _b[d5_w1] " (" %7.4f _se[d5_w1] ")"
estimates restore m5
di as text "  (5) d7_w1:  " %8.4f _b[d7_w1] " (" %7.4f _se[d7_w1] ")"
estimates restore m6
di as text "  (6) w0=" %8.4f _b[d6_w0] " (" %6.4f _se[d6_w0] ")  w1=" %8.4f _b[d6_w1] " (" %6.4f _se[d6_w1] ")"

* conflict_communal for text
reghdfe conflict_communal d6_w1 $ctrl_base, absorb(village_code wave_num) vce(cluster village_code)
di as text "  [communal] d6_w1: " %8.4f _b[d6_w1] " (" %7.4f _se[d6_w1] ")  N=" e(N)

* ── [2026-08-05] Kabupaten-clustered inference for the headline column ────────
* The table below reports village-clustered SEs, the field convention. But
* treatment here is earthquake exposure, which is strongly spatially clustered,
* and the 2026-07-31 audit found village clustering understates SEs by roughly a
* factor of two against kabupaten. A referee will ask. Rather than make them turn
* to the appendix, compute it here and state it in the note. The point estimate is
* unchanged by construction; only inference moves.
capture confirm variable kab_id
if _rc {
    capture gen long kab_id = real(substr(id_parent_2003, 1, 4))
    if _rc gen long kab_id = real(substr(id_parent_2003, 1, 4))
}
qui reghdfe conflict_gate D_treat $ctrl_base, absorb(village_code wave_num) vce(cluster kab_id)
local se_kabD : display %6.4f _se[D_treat]
local t_kabD  : display %5.2f _b[D_treat]/_se[D_treat]
local p_kabD  : display %5.3f 2*ttail(e(N_clust)-1, abs(_b[D_treat]/_se[D_treat]))
local n_kab   = e(N_clust)
qui reghdfe conflict_gate d6_w1 $ctrl_base, absorb(village_code wave_num) vce(cluster kab_id)
local se_kabE : display %6.4f _se[d6_w1]
local t_kabE  : display %5.2f _b[d6_w1]/_se[d6_w1]
local p_kabE  : display %5.3f 2*ttail(e(N_clust)-1, abs(_b[d6_w1]/_se[d6_w1]))
di as text "  [cluster check, kabupaten, `n_kab' clusters]"
di as text "    D_treat SE=`se_kabD' t=`t_kabD' p=`p_kabD'"
di as text "    d6_w1   SE=`se_kabE' t=`t_kabE' p=`p_kabE'"

esttab m0 m0c m1 m2 m3 m4 m5 m6 using "5. output/tables/tab_main_windowed_v2003.tex", replace ///
    booktabs label nomtitles                                           ///
    mgroups("Outcome: mass brawl, gate item (binary)", pattern(1 0 0 0 0 0 0 0) ///
        prefix(\multicolumn{@span}{c}{) suffix(}) span erepeat(\cmidrule(lr){@span})) ///
    b(4) se(4) star(* 0.1 ** 0.05 *** 0.01)                            ///
    keep(D_treat mmi_w1 d6_w1 d6_w2 d6_w3 d5_w1 d7_w1 d6_w0)           ///
    order(D_treat mmi_w1 d6_w0 d6_w1 d6_w2 d6_w3 d5_w1 d7_w1)          ///
    stats(N r2_a, fmt(%9.0fc %9.3f) labels("Observations" "Adj. R-squared")) ///
    nonotes addnotes(                                                  ///
        "Standard errors clustered at village level in parentheses."   ///
        "Columns (1) and (2) report the primary absorbing specification: a village is treated from" ///
        "the first survey wave following its first MMI\(\geq\)VI exposure onward. Columns (3) to (8)" ///
        "report episodic exposure in a given window." ///
        "Earthquake exposure is spatially clustered, so village-level clustering may understate" ///
        "uncertainty. Re-clustering at the kabupaten level (`n_kab' clusters) leaves every point estimate" ///
        "unchanged and gives, for column (2), SE = `se_kabD', t = `t_kabD', p = `p_kabD'; for column (4)," ///
        "SE = `se_kabE', t = `t_kabE', p = `p_kabE'. The absorbing estimate is the one that survives" ///
        "this and province-level clustering; see the clustering robustness table." ///
        "All specifications include village and survey-wave fixed effects, plus seven baseline village" ///
        "characteristics interacted with wave dummies: household electricity, paved road, internet access," ///
        "police post, health centre, primary schools, and distance to the district capital." ///
        "Baseline values are taken from its own first wave (2003, enumerated August 2002), which is" ///
        "contemporaneous with the first sample wave, so it is NOT pre-treatment for villages exposed before August 2002. Lagged rather than baseline covariates would be" ///
        "bad controls: exposure raises primary schools and paved roads and lowers police presence" ///
        "(see the mechanism table on village characteristics)." ///   // [2026-07-29] \ref{} dibuang: esttab meng-escape garis bawah menjadi \_ di dalam nama label, dan LaTeX menolaknya "Missing \endcsname"
        "Exposure windows are May-to-May 12-month blocks aligned to PODES enumeration;" ///
        "window t-1 lies fully before the conflict reference window." ///
        "* p$<$0.1, ** p$<$0.05, *** p$<$0.01")
di as text "Saved: 5. output/tables/tab_main_windowed_v2003.tex"
di as text "==== DONE $S_DATE $S_TIME ===="
log close
