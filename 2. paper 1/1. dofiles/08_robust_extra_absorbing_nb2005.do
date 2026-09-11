* [2026-07-28] $ctrl_base diganti kontrol BASELINE (bad-control fix);
* sumber data -> analysis_panel_nb2005.dta. Lihat
* quality_reports/2026-07-28_primary_spec_RESOLUTION.md
********************************************************************************
* 08_robust_extra_absorbing_nb2005.do
* Regenerates THREE robustness tables that were stuck on a stale single-lag
* spec (N=214,965, beta~-0.005 n.s.) predating the windowed absorbing design.
* All checks below use the SAME absorbing D_treat (windowed first exposure)
* as the paper's headline estimate (conflict_any -0.0266***, N=246,726).
*   (A) Clustering: village / kabupaten / province, both outcomes
*   (B) Outcome comparability: conflict_any vs conflict_warga, side by side
*   (C) Province x Wave FE
*   (D) Balanced panel (7 waves)
*   (E) Forward-lag placebo (no-anticipation): D_treat led one wave
* (Brace-free.) Output: 2. log/08_robust_extra_absorbing_nb2005.log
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
log using "2. log/08_robust_extra_absorbing_nb2005.log", replace text

di as text "==== Extra robustness, ABSORBING D_treat (windowed) ===="
di as text " Date: $S_DATE $S_TIME"

* Controls (2026-07-17): pop/n_hh dropped -- absent from raw PODES 2014+ (BPS stopped
* disseminating them), so they were fabricated zeros and are now honestly missing.
* Puskesmas count -> binary pusk_avail: PODES 2008 has no count (r604d_3/e_3 do not
* exist), so L_n_puskesmas alone deletes wave 2011. See session log 2026-07-17.
global ctrl_base "bxw_any_hh_elec_3 bxw_any_hh_elec_4 bxw_any_hh_elec_5 bxw_any_hh_elec_6 bxw_any_hh_elec_7 bxw_any_hh_elec_8 bxw_rd_asph_3 bxw_rd_asph_4 bxw_rd_asph_5 bxw_rd_asph_6 bxw_rd_asph_7 bxw_rd_asph_8 bxw_internet_3 bxw_internet_4 bxw_internet_5 bxw_internet_6 bxw_internet_7 bxw_internet_8 bxw_police_3 bxw_police_4 bxw_police_5 bxw_police_6 bxw_police_7 bxw_police_8 bxw_pusk_avail_3 bxw_pusk_avail_4 bxw_pusk_avail_5 bxw_pusk_avail_6 bxw_pusk_avail_7 bxw_pusk_avail_8 bxw_n_schl_prm_3 bxw_n_schl_prm_4 bxw_n_schl_prm_5 bxw_n_schl_prm_6 bxw_n_schl_prm_7 bxw_n_schl_prm_8 bxw_dist_district_cap_3 bxw_dist_district_cap_4 bxw_dist_district_cap_5 bxw_dist_district_cap_6 bxw_dist_district_cap_7 bxw_dist_district_cap_8"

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
drop if g_wave == 2
gen byte D_treat = (wave_num >= g_wave & g_wave > 0)
gen prov = real(substr(id_parent_2003,1,2))
gen kab  = real(substr(id_parent_2003,1,4))

* ── helper: two-sided p-value + stars, given b/se/df already in scalars ──────
capture program drop _stars2
program define _stars2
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

* ================= (A) Clustering =================
di as text " "
di as text "==== (A) Clustering: conflict_any ===="
reghdfe conflict_any D_treat $ctrl_base, absorb(village_code wave_num) vce(cluster village_code)
local b_any_v = _b[D_treat]
local se_any_v = _se[D_treat]
local df_any_v = e(df_r)
local n_any = e(N)
local nclust_v = e(N_clust)
* [2026-08-09] Basis komposit dihitung pada e(sample) yang SAMA dengan kolom 3,
* supaya perbandingan besaran relatif di catatan tabel setara. Jangan pakai
* angka pooled dari tabel lain: sampelnya berbeda.
quietly summarize conflict_any if e(sample), meanonly
local base_any = r(mean)
di as text "  cluster(village):   b=" %8.4f `b_any_v' "  SE=" %7.4f `se_any_v' "  t=" %6.2f `b_any_v'/`se_any_v' "  N=" `n_any' "  clusters=" `nclust_v'

reghdfe conflict_any D_treat $ctrl_base, absorb(village_code wave_num) vce(cluster kab)
local b_any_k = _b[D_treat]
local se_any_k = _se[D_treat]
local df_any_k = e(df_r)
local nclust_k = e(N_clust)
di as text "  cluster(kabupaten): b=" %8.4f `b_any_k' "  SE=" %7.4f `se_any_k' "  t=" %6.2f `b_any_k'/`se_any_k' "  clusters=" `nclust_k'

reghdfe conflict_any D_treat $ctrl_base, absorb(village_code wave_num) vce(cluster prov)
local b_any_p = _b[D_treat]
local se_any_p = _se[D_treat]
local df_any_p = e(df_r)
local nclust_p = e(N_clust)
di as text "  cluster(province):  b=" %8.4f `b_any_p' "  SE=" %7.4f `se_any_p' "  t=" %6.2f `b_any_p'/`se_any_p' "  clusters=" `nclust_p'

di as text " "
di as text "==== (A) Clustering: conflict_warga ===="
reghdfe conflict_warga D_treat $ctrl_base, absorb(village_code wave_num) vce(cluster village_code)
local b_wg_v = _b[D_treat]
local se_wg_v = _se[D_treat]
local df_wg_v = e(df_r)
local n_wg = e(N)
di as text "  cluster(village):   b=" %8.4f `b_wg_v' "  SE=" %7.4f `se_wg_v' "  t=" %6.2f `b_wg_v'/`se_wg_v' "  N=" `n_wg'

reghdfe conflict_warga D_treat $ctrl_base, absorb(village_code wave_num) vce(cluster kab)
local b_wg_k = _b[D_treat]
local se_wg_k = _se[D_treat]
local df_wg_k = e(df_r)
di as text "  cluster(kabupaten): b=" %8.4f `b_wg_k' "  SE=" %7.4f `se_wg_k' "  t=" %6.2f `b_wg_k'/`se_wg_k'

reghdfe conflict_warga D_treat $ctrl_base, absorb(village_code wave_num) vce(cluster prov)
local b_wg_p = _b[D_treat]
local se_wg_p = _se[D_treat]
local df_wg_p = e(df_r)
di as text "  cluster(province):  b=" %8.4f `b_wg_p' "  SE=" %7.4f `se_wg_p' "  t=" %6.2f `b_wg_p'/`se_wg_p'

* ---------------------------------------------------------------------------
* [2026-08-09] (A) Clustering: conflict_gate — outcome DEFINITION-STABLE
* conflict_any adalah union sub-tipe KOMUNAL, tetapi di gelombang 2005
* conflict_intergroup justru gate telanjang (r1202a==1). Jadi outcome primer
* luas di gelombang penjangkar dan sempit sesudahnya: wedge terukur 0% (2005)
* -> 33,7% (2024). conflict_gate memakai pertanyaan induk yang sama di seluruh
* 2005-2024, apa pun jenis perkelahian massalnya (termasuk lawan aparat
* keamanan, aparat pemerintah, pelajar, dan lainnya).
* Detail: quality_reports/session_logs/2026-08-09_gate_outcome.md
* ---------------------------------------------------------------------------
di as text " "
di as text "==== (A) Clustering: conflict_gate ===="
reghdfe conflict_gate D_treat $ctrl_base, absorb(village_code wave_num) vce(cluster village_code)
local b_gt_v  = _b[D_treat]
local se_gt_v = _se[D_treat]
local df_gt_v = e(df_r)
local n_gt    = e(N)
di as text "  cluster(village):   b=" %8.4f `b_gt_v' "  SE=" %7.4f `se_gt_v' "  t=" %6.2f `b_gt_v'/`se_gt_v' "  N=" `n_gt'
quietly summarize conflict_gate if e(sample), meanonly
local base_gt = r(mean)
di as text "  baseline mean = " %7.5f `base_gt'

_stars2 `b_gt_v' `se_gt_v' `df_gt_v' star_gt_v

_stars2 `b_any_v' `se_any_v' `df_any_v' star_any_v
_stars2 `b_any_k' `se_any_k' `df_any_k' star_any_k
_stars2 `b_any_p' `se_any_p' `df_any_p' star_any_p
_stars2 `b_wg_v' `se_wg_v' `df_wg_v' star_wg_v
_stars2 `b_wg_k' `se_wg_k' `df_wg_k' star_wg_k
_stars2 `b_wg_p' `se_wg_p' `df_wg_p' star_wg_p

* ================= (A2) Wild cluster bootstrap, province level =================
* boottest does not support reghdfe with 2+ absorbed FEs, so switch to areg with
* i.wave_num as the second FE (same substitution used in 08_balance_boottest_nb2005.do,
* which is the sole other place this project runs boottest on the headline spec).
di as text " "
di as text "==== (A2) Wild cluster bootstrap (province, 9,999 reps, Webb weights) ===="
areg conflict_any D_treat $ctrl_base i.wave_num, absorb(village_code) vce(cluster prov)
boottest D_treat, cluster(prov) weighttype(webb) reps(9999) seed(42) nograph
local pboot_any = r(p)
di as text "  BOOTTEST conflict_any:   p=" %6.4f `pboot_any'

areg conflict_warga D_treat $ctrl_base i.wave_num, absorb(village_code) vce(cluster prov)
boottest D_treat, cluster(prov) weighttype(webb) reps(9999) seed(42) nograph
local pboot_wg = r(p)
di as text "  BOOTTEST conflict_warga: p=" %6.4f `pboot_wg'

* ================= (C) Province x Wave FE =================
di as text " "
di as text "==== (C) Province x Wave FE (conflict_any) ===="
egen prov_wave = group(prov wave_num)
reghdfe conflict_any D_treat $ctrl_base, absorb(village_code prov_wave) vce(cluster village_code)
local b_pw = _b[D_treat]
local se_pw = _se[D_treat]
local df_pw = e(df_r)
local n_pw = e(N)
_stars2 `b_pw' `se_pw' `df_pw' star_pw
di as text "  province x wave FE: b=" %8.4f `b_pw' "  SE=" %7.4f `se_pw' "  t=" %6.2f `b_pw'/`se_pw' "  N=" `n_pw'

* ================= (D) Balanced panel (7 waves) =================
di as text " "
di as text "==== (D) Balanced panel (conflict_any) ===="
bysort village_code: gen _nw = _N
quietly count if _nw != 7
local n_dropped_bal = r(N)
di as text "  obs dropped for balance: " `n_dropped_bal'
preserve
drop if _nw != 7
reghdfe conflict_any D_treat $ctrl_base, absorb(village_code wave_num) vce(cluster village_code)
local b_bal = _b[D_treat]
local se_bal = _se[D_treat]
local df_bal = e(df_r)
local n_bal = e(N)
_stars2 `b_bal' `se_bal' `df_bal' star_bal
di as text "  balanced (7 waves): b=" %8.4f `b_bal' "  SE=" %7.4f `se_bal' "  t=" %6.2f `b_bal'/`se_bal' "  N=" `n_bal'
restore
drop _nw

* ================= (E) Forward-lag placebo (no anticipation) =================
di as text " "
di as text "==== (E) Forward-lag placebo (conflict_any) ===="
* F1_D_treat = 1 if the village will be absorbing-treated NEXT wave (not yet this wave)
gen byte F1_D_treat = (wave_num == g_wave - 1) & g_wave > 0
quietly count if F1_D_treat == 1
di as text "  F1_D_treat==1 obs: " r(N)
reghdfe conflict_any D_treat F1_D_treat $ctrl_base, absorb(village_code wave_num) vce(cluster village_code)
local b_e_d = _b[D_treat]
local se_e_d = _se[D_treat]
local df_e_d = e(df_r)
local n_e = e(N)
local b_e_f1 = _b[F1_D_treat]
local se_e_f1 = _se[F1_D_treat]
local df_e_f1 = e(df_r)
_stars2 `b_e_d' `se_e_d' `df_e_d' star_e_d
_stars2 `b_e_f1' `se_e_f1' `df_e_f1' star_e_f1
local t_e_f1 = `b_e_f1'/`se_e_f1'
local p_e_f1 = 2*ttail(`df_e_f1', abs(`t_e_f1'))
di as text "  D_treat:    b=" %8.4f `b_e_d' "  SE=" %7.4f `se_e_d' "  t=" %6.2f `b_e_d'/`se_e_d' "  N=" `n_e'
di as text "  F1_D_treat: b=" %8.4f `b_e_f1' "  SE=" %7.4f `se_e_f1' "  t=" %6.2f `t_e_f1' "  p=" %6.4f `p_e_f1'

* ============================================================================
* EXPORTS -- three tables, all fed by the results above
* ============================================================================

* ── pre-format numbers ───────────────────────────────────────────────────────
foreach s in b_any_v se_any_v b_any_k se_any_k b_any_p se_any_p ///
             b_wg_v se_wg_v b_wg_k se_wg_k b_wg_p se_wg_p ///
             b_gt_v se_gt_v {
    local fmt_`s' : di %7.4f ``s''
}
local fmt_t_gt_v  : di %5.2f `b_gt_v'/`se_gt_v'
local fmt_n_gt    : di %9.0fc `n_gt'
local fmt_base_gt : di %6.4f `base_gt'
local fmt_base_any : di %6.4f `base_any'
* Besaran relatif terhadap basis masing-masing, dihitung bukan diketik
local fmt_rel_gt  : di %4.1f 100*abs(`b_gt_v')/`base_gt'
local fmt_rel_any : di %4.1f 100*abs(`b_any_v')/`base_any'
foreach s in b_pw se_pw b_bal se_bal b_e_d se_e_d b_e_f1 se_e_f1 {
    local fmt_`s' : di %7.4f ``s''
}
local fmt_t_any_v : di %5.2f `b_any_v'/`se_any_v'
local fmt_t_any_k : di %5.2f `b_any_k'/`se_any_k'
local fmt_t_any_p : di %5.2f `b_any_p'/`se_any_p'
local fmt_t_wg_v  : di %5.2f `b_wg_v'/`se_wg_v'
local fmt_t_wg_k  : di %5.2f `b_wg_k'/`se_wg_k'
local fmt_t_wg_p  : di %5.2f `b_wg_p'/`se_wg_p'
local fmt_t_e_f1  : di %5.2f `t_e_f1'
local fmt_p_e_f1  : di %5.3f `p_e_f1'
local fmt_pboot_any : di %5.3f `pboot_any'
local fmt_pboot_wg  : di %5.3f `pboot_wg'
local fmt_n_any    : di %9.0fc `n_any'
local fmt_nclust_v : di %9.0fc `nclust_v'
local fmt_nclust_k : di %9.0fc `nclust_k'
local fmt_nclust_p : di %9.0fc `nclust_p'
local fmt_n_pw   : di %9.0fc `n_pw'
local fmt_n_bal  : di %9.0fc `n_bal'
local fmt_n_e    : di %9.0fc `n_e'

* ---------------------------------------------------------------------------
* (1) tab_robust_cluster_nb2005.tex
* ---------------------------------------------------------------------------
file open fh1 using "5. output/tables/tab_robust_cluster_nb2005.tex", write replace
file write fh1 `"\def\sym#1{\ifmmode^{#1}\else\(^{#1}\)\fi}"' _n
file write fh1 `"\begin{tabular}{lccc}"' _n
file write fh1 `"\toprule"' _n
file write fh1 `" & Village cluster & Kabupaten cluster & Province cluster \\"' _n
file write fh1 `" & (`fmt_nclust_v' clusters) & (`fmt_nclust_k' clusters) & (`fmt_nclust_p' clusters) \\"' _n
file write fh1 `"\midrule"' _n
file write fh1 `"\multicolumn{4}{l}{\textit{Outcome: composite}} \\"' _n
file write fh1 `"\$D_{\text{treat}}\$ & \$`fmt_b_any_v'\$\sym{`star_any_v'} & \$`fmt_b_any_k'\$\sym{`star_any_k'} & \$`fmt_b_any_p'\$\sym{`star_any_p'} \\"' _n
file write fh1 `" & \$(`fmt_se_any_v')\$ & \$(`fmt_se_any_k')\$ & \$(`fmt_se_any_p')\$ \\"' _n
file write fh1 `" \$t\$-statistic & \$`fmt_t_any_v'\$ & \$`fmt_t_any_k'\$ & \$`fmt_t_any_p'\$ \\"' _n
file write fh1 `"\addlinespace"' _n
file write fh1 `"\multicolumn{4}{l}{\textit{Outcome: \emph{warga}}} \\"' _n
file write fh1 `"\$D_{\text{treat}}\$ & \$`fmt_b_wg_v'\$\sym{`star_wg_v'} & \$`fmt_b_wg_k'\$\sym{`star_wg_k'} & \$`fmt_b_wg_p'\$\sym{`star_wg_p'} \\"' _n
file write fh1 `" & \$(`fmt_se_wg_v')\$ & \$(`fmt_se_wg_k')\$ & \$(`fmt_se_wg_p')\$ \\"' _n
file write fh1 `" \$t\$-statistic & \$`fmt_t_wg_v'\$ & \$`fmt_t_wg_k'\$ & \$`fmt_t_wg_p'\$ \\"' _n
file write fh1 `"\midrule"' _n
file write fh1 `"Observations & \multicolumn{3}{c}{`fmt_n_any'} \\"' _n
file write fh1 `"Village + wave FE & \multicolumn{3}{c}{Yes} \\"' _n
file write fh1 `"\bottomrule"' _n
file write fh1 `"\multicolumn{4}{p{0.85\textwidth}}{\footnotesize Point estimate is identical"' _n
file write fh1 `"across columns by construction (same coefficient, only the clustering level"' _n
file write fh1 `"of inference changes). All"' _n
file write fh1 `"specifications include village and wave fixed effects and the baseline"' _n
* [2026-08-09] Cross-ref corrected: main.tex:2941 labels that float tab:main_nb2005,
* not tab:main_windowed_nb2005, so this note rendered as "Table ??" in the PDF.
file write fh1 `"covariates interacted with wave dummies (see Supplementary Material Section~S7)."' _n
file write fh1 `"Because the province level has few clusters, we also report wild cluster bootstrap"' _n
file write fh1 `"\$p\$-values (Webb weights, 9,999 replications): \$p = `fmt_pboot_any'\$"' _n
file write fh1 `"(conflict\_any) and \$p = `fmt_pboot_wg'\$ (conflict\_warga), consistent with the analytic"' _n
file write fh1 `"inference. * \$p<0.1\$, ** \$p<0.05\$, *** \$p<0.01\$.} \\"' _n
file write fh1 `"\end{tabular}"' _n
file close fh1
capture confirm file "5. output/tables/tab_robust_cluster_nb2005.tex"
if _rc di as error "  GAGAL: tab_robust_cluster_nb2005.tex tidak terbentuk"
else   di as text  "  tabel terkonfirmasi: 5. output/tables/tab_robust_cluster_nb2005.tex"

* ---------------------------------------------------------------------------
* (2) tab_robust_alt_outcome_nb2005.tex  (composite vs warga, village cluster)
* ---------------------------------------------------------------------------
file open fh2 using "5. output/tables/tab_robust_alt_outcome_nb2005.tex", write replace
file write fh2 `"{"' _n
file write fh2 `"\def\sym#1{\ifmmode^{#1}\else\(^{#1}\)\fi}"' _n
file write fh2 `"\begin{tabular}{l*{3}{c}}"' _n
file write fh2 `"\toprule"' _n
file write fh2 `"            &\multicolumn{1}{c}{(1)}&\multicolumn{1}{c}{(2)}&\multicolumn{1}{c}{(3)}\\"' _n
file write fh2 `"            &\multicolumn{1}{c}{Composite}&\multicolumn{1}{c}{\emph{Warga}}&\multicolumn{1}{c}{Any mass brawl}\\"' _n
file write fh2 `"\midrule"' _n
file write fh2 `"\$D_{\text{treat}}\$&     `fmt_b_any_v'\sym{`star_any_v'}         &     `fmt_b_wg_v'\sym{`star_wg_v'}         &     `fmt_b_gt_v'\sym{`star_gt_v'}         \\"' _n
file write fh2 `"            &    (`fmt_se_any_v')         &    (`fmt_se_wg_v')         &    (`fmt_se_gt_v')         \\"' _n
file write fh2 `"            \$t\$-statistic&    `fmt_t_any_v'         &    `fmt_t_wg_v'         &    `fmt_t_gt_v'         \\"' _n
file write fh2 `"\midrule"' _n
file write fh2 `"Observations&     `fmt_n_any'         &     `fmt_n_any'         &     `fmt_n_gt'         \\"' _n
file write fh2 `"Village + wave FE&        Yes         &        Yes         &        Yes         \\"' _n
file write fh2 `"\bottomrule"' _n
file write fh2 `"\multicolumn{4}{p{0.9\textwidth}}{\footnotesize Notes: Standard errors clustered at village level in parentheses. All specifications use the absorbing \$D_{\text{treat}}\$ (windowed first exposure) and include village and wave fixed effects plus the baseline-covariate-by-wave control set. Column 1, conflict\_any, is the composite outcome (warga + antar-desa + suku) used in the headline result. Column 2 restricts to civilian-vs-civilian conflict, the subtype defined consistently across all PODES waves (see Section~\ref{sec:data}). Column 3 is the enumerator's gate question itself, recording whether any mass brawl occurred regardless of type, and so also counts brawls against security or government personnel, student brawls, and other types that columns 1 and 2 exclude by construction. It is the only one of the three whose definition is identical in every wave from 2005 to 2024: in 2005 the composite is the bare gate, whereas from 2008 it is restricted to communal subtypes, so the share of gate-positive villages that the composite records as zero rises from 11.3 percent in 2008 to 33.7 percent in 2024. On the same estimation sample its mean is `fmt_base_gt' against `fmt_base_any' for the composite, so the estimate in column 3 is `fmt_rel_gt' percent of its own base while column 1 is `fmt_rel_any' percent of its own. We report it because a decline measured on a narrowing definition would overstate the effect, not because it resolves the pre-trend evidence discussed in Section~\ref{sec:identification}, which it does not."' _n
file write fh2 `"* p\$<\$0.1, ** p\$<\$0.05, *** p\$<\$0.01}\\"' _n
file write fh2 `"\end{tabular}"' _n
file write fh2 `"}"' _n
file close fh2
capture confirm file "5. output/tables/tab_robust_alt_outcome_nb2005.tex"
if _rc di as error "  GAGAL: tab_robust_alt_outcome_nb2005.tex tidak terbentuk"
else   di as text  "  tabel terkonfirmasi: 5. output/tables/tab_robust_alt_outcome_nb2005.tex"

* ---------------------------------------------------------------------------
* (3) tab_robust_extra_summary.tex  (Panels A-D, self-contained sidewaystable)
* ---------------------------------------------------------------------------
file open fh3 using "5. output/tables/tab_robust_extra_summary.tex", write replace
file write fh3 `"\begin{sidewaystable}[p]"' _n
file write fh3 `"\centering"' _n
file write fh3 `"\caption{Additional Robustness Checks: nb2005 Baseline (Primary)}"' _n
file write fh3 `"\label{tab:robust_extra_nb2005}"' _n
file write fh3 `"\footnotesize"' _n
file write fh3 `"\begin{tabular}{lcccc}"' _n
file write fh3 `"\toprule"' _n
file write fh3 `"Specification & \$\hat{\beta}\$ & SE & \$N\$ & Note \\"' _n
file write fh3 `"\midrule"' _n
file write fh3 `"\multicolumn{5}{l}{\textit{Panel A: Province \$\times\$ Wave Fixed Effects}} \\"' _n
file write fh3 `"Village + wave FE (baseline) & \$`fmt_b_any_v'^{`star_any_v'}\$ & \$(`fmt_se_any_v')\$ & `fmt_n_any' & Headline specification \\"' _n
file write fh3 `"Village + province\$\times\$wave FE & \$`fmt_b_pw'^{`star_pw'}\$ & \$(`fmt_se_pw')\$ & `fmt_n_pw' & Absorbs province-level shocks \\"' _n
file write fh3 `"\addlinespace"' _n
file write fh3 `"\multicolumn{5}{l}{\textit{Panel B: Balanced Panel}} \\"' _n
file write fh3 `"Unbalanced (baseline) & \$`fmt_b_any_v'^{`star_any_v'}\$ & \$(`fmt_se_any_v')\$ & `fmt_n_any' & All villages \\"' _n
file write fh3 `"Balanced (7 waves) & \$`fmt_b_bal'^{`star_bal'}\$ & \$(`fmt_se_bal')\$ & `fmt_n_bal' & `n_dropped_bal' obs dropped for balance \\"' _n
file write fh3 `"\addlinespace"' _n
file write fh3 `"\multicolumn{5}{l}{\textit{Panel C: Always-Treated Villages}} \\"' _n
file write fh3 `"\multicolumn{5}{p{0.95\linewidth}}{\footnotesize Under the absorbing windowed-first-exposure design, villages already exposed at the survey baseline (\$g\_wave = 2\$, i.e., first exposure at or before the 2005 wave) are excluded from \$g\$ by construction, so there is no separate always-treated group left to drop as an ablation; this concern is structural to the design rather than a further robustness check.} \\"' _n
file write fh3 `"\addlinespace"' _n
file write fh3 `"\multicolumn{5}{l}{\textit{Panel D: Forward-Lag Placebo (No Anticipation)}} \\"' _n
file write fh3 `"\$D_{\text{treat}}\$ (current) & \$`fmt_b_e_d'^{`star_e_d'}\$ & \$(`fmt_se_e_d')\$ & `fmt_n_e' & Headline treatment, jointly estimated with lead \\"' _n
file write fh3 `"\$F1\_D_{\text{treat}}\$ (future, placebo) & \$`fmt_b_e_f1'^{`star_e_f1'}\$ & \$(`fmt_se_e_f1')\$ & `fmt_n_e' & \$t=`fmt_t_e_f1'\$, \$p=`fmt_p_e_f1'\$ (see notes) \\"' _n
file write fh3 `"\midrule"' _n
file write fh3 `"\multicolumn{5}{p{0.95\linewidth}}{\textit{Notes:} Baseline: absorbing two-way fixed-effects LPM with village and wave fixed effects, matching Table~\ref{tab:estimator_comparison}. Outcome: any communal conflict. Sample: KRB Medium/High seismic hazard zones, nb2005 windowed first-exposure design. Panel~A replaces wave FE with province\$\times\$wave FE to absorb regional time trends. Panel~D leads \$D_{\text{treat}}\$ by one wave to test for anticipation. Standard errors clustered at village level."' _n
file write fh3 `"\$^{*}p<0.1\$, \$^{**}p<0.05\$, \$^{***}p<0.01\$.} \\"' _n
file write fh3 `"\bottomrule"' _n
file write fh3 `"\end{tabular}"' _n
file write fh3 `"\end{sidewaystable}"' _n
file close fh3
capture confirm file "5. output/tables/tab_robust_extra_summary.tex"
if _rc di as error "  GAGAL: tab_robust_extra_summary.tex tidak terbentuk"
else   di as text  "  tabel terkonfirmasi: 5. output/tables/tab_robust_extra_summary.tex"

di as text " "
di as text "==== DONE $S_DATE $S_TIME ===="
log close
