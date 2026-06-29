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
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/11_export_dcdh_table_nb2005.log", replace text

di as text "========================================================"
di as text " dCdH table export — nb2005"
di as text " Date: $S_DATE $S_TIME"
di as text "========================================================"

* ── Load main panel ──────────────────────────────────────────────────────────
use "4. cleandata/podes_mmi_native_b2005.dta", clear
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
global ctrl_base "L_pop L_n_hh L_any_hh_elec L_rd_asph L_internet L_police L_n_puskesmas L_n_schl_prm L_dist_district_cap"

reghdfe conflict_any D_interval $ctrl_base, ///
    absorb(village_code year_podes) vce(cluster village_code)

local twfe_b   = _b[D_interval]
local twfe_se  = _se[D_interval]
local twfe_n   = e(N)
di as text "TWFE D_interval: b=" %7.4f `twfe_b' "  SE=" %7.4f `twfe_se' "  N=" `twfe_n'

* ── dCdH main (no controls) ──────────────────────────────────────────────────
di as text ""
di as text "Running dCdH (no controls)..."
capture did_multiplegt_dyn conflict_any village_code wave_num D_interval, ///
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
file open fh using "5. output/tables/tab_dcdh_nb2005.tex", write replace

file write fh `"\begin{table}[htbp]"' _n
file write fh `"\centering"' _n
file write fh `"\caption{dCdH Event-Study Estimates: Effect of Inter-PODES Earthquake Exposure on Conflict (nb2005)}"' _n
file write fh `"\label{tab:dcdh_nb2005}"' _n
file write fh `"\footnotesize"' _n
file write fh `"\begin{tabular}{lcc}"' _n
file write fh `"\toprule"' _n
file write fh `" & TWFE & dCdH \\"' _n
file write fh `" & (1) & (2) \\"' _n
file write fh `"\midrule"' _n
file write fh `"\multicolumn{3}{l}{\textit{Panel A: Treatment effects}} \\"' _n
file write fh `"[3pt]"' _n

* TWFE row (one cell, spanning dCdH column with blank)
file write fh `"$D_{\text{interval},it}$ & `fmt_twfe'\sym{`star_twfe'} & \\"' _n
file write fh `" & (`fmt_twfese') & \\"' _n
file write fh `"[3pt]"' _n

* dCdH effects
file write fh `"\text{Effect}_1 & & `fmt_e1'\sym{`star_e1'} \\"' _n
file write fh `" & & (`fmt_e1se') \\"' _n
file write fh `"[3pt]"' _n
file write fh `"\text{Effect}_2 & & `fmt_e2'\sym{`star_e2'} \\"' _n
file write fh `" & & (`fmt_e2se') \\"' _n
file write fh `"[3pt]"' _n
file write fh `"\text{Effect}_3 & & `fmt_e3'\sym{`star_e3'} \\"' _n
file write fh `" & & (`fmt_e3se') \\"' _n
file write fh `"[6pt]"' _n
file write fh `"\multicolumn{3}{l}{\textit{Panel B: Pre-trend (placebo) tests}} \\"' _n
file write fh `"[3pt]"' _n
file write fh `"\text{Placebo}_1 & & `fmt_p1'\sym{`star_p1'} \\"' _n
file write fh `" & & (`fmt_p1se') \\"' _n
file write fh `"[3pt]"' _n
file write fh `"\text{Placebo}_2 & & `fmt_p2'\sym{`star_p2'} \\"' _n
file write fh `" & & (`fmt_p2se') \\"' _n
file write fh `"[6pt]"' _n
file write fh `"\midrule"' _n
file write fh `"Placebo joint \$p\$-value & & `fmt_pjoint' \\"' _n
file write fh `"Effects joint \$p\$-value & & `fmt_peff' \\"' _n
file write fh `"N switchers (Effect\$_1\$) & & `fmt_nsw' \\"' _n
file write fh `"Observations & `fmt_twfen' & `fmt_nobs' \\"' _n
file write fh `"Village FE & Yes & Yes \\"' _n
file write fh `"Year FE & Yes & Yes \\"' _n
file write fh `"Controls & Yes & No\$^\dagger\$ \\"' _n
file write fh `"\midrule"' _n
file write fh `"\multicolumn{3}{p{0.80\textwidth}}{\textit{Notes:} Outcome: binary indicator for"' _n
file write fh `" any communal conflict (\texttt{conflict\_any}). Treatment:"' _n
file write fh `" \$D_{\text{interval},it}=1\$ if any earthquake with MMI\$\geq\$VI occurred in"' _n
file write fh `" \$[\text{enum}(t{-}1)+1\text{mo},\,\text{enum}(t){-}1\text{yr}{-}1\text{mo}]\$;"' _n
file write fh `" non-absorbing (can switch 0\$\to\$1\$\to\$0). Sources: USGS ShakeMap event-level"' _n
file write fh `" rasters; PODES 2005--2024 (7 waves). Sample: KRB Medium/High seismic hazard"' _n
file write fh `" (\texttt{in\_sample}=1), native 2005 village boundaries. "' _n
file write fh `" TWFE: \texttt{reghdfe} with lagged controls (population, roads, electrification,"' _n
file write fh `" internet, police, health facilities, schools, district distance); SE clustered"' _n
file write fh `" at village level. dCdH: \texttt{did\_multiplegt\_dyn} (de Chaisemartin \&"' _n
file write fh `" D'Haultf\oe{}ille, 2024), Effect\$_\ell\$ = ATT\$_\ell\$ for villages switching"' _n
file write fh `" to D\$=1\$ for the first time, \$\ell\$ waves after first switch."' _n
file write fh `" \$\dagger\$ Controls omitted in dCdH: lagged controls are missing at wave 2005"' _n
file write fh `" (first nb2005 wave, no prior PODES lag available), which is the baseline for"' _n
file write fh `" all Effect\$_1\$ comparisons. TWFE with controls (\$-0.013^{***}\$) provides the"' _n
file write fh `" controls-adjusted benchmark. * \$p<0.1\$ ** \$p<0.05\$ *** \$p<0.01\$} \\"' _n
file write fh `"\bottomrule"' _n
file write fh `"\end{tabular}"' _n
file write fh `"\end{table}"' _n

file close fh
di as text "Saved: 5. output/tables/tab_dcdh_nb2005.tex"

di as text ""
di as text "========================================================"
di as text " DONE: $S_DATE $S_TIME"
di as text "========================================================"

log close
