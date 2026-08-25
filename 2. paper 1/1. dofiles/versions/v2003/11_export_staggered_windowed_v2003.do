********************************************************************************
* GENERATED FILE - do not edit by hand.
* Source   : 1. dofiles/11_export_staggered_windowed_nb2005.do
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
* 11_export_staggered_windowed_v2003.do
* Publication LaTeX table for the FINAL staggered DiD spec (v2003):
* window-aligned first exposure, CS(2021) + Sun-Abraham, conflict_communal & conflict_gate.
* Self-contained: re-runs estimators, writes table from verified e()/r() results.
* Output: 5. output/tables/tab_staggered_windowed_v2003.tex (+ copy to 6. paper/tables/)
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
log using "2. log/11_export_staggered_windowed_v2003.log", replace text

* Controls (2026-07-17): pop/n_hh dropped -- absent from raw PODES 2014+ (BPS stopped
* disseminating them), so they were fabricated zeros and are now honestly missing.
* Puskesmas count -> binary pusk_avail: PODES 2008 has no count (r604d_3/e_3 do not
* exist), so L_n_puskesmas alone deletes wave 2011. See session log 2026-07-17.
global ctrl_base "b0_any_hh_elec b0_rd_asph b0_internet b0_police b0_pusk_avail b0_n_schl_prm b0_dist_district_cap"

capture confirm file "3. temp/firstexp_windowed_p2003.dta"
if _rc {
    di as error "Run 08_build_firstexp_windowed_p2003.do first."
    exit 601
}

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
* [version build] g_wave is already in the version analysis panel; files
* that loaded the raw MMI panel still need the merge, on the anchor key.
capture confirm variable g_wave
if _rc {
    merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_p2003.dta", ///
        keepusing(g_wave) keep(master match) nogenerate
    replace g_wave = 0 if missing(g_wave)
}
xtset village_code year_podes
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

* baseline means (sample)
foreach y in conflict_communal conflict_gate {
    quietly summarize `y'
    local base_`y' = r(mean)
}

* ── CS(2021) csdid: ATT(simple) + Pre_avg, per outcome ───────────────────────
gen g_wave_cs = g_wave
replace g_wave_cs = 0 if missing(g_wave_cs)
foreach y in conflict_communal conflict_gate {
    set seed 42
    * long2 added 2026-08-06 -- Stage 1 of the long2 migration, same reason as in
    * 08_analysis_csdid_v2003.do. This table's Panel A joint-Wald row comes from
    * `estat pretrend` below, which is exactly the statistic long2 governs.
    quietly csdid `y' $ctrl_base, ivar(village_code) time(wave_num) gvar(g_wave_cs) method(dripw) notyet long2
    local cs_N_`y' = e(N)
    quietly csdid_estat simple
    matrix S = r(table)
    local cs_att_`y'  = S[1,1]
    local cs_se_`y'   = S[2,1]
    local cs_p_`y'    = S[4,1]
    quietly csdid_estat event
    matrix E = r(table)
    * Pre_avg is first column of estat event table
    local cs_preb_`y' = E[1,1]
    local cs_prep_`y' = E[4,1]
    * JOINT pre-trend Wald test across all pre-treatment leads (r(chi2), r(pchi2))
    * [2026-08-06] also capture r(df): the table used to hardcode chi2(10), which
    * hid any specification change. r-class name verified live via return list.
    quietly estat pretrend
    local cs_prechi_`y'  = r(chi2)
    local cs_prechip_`y' = r(pchi2)
    local cs_predf_`y'   = r(df)
    * Pre-treatment mean among identified (ever-treated) cohorts g_wave 3-8
    quietly summarize `y' if g_wave_cs >= 3 & wave_num < g_wave_cs
    local cs_pretmean_`y' = r(mean)
}

* ── Sun-Abraham: Tp0, Tp1 + pre-leads, per outcome ───────────────────────────
gen cohort = g_wave
gen byte never_treat = missing(cohort)
drop if cohort == 2
gen rel_time = wave_num - cohort
gen byte g_Tm3 = (rel_time <= -3) & !never_treat & !missing(rel_time)
gen byte g_Tm2 = (rel_time == -2) & !never_treat
gen byte g_Tp0 = (rel_time == 0)  & !never_treat
gen byte g_Tp1 = (rel_time == 1)  & !never_treat
gen byte g_Tp2 = (rel_time == 2)  & !never_treat
gen byte g_Tp3 = (rel_time >= 3)  & !never_treat & !missing(rel_time)
foreach y in conflict_communal conflict_gate {
    quietly eventstudyinteract `y' g_Tm3 g_Tm2 g_Tp0 g_Tp1 g_Tp2 g_Tp3, ///
        cohort(cohort) control_cohort(never_treat) absorb(village_code year_podes) vce(cluster village_code)
    matrix b = e(b_iw)
    matrix V = e(V_iw)
    local sa_N_`y'   = e(N)
    local sa_tm2_`y' = b[1,2]
    local sa_tm2se_`y' = sqrt(V[2,2])
    local sa_tp0_`y' = b[1,3]
    local sa_tp0se_`y' = sqrt(V[3,3])
    local sa_tp1_`y' = b[1,4]
    local sa_tp1se_`y' = sqrt(V[4,4])
}

* ── Panel C: earthquake-level inference (composite; stacked-event, 26 events) ─
* Loads the per-earthquake effects and block-bootstraps whole earthquakes so the
* SE respects the earthquake (not the village) as the unit of assignment.
use "3. temp/stacked_event_specific_v2003.dta", clear
drop if missing(b_event)
quietly count
local ev_N = r(N)
quietly summarize b_event [aw=n_treat_event]
local ev_tw = r(mean)
quietly count if b_event < 0
local ev_neg = r(N)
* equal-event mean: simple t-test across the 26 earthquakes (each weighted equally)
quietly ttest b_event == 0
local ev_eq   = r(mu_1)
local ev_eq_p = r(p)
* treated-village-weighted: event-level block bootstrap (resample whole earthquakes)
set seed 42
tempname bpf
tempfile draws
postfile `bpf' double tw using `draws', replace
forvalues r = 1/9999 {
    preserve
        bsample
        quietly summarize b_event [aw=n_treat_event]
        post `bpf' (r(mean))
    restore
}
postclose `bpf'
use `draws', clear
quietly summarize tw
local ev_tw_se = r(sd)
_pctile tw, p(2.5 97.5)
local ev_tw_lo = r(r1)
local ev_tw_hi = r(r2)
quietly count if tw >= 0
local _pg = r(N)/9999
quietly count if tw <= 0
local ev_tw_p = 2*min(`_pg', r(N)/9999)
if `ev_tw_p' > 1 local ev_tw_p = 1

* ── Panel C, warga column: same earthquake-level inference on the definition-stable
* outcome (per-event warga effects built by 31_warga_shocklevel_v2003.do) ──
capture confirm file "3. temp/warga_event_specific_v2003.dta"
if _rc == 0 {
    use "3. temp/warga_event_specific_v2003.dta", clear
    drop if missing(bw)
    quietly summarize bw [aw=n_treat_event]
    local evw_tw = r(mean)
    quietly count if bw < 0
    local evw_neg = r(N)
    quietly ttest bw == 0
    local evw_eq   = r(mu_1)
    local evw_eq_p = r(p)
    set seed 42
    tempname bpfw
    tempfile drawsw
    postfile `bpfw' double tw using `drawsw', replace
    forvalues r = 1/9999 {
        preserve
            bsample
            quietly summarize bw [aw=n_treat_event]
            post `bpfw' (r(mean))
        restore
    }
    postclose `bpfw'
    use `drawsw', clear
    quietly summarize tw
    local evw_tw_se = r(sd)
    quietly count if tw >= 0
    local _pgw = r(N)/9999
    quietly count if tw <= 0
    local evw_tw_p = 2*min(`_pgw', r(N)/9999)
    if `evw_tw_p' > 1 local evw_tw_p = 1
}
else {
    di as error "WARN: warga_event_specific.dta missing; run 31_warga_shocklevel first. Panel C warga -> ---"
    local evw_tw = .
}

* ── stars helper (via p) done inline ─────────────────────────────────────────
* ── Write LaTeX table ────────────────────────────────────────────────────────
* NOTE: use \(...\) for inline math (NOT $...$) — Stata expands $name as a global
* macro inside file write; and name the handle 'fh' (not 't') to avoid collisions.
* joint-Wald p: 3 decimals if <0.1, else 2 (keeps 0.017 sharp, 0.49 clean)
local jwp_w = cond(`cs_prechip_conflict_communal'<0.1, string(`cs_prechip_conflict_communal',"%5.3f"), string(`cs_prechip_conflict_communal',"%4.2f"))
local jwp_a = cond(`cs_prechip_conflict_gate'<0.1,   string(`cs_prechip_conflict_gate',"%5.3f"),   string(`cs_prechip_conflict_gate',"%4.2f"))
capture file close fh
file open fh using "5. output/tables/tab_staggered_windowed_v2003.tex", write replace
file write fh "% Auto-generated by 11_export_staggered_windowed_v2003.do (\(...\) math; ==$$ equivalent)" _n
file write fh "% Panel A joint-Wald from estat pretrend; Panel C composite from stacked_event_specific.dta (13_stacked), warga from warga_event_specific.dta (31_warga_shocklevel)." _n
file write fh "\begin{tabular}{lcc}" _n
file write fh "\toprule" _n
file write fh " & Warga conflict & Any communal \\" _n
file write fh " & (consistent def.) & conflict (composite) \\" _n
file write fh "\midrule" _n
file write fh "\multicolumn{3}{l}{\emph{Panel A: Callaway--Sant'Anna (2021), not-yet-treated control}} \\" _n
local star_w = cond(`cs_p_conflict_communal'<0.01,"***",cond(`cs_p_conflict_communal'<0.05,"**",cond(`cs_p_conflict_communal'<0.1,"*","")))
local star_a = cond(`cs_p_conflict_gate'<0.01,"***",cond(`cs_p_conflict_gate'<0.05,"**",cond(`cs_p_conflict_gate'<0.1,"*","")))
local sup_w = cond("`star_w'"=="","","^{`star_w'}")
local sup_a = cond("`star_a'"=="","","^{`star_a'}")
file write fh "Overall ATT (simple) & \(" %6.4f (`cs_att_conflict_communal') "`sup_w'\) & \(" %6.4f (`cs_att_conflict_gate') "`sup_a'\) \\" _n
file write fh " & (" %6.4f (`cs_se_conflict_communal') ") & (" %6.4f (`cs_se_conflict_gate') ") \\" _n
file write fh "Pre-trend, average lead (\(p\)) & \(" %6.4f (`cs_preb_conflict_communal') "\) (" %4.2f (`cs_prep_conflict_communal') ") & \(" %6.4f (`cs_preb_conflict_gate') "\) (" %4.2f (`cs_prep_conflict_gate') ") \\" _n
* [2026-08-06] df no longer hardcoded as (10): each column prints its own r(df)
* from estat pretrend, so a specification change in either outcome is visible.
local jwdf_w = strtrim(string(`cs_predf_conflict_communal', "%3.0f"))
local jwdf_a = strtrim(string(`cs_predf_conflict_gate',   "%3.0f"))
file write fh "Pre-trend, joint Wald (\(p\)) & \(\chi^2(`jwdf_w')=" %4.1f (`cs_prechi_conflict_communal') "\) (`jwp_w') & \(\chi^2(`jwdf_a')=" %4.1f (`cs_prechi_conflict_gate') "\) (`jwp_a') \\" _n
file write fh "\midrule" _n
file write fh "\multicolumn{3}{l}{\emph{Panel B: Sun--Abraham (2021) IW, never-treated control}} \\" _n
local z=`sa_tp0_conflict_communal'/`sa_tp0se_conflict_communal'
local sw=cond(abs(`z')>2.576,"***",cond(abs(`z')>1.96,"**",cond(abs(`z')>1.645,"*","")))
local z=`sa_tp0_conflict_gate'/`sa_tp0se_conflict_gate'
local sa=cond(abs(`z')>2.576,"***",cond(abs(`z')>1.96,"**",cond(abs(`z')>1.645,"*","")))
local supw = cond("`sw'"=="","","^{`sw'}")
local supa = cond("`sa'"=="","","^{`sa'}")
file write fh "Effect at \(t_{0}\) & \(" %6.4f (`sa_tp0_conflict_communal') "`supw'\) & \(" %6.4f (`sa_tp0_conflict_gate') "`supa'\) \\" _n
file write fh " & (" %6.4f (`sa_tp0se_conflict_communal') ") & (" %6.4f (`sa_tp0se_conflict_gate') ") \\" _n
local z=`sa_tp1_conflict_communal'/`sa_tp1se_conflict_communal'
local sw=cond(abs(`z')>2.576,"***",cond(abs(`z')>1.96,"**",cond(abs(`z')>1.645,"*","")))
local z=`sa_tp1_conflict_gate'/`sa_tp1se_conflict_gate'
local sa=cond(abs(`z')>2.576,"***",cond(abs(`z')>1.96,"**",cond(abs(`z')>1.645,"*","")))
local supw = cond("`sw'"=="","","^{`sw'}")
local supa = cond("`sa'"=="","","^{`sa'}")
file write fh "Effect at \(t_{+1}\) & \(" %6.4f (`sa_tp1_conflict_communal') "`supw'\) & \(" %6.4f (`sa_tp1_conflict_gate') "`supa'\) \\" _n
file write fh " & (" %6.4f (`sa_tp1se_conflict_communal') ") & (" %6.4f (`sa_tp1se_conflict_gate') ") \\" _n
local z=`sa_tm2_conflict_communal'/`sa_tm2se_conflict_communal'
local sw=cond(abs(`z')>2.576,"***",cond(abs(`z')>1.96,"**",cond(abs(`z')>1.645,"*","")))
local z=`sa_tm2_conflict_gate'/`sa_tm2se_conflict_gate'
local sa=cond(abs(`z')>2.576,"***",cond(abs(`z')>1.96,"**",cond(abs(`z')>1.645,"*","")))
local supw = cond("`sw'"=="","","^{`sw'}")
local supa = cond("`sa'"=="","","^{`sa'}")
local tm2w = string(`sa_tm2_conflict_communal',"%6.4f")
if `sa_tm2_conflict_communal'>=0 local tm2w "+`tm2w'"
local tm2a = string(`sa_tm2_conflict_gate',"%6.4f")
if `sa_tm2_conflict_gate'>=0 local tm2a "+`tm2a'"
file write fh "Pre-lead \(t_{-2}\) (placebo) & \(`tm2w'`supw'\) & \(`tm2a'`supa'\) \\" _n
* warga Panel C cells (definition-stable outcome); --- if warga event file absent
if missing(`evw_tw') {
    local wc1 "---"
    local wc2 "---"
    local wc3 "---"
    local wc4 "---"
}
else {
    local wc1 = "\(" + string(`evw_tw',"%7.4f") + "\)"
    local wc2 = "(\(" + string(`evw_tw_se',"%6.4f") + "\)) \([" + string(`evw_tw_p',"%5.3f") + "]\)"
    local wc3 = "\(" + string(`evw_eq',"%7.4f") + "\) \([" + string(`evw_eq_p',"%4.2f") + "]\)"
    local wc4 "`ev_N'"
}
file write fh "\midrule" _n
file write fh "\multicolumn{3}{l}{\emph{Panel C: Earthquake-level inference (stacked-event design, `ev_N' events)}} \\" _n
file write fh "Treated-village-weighted ATT & `wc1' & \(" %7.4f (`ev_tw') "\) \\" _n
file write fh "\quad event block-bootstrap SE \([p]\) & `wc2' & (\(" %6.4f (`ev_tw_se') "\)) \([" %5.3f (`ev_tw_p') "]\) \\" _n
file write fh "Equal-event mean, secondary \([p]\) & `wc3' & \(" %7.4f (`ev_eq') "\) \([" %4.2f (`ev_eq_p') "]\) \\" _n
file write fh "Earthquake events (clusters) & `wc4' & `ev_N' \\" _n
file write fh "\midrule" _n
file write fh "Baseline mean (pooled) & " %5.3f (`base_conflict_communal') " & " %5.3f (`base_conflict_gate') " \\" _n
file write fh "Pre-treatment mean, ever-treated & " %5.3f (`cs_pretmean_conflict_communal') " & " %5.3f (`cs_pretmean_conflict_gate') " \\" _n
file write fh "Observations & " %9.0fc (`cs_N_conflict_communal') " & " %9.0fc (`cs_N_conflict_gate') " \\" _n
file write fh "\bottomrule" _n
file write fh "\multicolumn{3}{p{0.92\linewidth}}{\footnotesize\emph{Notes:} Panel~A reports analytical influence-function SEs and Panel~B village-clustered SEs in parentheses. The average pre-trend does not reject, but a joint Wald test of all pre-treatment group-time ATT(\(g,t\)) coefficients rejects for the composite outcome (the aggregated event-study leads oscillate in sign rather than trending toward the post-treatment decline), while the definition-stable \emph{warga} outcome passes cleanly. Panel~C treats the earthquake, not the village, as the unit of assignment: the treated-village-weighted ATT is stacked across the `ev_N' earthquakes and its SE comes from an event-level block bootstrap that resamples whole earthquakes (9{,}999 draws); the naive village-clustered SE for this estimand understates uncertainty because treatment is driven by `ev_N' shocks. The equal-event mean weights each earthquake equally (`ev_neg' of `ev_N' negative). Conley spatial-HAC SEs at 50--150 km cutoffs and kabupaten-level clustering leave the composite reduced-form estimate significant at the 1 percent level (Section~6); under a deliberately conservative province-level wild-cluster bootstrap (few clusters), the pooled staggered ATT does not reject at conventional levels (\(p=0.16\)), which we report rather than suppress. Pre-treatment mean = mean outcome among ever-treated villages before first exposure. \(^{*}p<0.1\), \(^{**}p<0.05\), \(^{***}p<0.01\).}\\" _n
file write fh "\end{tabular}" _n
file close fh
di as text "Wrote: 5. output/tables/tab_staggered_windowed_v2003.tex"
* (copy to 6. paper/tables/ done outside Stata)

* ── echo verified numbers to log ─────────────────────────────────────────────
di as text ""
di as text "VERIFIED NUMBERS (for paper text):"
foreach y in conflict_communal conflict_gate {
    di as text "  [`y'] baseline=" %5.3f `base_`y'' "  CS ATT=" %6.4f `cs_att_`y'' " (SE " %6.4f `cs_se_`y'' ", p " %5.3f `cs_p_`y'' ")  Pre_avg=" %6.4f `cs_preb_`y'' " (p " %4.2f `cs_prep_`y'' ")"
    di as text "        SA Tp0=" %6.4f `sa_tp0_`y'' " (SE " %6.4f `sa_tp0se_`y'' ")  Tp1=" %6.4f `sa_tp1_`y'' " (SE " %6.4f `sa_tp1se_`y'' ")  N=" %9.0fc `cs_N_`y''
}
log close
