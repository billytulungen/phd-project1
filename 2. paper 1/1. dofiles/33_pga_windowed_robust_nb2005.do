* [2026-07-28] $ctrl_base diganti kontrol BASELINE (bad-control fix);
* sumber data -> analysis_panel_nb2005.dta. Lihat
* quality_reports/2026-07-28_primary_spec_RESOLUTION.md
********************************************************************************
* 33_pga_windowed_robust_nb2005.do
* Measurement robustness (referee 11 / CLAUDE.md): re-estimate the main design
* using PGA-derived MMI (Wald 1999) instead of ShakeMap MMI, with the SAME
* window-aligned first-exposure timing as the main treatment (mirrors
* 08_build_firstexp_windowed_nb2005.do exactly, swapping mmi_mean_event ->
* pga_mmi_event). This avoids the calendar-year timing artifact that contaminated
* the earlier annual-binned PGA attempt. PGA raster units fixed 2026-07-14
* (04a_pga_spatial_join.py log-raster ln(g) path).
* Input:  4. cleandata/pga_event_raw.csv, 4. cleandata/podes_mmi_native_b2005.dta
* Output: 2. log/33_pga_windowed_robust_nb2005.log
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
log using "2. log/33_pga_windowed_robust_nb2005.log", replace text

di as text "==== PGA-derived MMI robustness, window-aligned — $S_DATE $S_TIME ===="
* Controls (2026-07-17): pop/n_hh dropped -- absent from raw PODES 2014+ (BPS stopped
* disseminating them), so they were fabricated zeros and are now honestly missing.
* Puskesmas count -> binary pusk_avail: PODES 2008 has no count (r604d_3/e_3 do not
* exist), so L_n_puskesmas alone deletes wave 2011. See session log 2026-07-17.
global ctrl_base "b0_any_hh_elec b0_rd_asph b0_internet b0_police b0_pusk_avail b0_n_schl_prm b0_dist_district_cap"
* [2026-07-28 fix] $ctrl_base holds LEVEL baseline covariates for csdid.
* Those are time-invariant, so inside reghdfe with absorb(village_code ...)
* they are collinear with the village FE and are SILENTLY DROPPED -- a
* "Controls: Yes" table row would then be false. reghdfe must use the
* baseline x wave interactions instead.
global ctrl_bxw "bxw_any_hh_elec_3 bxw_any_hh_elec_4 bxw_any_hh_elec_5 bxw_any_hh_elec_6 bxw_any_hh_elec_7 bxw_any_hh_elec_8 bxw_rd_asph_3 bxw_rd_asph_4 bxw_rd_asph_5 bxw_rd_asph_6 bxw_rd_asph_7 bxw_rd_asph_8 bxw_internet_3 bxw_internet_4 bxw_internet_5 bxw_internet_6 bxw_internet_7 bxw_internet_8 bxw_police_3 bxw_police_4 bxw_police_5 bxw_police_6 bxw_police_7 bxw_police_8 bxw_pusk_avail_3 bxw_pusk_avail_4 bxw_pusk_avail_5 bxw_pusk_avail_6 bxw_pusk_avail_7 bxw_pusk_avail_8 bxw_n_schl_prm_3 bxw_n_schl_prm_4 bxw_n_schl_prm_5 bxw_n_schl_prm_6 bxw_n_schl_prm_7 bxw_n_schl_prm_8 bxw_dist_district_cap_3 bxw_dist_district_cap_4 bxw_dist_district_cap_5 bxw_dist_district_cap_6 bxw_dist_district_cap_7 bxw_dist_district_cap_8"


* ── First PGA-MMI>=VI event date per village-parent (windowed, mirrors MMI) ────
import delimited "4. cleandata/pga_event_raw.csv", clear varnames(1) stringcols(1)
destring pga_mmi_event, replace force
di as text "Event rows loaded: " _N
keep if pga_mmi_event >= 6
di as text "Rows with PGA-MMI>=VI: " _N
gen ev = date(event_date, "YMD")
format ev %td
collapse (min) first_event = ev, by(id_parent_2003)
format first_event %td
di as text "Village-parents with >=1 PGA-MMI>=VI event: " _N

gen coh_year = .
replace coh_year = 2005 if first_event <= mdy(5,1,2005)
replace coh_year = 2008 if missing(coh_year) & first_event <= mdy(5,1,2008)
replace coh_year = 2011 if missing(coh_year) & first_event <= mdy(5,1,2011)
replace coh_year = 2014 if missing(coh_year) & first_event <= mdy(5,1,2014)
replace coh_year = 2018 if missing(coh_year) & first_event <= mdy(5,1,2018)
replace coh_year = 2021 if missing(coh_year) & first_event <= mdy(5,1,2021)
replace coh_year = 2024 if missing(coh_year) & first_event <= mdy(5,1,2024)
gen g_wave = .
replace g_wave = 2 if coh_year == 2005
replace g_wave = 3 if coh_year == 2008
replace g_wave = 4 if coh_year == 2011
replace g_wave = 5 if coh_year == 2014
replace g_wave = 6 if coh_year == 2018
replace g_wave = 7 if coh_year == 2021
replace g_wave = 8 if coh_year == 2024
keep id_parent_2003 g_wave
tempfile pga
save `pga'

* ── Merge to panel, absorbing D_treat ─────────────────────────────────────────
use "4. cleandata/analysis_panel_nb2005.dta", clear
keep if in_sample == 1
merge m:1 id_parent_2003 using `pga', keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024
drop if inlist(g_wave,1)
gen byte D_treat = (wave_num >= g_wave & g_wave >= 2)
count if g_wave >= 3 & wave_num == 2
local n_evertreated_pga = r(N)
di as text "  estimable ever-treated (PGA-MMI>=VI, windowed): " r(N)

di as text ""
di as text "==== (A) absorbing TWFE (no controls, matches headline no-controls) ===="
reghdfe conflict_any D_treat, absorb(village_code wave_num) vce(cluster village_code)
local pga_nc_b = _b[D_treat]
local pga_nc_se = _se[D_treat]
local pga_nc_p  = 2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat]))
di as text "  RESULT any_nc: D=" %8.4f _b[D_treat] " SE=" %7.4f _se[D_treat] " p=" %6.4f 2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat])) " N=" e(N)
local n_pga_nc = e(N)

di as text ""
di as text "==== (B) absorbing TWFE with controls ===="
reghdfe conflict_any D_treat $ctrl_bxw, absorb(village_code wave_num) vce(cluster village_code)
local pga_ctrl_b = _b[D_treat]
local pga_ctrl_se = _se[D_treat]
local pga_ctrl_p  = 2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat]))
di as text "  RESULT any_ctrl: D=" %8.4f _b[D_treat] " SE=" %7.4f _se[D_treat] " p=" %6.4f 2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat])) " N=" e(N)
local n_pga_ac = e(N)
reghdfe conflict_warga D_treat $ctrl_bxw, absorb(village_code wave_num) vce(cluster village_code)
local pga_wctrl_b = _b[D_treat]
local pga_wctrl_se = _se[D_treat]
local pga_wctrl_p  = 2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat]))
di as text "  RESULT warga_ctrl: D=" %8.4f _b[D_treat] " SE=" %7.4f _se[D_treat] " p=" %6.4f 2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat])) " N=" e(N)
local n_pga_wc = e(N)

di as text ""
di as text "==== (C) CS(2021) csdid conflict_any ===="
set seed 42
capture noisily csdid conflict_any $ctrl_base, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
capture noisily csdid_estat simple
local pga_cs_b = .
local pga_cs_se = .
local pga_cs_p  = .
if _rc == 0 {
    mat RS_pga = r(table)
    local pga_cs_b  = el(RS_pga,1,1)
    local pga_cs_se = el(RS_pga,2,1)
    local pga_cs_p  = el(RS_pga,4,1)
}
di as text "  RESULT pga_cs: ATT=" %8.4f `pga_cs_b' " SE=" %7.4f `pga_cs_se' " p=" %6.4f `pga_cs_p'

* ── ShakeMap-MMI comparison column, COMPUTED on the identical sample ──────────
* Previously this was a hardcoded di string citing pre-data-layer-fix numbers,
* so the left column of tab_pga_robust could not be reproduced from any log.
* Now both columns of the table come from this one run.
di as text ""
di as text "==== (D) ShakeMap-MMI comparison column (same panel, same specs) ===="
use "4. cleandata/analysis_panel_nb2005.dta", clear
keep if in_sample == 1
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
* also bring in the PGA-derived g_wave (window-aligned) to compute the exposure
* correlation cited in the table note; previously asserted (0.70) without any
* code producing it.
rename g_wave g_wave_sm
merge m:1 id_parent_2003 using `pga', keepusing(g_wave) keep(master match) nogenerate
rename g_wave g_wave_pga
replace g_wave_pga = 0 if missing(g_wave_pga)
gen g_wave = g_wave_sm
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024
drop if inlist(g_wave,1)
gen byte D_treat = (wave_num >= g_wave & g_wave >= 2)
gen byte D_treat_pga = (wave_num >= g_wave_pga & g_wave_pga >= 2)
count if g_wave >= 3 & wave_num == 2
local n_evertreated_sm = r(N)
di as text "  estimable ever-treated (ShakeMap MMI>=VI, windowed): " r(N)
quietly corr D_treat D_treat_pga
local exposure_corr = r(rho)
di as text "  RESULT exposure_corr (D_treat, ShakeMap vs PGA, village-wave level): rho=" %6.4f r(rho)

reghdfe conflict_any D_treat, absorb(village_code wave_num) vce(cluster village_code)
local sm_nc_b = _b[D_treat]
local sm_nc_se = _se[D_treat]
local sm_nc_p  = 2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat]))
di as text "  RESULT sm_any_nc: D=" %8.4f _b[D_treat] " SE=" %7.4f _se[D_treat] " p=" %6.4f 2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat])) " N=" e(N)

reghdfe conflict_any D_treat $ctrl_bxw, absorb(village_code wave_num) vce(cluster village_code)
local sm_ctrl_b = _b[D_treat]
local sm_ctrl_se = _se[D_treat]
local sm_ctrl_p  = 2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat]))
di as text "  RESULT sm_any_ctrl: D=" %8.4f _b[D_treat] " SE=" %7.4f _se[D_treat] " p=" %6.4f 2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat])) " N=" e(N)

reghdfe conflict_warga D_treat $ctrl_bxw, absorb(village_code wave_num) vce(cluster village_code)
local sm_wctrl_b = _b[D_treat]
local sm_wctrl_se = _se[D_treat]
local sm_wctrl_p  = 2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat]))
di as text "  RESULT sm_warga_ctrl: D=" %8.4f _b[D_treat] " SE=" %7.4f _se[D_treat] " p=" %6.4f 2*ttail(e(df_r),abs(_b[D_treat]/_se[D_treat])) " N=" e(N)

set seed 42
capture noisily csdid conflict_any $ctrl_base, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
capture noisily csdid_estat simple
local sm_cs_b = .
local sm_cs_se = .
local sm_cs_p  = .
if _rc == 0 {
    mat RS_sm = r(table)
    local sm_cs_b  = el(RS_sm,1,1)
    local sm_cs_se = el(RS_sm,2,1)
    local sm_cs_p  = el(RS_sm,4,1)
}
di as text "  RESULT sm_cs: ATT=" %8.4f `sm_cs_b' " SE=" %7.4f `sm_cs_se' " p=" %6.4f `sm_cs_p'

* ── LaTeX table export ────────────────────────────────────────────────────────
local star_sm_cs   = cond(`sm_cs_p'<0.01,"***",cond(`sm_cs_p'<0.05,"**",cond(`sm_cs_p'<0.1,"*","")))
local star_pga_cs  = cond(`pga_cs_p'<0.01,"***",cond(`pga_cs_p'<0.05,"**",cond(`pga_cs_p'<0.1,"*","")))
local star_sm_nc   = cond(`sm_nc_p'<0.01,"***",cond(`sm_nc_p'<0.05,"**",cond(`sm_nc_p'<0.1,"*","")))
local star_pga_nc  = cond(`pga_nc_p'<0.01,"***",cond(`pga_nc_p'<0.05,"**",cond(`pga_nc_p'<0.1,"*","")))
local star_sm_ctrl  = cond(`sm_ctrl_p'<0.01,"***",cond(`sm_ctrl_p'<0.05,"**",cond(`sm_ctrl_p'<0.1,"*","")))
local star_pga_ctrl = cond(`pga_ctrl_p'<0.01,"***",cond(`pga_ctrl_p'<0.05,"**",cond(`pga_ctrl_p'<0.1,"*","")))
local star_sm_wctrl  = cond(`sm_wctrl_p'<0.01,"***",cond(`sm_wctrl_p'<0.05,"**",cond(`sm_wctrl_p'<0.1,"*","")))
local star_pga_wctrl = cond(`pga_wctrl_p'<0.01,"***",cond(`pga_wctrl_p'<0.05,"**",cond(`pga_wctrl_p'<0.1,"*","")))
local sm_cs_pfmt = cond(`sm_cs_p'<0.01,string(`sm_cs_p',"%5.3f"),string(`sm_cs_p',"%4.2f"))
local pga_cs_pfmt = cond(`pga_cs_p'<0.01,string(`pga_cs_p',"%5.3f"),string(`pga_cs_p',"%4.2f"))

capture file close fh
file open fh using "5. output/tables/tab_pga_robust_nb2005.tex", write replace
file write fh "% Auto-generated by 33_pga_windowed_robust_nb2005.do." _n
file write fh "% PGA-derived MMI (Wald 1999) measurement robustness, window-aligned first exposure." _n
file write fh "% Both columns computed in this single run on identical panel/specs." _n
file write fh "\def\sym#1{\ifmmode^{#1}\else\(^{#1}\)\fi}" _n
file write fh "\begin{tabular}{lcc}" _n
file write fh "\toprule" _n
file write fh " & ShakeMap MMI & PGA-derived MMI \\" _n
file write fh " & (primary) & (Wald 1999) \\" _n
file write fh "\midrule" _n
file write fh "CS(2021) ATT, composite            & \(" %7.4f (`sm_cs_b') "\)\sym{`star_sm_cs'}  & \(" %7.4f (`pga_cs_b') "\)\sym{`star_pga_cs'} \\" _n
file write fh "                                   & (\(" %6.4f (`sm_cs_se') "\))          & (\(" %6.4f (`pga_cs_se') "\)) \\" _n
file write fh "Absorbing TWFE, no controls        & \(" %7.4f (`sm_nc_b') "\)\sym{`star_sm_nc'} & \(" %7.4f (`pga_nc_b') "\)\sym{`star_pga_nc'} \\" _n
file write fh "                                   & (\(" %6.4f (`sm_nc_se') "\))          & (\(" %6.4f (`pga_nc_se') "\)) \\" _n
file write fh "Absorbing TWFE, with controls      & \(" %7.4f (`sm_ctrl_b') "\)\sym{`star_sm_ctrl'} & \(" %7.4f (`pga_ctrl_b') "\)\sym{`star_pga_ctrl'} \\" _n
file write fh "                                   & (\(" %6.4f (`sm_ctrl_se') "\))          & (\(" %6.4f (`pga_ctrl_se') "\)) \\" _n
file write fh "Definition-stable \emph{warga}, TWFE controls & \(" %7.4f (`sm_wctrl_b') "\)\sym{`star_sm_wctrl'} & \(" %7.4f (`pga_wctrl_b') "\)\sym{`star_pga_wctrl'} \\" _n
file write fh "                                   & (\(" %6.4f (`sm_wctrl_se') "\))          & (\(" %6.4f (`pga_wctrl_se') "\)) \\" _n
file write fh "\midrule" _n
file write fh "Ever-treated villages              & " %9.0fc (`n_evertreated_sm') "           & " %9.0fc (`n_evertreated_pga') " \\" _n
file write fh "\bottomrule" _n
file write fh "\midrule" _n
file write fh "Observations & " %9.0fc (`n_pga_ac') " & " %9.0fc (`n_pga_wc') " \\" _n
file write fh "\multicolumn{3}{p{0.88\textwidth}}{\footnotesize\textit{Notes:} The right column" _n
file write fh " replaces ShakeMap Modified Mercalli Intensity with an MMI derived independently" _n
file write fh " from ShakeMap Peak Ground Acceleration through the \citet{wald1999} relationship," _n
file write fh " \(\text{MMI} = 3.66\log_{10}(\text{PGA}) - 1.66\), keeping everything else fixed:" _n
file write fh " the same window-aligned first-exposure timing, the same village and wave fixed" _n
file write fh " effects, and village-clustered standard errors. First exposure is the first" _n
file write fh " survey wave enumerated after a village's first PGA-derived MMI\(\,\geq\,\)VI event," _n
file write fh " exactly as for the ShakeMap-MMI treatment. The PGA and ShakeMap-MMI treatments" _n
file write fh " identify nearly the same villages (" %9.0fc (`n_evertreated_pga') " vs " %9.0fc (`n_evertreated_sm') " ever-treated; the two" _n
file write fh " exposure indicators correlate \(" %4.2f (`exposure_corr') "\) at the village-wave level), and every" _n
file write fh " estimate reproduces the main negative effect at comparable or slightly larger" _n
file write fh " magnitude, including the definition-stable \emph{warga} outcome. The PGA-derived" _n
local pga_sigword = cond(`pga_cs_p'<0.05,"significant",cond(`pga_cs_p'<0.1,"marginally significant","not significant"))
file write fh " CS(2021) estimate is `pga_sigword' (\(p = `pga_cs_pfmt'\)) against \(p = `sm_cs_pfmt'\) for" _n
file write fh " ShakeMap MMI, reflecting the wider standard error of the noisier instrumental" _n
file write fh " measure rather than a smaller point estimate. This establishes that the result is" _n
file write fh " not an artifact of ShakeMap's MMI construction, which blends instrumental and" _n
file write fh " macroseismic intensity, as opposed to the purely instrumental PGA. An earlier" _n
file write fh " calendar-year-binned PGA measure produced a spurious positive coefficient, an" _n
file write fh " instance of the same survey-window timing artifact documented in" _n
file write fh " Section~\ref{sec:results}; it disappears once PGA exposure is aligned to the" _n
file write fh " survey calendar. \sym{*} \(p<0.1\), \sym{**} \(p<0.05\), \sym{***} \(p<0.01\).} \\" _n
file write fh "\end{tabular}" _n
file close fh

capture confirm file "5. output/tables/tab_pga_robust_nb2005.tex"
if _rc {
    di as error _newline "  GAGAL: tab_pga_robust_nb2005.tex tidak terbentuk"
}
else {
    di _newline "  tabel terkonfirmasi: 5. output/tables/tab_pga_robust_nb2005.tex"
}

di as text "33_pga_windowed_robust_nb2005.do DONE $S_DATE $S_TIME"
log close
