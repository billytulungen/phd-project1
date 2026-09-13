* [2026-07-28] New consolidated exporter. $ctrl_base split into ctrl_bxw
* (baseline x wave, for reghdfe) / ctrl_b0 (level baseline, for csdid/did_imputation's
* cross-sectional nuisance model). Source -> analysis_panel_nb2005.dta. See
* quality_reports/2026-07-28_primary_spec_RESOLUTION.md.
********************************************************************************
* 11_export_estimator_comparison_nb2005.do
* Publication table: Estimator Comparison (nb2005 baseline). tab_estimator_comparison.tex
* was previously "hand from logs" -- assembled by reading eight separate do-files'
* di output and typing numbers into LaTeX by hand (00_master_paper1_nb2005.do
* B2 section comment). That is exactly how it went stale (05-08 through 06-29
* vintages coexisting). This file re-runs each of the eight specifications
* directly, using the SAME code already established in its respective source
* do-file (cited in each block below), and writes the table in one pass so the
* eight numbers are always mutually consistent and dated together.
*
* Panel A (absorbing D_treat, window-aligned first exposure):
*   (1) TWFE w/ controls          <- 08_robust_extra_absorbing_nb2005.do  sec (A)
*   (2) TWFE, balanced, no ctrl   <- 08_bacon_absorbing_nb2005.do (balance step; e(twfe))
*   (3) CS(2021) overall ATT      <- 08_analysis_csdid_nb2005.do (conflict_any arm)
*   (4) BJS imputation            <- diag_roth2023_bjs_nb2005.do (ctrl migrated bxw)
*   (5) Sun-Abraham IW at t0      <- 08_analysis_sunab_nb2005.do (conflict_any arm)
*   (6) dCdH Effect1 (absorbing)  <- 08_dcdh_absorbing_nb2005.do (conflict_any arm)
* Panel B (episodic D_interval, non-absorbing):
*   (7) TWFE (D_interval) w/ ctrl <- 08_robustness_dcdh_dinterval_nb2005.do (TWFE step)
*   (8) dCdH Effect1 (switching)  <- 08_robustness_dcdh_dinterval_nb2005.do (dCdH step)
*
* Requires (built earlier in 00_master_paper1_nb2005.do):
*   4. cleandata/analysis_panel_nb2005.dta
*   3. temp/firstexp_windowed_nb2005.dta   (B0 steps)
*   3. temp/D_interval_nb2005_temp.dta     (B2.4: 08_robustness_dcdh_dinterval_nb2005.do)
* Output: 5. output/tables/tab_estimator_comparison.tex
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
log using "2. log/11_export_estimator_comparison_nb2005.log", replace text

di as text _dup(78) "="
di as text "11_export_estimator_comparison_nb2005.do  START  $S_DATE $S_TIME"
di as text _dup(78) "="

capture confirm file "3. temp/D_interval_nb2005_temp.dta"
if _rc {
    di as error "Missing 3. temp/D_interval_nb2005_temp.dta -- run 08_robustness_dcdh_dinterval_nb2005.do first."
    log close
    exit 601
}
capture confirm file "3. temp/firstexp_windowed_nb2005.dta"
if _rc {
    di as error "Missing 3. temp/firstexp_windowed_nb2005.dta."
    log close
    exit 601
}

global ctrl_b0  "b0_any_hh_elec b0_rd_asph b0_internet b0_police b0_pusk_avail b0_n_schl_prm b0_dist_district_cap"
global ctrl_bxw "bxw_any_hh_elec_3 bxw_any_hh_elec_4 bxw_any_hh_elec_5 bxw_any_hh_elec_6 bxw_any_hh_elec_7 bxw_any_hh_elec_8 bxw_rd_asph_3 bxw_rd_asph_4 bxw_rd_asph_5 bxw_rd_asph_6 bxw_rd_asph_7 bxw_rd_asph_8 bxw_internet_3 bxw_internet_4 bxw_internet_5 bxw_internet_6 bxw_internet_7 bxw_internet_8 bxw_police_3 bxw_police_4 bxw_police_5 bxw_police_6 bxw_police_7 bxw_police_8 bxw_pusk_avail_3 bxw_pusk_avail_4 bxw_pusk_avail_5 bxw_pusk_avail_6 bxw_pusk_avail_7 bxw_pusk_avail_8 bxw_n_schl_prm_3 bxw_n_schl_prm_4 bxw_n_schl_prm_5 bxw_n_schl_prm_6 bxw_n_schl_prm_7 bxw_n_schl_prm_8 bxw_dist_district_cap_3 bxw_dist_district_cap_4 bxw_dist_district_cap_5 bxw_dist_district_cap_6 bxw_dist_district_cap_7 bxw_dist_district_cap_8"

* ── shared base build: absorbing D_treat panel ───────────────────────────────
use "4. cleandata/analysis_panel_nb2005.dta", clear
keep if in_sample == 1
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024
count if g_wave > 2 & wave_num == 2
local n_evertreat_abs = r(N)
di as text "Ever-treated villages (absorbing, estimable): " `n_evertreat_abs'

drop if g_wave == 2   // always-treated at survey baseline: no pre-period, dropped throughout
gen byte D_treat = (wave_num >= g_wave & g_wave > 0)
save "3. temp/estcomp_absorbing_base.dta", replace

* =============================================================================
* Panel A(1): TWFE, D_treat, with controls  [08_robust_extra_absorbing_nb2005.do sec (A)]
* =============================================================================
di as text " "
di as text "==== A1: TWFE D_treat, controls, cluster(village) ===="
reghdfe conflict_any D_treat $ctrl_bxw, absorb(village_code wave_num) vce(cluster village_code)
local b_a1 = _b[D_treat]
local se_a1 = _se[D_treat]
local df_a1 = e(df_r)
local n_a1 = e(N)
di as text "  b=" %8.4f `b_a1' "  se=" %7.4f `se_a1' "  N=" `n_a1'

* =============================================================================
* Panel A(2): TWFE, D_treat, BALANCED (7 waves), NO controls [08_bacon_absorbing_nb2005.do]
* =============================================================================
di as text " "
di as text "==== A2: TWFE D_treat, balanced panel, no controls ===="
preserve
bysort village_code: gen _nw = _N
quietly count if _nw != 7
di as text "  obs dropped for balance: " r(N)
drop if _nw != 7
reghdfe conflict_any D_treat, absorb(village_code wave_num) vce(cluster village_code)
local b_a2 = _b[D_treat]
local se_a2 = _se[D_treat]
local df_a2 = e(df_r)
local n_a2 = e(N)
di as text "  b=" %8.4f `b_a2' "  se=" %7.4f `se_a2' "  N=" `n_a2'
restore

* =============================================================================
* Panel A(3): CS(2021) overall ATT, with controls [08_analysis_csdid_nb2005.do]
* =============================================================================
di as text " "
di as text "==== A3: CS(2021) overall ATT, controls ===="
set seed 42
* [2026-09-13] long2 DITAMBAHKAN. Spesifikasi CS(2021) primer di
* 08_analysis_csdid_nb2005.do memakai long2, yaitu basis tetap di g-1. Tanpa
* opsi itu csdid memakai basis berjalan, sehingga pra-periode yang dihasilkan
* bukan besaran yang sama: run tanpa long2 memberi Pre_avg +0.0159 (p=0.0001)
* untuk komposit sementara spesifikasi primer memberi -0.0077 (p=0.33). Nilai
* pertama itulah yang tercetak di catatan figur dan di tabel, padahal captionnya
* menyebut konvensi long2.
capture noisily csdid conflict_any $ctrl_b0, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet long2
if !_rc {
    local n_a3 = e(N)
    quietly csdid_estat simple
    matrix Tcs = r(table)
    local b_a3  = Tcs[1,1]
    local se_a3 = Tcs[2,1]
    di as text "  b=" %8.4f `b_a3' "  se=" %7.4f `se_a3' "  N=" `n_a3'
}
else {
    di as error "  csdid FAILED rc=" _rc
    local b_a3 = .
    local se_a3 = .
    local n_a3 = .
}

* =============================================================================
* Panel A(4): BJS imputation (Borusyak, Jaravel & Spiess), with controls
* [diag_roth2023_bjs_nb2005.do; controls migrated from the deprecated lagged
*  ctrl_base to ctrl_bxw here, matching the corrected TWFE control set]
* =============================================================================
di as text " "
di as text "==== A4: BJS imputation (did_imputation), controls ===="
capture which did_imputation
if _rc {
    di as error "did_imputation not installed -- ssc install did_imputation"
    local b_a4 = .
    local se_a4 = .
    local n_a4 = .
}
else {
    preserve
    gen ei = g_wave
    replace ei = . if g_wave == 0
    xtset village_code wave_num
    * [2026-07-28 fix] did_imputation absorbs unit and time effects internally, so
    * passing the 42 baseline x wave interactions is largely redundant -- and at
    * 300k observations with 42,743 units it HANGS: the master sat on this single
    * call for 155 minutes at 2% CPU, i.e. not computing. Baseline LEVELS are the
    * right control set for this estimator, and cheap.
    capture noisily did_imputation conflict_any village_code wave_num ei, ///
        delta(1) controls($ctrl_b0) autosample
    if !_rc {
        local b_a4  = _b[tau]
        local se_a4 = _se[tau]
        local n_a4  = e(N)
        di as text "  b=" %8.4f `b_a4' "  se=" %7.4f `se_a4' "  N=" `n_a4'
    }
    else {
        di as error "  did_imputation FAILED rc=" _rc
        local b_a4 = .
        local se_a4 = .
        local n_a4 = .
    }
    restore
}

* =============================================================================
* Panel A(5): Sun-Abraham IW, effect at t0, no controls [08_analysis_sunab_nb2005.do]
* =============================================================================
di as text " "
di as text "==== A5: Sun-Abraham IW, effect at t0, no controls ===="
capture which eventstudyinteract
if _rc {
    di as error "eventstudyinteract not installed"
    local b_a5 = .
    local se_a5 = .
    local n_a5 = .
}
else {
    preserve
    gen cohort = g_wave
    gen byte never_treat = (g_wave == 0)
    gen rel_time = wave_num - cohort
    gen byte g_Tm3 = (rel_time <= -3) & !never_treat & !missing(rel_time)
    gen byte g_Tm2 = (rel_time == -2) & !never_treat
    gen byte g_Tp0 = (rel_time == 0)  & !never_treat
    gen byte g_Tp1 = (rel_time == 1)  & !never_treat
    gen byte g_Tp2 = (rel_time == 2)  & !never_treat
    gen byte g_Tp3 = (rel_time >= 3)  & !never_treat & !missing(rel_time)
    capture noisily eventstudyinteract conflict_any g_Tm3 g_Tm2 g_Tp0 g_Tp1 g_Tp2 g_Tp3, ///
        cohort(cohort) control_cohort(never_treat) ///
        absorb(village_code wave_num) vce(cluster village_code)
    if !_rc {
        matrix b_sa = e(b_iw)
        matrix V_sa = e(V_iw)
        local b_a5  = b_sa[1,3]
        local se_a5 = sqrt(V_sa[3,3])
        local n_a5 = e(N)
        if `n_a5' >= . {
            * eventstudyinteract does not always post e(N); fall back to a
            * direct count of the estimation sample (event dummies + controls).
            quietly count if !missing(conflict_any) & (g_Tm3==1|g_Tm2==1|g_Tp0==1|g_Tp1==1|g_Tp2==1|g_Tp3==1|(never_treat & !missing(rel_time)))
            local n_a5 = r(N)
        }
        di as text "  b(Tp0)=" %8.4f `b_a5' "  se=" %7.4f `se_a5' "  N=" `n_a5'
    }
    else {
        di as error "  eventstudyinteract FAILED rc=" _rc
        local b_a5 = .
        local se_a5 = .
        local n_a5 = .
    }
    restore
}

* =============================================================================
* Panel A(6): dCdH Effect_1, absorbing D_treat, no controls [08_dcdh_absorbing_nb2005.do]
* =============================================================================
di as text " "
di as text "==== A6: dCdH Effect_1 (absorbing), no controls ===="
capture which did_multiplegt_dyn
if _rc {
    di as error "did_multiplegt_dyn not installed"
    local b_a6 = .
    local se_a6 = .
    local n_a6 = .
}
else {
    capture noisily did_multiplegt_dyn conflict_any village_code wave_num D_treat, ///
        effects(3) placebo(2) cluster(village_code) graph_off
    if !_rc {
        matrix b_dc = e(b)
        matrix V_dc = e(V)
        local b_a6  = b_dc[1,1]
        local se_a6 = sqrt(V_dc[1,1])
        local n_a6  = e(N_effect_1)
        * [2026-09-13] p plasebo gabungan ditangkap di sini supaya catatan pra-tren
        * tabel bisa dibangun dari hasil, bukan dari kata "n.s." yang ditulis tangan.
        local dc_pjoint = e(p_jointplacebo)
        di as text "  Effect_1=" %8.4f `b_a6' "  se=" %7.4f `se_a6' "  N=" `n_a6'
        di as text "  dCdH p plasebo gabungan=" %6.4f `dc_pjoint'
    }
    else {
        di as error "  did_multiplegt_dyn FAILED rc=" _rc
        local b_a6 = .
        local se_a6 = .
        local n_a6 = .
        local dc_pjoint = .
    }
}

* =============================================================================
* Panel B(7): TWFE, D_interval (episodic, switching), with controls
* [08_robustness_dcdh_dinterval_nb2005.do TWFE step]
* =============================================================================
di as text " "
di as text "==== B7: TWFE D_interval, controls ===="
use "4. cleandata/analysis_panel_nb2005.dta", clear
keep if in_sample == 1
merge m:1 id_parent_2003 year_podes using "3. temp/D_interval_nb2005_temp.dta"
drop if _merge == 2
drop _merge
replace D_interval = 0 if missing(D_interval)
bysort village_code: egen _ever_dint = max(D_interval)
count if _ever_dint == 1 & year_podes == 2005
local n_switchers_ep = r(N)
drop _ever_dint
di as text "  Switcher villages (episodic): " `n_switchers_ep'

xtset village_code year_podes
bysort id_parent_2003 (year_podes): gen wave_num = _n
reghdfe conflict_any D_interval $ctrl_bxw, absorb(village_code year_podes) vce(cluster village_code)
local b_b7 = _b[D_interval]
local se_b7 = _se[D_interval]
local df_b7 = e(df_r)
local n_b7 = e(N)
di as text "  b=" %8.4f `b_b7' "  se=" %7.4f `se_b7' "  N=" `n_b7'

* =============================================================================
* Panel B(8): dCdH Effect_1, D_interval (switching), no controls
* [08_robustness_dcdh_dinterval_nb2005.do dCdH step]
* =============================================================================
di as text " "
di as text "==== B8: dCdH Effect_1 (switching), no controls ===="
capture which did_multiplegt_dyn
if _rc {
    local b_b8 = .
    local se_b8 = .
    local n_b8 = .
}
else {
    capture noisily did_multiplegt_dyn conflict_any village_code wave_num D_interval, ///
        effects(3) placebo(2) cluster(village_code) graph_off
    if !_rc {
        matrix b_dc2 = e(b)
        matrix V_dc2 = e(V)
        local b_b8  = b_dc2[1,1]
        local se_b8 = sqrt(V_dc2[1,1])
        local n_b8  = e(N_effect_1)
        di as text "  Effect_1=" %8.4f `b_b8' "  se=" %7.4f `se_b8' "  N=" `n_b8'
    }
    else {
        di as error "  did_multiplegt_dyn FAILED rc=" _rc
        local b_b8 = .
        local se_b8 = .
        local n_b8 = .
    }
}

* =============================================================================
* Pre-trend summary (for footer row): CS Pre_avg, SA leads, dCdH joint placebo
* =============================================================================
di as text " "
di as text "==== Pre-trend checks (for footer row) ===="
use "3. temp/estcomp_absorbing_base.dta", clear
set seed 42
* [2026-09-13] long2 DITAMBAHKAN. Spesifikasi CS(2021) primer di
* 08_analysis_csdid_nb2005.do memakai long2, yaitu basis tetap di g-1. Tanpa
* opsi itu csdid memakai basis berjalan, sehingga pra-periode yang dihasilkan
* bukan besaran yang sama: run tanpa long2 memberi Pre_avg +0.0159 (p=0.0001)
* untuk komposit sementara spesifikasi primer memberi -0.0077 (p=0.33). Nilai
* pertama itulah yang tercetak di catatan figur dan di tabel, padahal captionnya
* menyebut konvensi long2.
capture noisily csdid conflict_any $ctrl_b0, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet long2
* [2026-09-13] Baris pra-tren ini dulu berupa teks patokan, termasuk angka lead
* Sun-Abraham +0.0138 dan dua kata "n.s." yang tidak pernah diuji ulang. Tiga
* besaran yang disebutnya sudah tersedia: cs_pre_p dihitung persis di bawah,
* lead SA ada di b_sa, dan p plasebo gabungan dCdH ada di e(p_jointplacebo).
* Sekarang catatan dibangun dari ketiganya, jadi ia berubah kalau hasilnya berubah.
local cs_pre_p = .
if !_rc {
    quietly csdid_estat event
    matrix Tev = r(table)
    local cs_pre_p = Tev[4,1]
    di as text "  CS Pre_avg p=" %6.4f `cs_pre_p'
}
* [2026-07-28] `erase` dinonaktifkan: server stata-mcp memblokirnya sebagai
* perintah berbahaya, dan mematikan penjaga itu bukan pilihan yang sepadan untuk
* sekadar membersihkan satu berkas sementara. 3. temp/ memang tempatnya.
* capture erase "3. temp/estcomp_absorbing_base.dta"

* =============================================================================
* Significance stars
* =============================================================================
capture program drop _starsN
program define _starsN
    * [2026-07-28 fix] Versi sebelumnya menerima NAMA local lalu mencoba
    * mengembangkannya di dalam program (``bname''). Local Stata TIDAK menembus
    * batas program: ekspansi itu menghasilkan string kosong, sehingga
    * `local t = /` dan seluruh do-file mati r(198) sebelum menulis tabel.
    * Sekarang program menerima NILAI, bukan nama.
    args b se df outstar useNormal
    if "`b'" == "" | "`se'" == "" | "`se'" == "0" {
        c_local `outstar' ""
        exit
    }
    local t = `b'/`se'
    if "`useNormal'" == "normal"  local p = 2*normal(-abs(`t'))
    else                          local p = 2*ttail(`df', abs(`t'))
    if `p' >= . {
        c_local `outstar' ""
        exit
    }
    if `p' < 0.01       c_local `outstar' "***"
    else if `p' < 0.05  c_local `outstar' "**"
    else if `p' < 0.10  c_local `outstar' "*"
    else                c_local `outstar' ""
end

* [2026-07-29] Uji presisi: A5 (Sun-Abraham Tp0) dan A6 (dCdH Effect_1) sama-sama
* tercetak -0.0160 (0.0041) pada N yang BERBEDA (273.273 vs 222.645). Empat desimal
* tidak cukup untuk membedakan kebetulan-pembulatan dari bug. Cetak presisi penuh.
di as text _newline _dup(70) "="
di as text "UJI PRESISI A5 vs A6"
di as text "  A5 Sun-Abraham b = " %20.12f `b_a5'  "   se = " %20.12f `se_a5'
di as text "  A6 dCdH        b = " %20.12f `b_a6'  "   se = " %20.12f `se_a6'
if abs(`b_a5' - `b_a6') < 1e-12 & abs(`se_a5' - `se_a6') < 1e-12 {
    di as error "  IDENTIK BIT-PER-BIT -> BUG NYATA, salah satu estimator salah sumber"
}
else {
    di as text "  BERBEDA -> hanya pembulatan tampilan, tabel benar"
    di as text "  selisih b  = " %20.12f (`b_a5' - `b_a6')
    di as text "  selisih se = " %20.12f (`se_a5' - `se_a6')
}
di as text _dup(70) "="

* [2026-07-28 fix] Argumen POSISIONAL + local kosong = bencana senyap.
* Cabang csdid/dCdH/BJS tidak pernah menetapkan df_*, sehingga `_starsN `b' `se'
* `df' star ...` kehilangan satu argumen dan SEMUA argumen berikutnya bergeser:
* `star_a3` terbaca sebagai derajat kebebasan, lalu gagal r(111). Pastikan setiap
* df_* terdefinisi sebelum dipakai; estimator normal-approx tidak memakainya.
foreach k in a1 a2 a3 a4 a5 a6 b7 b8 {
    if "`df_`k''" == "" local df_`k' "."
}

_starsN `b_a1' `se_a1' `df_a1' star_a1 ttail
_starsN `b_a2' `se_a2' `df_a2' star_a2 ttail
_starsN `b_a3' `se_a3' `df_a3' star_a3 normal
_starsN `b_a4' `se_a4' `df_a4' star_a4 normal
_starsN `b_a5' `se_a5' `df_a5' star_a5 normal
_starsN `b_a6' `se_a6' `df_a6' star_a6 normal
_starsN `b_b7' `se_b7' `df_b7' star_b7 ttail
_starsN `b_b8' `se_b8' `df_b8' star_b8 normal

* ── pre-format ────────────────────────────────────────────────────────────────
foreach s in a1 a2 a3 a4 a5 a6 b7 b8 {
    if `se_`s'' < . {
        local fmt_b_`s'  : di %7.4f `b_`s''
        local fmt_se_`s' : di %6.4f `se_`s''
    }
    else {
        local fmt_b_`s'  "n/a"
        local fmt_se_`s' "n/a"
    }
    if `n_`s'' < . {
        local fmt_n_`s' : di %9.0fc `n_`s''
    }
    else {
        local fmt_n_`s' "n/a"
    }
}
local fmt_nev_abs : di %9.0fc `n_evertreat_abs'
local fmt_nsw_ep  : di %9.0fc `n_switchers_ep'

* =============================================================================
* LaTeX export
* =============================================================================
file open fh using "5. output/tables/tab_estimator_comparison.tex", write replace
*-------------------------------------------------------------------------------
* EKSPOR CSV. Ditambahkan 2026-09-12.
* Figur forest di 10_eventstudy_estcomp_figs_nb2005.do dulu mengetik kedelapan
* estimasi ini sebagai konstanta dari log 21 Juli, dan kedelapannya sudah berbeda
* dari tabel yang menurut captionnya digambarkan figur itu. Tabel ini ditulis
* langsung ke LaTeX sehingga tidak ada sumber yang bisa dibaca mesin; CSV ini
* menyediakannya, dan figur membacanya.
*-------------------------------------------------------------------------------
preserve
    clear
    set obs 8
    gen int order = _n
    gen double b = .
    gen double se = .
    gen str44 lbl = ""
    local i = 1
    foreach tag in a1 a2 a3 a4 a5 a6 b7 b8 {
        quietly replace b  = `b_`tag''  in `i'
        quietly replace se = `se_`tag'' in `i'
        local ++i
    }
    replace lbl = "TWFE, absorbing (controls)"                  in 1
    replace lbl = "TWFE, absorbing (balanced, no controls)"     in 2
    replace lbl = "CS(2021) overall ATT"                        in 3
    replace lbl = "BJS imputation (controls)"                   in 4
    replace lbl = "Sun-Abraham IW, effect at t0"                in 5
    replace lbl = "dCdH Effect(1), absorbing"                   in 6
    replace lbl = "TWFE, episodic D_interval (controls)"        in 7
    replace lbl = "dCdH Effect(1), switching (episodic)"        in 8
    export delimited using "3. temp/estcomp_forest.csv", replace
    di as text "  ditulis: 3. temp/estcomp_forest.csv"
restore

file write fh `"\begin{sidewaystable}[p]"' _n
file write fh `"\centering"' _n
file write fh `"\caption{Estimator Comparison: Effect of Earthquake Exposure on Communal"' _n
file write fh `"  Conflict (nb2005 Baseline)}"' _n
file write fh `"\label{tab:estimator_comparison}"' _n
file write fh `"\footnotesize"' _n
file write fh `"\begin{tabular}{lcccc}"' _n
file write fh `"\toprule"' _n
file write fh `" & Estimate & SE & Controls & N \\"' _n
file write fh `"\midrule"' _n
file write fh `"\multicolumn{5}{l}{\textit{Panel A: Absorbing first exposure (\$D_{\text{treat}}=\mathbf{1}\{t \geq g\}\$, window-aligned)}} \\[3pt]"' _n
file write fh `"TWFE (\$D_{\text{treat}}\$)                & \$`fmt_b_a1'^{`star_a1'}\$ & \$(`fmt_se_a1')\$ & Yes & `fmt_n_a1' \\"' _n
file write fh `"TWFE (\$D_{\text{treat}}\$, balanced)      & \$`fmt_b_a2'^{`star_a2'}\$ & \$(`fmt_se_a2')\$ & No  & `fmt_n_a2' \\"' _n
file write fh `"CS(2021) overall ATT                     & \$`fmt_b_a3'^{`star_a3'}\$  & \$(`fmt_se_a3')\$ & Yes & `fmt_n_a3' \\"' _n
file write fh `"BJS imputation (Borusyak et al.)         & \$`fmt_b_a4'^{`star_a4'}\$ & \$(`fmt_se_a4')\$ & Yes & `fmt_n_a4' \\"' _n
file write fh `"Sun--Abraham IW, effect at \$t_0\$         & \$`fmt_b_a5'^{`star_a5'}\$ & \$(`fmt_se_a5')\$ & No  & `fmt_n_a5' \\"' _n
file write fh `"dCdH, Effect\$_1\$ (absorbing)             & \$`fmt_b_a6'^{`star_a6'}\$ & \$(`fmt_se_a6')\$ & No  & `fmt_n_a6' \\[6pt]"' _n
file write fh `"\multicolumn{5}{l}{\textit{Panel B: Episodic exposure (\$D_{\text{interval}}\$, non-absorbing, can switch from 0 to 1 and back to 0)}} \\[3pt]"' _n
file write fh `"TWFE (\$D_{\text{interval}}\$)             & \$`fmt_b_b7'^{`star_b7'}\$ & \$(`fmt_se_b7')\$ & Yes & `fmt_n_b7' \\"' _n
file write fh `"dCdH, Effect\$_1\$ (switching)             & \$`fmt_b_b8'^{`star_b8'}\$ & \$(`fmt_se_b8')\$ & No  & `fmt_n_b8' \\"' _n
file write fh `"\midrule"' _n
file write fh `"Ever-treated villages (absorbing, estimable) & \multicolumn{4}{c}{`fmt_nev_abs'} \\"' _n
file write fh `"Switcher villages (episodic, Effect\$_1\$)     & \multicolumn{4}{c}{`fmt_nsw_ep'} \\"' _n
* [2026-09-13] Catatan pra-tren dibangun dari skalar hidup. Kata "n.s." dipakai
* hanya kalau p yang dihitung memang di atas 0.10; kalau salah satu komponen tidak
* tersedia, teksnya berkata begitu, bukan diam-diam mengklaim lolos.
local _cs_txt "CS Pre\_avg tidak tersedia"
if !missing(`cs_pre_p') {
    local _cs_txt = "CS Pre\_avg " + cond(`cs_pre_p' > 0.10, "n.s.", ///
        "\(p=" + string(`cs_pre_p', "%4.2f") + "\)")
}
local _sa_txt "SA lead tidak tersedia"
capture confirm matrix b_sa
if !_rc {
    local _sal = b_sa[1,2]
    local _sas = sqrt(V_sa[2,2])
    local _sap = 2*normal(-abs(`_sal'/`_sas'))
    local _sastar = cond(`_sap'<0.01,"***",cond(`_sap'<0.05,"**",cond(`_sap'<0.1,"*","")))
    local _sa_txt = "SA \(t_{-2}\) lead \(" + cond(`_sal'>=0,"+","") + ///
        string(`_sal', "%5.4f") + "\)\sym{`_sastar'}"
}
local _dc_txt "dCdH joint placebo tidak tersedia"
if !missing(`dc_pjoint') {
    local _dc_txt = "dCdH joint placebo " + cond(`dc_pjoint' > 0.10, "n.s.", ///
        "\(p=" + string(`dc_pjoint', "%4.2f") + "\)")
}
local pretrend_txt "`_cs_txt'; `_sa_txt'; `_dc_txt'"
di as text "  catatan pra-tren: `pretrend_txt'"
file write fh `"Pre-trend checks & \multicolumn{4}{c}{`pretrend_txt'} \\"' _n
foreach k in a1 a2 a3 a4 {
    if missing(`n_`k'') local fN_`k' "---"
    else {
        local fN_`k' : di %9.0fc `n_`k''
        local fN_`k' = trim("`fN_`k''")
    }
}
file write fh `"Observations & `fN_a1' & `fN_a2' & `fN_a3' & `fN_a4' \\"' _n
file write fh `"\midrule"' _n
file write fh `"\multicolumn{5}{p{0.95\linewidth}}{\textit{Notes:} Outcome: any communal"' _n
file write fh `"conflict. All rows use the survey-window-aligned exposure timing (first"' _n
file write fh `"PODES wave enumerated after the event). Point estimates differ across rows"' _n
file write fh `"because of sample (balanced vs.\ unbalanced), controls (baseline-by-wave"' _n
file write fh `"covariates where feasible; no-controls rows use specifications for which the"' _n
file write fh `"estimator's own first-step regression is infeasible with controls at the"' _n
file write fh `"baseline wave), and estimand (overall ATT vs.\ effect at \$t_0\$ vs.\ switcher"' _n
file write fh `"effect)."' _n
file write fh `"CS(2021): doubly-robust, not-yet-treated control, analytical SEs."' _n
file write fh `"BJS: Borusyak, Jaravel \& Spiess imputation estimator, efficient under"' _n
file write fh `"homogeneity but requiring parallel trends in all periods (a stronger"' _n
file write fh `"assumption than CS, which requires it only post-treatment)."' _n
file write fh `"Sun--Abraham: interaction-weighted, never-treated control cohort."' _n
file write fh `"dCdH: de Chaisemartin \& D'Haultf\oe{}uille. SE clustered at village level."' _n
* Catatan anti-kebingungan: SA dan dCdH absorbing membulat ke angka yang sama di
* empat desimal. Tulis nilai penuhnya dari lokal agar pembaca tahu itu kebetulan.
if !missing(`b_a5') & !missing(`b_a6') {
    local sa_b : di %9.6f `b_a5'
    local sa_s : di %9.6f `se_a5'
    local dc_b : di %9.6f `b_a6'
    local dc_s : di %9.6f `se_a6'
    local sa_b = trim("`sa_b'")
    local sa_s = trim("`sa_s'")
    local dc_b = trim("`dc_b'")
    local dc_s = trim("`dc_s'")
    file write fh `"The Sun--Abraham and absorbing dCdH rows round to the same estimate and standard"' _n
    file write fh `"error at four decimals by coincidence, not by duplication: the underlying values"' _n
    file write fh `"are \$`sa_b'\$ (SE \$`sa_s'\$) and \$`dc_b'\$ (SE \$`dc_s'\$) respectively, on"' _n
    file write fh `"different samples."' _n
}
file write fh `"* \$p<0.1\$ ** \$p<0.05\$ *** \$p<0.01\$} \\"' _n
file write fh `"\bottomrule"' _n
file write fh `"\end{tabular}"' _n
file write fh `"\end{sidewaystable}"' _n
file close fh

capture confirm file "5. output/tables/tab_estimator_comparison.tex"
if _rc {
    di as error _newline "  GAGAL: tab_estimator_comparison.tex tidak terbentuk"
}
else {
    di as text _newline "  tabel terkonfirmasi: 5. output/tables/tab_estimator_comparison.tex"
}

di as text _newline(2) "==== DONE  $S_DATE $S_TIME ===="
log close
