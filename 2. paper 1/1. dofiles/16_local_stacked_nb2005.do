********************************************************************************
* 16_local_stacked_nb2005.do
* LOCAL-comparison stacked event design (referee P1/P2). For each earthquake,
* treated villages (MMI>=VI) are compared to villages that felt the SAME shock at
* sub-damaging intensity (MMI in [4,6)), in event-relative time, with event x
* village and event x wave fixed effects. Inference at the earthquake-event level
* (and village). Estimated on BOTH the composite outcome and the
* definition-consistent warga outcome (P2). Event-specific effects reported.
* Input:  4. cleandata/podes_mmi_p2005_b2005.dta, 3. temp/local_control_stacks.csv
* Output: 2. log/16_local_stacked_nb2005.log, 3. temp/local_event_specific.dta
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
log using "2. log/16_local_stacked_nb2005.log", replace text

di as text "==== Local-comparison stacked design — $S_DATE $S_TIME ===="

* stack membership: event x village (treated=MMI>=VI, control=felt MMI[4,6))
import delimited "3. temp/local_control_stacks.csv", clear stringcols(1 3)
replace id_parent_2003 = string(real(id_parent_2003), "%010.0f") if !mi(real(id_parent_2003))
keep event_id e_onset id_parent_2003 treated
tempfile mem
save `mem'

* outcomes panel (in-sample), keyed id_parent_2003 (= id_parent_2005 legacy)
use "4. cleandata/podes_mmi_p2005_b2005.dta", clear
keep if in_sample == 1
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024
rename id_parent_2005 id_parent_2003
keep id_parent_2003 village_code wave_num conflict_any conflict_warga
tempfile panel
save `panel'

* join membership to panel waves, keep event-relative window [-2,+2]
use `mem', clear
joinby id_parent_2003 using `panel'
gen rel = wave_num - e_onset
keep if inrange(rel, -2, 2)
gen byte post = (wave_num >= e_onset)
gen byte D = treated * post
egen stack_id = group(event_id)
egen sv = group(stack_id village_code)
egen sw = group(stack_id wave_num)
* kabupaten cluster
gen str4 kabu = substr(id_parent_2003, 1, 4)
egen kab_id = group(kabu)

di as text ""
di as text "==== stacked local dataset ===="
di as text "  obs=" _N
local n_stacked_obs = _N
quietly levelsof stack_id, local(sids)
local n_events : word count `sids'
di as text "  events(stacks) = " `n_events'
count if treated == 1 & post == 0
local n_treat_pre = r(N)
di as text "  treated pre-cells = " r(N)
count if treated == 0 & post == 0
local n_control_pre = r(N)
di as text "  local-control pre-cells = " r(N)
summ conflict_any conflict_warga if treated == 1 & post == 0

foreach y in conflict_any conflict_warga {
    di as text ""
    di as text "==== OUTCOME: `y' ===="
    reghdfe `y' D, absorb(sv sw) vce(cluster village_code)
    local b_vclust_`y'  = _b[D]
    local se_vclust_`y' = _se[D]
    local p_vclust_`y'  = 2*ttail(e(df_r),abs(_b[D]/_se[D]))
    local N_`y' = e(N)
    di as text "  RESULT `y'_vclust: D=" %8.4f _b[D] " (SE " %6.4f _se[D] ") p=" %6.4f 2*ttail(e(df_r),abs(_b[D]/_se[D])) " N=" e(N)
    reghdfe `y' D, absorb(sv sw) vce(cluster stack_id)
    local b_eclust_`y'  = _b[D]
    local se_eclust_`y' = _se[D]
    local p_eclust_`y'  = 2*ttail(e(df_r),abs(_b[D]/_se[D]))
    di as text "  RESULT `y'_eclust: D=" %8.4f _b[D] " (SE " %6.4f _se[D] ") nclust=" e(N_clust)
    reghdfe `y' D, absorb(sv sw) vce(cluster kab_id)
    local b_kclust_`y'  = _b[D]
    local se_kclust_`y' = _se[D]
    local p_kclust_`y'  = 2*ttail(e(df_r),abs(_b[D]/_se[D]))
    di as text "  RESULT `y'_kclust: D=" %8.4f _b[D] " (SE " %6.4f _se[D] ") p=" %6.4f `p_kclust_`y''

    * --- pre-trend diagnostics ---
    * event study: leads/lags relative to rel==-1 (last pre-wave) as base
    capture drop rt_*
    gen rt_m2 = treated*(rel==-2)
    gen rt_p0 = treated*(rel==0)
    gen rt_p1 = treated*(rel==1)
    gen rt_p2 = treated*(rel==2)
    reghdfe `y' rt_m2 rt_p0 rt_p1 rt_p2, absorb(sv sw) vce(cluster village_code)
    local b_lead_`y' = _b[rt_m2]
    local p_lead_`y' = 2*ttail(e(df_r),abs(_b[rt_m2]/_se[rt_m2]))
    di as text "  RESULT `y'_eventstudy (base rel=-1): m2=" %8.4f _b[rt_m2] " (p=" %5.3f 2*ttail(e(df_r),abs(_b[rt_m2]/_se[rt_m2])) ")" ///
        "  p0=" %8.4f _b[rt_p0] "  p1=" %8.4f _b[rt_p1] "  p2=" %8.4f _b[rt_p2]
    * robustness: DiD using ONLY rel-1 as the pre-baseline (drop rel==-2)
    reghdfe `y' D if rel != -2, absorb(sv sw) vce(cluster village_code)
    local b_lastpre_`y' = _b[D]
    local p_lastpre_`y' = 2*ttail(e(df_r),abs(_b[D]/_se[D]))
    di as text "  RESULT `y'_lastpre: D=" %8.4f _b[D] " (SE " %6.4f _se[D] ") p=" %6.4f 2*ttail(e(df_r),abs(_b[D]/_se[D]))
    * pre-window placebo: within pre-period, rel==-1 vs rel==-2
    gen byte Dpre = treated*(rel==-1)
    reghdfe `y' Dpre if rel < 0, absorb(sv sw) vce(cluster village_code)
    local p_placebo_`y' = 2*ttail(e(df_r),abs(_b[Dpre]/_se[Dpre]))
    di as text "  RESULT `y'_placebo (pre rel-1 vs -2): b=" %8.4f _b[Dpre] " p=" %6.4f 2*ttail(e(df_r),abs(_b[Dpre]/_se[Dpre]))
    drop rt_* Dpre
}

* ── Crossover-control exclusion (added 2026-07-19) ────────────────────────────
* The table note for tab_local_stacked claims that excluding felt-controls which
* themselves cross MMI>=VI during the [-2,+2] window moves the estimate only
* immaterially. That number was published without any code producing it. This
* block computes it. A control is a "crossover" if its own window-aligned first
* exposure wave (g_wave, from firstexp_windowed) falls inside this stack's window.
di as text ""
di as text "==== CROSSOVER-CONTROL EXCLUSION ===="
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen byte crossover = (treated == 0) & g_wave >= 2 & inrange(g_wave - e_onset, -2, 2)
quietly count if crossover == 1 & post == 0
di as text "  crossover control pre-cells = " r(N)
quietly levelsof village_code if crossover == 1, local(xv)
foreach y in conflict_any conflict_warga {
    reghdfe `y' D if crossover == 0, absorb(sv sw) vce(cluster village_code)
    local b_nocross_`y' = _b[D]
    di as text "  RESULT `y'_nocrossover: D=" %8.4f _b[D] " (SE " %6.4f _se[D] ") p=" %6.4f 2*ttail(e(df_r),abs(_b[D]/_se[D])) " N=" e(N)
}
drop crossover g_wave

* event-specific (composite): one local DiD per event + t-test on the mean
di as text ""
di as text "==== EVENT-SPECIFIC local DiDs (composite) ===="
tempname EB
postfile `EB' double b_event double se_event double n_treat using "3. temp/local_event_specific.dta", replace
levelsof stack_id, local(slist)
foreach s of local slist {
    quietly count if stack_id == `s' & treated == 1 & post == 0
    local nt = r(N)
    capture reghdfe conflict_any D if stack_id == `s', absorb(village_code wave_num) vce(cluster village_code)
    if !_rc post `EB' (_b[D]) (_se[D]) (`nt')
}
postclose `EB'
preserve
    use "3. temp/local_event_specific.dta", clear
    qui summ b_event
    local nn = r(N)
    local mean = r(mean)
    local se = r(sd)/sqrt(`nn')
    local t = `mean'/`se'
    count if b_event < 0
    local neg = r(N)
    di as text "  RESULT local_event_specific: n=" `nn' "  mean=" %8.4f `mean' ///
        "  SE(mean)=" %7.4f `se' "  t=" %6.2f `t' "  p=" %6.4f 2*ttail(`nn'-1, abs(`t')) ///
        "  negative=" `neg' "/" `nn'
restore

* ── LaTeX table export ────────────────────────────────────────────────────────
* Mixed numeric + narrative-diagnostic layout (2 outcome rows x 3 clustering
* columns, plus a text-only pre-trend-diagnostics panel and a long interpretive
* note citing several of the scalars above): no single esttab call can produce
* this, so it is built directly with file write, following the same pattern as
* 11_export_staggered_windowed_nb2005.do.
foreach y in conflict_any conflict_warga {
    local star_v_`y' = cond(`p_vclust_`y''<0.01,"***",cond(`p_vclust_`y''<0.05,"**",cond(`p_vclust_`y''<0.1,"*","")))
    local star_e_`y' = cond(`p_eclust_`y''<0.01,"***",cond(`p_eclust_`y''<0.05,"**",cond(`p_eclust_`y''<0.1,"*","")))
    local star_k_`y' = cond(`p_kclust_`y''<0.01,"***",cond(`p_kclust_`y''<0.05,"**",cond(`p_kclust_`y''<0.1,"*","")))
    local star_lastpre_`y' = cond(`p_lastpre_`y''<0.01,"***",cond(`p_lastpre_`y''<0.05,"**",cond(`p_lastpre_`y''<0.1,"*","")))
}
local sigword_v  = cond("`star_v_conflict_any'"=="***","1 percent",cond("`star_v_conflict_any'"=="**","5 percent",cond("`star_v_conflict_any'"=="*","10 percent","no")))
local sigword_k  = cond("`star_k_conflict_any'"=="***","1 percent",cond("`star_k_conflict_any'"=="**","5 percent",cond("`star_k_conflict_any'"=="*","10 percent","no")))
local sigword_e  = cond("`star_e_conflict_any'"=="***","1 percent",cond("`star_e_conflict_any'"=="**","5 percent",cond("`star_e_conflict_any'"=="*","10 percent","no")))

capture file close fh
file open fh using "5. output/tables/tab_local_stacked_nb2005.tex", write replace
file write fh "% Auto-generated by 16_local_stacked_nb2005.do." _n
file write fh "% LOCAL-comparison stacked design: treated (MMI>=VI) vs villages that felt the" _n
file write fh "% SAME earthquake at MMI in [4,6), event x village + event x wave FE, `n_events' events." _n
file write fh "% N=`n_stacked_obs' stacked village-waves; treated pre-cells `n_treat_pre', felt-control `n_control_pre'." _n
file write fh "\def\sym#1{\ifmmode^{#1}\else\(^{#1}\)\fi}" _n
file write fh "\begin{tabular}{lccc}" _n
file write fh "\toprule" _n
file write fh " & Village & Earthquake-event & Kabupaten \\" _n
file write fh "Outcome & cluster & cluster (`n_events') & cluster \\" _n
file write fh "\midrule" _n
file write fh "Composite (any communal) & \(" %7.4f (`b_vclust_conflict_any') "\)\sym{`star_v_conflict_any'} & \(" %7.4f (`b_eclust_conflict_any') "\)\sym{`star_e_conflict_any'} & \(" %7.4f (`b_kclust_conflict_any') "\)\sym{`star_k_conflict_any'} \\" _n
file write fh "                         & (\(" %6.4f (`se_vclust_conflict_any') "\)) & (\(" %6.4f (`se_eclust_conflict_any') "\)) & (\(" %6.4f (`se_kclust_conflict_any') "\)) \\" _n
file write fh "\emph{Warga} (definition-consistent) & \(" %7.4f (`b_vclust_conflict_warga') "\)\sym{`star_v_conflict_warga'} & \(" %7.4f (`b_eclust_conflict_warga') "\)\sym{`star_e_conflict_warga'} & \(" %7.4f (`b_kclust_conflict_warga') "\)\sym{`star_k_conflict_warga'} \\" _n
file write fh "                         & (\(" %6.4f (`se_vclust_conflict_warga') "\)) & (\(" %6.4f (`se_eclust_conflict_warga') "\)) & (\(" %6.4f (`se_kclust_conflict_warga') "\)) \\" _n
file write fh "\addlinespace" _n
file write fh "\multicolumn{4}{l}{\textit{Pre-trend diagnostics (village-clustered)}} \\" _n
local lead_a = cond(`b_lead_conflict_any'>=0,"+","") + string(`b_lead_conflict_any',"%5.3f")
local lead_w = cond(`b_lead_conflict_warga'>=0,"+","") + string(`b_lead_conflict_warga',"%5.3f")
file write fh "Pre-lead (\(t_{-2}\), base \(t_{-1}\)) & \multicolumn{3}{c}{composite \(`lead_a'\) (\(p=" %4.2f (`p_lead_conflict_any') "\)); \emph{warga} \(`lead_w'\) (\(p=" %4.2f (`p_lead_conflict_warga') "\))} \\" _n
file write fh "Last-pre-wave baseline only & \multicolumn{3}{c}{composite \(" %7.4f (`b_lastpre_conflict_any') "\)\sym{`star_lastpre_conflict_any'} (\(p=" %4.2f (`p_lastpre_conflict_any') "\)); \emph{warga} \(" %7.4f (`b_lastpre_conflict_warga') "\) (\(p=" %4.2f (`p_lastpre_conflict_warga') "\))} \\" _n
file write fh "Pre-window placebo (\(t_{-1}\) vs \(t_{-2}\)) & \multicolumn{3}{c}{composite \(p=" %4.2f (`p_placebo_conflict_any') "\); \emph{warga} \(p=" %4.2f (`p_placebo_conflict_warga') "\)} \\" _n
file write fh "\bottomrule" _n
file write fh "\multicolumn{4}{p{0.92\textwidth}}{\footnotesize\textit{Notes:} Each of `n_events'" _n
file write fh " earthquakes forms a stack in which treated villages (mean MMI\(\geq\)VI) are" _n
file write fh " compared to villages that felt the \emph{same} earthquake at sub-damaging" _n
file write fh " intensity (mean MMI in \([4,6)\)) and are not themselves MMI\(\geq\)VI-treated as of" _n
file write fh " that event (a small share cross the threshold in a later wave of the window;" _n
file write fh " excluding them moves the estimate to \(" %7.4f (`b_nocross_conflict_any') "\), immaterially), in event-relative" _n
file write fh " time (a \([-2,+2]\)-wave window), with" _n
file write fh " event\(\times\)village and event\(\times\)wave fixed effects. This holds the" _n
file write fh " earthquake and the survey wave fixed, but not region, soil, or topography, since" _n
file write fh " treated and felt-control villages differ; it identifies the incremental effect of" _n
file write fh " shaking crossing the damage threshold within a common earthquake. \(N = " %9.0fc (`n_stacked_obs') "\) stacked village-waves (" %9.0fc (`n_treat_pre') " treated and" _n
file write fh " " %9.0fc (`n_control_pre') " felt-control pre-treatment cells). The same coefficient is shown under three" _n
* Frasa disusun dari cond() lengkap, bukan menyisipkan satu kata ke dalam kalimat.
* Versi lama menulis "and `sigword_e' under the most demanding ..." yang menjadi
* "and no under the most demanding ..." begitu koefisiennya tidak signifikan.
local phrase_k = cond("`sigword_k'"=="no","is not significant under kabupaten clustering","at the `sigword_k' level under kabupaten clustering")
local join_k   = cond("`sigword_k'"=="no",", but it","and")
local phrase_e = cond("`sigword_e'"=="no","but is not significant under the most demanding `n_events'-cluster earthquake-level inference","and at the `sigword_e' level under the most demanding `n_events'-cluster earthquake-level inference")
file write fh " clustering choices. The composite effect is significant at the `sigword_v' level" _n
file write fh " under village clustering `join_k' `phrase_k'," _n
file write fh " `phrase_e', and it survives" _n
* [2026-09-13] Dua angka di baris ini dulu dipatok keras pada "+0.015 (p=0.03)"
* dan "p=0.06", padahal keduanya sudah dihitung di atas sebagai `lead_a',
* `p_lead_conflict_any' dan `p_placebo_conflict_any'. Baris diagnostik di BADAN
* tabel memakai nilai hidup, sehingga tabel yang sama mencetak "+0.014 (p=0.06)"
* di badan dan "+0.015 (p=0.03)" di catatan. Sekarang keduanya dari sumber yang sama.
file write fh " the pre-trend diagnostics only in part: the composite pre-lead is \(`lead_a'\)" _n
file write fh " (\(p=" %4.2f (`p_lead_conflict_any') "\)) and the pre-window placebo \(p=" %4.2f (`p_placebo_conflict_any') "\), neither of which is a clean pass," _n
file write fh " alongside a last-pre-wave-only baseline" _n
file write fh " that leaves it at \(" %7.4f (`b_lastpre_conflict_any') "\)" _n
file write fh " (\(p = " %4.2f (`p_lastpre_conflict_any') "\)). The definition-consistent \emph{warga} estimate is negative and" _n
file write fh " significant under village clustering, but we do \emph{not} read it as overturning" _n
file write fh " its pooled CS(2021) null: it is imprecise under event-level inference and falls to" _n
file write fh " \(" %7.4f (`b_lastpre_conflict_warga') "\) (\(p = " %4.2f (`p_lastpre_conflict_warga') "\)) once only the last pre-wave anchors the baseline, so its" _n
file write fh " village-clustered significance is sensitive to the pre-period. Across the `n_events'" _n
file write fh " event-specific local estimates, `neg' are negative (mean \(" %6.3f (`mean') "\)), though the" _n
file write fh " equal-weight average remains imprecise. \sym{*} \(p<0.1\), \sym{**} \(p<0.05\)," _n
file write fh " \sym{***} \(p<0.01\).} \\" _n
file write fh "\end{tabular}" _n
file close fh

capture confirm file "5. output/tables/tab_local_stacked_nb2005.tex"
if _rc {
    di as error _newline "  GAGAL: tab_local_stacked_nb2005.tex tidak terbentuk"
}
else {
    di _newline "  tabel terkonfirmasi: 5. output/tables/tab_local_stacked_nb2005.tex"
}

* ================================================================
* Contribution to tab_event_inference_nb2005.tex, Panel B rows 6-8 (added
* 2026-07-28). Uses the composite (conflict_any) vclust/eclust locals and
* the local_event_specific equal-event-mean stats already computed above.
* Assembled by 20_event_bootstrap_nb2005.do (master step B2b.5); see that
* file's tail for the esttab/file-write export code.
* ================================================================
preserve
    clear
    set obs 3
    gen byte roworder = .
    gen str48 rowlabel = ""
    gen double estimate = .
    gen double se = .
    gen double cilo = .
    gen double cihi = .
    gen double p = .
    gen double events = .

    replace roworder = 6 in 1
    replace rowlabel  = "Unmatched pooled (village clustered)" in 1
    replace estimate  = `b_vclust_conflict_any' in 1
    replace se        = `se_vclust_conflict_any' in 1
    replace p         = `p_vclust_conflict_any' in 1
    replace events    = `n_events' in 1

    replace roworder = 7 in 2
    replace rowlabel  = "same, earthquake clustered" in 2
    replace estimate  = `b_eclust_conflict_any' in 2
    replace se        = `se_eclust_conflict_any' in 2
    replace p         = `p_eclust_conflict_any' in 2
    replace events    = `n_events' in 2

    replace roworder = 8 in 3
    replace rowlabel  = "Unmatched equal-event mean" in 3
    replace estimate  = `mean' in 3
    replace se        = `se' in 3
    replace p         = 2*ttail(`nn'-1, abs(`mean'/`se')) in 3
    replace events    = `nn' in 3

    save "3. temp/tab_evinf_panelB_local.dta", replace
    di as text "  Saved: 3. temp/tab_evinf_panelB_local.dta (3 rows)"
restore

di as text "16_local_stacked_nb2005.do DONE $S_DATE $S_TIME"
log close
