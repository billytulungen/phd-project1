********************************************************************************
* 08_snpk_analysis.do
* SNPK/NVMS companion analysis: kabupaten x year, 2005-2014, 18 coverage-
* constant provinces. Treatment = first exposure to MMI>=VI (absorbing),
* kabupaten-level (2003-vintage codes), from event dates. Outcomes: SNPK
* "Konflik Identitas" (communal analogue) and "Konflik Main Hakim Sendiri"
* (vigilante/mob justice) — independent newspaper-based source, tests both
* the direction of the main result AND the mechanism gradient (identitas down,
* main hakim sendiri up) at annual frequency with a multi-year pre-period.
*
* Padang (West Sumatra, 2009) is OUT of SNPK's pre-2012 coverage — this
* analysis cannot validate that specific episode; it validates OTHER
* earthquake-exposed kabupaten within the covered provinces and years.
*
* (Brace-free — stata-mcp mishandles foreach+nested-if.)
* Output: 2. log/08_snpk_analysis.log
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
log using "2. log/08_snpk_analysis.log", replace text

di as text "==== SNPK companion analysis: kabupaten x year, 2005-2014 ===="
di as text " Date: $S_DATE $S_TIME"

import delimited "3. temp/snpk_panel_kab_2005_2014.csv", clear
gen byte d_konflik = (n_konflik_total > 0)
label var d_konflik "Any social conflict (Bazzi-Gudgeon 2021 definition: jenis_kek==Konflik, excl. domestic violence/crime/law enforcement)"
di as text "  N (kabupaten x year): " _N
di as text "  N kabupaten: "
quietly levelsof kab2003, local(kl)
di as text "  " `: word count `kl''

* ── Treatment: absorbing first exposure, drop always-treated (g_year<2005) ──
gen byte g_valid = !missing(g_year) & g_year >= 2005 & g_year <= 2014
gen g_use = g_year if g_valid
replace g_use = 0 if !g_valid
count if !missing(g_year) & g_year < 2005
di as text "  Kabupaten dropped (always-treated, first exposure pre-2005): " r(N)/10
drop if !missing(g_year) & g_year < 2005

gen byte D_treat = (year >= g_use & g_use > 0)
count if g_use > 0 & year == 2005
local n_evertreated_kab = r(N)
di as text "  Ever-treated kabupaten (in-window first exposure): " r(N)
local n_kabyear_cells = _N

di as text ""
di as text "  D_treat distribution by year:"
tab year D_treat

* ── Baseline means ──────────────────────────────────────────────────────────
quietly summarize d_identitas
local base_identitas = r(mean)
di as text "  base d_identitas = " %6.4f r(mean)
quietly summarize d_mainhakim
local base_mainhakim = r(mean)
di as text "  base d_mainhakim = " %6.4f r(mean)
quietly summarize d_konflik
local base_konflik = r(mean)
di as text "  base d_konflik (Bazzi-Gudgeon def) = " %6.4f r(mean)
quietly summarize n_identitas
di as text "  mean n_identitas = " %6.3f r(mean)
quietly summarize n_mainhakim
di as text "  mean n_mainhakim = " %6.3f r(mean)

* ── TWFE (kab + year FE, cluster kabupaten) ──────────────────────────────────
di as text ""
di as text "==== TWFE: kabupaten + year FE, cluster kabupaten ===="
reghdfe d_identitas D_treat, absorb(kab2003 year) vce(cluster kab2003)
local twfe_identitas_b = _b[D_treat]
local twfe_identitas_se = _se[D_treat]
local twfe_identitas_p  = 2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat]))
di as text "  [d_identitas] b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat] "  N=" e(N)
reghdfe d_mainhakim D_treat, absorb(kab2003 year) vce(cluster kab2003)
local twfe_mainhakim_b = _b[D_treat]
local twfe_mainhakim_se = _se[D_treat]
local twfe_mainhakim_p  = 2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat]))
di as text "  [d_mainhakim] b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat]
reghdfe n_identitas D_treat, absorb(kab2003 year) vce(cluster kab2003)
di as text "  [n_identitas] b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat]
reghdfe n_mainhakim D_treat, absorb(kab2003 year) vce(cluster kab2003)
di as text "  [n_mainhakim] b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat]
reghdfe d_konflik D_treat, absorb(kab2003 year) vce(cluster kab2003)
local twfe_konflik_b = _b[D_treat]
local twfe_konflik_se = _se[D_treat]
local twfe_konflik_p  = 2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat]))
di as text "  [d_konflik, Bazzi-Gudgeon def] b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat] "  N=" e(N)

* ── csdid (heterogeneity-robust + pre-trends) ────────────────────────────────
di as text ""
di as text "==== csdid: d_identitas ===="
set seed 42
capture noisily csdid d_identitas, ivar(kab2003) time(year) gvar(g_use) method(dripw) notyet
capture noisily csdid_estat simple
local cs_identitas_att = .
local cs_identitas_se  = .
local cs_identitas_p   = .
if _rc == 0 {
    mat RS_i = r(table)
    local cs_identitas_att = el(RS_i,1,1)
    local cs_identitas_se  = el(RS_i,2,1)
    local cs_identitas_p   = el(RS_i,4,1)
}
capture noisily csdid_estat event
local cs_identitas_preb  = .
local cs_identitas_prep  = .
local cs_identitas_postb = .
local cs_identitas_postp = .
local cs_identitas_postse = .
if _rc == 0 {
    mat EV_i = r(table)
    local cs_identitas_preb  = el(EV_i,1,1)
    local cs_identitas_prep  = el(EV_i,4,1)
    local cs_identitas_postb = el(EV_i,1,2)
    local cs_identitas_postse = el(EV_i,2,2)
    local cs_identitas_postp = el(EV_i,4,2)
}

di as text ""
di as text "==== csdid: d_mainhakim ===="
set seed 42
capture noisily csdid d_mainhakim, ivar(kab2003) time(year) gvar(g_use) method(dripw) notyet
capture noisily csdid_estat simple
local cs_mainhakim_att = .
local cs_mainhakim_se  = .
local cs_mainhakim_p   = .
if _rc == 0 {
    mat RS_m = r(table)
    local cs_mainhakim_att = el(RS_m,1,1)
    local cs_mainhakim_se  = el(RS_m,2,1)
    local cs_mainhakim_p   = el(RS_m,4,1)
}
capture noisily csdid_estat event
local cs_mainhakim_preb  = .
local cs_mainhakim_prep  = .
local cs_mainhakim_postb = .
local cs_mainhakim_postp = .
local cs_mainhakim_postse = .
if _rc == 0 {
    mat EV_m = r(table)
    local cs_mainhakim_preb  = el(EV_m,1,1)
    local cs_mainhakim_prep  = el(EV_m,4,1)
    local cs_mainhakim_postb = el(EV_m,1,2)
    local cs_mainhakim_postse = el(EV_m,2,2)
    local cs_mainhakim_postp = el(EV_m,4,2)
}

di as text ""
di as text "==== csdid: d_konflik (Bazzi-Gudgeon 'any social conflict' definition) ===="
set seed 42
capture noisily csdid d_konflik, ivar(kab2003) time(year) gvar(g_use) method(dripw) notyet
capture noisily csdid_estat simple
local cs_konflik_att = .
local cs_konflik_se  = .
local cs_konflik_p   = .
if _rc == 0 {
    mat RS_k = r(table)
    local cs_konflik_att = el(RS_k,1,1)
    local cs_konflik_se  = el(RS_k,2,1)
    local cs_konflik_p   = el(RS_k,4,1)
}
capture noisily csdid_estat event
local cs_konflik_preb  = .
local cs_konflik_prep  = .
local cs_konflik_postb = .
local cs_konflik_postp = .
local cs_konflik_postse = .
if _rc == 0 {
    mat EV_k = r(table)
    local cs_konflik_preb  = el(EV_k,1,1)
    local cs_konflik_prep  = el(EV_k,4,1)
    local cs_konflik_postb = el(EV_k,1,2)
    local cs_konflik_postse = el(EV_k,2,2)
    local cs_konflik_postp = el(EV_k,4,2)
}

* ── LaTeX table export ────────────────────────────────────────────────────────
* Two structurally different panels (TWFE regressions; csdid aggregate scalars)
* in one tabular: built with file write, following 11_export_staggered_windowed's
* precedent for mixed TWFE+csdid tables.
local star_twfe_konflik    = cond(`twfe_konflik_p'<0.01,"***",cond(`twfe_konflik_p'<0.05,"**",cond(`twfe_konflik_p'<0.1,"*","")))
local star_twfe_identitas  = cond(`twfe_identitas_p'<0.01,"***",cond(`twfe_identitas_p'<0.05,"**",cond(`twfe_identitas_p'<0.1,"*","")))
local star_twfe_mainhakim  = cond(`twfe_mainhakim_p'<0.01,"***",cond(`twfe_mainhakim_p'<0.05,"**",cond(`twfe_mainhakim_p'<0.1,"*","")))
local star_cs_konflik    = cond(`cs_konflik_p'<0.01,"***",cond(`cs_konflik_p'<0.05,"**",cond(`cs_konflik_p'<0.1,"*","")))
local star_cs_identitas  = cond(`cs_identitas_p'<0.01,"***",cond(`cs_identitas_p'<0.05,"**",cond(`cs_identitas_p'<0.1,"*","")))
local star_cs_mainhakim  = cond(`cs_mainhakim_p'<0.01,"***",cond(`cs_mainhakim_p'<0.05,"**",cond(`cs_mainhakim_p'<0.1,"*","")))
local star_pre_konflik    = cond(`cs_konflik_prep'<0.01,"***",cond(`cs_konflik_prep'<0.05,"**",cond(`cs_konflik_prep'<0.1,"*","")))
local star_pre_identitas  = cond(`cs_identitas_prep'<0.01,"***",cond(`cs_identitas_prep'<0.05,"**",cond(`cs_identitas_prep'<0.1,"*","")))
local star_pre_mainhakim  = cond(`cs_mainhakim_prep'<0.01,"***",cond(`cs_mainhakim_prep'<0.05,"**",cond(`cs_mainhakim_prep'<0.1,"*","")))
local star_post_konflik    = cond(`cs_konflik_postp'<0.01,"***",cond(`cs_konflik_postp'<0.05,"**",cond(`cs_konflik_postp'<0.1,"*","")))
local star_post_identitas  = cond(`cs_identitas_postp'<0.01,"***",cond(`cs_identitas_postp'<0.05,"**",cond(`cs_identitas_postp'<0.1,"*","")))
local star_post_mainhakim  = cond(`cs_mainhakim_postp'<0.01,"***",cond(`cs_mainhakim_postp'<0.05,"**",cond(`cs_mainhakim_postp'<0.1,"*","")))

capture file close fh
file open fh using "5. output/tables/tab_snpk_nb2005.tex", write replace
file write fh "% Auto-generated by 08_snpk_analysis.do: kabupaten x year panel, 2005-2014," _n
file write fh "% 18 SNPK coverage-constant provinces, absorbing first exposure." _n
file write fh "\def\sym#1{\ifmmode^{#1}\else\(^{#1}\)\fi}" _n
file write fh "\begin{tabular}{lccc}" _n
file write fh "\toprule" _n
file write fh " & (1) & (2) & (3) \\" _n
file write fh " & Any social conflict & Konflik Identitas & Konflik Main Hakim Sendiri \\" _n
file write fh " & (Bazzi--Gudgeon defn.) & (communal analogue) & (vigilante / mob justice) \\" _n
file write fh "\midrule" _n
file write fh "\multicolumn{4}{l}{\textit{Panel A: TWFE (kabupaten + year FE)}} \\" _n
file write fh "\(D_{\text{treat}}\) & \(" %7.4f (`twfe_konflik_b') "\)\sym{`star_twfe_konflik'} & \(" %7.4f (`twfe_identitas_b') "\)\sym{`star_twfe_identitas'} & \(" %7.4f (`twfe_mainhakim_b') "\)\sym{`star_twfe_mainhakim'} \\" _n
file write fh " & (\(" %6.4f (`twfe_konflik_se') "\)) & (\(" %6.4f (`twfe_identitas_se') "\)) & (\(" %6.4f (`twfe_mainhakim_se') "\)) \\" _n
file write fh "\addlinespace" _n
file write fh "\multicolumn{4}{l}{\textit{Panel B: CS(2021), not-yet-treated control}} \\" _n
file write fh "Overall ATT & \(" %7.4f (`cs_konflik_att') "\)\sym{`star_cs_konflik'} & \(" %7.4f (`cs_identitas_att') "\)\sym{`star_cs_identitas'} & \(" %7.4f (`cs_mainhakim_att') "\)\sym{`star_cs_mainhakim'} \\" _n
file write fh " & (\(" %6.4f (`cs_konflik_se') "\)) & (\(" %6.4f (`cs_identitas_se') "\)) & (\(" %6.4f (`cs_mainhakim_se') "\)) \\" _n
file write fh "Pre-trend Pre\_avg & \(" %7.4f (`cs_konflik_preb') "\)\sym{`star_pre_konflik'} & \(" %7.4f (`cs_identitas_preb') "\)\sym{`star_pre_identitas'} & \(" %7.4f (`cs_mainhakim_preb') "\)\sym{`star_pre_mainhakim'} \\" _n
file write fh " & (\(p=" %4.3f (`cs_konflik_prep') "\)) & (\(p=" %4.3f (`cs_identitas_prep') "\)) & (\(p=" %4.3f (`cs_mainhakim_prep') "\)) \\" _n
file write fh "Post\_avg & \(" %7.4f (`cs_konflik_postb') "\)\sym{`star_post_konflik'} & \(" %7.4f (`cs_identitas_postb') "\)\sym{`star_post_identitas'} & \(" %7.4f (`cs_mainhakim_postb') "\)\sym{`star_post_mainhakim'} \\" _n
file write fh " & (\(" %6.4f (`cs_konflik_postse') "\)) & (\(" %6.4f (`cs_identitas_postse') "\)) & (\(" %6.4f (`cs_mainhakim_postse') "\)) \\" _n
file write fh "\midrule" _n
file write fh "Baseline mean & " %5.3f (`base_konflik') " & " %5.3f (`base_identitas') " & " %5.3f (`base_mainhakim') " \\" _n
file write fh "Ever-treated kabupaten & \multicolumn{3}{c}{`n_evertreated_kab'} \\" _n
file write fh "Kabupaten \(\times\) year cells & \multicolumn{3}{c}{" %9.0fc (`n_kabyear_cells') "} \\" _n
file write fh "\bottomrule" _n
file write fh "\multicolumn{4}{p{0.9\linewidth}}{\footnotesize\textit{Notes:} Outcome:" _n
file write fh " any incident of the given type in kabupaten-year, from SNPK/NVMS" _n
file write fh " (Sistem Nasional Pemantauan Kekerasan), a newspaper-based violence database" _n
file write fh " independent of PODES self-reports \citep{barron_et_al2016}. Column (1)" _n
file write fh " reproduces the literature-standard outcome definition of" _n
file write fh " \citet{bazzi_gudgeon2021} (the social-conflict event type: any social conflict," _n
file write fh " excluding domestic violence, ordinary crime, and law-enforcement violence);" _n
file write fh " it pools earthquake-irrelevant categories (land disputes, election" _n
file write fh " disputes, government-tender conflicts) with communal violence, diluting any" _n
file write fh " signal in a high-base-rate, heterogeneous indicator. Column (2)" _n
file write fh " isolates \emph{Konflik Identitas} (identity/inter-group conflict), SNPK's" _n
file write fh " narrower analogue to PODES communal violence and the theoretically relevant" _n
file write fh " comparison for this paper. Sample: 2005--2014, restricted to the 18 provinces with constant" _n
file write fh " SNPK coverage over this period (SNPK expanded to national coverage in 2012;" _n
file write fh " mixing that expansion into the panel would confound coverage growth with" _n
file write fh " treatment). Treatment: kabupaten-level (2003-vintage codes) absorbing first" _n
file write fh " exposure to MMI\(\geq\)VI from event dates; always-treated kabupaten (first" _n
file write fh " exposure before 2005) excluded. Kabupaten codes are harmonized to" _n
file write fh " 2003-vintage identifiers using a single fixed (2014-vintage) BPS crosswalk" _n
file write fh " (see the crosswalk validation note in the replication archive for the match-rate" _n
file write fh " comparison against a year-specific crosswalk). Kecamatan-level harmonization was not available" _n
file write fh " (source MFD crosswalk requires archive extraction unavailable in this" _n
file write fh " environment), so this analysis is coarser than the village-level design." _n
file write fh " West Sumatra (Padang, the 2009 episode driving the largest treated cohort" _n
file write fh " in the main analysis) is outside SNPK's pre-2012 coverage and cannot be" _n
file write fh " validated by this exercise. SE clustered at kabupaten level." _n
file write fh " \sym{*} \(p<0.1\), \sym{**} \(p<0.05\), \sym{***} \(p<0.01\).}\\" _n
file write fh "\end{tabular}" _n
file close fh

capture confirm file "5. output/tables/tab_snpk_nb2005.tex"
if _rc {
    di as error _newline "  GAGAL: tab_snpk_nb2005.tex tidak terbentuk"
}
else {
    di _newline "  tabel terkonfirmasi: 5. output/tables/tab_snpk_nb2005.tex"
}

di as text ""
di as text "==== DONE $S_DATE $S_TIME ===="
log close
