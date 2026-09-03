* [2026-07-28] $ctrl_base diganti kontrol BASELINE (bad-control fix);
* sumber data -> analysis_panel_nb2005.dta. Lihat
* quality_reports/2026-07-28_primary_spec_RESOLUTION.md
********************************************************************************
* 08_doseresponse_nb2005.do
* MMI dose-response / alternative-threshold robustness (nb2005, windowed first
* exposure). Absorbing D_treat at MMI thresholds V(>=5), VI(>=6, main), VII(>=7).
* Expect monotone gradient |ATT(V)| < |ATT(VI)| < |ATT(VII)| = dose-response,
* strong causal evidence (effect scales with shaking intensity).
* reghdfe (fast) for both outcomes + csdid conflict_any (primary) per threshold.
* (Brace-free; preserve/restore per threshold.)
* Output: 2. log/08_doseresponse_nb2005.log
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
log using "2. log/08_doseresponse_nb2005.log", replace text

di as text "==== MMI dose-response (V/VI/VII), windowed first exposure ===="
di as text " Date: $S_DATE $S_TIME"

* Controls (2026-07-17): pop/n_hh dropped -- absent from raw PODES 2014+ (BPS stopped
* disseminating them), so they were fabricated zeros and are now honestly missing.
* Puskesmas count -> binary pusk_avail: PODES 2008 has no count (r604d_3/e_3 do not
* exist), so L_n_puskesmas alone deletes wave 2011. See session log 2026-07-17.
* [2026-07-28] FIX: this global held the LEVEL baseline (b0_*), which is
* time-invariant within village and therefore exactly collinear with
* absorb(village_code ...) in the reghdfe calls below -- reghdfe silently drops
* it, so "Controls: Yes" was false for the TWFE rows (the b0_* terms contribute
* nothing once village FE partial them out). csdid's covariates() DOES want the
* level baseline (its DR nuisance model is cross-sectional), so that use was
* correct. Split into two globals: ctrl_b0 (level, for csdid) and ctrl_bxw
* (baseline x wave interaction, for reghdfe) -- same split used throughout the
* rest of the nb2005 battery post-2026-07-28 (see 00b_build_analysis_panel_nb2005.do).
global ctrl_b0  "b0_any_hh_elec b0_rd_asph b0_internet b0_police b0_pusk_avail b0_n_schl_prm b0_dist_district_cap"
global ctrl_bxw "bxw_any_hh_elec_3 bxw_any_hh_elec_4 bxw_any_hh_elec_5 bxw_any_hh_elec_6 bxw_any_hh_elec_7 bxw_any_hh_elec_8 bxw_rd_asph_3 bxw_rd_asph_4 bxw_rd_asph_5 bxw_rd_asph_6 bxw_rd_asph_7 bxw_rd_asph_8 bxw_internet_3 bxw_internet_4 bxw_internet_5 bxw_internet_6 bxw_internet_7 bxw_internet_8 bxw_police_3 bxw_police_4 bxw_police_5 bxw_police_6 bxw_police_7 bxw_police_8 bxw_pusk_avail_3 bxw_pusk_avail_4 bxw_pusk_avail_5 bxw_pusk_avail_6 bxw_pusk_avail_7 bxw_pusk_avail_8 bxw_n_schl_prm_3 bxw_n_schl_prm_4 bxw_n_schl_prm_5 bxw_n_schl_prm_6 bxw_n_schl_prm_7 bxw_n_schl_prm_8 bxw_dist_district_cap_3 bxw_dist_district_cap_4 bxw_dist_district_cap_5 bxw_dist_district_cap_6 bxw_dist_district_cap_7 bxw_dist_district_cap_8"

import delimited "3. temp/firstexp_thresholds_nb2005.csv", clear stringcols(1)
tempfile thr
save `thr'

use "4. cleandata/analysis_panel_nb2005.dta", clear
keep if in_sample == 1
merge m:1 id_parent_2003 using `thr', keep(master match) nogenerate
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024
quietly summarize conflict_any
local base_any = r(mean)
quietly summarize conflict_warga
local base_warga = r(mean)
di as text "  baseline means: any=" %6.4f `base_any' "  warga=" %6.4f `base_warga'

* ── helper: two-sided p-value + stars, given b/se/df already in scalars ──────
capture program drop _stars3
program define _stars3
    * [2026-07-29 fix] Versi agen menerima NAMA local lalu mencoba mengembangkannya
    * di dalam program (``bname''). Local Stata TIDAK menembus batas program, jadi
    * ekspansi itu kosong, `local t = /` dan seluruh do-file mati r(198) sebelum
    * menulis satu baris tabel pun. Sekarang menerima NILAI. Bug identik terjadi di
    * _starsN (11_export_estimator_comparison) dan _stars/_stars2/_stars3.
    args b se df outstar
    if "`b'" == "" | "`se'" == "" | "`se'" == "0" {
        c_local `outstar' ""
        exit
    }
    if "`df'" == "" local df = 1e9
    local t = `b'/`se'
    local p = 2*ttail(`df', abs(`t'))
    if `p' >= . {
        c_local `outstar' ""
        exit
    }
    if `p' < 0.01       c_local `outstar' "***"
    else if `p' < 0.05  c_local `outstar' "**"
    else if `p' < 0.10  c_local `outstar' "*"
    else                c_local `outstar' ""
end

local roman5 "V"
local roman6 "VI"
local roman7 "VII"

foreach thr in 5 6 7 {
    di as text " "
    di as text "==== MMI >= `roman`thr'' ===="
    preserve
    gen g_wave = g_wave`thr'
    replace g_wave = 0 if missing(g_wave)
    drop if g_wave == 2
    gen byte D_treat = (wave_num >= g_wave & g_wave > 0)
    count if g_wave > 2 & wave_num == 2
    local nev_`thr' = r(N)
    di as text "  ever-treated (in-sample): " `nev_`thr''

    reghdfe conflict_any D_treat $ctrl_bxw, absorb(village_code wave_num) vce(cluster village_code)
    local twfe_b_`thr' = _b[D_treat]
    local twfe_se_`thr' = _se[D_treat]
    local twfe_df_`thr' = e(df_r)
    local twfe_n_`thr' = e(N)
    di as text "  [any]   TWFE D_treat=" %8.4f `twfe_b_`thr'' "  SE=" %7.4f `twfe_se_`thr'' "  t=" %6.2f `twfe_b_`thr''/`twfe_se_`thr''

    reghdfe conflict_warga D_treat $ctrl_bxw, absorb(village_code wave_num) vce(cluster village_code)
    di as text "  [warga] TWFE D_treat=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat]

    set seed 42
    capture noisily csdid conflict_any $ctrl_b0, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
    if !_rc {
        quietly csdid_estat simple
        matrix T`thr' = r(table)
        local cs_b_`thr'  = T`thr'[1,1]
        local cs_se_`thr' = T`thr'[2,1]
        local cs_df_`thr' = e(df_r)
        di as text "  [any]   CS(2021) ATT=" %8.4f `cs_b_`thr'' "  SE=" %7.4f `cs_se_`thr''
    }
    else {
        di as error "  csdid FAILED at threshold `thr' rc=" _rc
        local cs_b_`thr' = .
        local cs_se_`thr' = .
    }
    restore
}

* ── significance stars ────────────────────────────────────────────────────────
foreach thr in 5 6 7 {
    _stars3 `twfe_b_`thr'' `twfe_se_`thr'' `twfe_df_`thr'' star_twfe_`thr'
    if `cs_se_`thr'' < . {
        local t = `cs_b_`thr''/`cs_se_`thr''
        local p = 2*normal(-abs(`t'))
        if `p' < 0.01       local star_cs_`thr' "***"
        else if `p' < 0.05  local star_cs_`thr' "**"
        else if `p' < 0.10  local star_cs_`thr' "*"
        else                local star_cs_`thr' ""
    }
    else local star_cs_`thr' ""
}

* ── pre-format numbers ───────────────────────────────────────────────────────
foreach thr in 5 6 7 {
    local fmt_twfe_b_`thr'  : di %7.4f `twfe_b_`thr''
    local fmt_twfe_se_`thr' : di %6.4f `twfe_se_`thr''
    local fmt_nev_`thr'     : di %9.0fc `nev_`thr''
    if `cs_se_`thr'' < . {
        local fmt_cs_b_`thr'  : di %7.4f `cs_b_`thr''
        local fmt_cs_se_`thr' : di %6.4f `cs_se_`thr''
    }
    else {
        local fmt_cs_b_`thr'  "n/a"
        local fmt_cs_se_`thr' "n/a"
    }
}

* ── LaTeX export ──────────────────────────────────────────────────────────────
* Structural spec: 6. paper/tables/tab_robust_mmi_nb2005.tex
file open fh using "5. output/tables/tab_robust_mmi_nb2005.tex", write replace
file write fh `"\def\sym#1{\ifmmode^{#1}\else\(^{#1}\)\fi}"' _n
file write fh `"\begin{tabular}{lccc}"' _n
file write fh `"\toprule"' _n
file write fh `" & (1) & (2) & (3) \\"' _n
file write fh `" & MMI\$\geq\$V & MMI\$\geq\$VI & MMI\$\geq\$VII \\"' _n
file write fh `" & (weak) & (strong, main) & (very strong) \\"' _n
file write fh `"\midrule"' _n
file write fh `"TWFE \$D_{treat}\$ (absorbing) & \$`fmt_twfe_b_5'\sym{`star_twfe_5'}\$ & \$`fmt_twfe_b_6'\sym{`star_twfe_6'}\$ & \$`fmt_twfe_b_7'\sym{`star_twfe_7'}\$ \\"' _n
file write fh `" & \$(`fmt_twfe_se_5')\$ & \$(`fmt_twfe_se_6')\$ & \$(`fmt_twfe_se_7')\$ \\"' _n
file write fh `"\addlinespace"' _n
file write fh `"CS(2021) overall ATT & \$`fmt_cs_b_5'\sym{`star_cs_5'}\$ & \$`fmt_cs_b_6'\sym{`star_cs_6'}\$ & \$`fmt_cs_b_7'\sym{`star_cs_7'}\$ \\"' _n
file write fh `" & \$(`fmt_cs_se_5')\$ & \$(`fmt_cs_se_6')\$ & \$(`fmt_cs_se_7')\$ \\"' _n
file write fh `"\midrule"' _n
foreach thr in 5 6 7 {
    local fmt_n_`thr' : di %9.0fc `twfe_n_`thr''
    local fmt_n_`thr' = trim("`fmt_n_`thr''")
}
file write fh `"Observations & `fmt_n_5' & `fmt_n_6' & `fmt_n_7' \\"' _n
file write fh `"Ever-treated villages & `fmt_nev_5' & `fmt_nev_6' & `fmt_nev_7' \\"' _n
file write fh `"Village + wave FE & Yes & Yes & Yes \\"' _n
file write fh `"Controls & Yes & Yes & Yes \\"' _n
file write fh `"\bottomrule"' _n
file write fh `"\multicolumn{4}{p{0.86\textwidth}}{\footnotesize\textit{Notes:} Outcome:"' _n
file write fh `" any communal conflict. Window-aligned first exposure at each threshold"' _n
file write fh `" (cohort = first PODES wave enumerated after the first event above threshold);"' _n
file write fh `" always-treated (first observed 2005) excluded. Controls are baseline (PODES"' _n
file write fh `" 2003, enumerated August 2002) village characteristics interacted with wave"' _n
file write fh `" dummies for the TWFE rows, and the corresponding level baseline for CS(2021)'s"' _n
file write fh `" doubly-robust nuisance model. SE clustered at"' _n
file write fh `" village level."' _n
file write fh `" \sym{*} \$p<0.1\$, \sym{**} \$p<0.05\$, \sym{***} \$p<0.01\$.} \\"' _n
file write fh `"\end{tabular}"' _n
file close fh

capture confirm file "5. output/tables/tab_robust_mmi_nb2005.tex"
if _rc {
    di as error _newline "  GAGAL: tab_robust_mmi_nb2005.tex tidak terbentuk"
}
else {
    di as text _newline "  tabel terkonfirmasi: 5. output/tables/tab_robust_mmi_nb2005.tex"
}

di as text " "
di as text "==== DONE $S_DATE $S_TIME ===="
di as text " Dose-response check: |ATT| should rise V < VI < VII"
log close
