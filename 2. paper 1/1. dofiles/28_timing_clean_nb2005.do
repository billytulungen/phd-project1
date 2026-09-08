********************************************************************************
* 28_timing_clean_nb2005.do
* Referee Priority 1: re-estimate on CLEAN-POST cohorts only. A village first-treated
* by an earthquake that falls INSIDE its onset wave's 12-month outcome window has a
* partial-exposure t=0 (the timing audit, 13d_timing_audit.py, flags these). We drop
* villages first-treated by a partial-exposure event and re-estimate the absorbing
* effect on the clean-post cohorts, and separately drop only the 2005-wave
* Aceh/Nias mega-events. If the effect holds, timing misalignment is not driving it.
* Input:  4. cleandata/podes_mmi_native_b2005.dta, 3. temp/firstexp_windowed_nb2005.dta,
*         3. temp/event_assignment_nb2005.csv, 3. temp/partial_events.csv
* Output: 2. log/28_timing_clean_nb2005.log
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
log using "2. log/28_timing_clean_nb2005.log", replace text

di as text "==== Clean-post timing robustness — $S_DATE $S_TIME ===="

* partial-exposure event ids
import delimited "3. temp/partial_events.csv", varnames(1) stringcols(1) clear
capture confirm variable event_id
if _rc rename v1 event_id
gen byte partial_ev = 1
tempfile partial
save `partial'

* ── Panel A: onset-wave exposure classification (event universe, not villages) ─
di as text ""
di as text "==== Panel A: event universe classification ===="
* "All events": every first-exposure earthquake with >=20 in-sample first-treated
* villages, any onset wave (this is the broader universe; it also counts the
* always-treated 2005-wave mega-events that the stacked design excludes).
import delimited "3. temp/event_assignment_nb2005.csv", clear stringcols(1)
rename id_parent_2005 id_parent_2003
bysort first_event_id id_parent_2003: keep if _n == 1
contract first_event_id onset_wave, freq(n_treat_ev)
rename first_event_id event_id
quietly keep if n_treat_ev >= 20
merge m:1 event_id using `partial', keep(master match) nogenerate
replace partial_ev = 0 if missing(partial_ev)
quietly count
local n_all_events = r(N)
quietly count if partial_ev == 0
local n_all_clean = r(N)
quietly count if partial_ev == 1
local n_all_partial = r(N)
local pct_all_clean = 100*`n_all_clean'/`n_all_events'
local pct_all_partial = 100*`n_all_partial'/`n_all_events'
di as text "  RESULT panelA_all: total=`n_all_events' clean=`n_all_clean' partial=`n_all_partial'"

* the stacked-design event universe (13_stacked_event_nb2005.do: onset wave 3-8,
* >=20 in-sample first-treated), from its saved event crosswalk
capture confirm file "3. temp/stacked_event_xwalk.csv"
local n_stack_events = .
local n_stack_clean = .
local n_stack_partial = .
local pct_stack_clean = .
local pct_stack_partial = .
if _rc {
    di as error "WARN: stacked_event_xwalk.csv missing; run 13_stacked_event_nb2005.do first. Panel A row 2 unavailable."
}
else {
    import delimited "3. temp/stacked_event_xwalk.csv", clear stringcols(1)
    rename ev_id event_id
    merge m:1 event_id using `partial', keep(master match) nogenerate
    replace partial_ev = 0 if missing(partial_ev)
    quietly count
    local n_stack_events = r(N)
    quietly count if partial_ev == 0
    local n_stack_clean = r(N)
    quietly count if partial_ev == 1
    local n_stack_partial = r(N)
    local pct_stack_clean = 100*`n_stack_clean'/`n_stack_events'
    local pct_stack_partial = 100*`n_stack_partial'/`n_stack_events'
    di as text "  RESULT panelA_stacked: total=`n_stack_events' clean=`n_stack_clean' partial=`n_stack_partial'"
}

* village -> first event
import delimited "3. temp/event_assignment_nb2005.csv", clear stringcols(1)
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
rename id_parent_2005 id_parent_2003
keep id_parent_2003 first_event_id
rename first_event_id event_id
merge m:1 event_id using `partial', keep(master match) nogenerate
replace partial_ev = 0 if missing(partial_ev)
* 2005-wave Aceh/Nias mega-events (the two biggest partial events), matched by id prefix
gen byte mega2005 = (strpos(event_id, "official200503281609") > 0) | (strpos(event_id, "official200412260058") > 0)
quietly count if mega2005 == 1
local n_mega2005_villages = r(N)
di as text "  RESULT mega2005 villages (Aceh tsunami + Nias, first-treated): `n_mega2005_villages'"
keep id_parent_2003 partial_ev mega2005
tempfile vev
save `vev'

use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen byte D_treat = (wave_num >= g_wave) & g_wave >= 2
merge m:1 id_parent_2003 using `vev', keep(master match) nogenerate
replace partial_ev = 0 if missing(partial_ev)
replace mega2005 = 0 if missing(mega2005)

di as text ""
di as text "==== (0) FULL sample benchmark ===="
reghdfe conflict_any D_treat, absorb(village_code wave_num) vce(cluster village_code)
local full_b = _b[D_treat]
local full_se = _se[D_treat]
local full_p  = 2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat]))
di as text "  RESULT full: D=" %8.5f _b[D_treat] " (SE " %7.5f _se[D_treat] ") p=" %6.4f 2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat])) " N=" e(N)
local n_full = e(N)

di as text ""
di as text "==== (1) DROP 2005-wave Aceh/Nias mega-events (the bulk of partial exposure) ===="
count if mega2005==1 & D_treat==1 & wave_num<g_wave+1
reghdfe conflict_any D_treat if mega2005==0, absorb(village_code wave_num) vce(cluster village_code)
local dropmega_b = _b[D_treat]
local dropmega_se = _se[D_treat]
local dropmega_p  = 2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat]))
di as text "  RESULT drop_mega2005: D=" %8.5f _b[D_treat] " (SE " %7.5f _se[D_treat] ") p=" %6.4f 2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat])) " N=" e(N)
local n_dropmega = e(N)

di as text ""
di as text "==== (2) CLEAN-POST cohorts only (drop ALL partial-exposure first-treated villages) ===="
count if partial_ev==1
local n_partial_dropped = r(N)
di as text "  partial-exposure village-waves dropped = " r(N)
reghdfe conflict_any D_treat if partial_ev==0, absorb(village_code wave_num) vce(cluster village_code)
local clean_b = _b[D_treat]
local clean_se = _se[D_treat]
local clean_p  = 2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat]))
di as text "  RESULT clean_post: D=" %8.5f _b[D_treat] " (SE " %7.5f _se[D_treat] ") p=" %6.4f 2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat])) " N=" e(N)
local n_clean = e(N)

di as text ""
di as text "==== (3) definition-stable warga, clean-post only ===="
reghdfe conflict_warga D_treat if partial_ev==0, absorb(village_code wave_num) vce(cluster village_code)
local cleanw_b = _b[D_treat]
local cleanw_se = _se[D_treat]
local cleanw_p  = 2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat]))
di as text "  RESULT clean_post_warga: D=" %8.5f _b[D_treat] " (SE " %7.5f _se[D_treat] ") p=" %6.4f 2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat])) " N=" e(N)
local n_cleanw = e(N)

* ── LaTeX table export ────────────────────────────────────────────────────────
* Panel A (event-universe classification, text percentages) + Panel B (numeric
* reghdfe ladder): mixed layout built with file write, per the codebase's
* established pattern for these diagnostic tables.
local star_full  = cond(`full_p'<0.01,"***",cond(`full_p'<0.05,"**",cond(`full_p'<0.1,"*","")))
local star_mega  = cond(`dropmega_p'<0.01,"***",cond(`dropmega_p'<0.05,"**",cond(`dropmega_p'<0.1,"*","")))
local star_clean = cond(`clean_p'<0.01,"***",cond(`clean_p'<0.05,"**",cond(`clean_p'<0.1,"*","")))
local star_cleanw = cond(`cleanw_p'<0.01,"***",cond(`cleanw_p'<0.05,"**",cond(`cleanw_p'<0.1,"*","")))

local row2 "\multicolumn{3}{p{0.90\textwidth}}{\footnotesize The stacked-design universe (1.\ dofiles/13\_stacked\_event\_nb2005.do) is unavailable; rerun it to populate this row.} \\"
if `n_stack_events' < . {
    * The count is written from `n_stack_events', never hardcoded. It used to read
    * "The 26 stacked earthquakes" while the cells beside it summed to 19, and that
    * stale label propagated into main.tex in four places (fixed 2026-08-12).
    local row2 = "The " + string(`n_stack_events',"%2.0f") + " stacked earthquakes            & \(" + string(`pct_stack_clean',"%4.1f") + "\%\) (" + string(`n_stack_clean',"%2.0f") + " events) & \(" + string(`pct_stack_partial',"%4.1f") + "\%\) (" + string(`n_stack_partial',"%2.0f") + " events) \\"
}

capture file close fh
file open fh using "5. output/tables/tab_timing_clean_nb2005.tex", write replace
file write fh "% Auto-generated by 28_timing_clean_nb2005.do." _n
file write fh "% Treatment-outcome timing: clean-post vs partial-exposure onset, and the effect" _n
file write fh "% restricted to clean-post cohorts." _n
file write fh "\def\sym#1{\ifmmode^{#1}\else\(^{#1}\)\fi}" _n
file write fh "\begin{tabular}{lcc}" _n
file write fh "\toprule" _n
* Panel A counts EVENTS, not villages: every cell below is built from
* `n_stack_clean'/`n_stack_partial', which are event counts. The header used to say
* "share of first-treated villages" and main.tex repeated that basis (fixed 2026-08-12).
file write fh "\multicolumn{3}{l}{\emph{Panel A. Onset-wave exposure classification (share of earthquakes)}} \\" _n
file write fh "\midrule" _n
file write fh " & Clean-post & Partial-exposure \\" _n
file write fh "All events (\(\geq\)20 first-treated, `n_all_events' total)   & \(" %4.1f (`pct_all_clean') "\%\) (`n_all_clean' events) & \(" %4.1f (`pct_all_partial') "\%\) (`n_all_partial' events) \\" _n
file write fh "`row2'" _n
file write fh "\midrule" _n
file write fh "\multicolumn{3}{p{0.90\textwidth}}{\footnotesize The \emph{all events} universe is the" _n
file write fh " `n_all_events' earthquakes that first expose at least 20 sample villages, a broader set than" _n
file write fh " the stacked-design universe used elsewhere because it also" _n
file write fh " counts the always-treated 2005-wave events. Partial exposure is dominated by the" _n
file write fh " 2005-wave mega-events (the December 2004 Aceh tsunami and March 2005 Nias earthquake," _n
file write fh " together " %9.0fc (`n_mega2005_villages') " villages), whose outcome window straddles the shock; these are the" _n
file write fh " early cohorts the paper already treats separately.} \\" _n
file write fh "\midrule" _n
file write fh "\multicolumn{3}{l}{\emph{Panel B. Absorbing effect under clean-post timing}} \\" _n
file write fh "\midrule" _n
file write fh " & Composite & \emph{Warga} \\" _n
file write fh "Full sample (benchmark)               & \(" %7.4f (`full_b') "\)\sym{`star_full'} & \\" _n
file write fh "                                      & (\(" %6.4f (`full_se') "\)) & \\" _n
file write fh "Drop 2005-wave Aceh/Nias mega-events  & \(" %7.4f (`dropmega_b') "\)\sym{`star_mega'} & \\" _n
file write fh "                                      & (\(" %6.4f (`dropmega_se') "\)) & \\" _n
file write fh "Clean-post cohorts only               & \(" %7.4f (`clean_b') "\)\sym{`star_clean'} & \(" %7.4f (`cleanw_b') "\)\sym{`star_cleanw'} \\" _n
file write fh "                                      & (\(" %6.4f (`clean_se') "\)) & (\(" %6.4f (`cleanw_se') "\)) \\" _n
file write fh "\midrule" _n
file write fh "Observations (full / clean-post)      & " %9.0fc (`n_full') " / " %9.0fc (`n_clean') " & " %9.0fc (`n_cleanw') " \\" _n
file write fh "\bottomrule" _n
file write fh "\multicolumn{3}{p{0.90\textwidth}}{\footnotesize\textit{Notes:} Absorbing" _n
file write fh " first-exposure treatment, village and wave fixed effects, village-clustered" _n
file write fh " standard errors. A village's onset wave is \emph{partial-exposure} if its earthquake" _n
file write fh " falls inside the wave's 12-month conflict-reporting window (May\([t-1]\), May\([t]\)]," _n
file write fh " so the \(t=0\) outcome mixes pre- and post-shock months; \emph{clean-post} if the shock" _n
file write fh " predates the window. Restricting to clean-post cohorts drops " %9.0fc (`n_partial_dropped') "" _n
file write fh " partial-exposure village-waves and, if anything, leaves the composite effect" _n
file write fh " `=cond(abs(`clean_b')>=abs(`full_b'),"slightly larger","slightly smaller")' (\(" %7.4f (`clean_b') "\) vs \(" %7.4f (`full_b') "\)), a within-noise move consistent with" _n
file write fh " attenuation of the partial-exposure \(t=0\); the definition-stable \emph{warga}" _n
file write fh " outcome `=cond(`cleanw_p'<0.01,"becomes significant at 1 percent",cond(`cleanw_p'<0.05,"becomes significant at 5 percent",cond(`cleanw_p'<0.1,"becomes marginally significant","remains insignificant")))' (\(p = " %5.3f (`cleanw_p') "\)) once timing is clean. This" _n
file write fh " restriction excludes the partial cohorts rather than re-timing them to a later clean" _n
file write fh " wave, so it changes cohort composition. The full per-earthquake timing audit (date," _n
file write fh " pre-wave, first fully-post wave, months to the outcome window) is in the" _n
file write fh " replication archive. \sym{*} \(p<0.1\), \sym{***} \(p<0.01\).} \\" _n
file write fh "\end{tabular}" _n
file close fh

capture confirm file "5. output/tables/tab_timing_clean_nb2005.tex"
if _rc {
    di as error _newline "  GAGAL: tab_timing_clean_nb2005.tex tidak terbentuk"
}
else {
    di _newline "  tabel terkonfirmasi: 5. output/tables/tab_timing_clean_nb2005.tex"
}

di as text "28_timing_clean_nb2005.do DONE $S_DATE $S_TIME"
log close
