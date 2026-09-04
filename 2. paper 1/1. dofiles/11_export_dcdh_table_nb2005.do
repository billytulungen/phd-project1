* [2026-07-28] $ctrl_base diganti kontrol BASELINE (bad-control fix);
* sumber data -> analysis_panel_nb2005.dta. Lihat
* quality_reports/2026-07-28_primary_spec_RESOLUTION.md
********************************************************************************
* 11_export_dcdh_table_nb2005.do
* Generate tab_dcdh_nb2005.tex: dCdH event-study table (D_interval, nb2005)
*
* Requires: 3. temp/D_interval_nb2005_temp.dta (built by 08_robustness_dcdh_dinterval_nb2005.do)
* Output:   5. output/tables/tab_dcdh_nb2005.tex
*
* NOTE on controls: dCdH without controls (see 08_robustness_dcdh_dinterval_nb2005.do
* for explanation). TWFE with controls (-0.013***) reported in tab_estimator_comparison.tex.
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
log using "2. log/11_export_dcdh_table_nb2005.log", replace text

di as text "========================================================"
di as text " dCdH table export — nb2005"
di as text " Date: $S_DATE $S_TIME"
di as text "========================================================"

* ── Load main panel ──────────────────────────────────────────────────────────
use "4. cleandata/analysis_panel_nb2005.dta", clear
keep if in_sample == 1
di as text "N in_sample: " _N

* ── Merge D_interval from temp ───────────────────────────────────────────────
confirm file "3. temp/D_interval_nb2005_temp.dta"
merge m:1 id_parent_2003 year_podes using "3. temp/D_interval_nb2005_temp.dta"
drop if _merge == 2
drop _merge
replace D_interval = 0 if missing(D_interval)
label var D_interval "=1 if any event MMI>=VI in inter-PODES interval (non-absorbing)"

bysort village_code: egen _ever_dint = max(D_interval)
count if _ever_dint == 1 & year_podes == 2005
local n_ever = r(N)
drop _ever_dint
di as text "Ever-treated villages: " `n_ever'

* ── Panel + wave_num ─────────────────────────────────────────────────────────
xtset village_code year_podes
bysort id_parent_2003 (year_podes): gen wave_num = _n

* ── TWFE benchmark ───────────────────────────────────────────────────────────
* Controls (2026-07-17): pop/n_hh dropped -- absent from raw PODES 2014+ (BPS stopped
* disseminating them), so they were fabricated zeros and are now honestly missing.
* Puskesmas count -> binary pusk_avail: PODES 2008 has no count (r604d_3/e_3 do not
* exist), so L_n_puskesmas alone deletes wave 2011. See session log 2026-07-17.
global ctrl_base "bxw_any_hh_elec_3 bxw_any_hh_elec_4 bxw_any_hh_elec_5 bxw_any_hh_elec_6 bxw_any_hh_elec_7 bxw_any_hh_elec_8 bxw_rd_asph_3 bxw_rd_asph_4 bxw_rd_asph_5 bxw_rd_asph_6 bxw_rd_asph_7 bxw_rd_asph_8 bxw_internet_3 bxw_internet_4 bxw_internet_5 bxw_internet_6 bxw_internet_7 bxw_internet_8 bxw_police_3 bxw_police_4 bxw_police_5 bxw_police_6 bxw_police_7 bxw_police_8 bxw_pusk_avail_3 bxw_pusk_avail_4 bxw_pusk_avail_5 bxw_pusk_avail_6 bxw_pusk_avail_7 bxw_pusk_avail_8 bxw_n_schl_prm_3 bxw_n_schl_prm_4 bxw_n_schl_prm_5 bxw_n_schl_prm_6 bxw_n_schl_prm_7 bxw_n_schl_prm_8 bxw_dist_district_cap_3 bxw_dist_district_cap_4 bxw_dist_district_cap_5 bxw_dist_district_cap_6 bxw_dist_district_cap_7 bxw_dist_district_cap_8"

reghdfe conflict_any D_interval $ctrl_base, ///
    absorb(village_code year_podes) vce(cluster village_code)

local twfe_b   = _b[D_interval]
local twfe_se  = _se[D_interval]
local twfe_n   = e(N)
di as text "TWFE D_interval: b=" %7.4f `twfe_b' "  SE=" %7.4f `twfe_se' "  N=" `twfe_n'

* ── dCdH main (no controls) ──────────────────────────────────────────────────
di as text ""
di as text "Running dCdH (no controls)..."
* [2026-07-29] `capture' tanpa `noisily' MENELAN pesan error, sehingga run
* master hanya melaporkan rc=693 tanpa sebab. Panggilan identik di
* 11_export_estimator_comparison (B8) BERHASIL dengan opsi yang sama, jadi
* perbedaannya ada di keadaan data -- dan itu hanya terlihat kalau pesannya
* dibiarkan tercetak.
capture noisily did_multiplegt_dyn conflict_any village_code wave_num D_interval, ///
    effects(3) placebo(2)                                                    ///
    cluster(village_code)                                                    ///
    graph_off

if _rc {
    di as error "dCdH FAILED (rc=" _rc "). Cannot export table."
    log close
    exit _rc
}

* ── Extract results ──────────────────────────────────────────────────────────
mat b_dcdh = e(b)
mat V_dcdh = e(V)

local e1    = b_dcdh[1,1]
local e1se  = sqrt(V_dcdh[1,1])
local e2    = b_dcdh[1,2]
local e2se  = sqrt(V_dcdh[2,2])
local e3    = b_dcdh[1,3]
local e3se  = sqrt(V_dcdh[3,3])
local p1    = b_dcdh[1,4]
local p1se  = sqrt(V_dcdh[4,4])
local p2    = b_dcdh[1,5]
local p2se  = sqrt(V_dcdh[5,5])

local p_joint    = e(p_jointplacebo)
local p_eff      = e(p_jointeffects)
local nsw_e1     = e(N_switchers_effect_1)
local nobs_e1    = e(N_effect_1)
local avg_eff    = e(Av_tot_effect)
local se_avg     = e(se_avg_total_effect)

* Print for log
di as text ""
di as text "Verified results:"
di as text "  Effect_1  = " %8.4f `e1'  "  SE = " %8.4f `e1se'
di as text "  Effect_2  = " %8.4f `e2'  "  SE = " %8.4f `e2se'
di as text "  Effect_3  = " %8.4f `e3'  "  SE = " %8.4f `e3se'
di as text "  Placebo_1 = " %8.4f `p1'  "  SE = " %8.4f `p1se'
di as text "  Placebo_2 = " %8.4f `p2'  "  SE = " %8.4f `p2se'
di as text "  Avg total effect = " %8.4f `avg_eff' "  SE = " %8.4f `se_avg'
di as text "  N_switchers (E1) = " `nsw_e1'
di as text "  N obs (E1)       = " `nobs_e1'
di as text "  Placebo joint p  = " %6.4f `p_joint'
di as text "  Effects joint p  = " %6.4f `p_eff'

* ── Significance stars ────────────────────────────────────────────────────────
* Compute two-sided p-values from z-scores
foreach v in e1 e2 e3 p1 p2 {
    local z_`v' = abs(``v'') / ``v'se'
    local pval_`v' = 2 * (1 - normal(`z_`v''))
    if `pval_`v'' < 0.01       local star_`v' "***"
    else if `pval_`v'' < 0.05  local star_`v' "**"
    else if `pval_`v'' < 0.10  local star_`v' "*"
    else                       local star_`v' ""
}
* TWFE stars
local z_twfe = abs(`twfe_b') / `twfe_se'
local pval_twfe = 2 * (1 - normal(`z_twfe'))
if `pval_twfe' < 0.01       local star_twfe "***"
else if `pval_twfe' < 0.05  local star_twfe "**"
else if `pval_twfe' < 0.10  local star_twfe "*"
else                        local star_twfe ""

* ── Format numbers for LaTeX ─────────────────────────────────────────────────
local fmt_e1    : di %6.3f `e1'
local fmt_e1se  : di %6.3f `e1se'
local fmt_e2    : di %6.3f `e2'
local fmt_e2se  : di %6.3f `e2se'
local fmt_e3    : di %6.3f `e3'
local fmt_e3se  : di %6.3f `e3se'
local fmt_p1    : di %6.3f `p1'
local fmt_p1se  : di %6.3f `p1se'
local fmt_p2    : di %6.3f `p2'
local fmt_p2se  : di %6.3f `p2se'
local fmt_twfe  : di %6.3f `twfe_b'
local fmt_twfese: di %6.3f `twfe_se'
local fmt_pjoint: di %5.3f `p_joint'
local fmt_peff  : di %5.3f `p_eff'
local fmt_nsw   : di %6.0fc `nsw_e1'
local fmt_nobs  : di %9.0fc `nobs_e1'
local fmt_twfen : di %9.0fc `twfe_n'

* ── Write LaTeX table ────────────────────────────────────────────────────────
* NOTE: Use \$ for literal dollar signs in file write strings ($ expands Stata globals)
file open fh using "5. output/tables/tab_dcdh_nb2005.tex", write replace

* [2026-08-09] Float wrapper REMOVED. This exporter was the only one of the 25
* paper tables that emitted a full float (\begin{table}, \caption, \label);
* the other 24 emit \begin{tabular} only. main.tex:2969-2975 wraps the \input
* in its own \begin{table}[H] with its own \caption and \label{tab:dcdh_nb2005},
* so the emitted wrapper produced a nested float ("! LaTeX Error: Not in outer
* par mode") plus a duplicate label. main.pdf has not compiled since 2026-07-30,
* which is when this table last matched the paper. Emit the tabular only.
file write fh `"\def\sym#1{\ifmmode^{#1}\else\(^{#1}\)\fi}"' _n
file write fh `"\footnotesize"' _n
file write fh `"\begin{tabular}{lcc}"' _n
file write fh `"\toprule"' _n
file write fh `" & TWFE & dCdH \\"' _n
file write fh `" & (1) & (2) \\"' _n
file write fh `"\midrule"' _n
file write fh `"\multicolumn{3}{l}{\textit{Panel A: Treatment effects}} \\[3pt]"' _n

* TWFE row — use \$ for literal dollar sign, avoid $var$ expansion
file write fh `"\$D_{\text{interval},it}\$ & `fmt_twfe'\sym{`star_twfe'} & \\[2pt]"' _n
file write fh `" & (`fmt_twfese') & \\[6pt]"' _n

* dCdH effects — Effect_\ell rows
file write fh `"Effect\$_1\$ & & `fmt_e1'\sym{`star_e1'} \\[2pt]"' _n
file write fh `" & & (`fmt_e1se') \\[3pt]"' _n
file write fh `"Effect\$_2\$ & & `fmt_e2'\sym{`star_e2'} \\[2pt]"' _n
file write fh `" & & (`fmt_e2se') \\[3pt]"' _n
file write fh `"Effect\$_3\$ & & `fmt_e3'\sym{`star_e3'} \\[2pt]"' _n
file write fh `" & & (`fmt_e3se') \\[6pt]"' _n

file write fh `"\multicolumn{3}{l}{\textit{Panel B: Pre-trend (placebo) tests}} \\[3pt]"' _n
file write fh `"Placebo\$_1\$ & & `fmt_p1'\sym{`star_p1'} \\[2pt]"' _n
file write fh `" & & (`fmt_p1se') \\[3pt]"' _n
file write fh `"Placebo\$_2\$ & & `fmt_p2'\sym{`star_p2'} \\[2pt]"' _n
file write fh `" & & (`fmt_p2se') \\[6pt]"' _n

file write fh `"\midrule"' _n
file write fh `"Placebo joint \$p\$-value & & `fmt_pjoint' \\"' _n
file write fh `"Effects joint \$p\$-value & & `fmt_peff' \\"' _n
file write fh `"N switchers (Effect\$_1\$) & & `fmt_nsw' \\"' _n
file write fh `"Observations & `fmt_twfen' & `fmt_nobs' \\"' _n
file write fh `"Village FE & \multicolumn{2}{c}{Yes} \\"' _n
file write fh `"Year FE & \multicolumn{2}{c}{Yes} \\"' _n
file write fh `"Controls & Yes & No\$^\dagger\$ \\"' _n
file write fh `"\midrule"' _n
file write fh `"\multicolumn{3}{p{0.82\textwidth}}{\textit{Notes:} Outcome: binary indicator for"' _n
file write fh `" any communal conflict (\texttt{conflict\_any}). Treatment:"' _n
file write fh `" \$D_{\text{interval},it}=1\$ if any earthquake with MMI\$\geq\$VI occurred in"' _n
file write fh `" \$[\text{enum}(t{-}1)+1\text{mo},\,\text{enum}(t){-}1\text{yr}{-}1\text{mo}]\$;"' _n
file write fh `" non-absorbing (can switch 0\$\to\$1\$\to\$0). Source: USGS ShakeMap event-level"' _n
file write fh `" rasters; PODES 2005--2024 (7 waves). Sample: KRB Medium/High seismic hazard,"' _n
file write fh `" native 2005 village boundaries (nb2005). Column (1) TWFE:"' _n
file write fh `" \texttt{reghdfe} with baseline covariates; SE clustered at village level."' _n
file write fh `" Column (2) dCdH: \texttt{did\_multiplegt\_dyn} (de Chaisemartin \&"' _n
file write fh `" D'Haultf\oe{}uille, 2026), Effect\$_\ell\$ = ATT for switchers \$\ell\$ waves"' _n
file write fh `" after first switch; Placebo\$_\ell\$ tests parallel trends \$\ell\$ waves before"' _n
file write fh `" first switch. \$\dagger\$ Controls omitted in dCdH: the estimator's"' _n
file write fh `" switching design compares consecutive waves, and all Effect\$_1\$ comparisons"' _n
file write fh `" require wave 2005 as baseline. TWFE with controls (\$-0.013^{***}\$) is the controls-adjusted"' _n
file write fh `" benchmark. * \$p<0.1\$ ** \$p<0.05\$ *** \$p<0.01\$} \\"' _n
file write fh `"\bottomrule"' _n
file write fh `"\end{tabular}"' _n
* [2026-08-09] \end{table} removed with its opening tag; main.tex supplies the float.

file close fh
di as text "Saved: 5. output/tables/tab_dcdh_nb2005.tex"

di as text ""
di as text "========================================================"
di as text " DONE: $S_DATE $S_TIME"
di as text "========================================================"

log close
