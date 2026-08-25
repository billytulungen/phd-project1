********************************************************************************
* run_staggered_nb2005_pub.do
* Publication run: staggered DiD for nb2005 baseline only (reps=500)
* Standalone version (no nested do-call) for Stata MCP compatibility
* Generates:
*   5. output/tables/tab_staggered_nb2005.tex
*   5. output/figures/fig_eventstudy_csdid_nb2005.pdf
*   2. log/run_staggered_nb2005_pub.log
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
log using "2. log/run_staggered_nb2005_pub.log", replace text

di _dup(70) "="
di "run_staggered_nb2005_pub.do  START  $S_DATE  $S_TIME"
di "nb2005 PRIMARY baseline — reps(500) — publication SEs"
di "Corrected CS2021 spec: time(wave_num) gvar(g_wave) method(dripw) notyet"
di _dup(70) "="

capture mkdir "5. output/tables"
capture mkdir "5. output/figures"

which csdid
which csdid_plot

* ── Controls (nb2005 with L_mblphn) ─────────────────────────────────────────
* ═══ DEPRECATED 2026-07-17 — DO NOT RUN ═══════════════════════════════════
* This file's control set still contains L_pop / L_n_hh / L_n_puskesmas. After the
* data-layer fix those are honestly MISSING for the waves BPS never collected them
* (they were fabricated zeros before, and a zero never listwise-deletes). Running
* this file would silently estimate on roughly a third of the intended sample and
* still write a clean log. It is NOT called by 00_master_paper1_nb2005.do and feeds
* no paper table. To revive it, port the control set to the Phase-3 definition:
*   L_any_hh_elec L_rd_asph L_internet L_police L_pusk_avail L_n_schl_prm L_dist_district_cap
* See quality_reports/session_logs/2026-07-17_block0-datalayer.md
error 601
* ══════════════════════════════════════════════════════════════════════════

local ctrl "L_pop L_rd_asph L_any_hh_elec L_n_schl_prm L_dist_district_cap L_n_hh L_internet L_mblphn L_police L_n_puskesmas"

* ── Part 0: g_year from annual MMI raster ────────────────────────────────────
di _newline "--- Part 0: g_year ---"

capture confirm file "3. temp/_mmi_annual_temp.dta"
if _rc == 0 {
    use "3. temp/_mmi_annual_temp.dta", clear
    di "  Source: 3. temp/_mmi_annual_temp.dta"
}
else {
    import delimited "4. cleandata/mmi_annual_raster_only.csv", ///
        clear varnames(1) stringcols(_all)
    destring year mmi_mean D_mmi5 D_mmi6 D_mmi7 n_events_with_mmi, replace force
    gen str10 _id = string(real(id_parent_2003), "%010.0f")
    replace id_parent_2003 = _id if !missing(real(id_parent_2003))
    drop _id
    di "  Source: 4. cleandata/mmi_annual_raster_only.csv"
}

keep if D_mmi6 == 1
collapse (min) g_year = year, by(id_parent_2003)
quietly count
di "  Ever-treated villages: " r(N)

tempfile _g
save `_g'

* ── Part 1: Load nb2005 panel ─────────────────────────────────────────────────
di _newline "--- Part 1: Load nb2005 panel ---"
use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1

merge m:1 id_parent_2003 using `_g', nogen keepusing(g_year) keep(master match)
replace g_year = 0 if missing(g_year)

quietly count
local N_raw = r(N)
di "  N obs in_sample==1 before dropping: " `N_raw'

quietly bysort village_code (year_podes): gen byte _v1 = (_n == 1)
quietly count if _v1
di "  Villages: " r(N)
drop _v1

* Drop missing controls and outcome
local ctrl_use ""
foreach v of local ctrl {
    capture confirm variable `v'
    if _rc == 0 local ctrl_use "`ctrl_use' `v'"
    else di "  NOTE: control `v' not found — excluded"
}

foreach v of local ctrl_use {
    drop if missing(`v')
}
drop if missing(conflict_any)

quietly count
local N_reg = r(N)
di "  N obs after dropping missing: " `N_reg'

* ── Part 1b: wave_num and g_wave ────────────────────────────────────────────
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024

gen g_wave = 0
replace g_wave = 1 if g_year > 0    & g_year <= 2002
replace g_wave = 2 if g_year > 2002 & g_year <= 2005
replace g_wave = 3 if g_year > 2005 & g_year <= 2008
replace g_wave = 4 if g_year > 2008 & g_year <= 2011
replace g_wave = 5 if g_year > 2011 & g_year <= 2014
replace g_wave = 6 if g_year > 2014 & g_year <= 2018
replace g_wave = 7 if g_year > 2018 & g_year <= 2021
replace g_wave = 8 if g_year > 2021 & g_year <= 2024

di _newline "  g_wave distribution:"
tab g_wave

gen byte D_treat = (year_podes >= g_year & g_year > 0)

* ── [1] TWFE ─────────────────────────────────────────────────────────────────
di _newline "--- [1] TWFE (staggered D_treat) ---"
quietly reghdfe conflict_any D_treat `ctrl_use', ///
    absorb(village_code year_podes) vce(cluster village_code)
local b_twfe  = _b[D_treat]
local se_twfe = _se[D_treat]
local N_twfe  = e(N)
di "  D_treat: b=" %9.6f `b_twfe' "  se=" %8.6f `se_twfe' "  N=" `N_twfe'

* ── [2] CS(2021) — publication run reps(500) ─────────────────────────────────
di _newline "--- [2] CS(2021) csdid — reps(500) publication run ---"
di "  time(wave_num)  gvar(g_wave)  method(dripw)  notyet  rseed(42)"
di "  g_wave=1,2 always-treated → auto-dropped"
di ""

set seed 42
csdid conflict_any `ctrl_use', ///
    ivar(village_code) time(wave_num) gvar(g_wave) ///
    method(dripw) reps(500) rseed(42) notyet

* Simple ATT
di _newline "  [2a] Simple ATT (publication):"
estat simple
mat _s = r(table)
local b_cs   = _s[1,1]
local se_cs  = _s[2,1]
local z_cs   = _s[3,1]
local p_cs   = _s[4,1]
di ""
di "  ATT = " %9.6f `b_cs' "  SE = " %8.6f `se_cs' "  z = " %6.3f `z_cs' "  p = " %6.4f `p_cs'

* Group ATTs
di _newline "  [2b] Group ATTs:"
estat group

* Calendar ATTs
di _newline "  [2c] Calendar ATTs:"
estat calendar

* Event study + Wald parallel trends test
di _newline "  [2d] Event study + WALD PARALLEL TRENDS TEST:"
estat event
mat _ev = r(table)

* Extract Pre_avg Wald results
di _newline "  >>> PARALLEL TRENDS SUMMARY <<<"
di "  Pre_avg  = " %9.6f `=_ev[1,1]' "  SE = " %8.6f `=_ev[2,1]' "  z = " %6.3f `=_ev[3,1]' "  p = " %6.4f `=_ev[4,1]'
di "  Post_avg = " %9.6f `=_ev[1,2]' "  SE = " %8.6f `=_ev[2,2]' "  z = " %6.3f `=_ev[3,2]' "  p = " %6.4f `=_ev[4,2]'

* ── [2d-joint] JOINT pre-trend Wald test across ALL leads ───────────────────
* Referee: Pre_avg AVERAGES the leads and can mask offsetting signs (e.g. a
* positive Tm2 and a negative Tm3 that cancel). Report the JOINT Wald test of
* the null that all pre-treatment ATTs = 0, which does not net them out.
di _newline "  [2d-joint] JOINT pre-trend Wald test (estat pretrend):"
capture noisily estat pretrend
if _rc == 0 {
    di "  >>> JOINT PRE-TREND WALD: chi2 = " %8.4f r(wald) "  df = " r(df) "  p = " %6.4f r(p)
}
else di as text "  estat pretrend failed (rc=" _rc ") — see event-study leads below"

* Individual leads, listed explicitly for transparency on offsetting signs
di _newline "  [2d-leads] Individual event-study coefficients (Tm* = leads):"
matrix list _ev

* Event study plot
csdid_plot, ///
    xtitle("PODES waves since first earthquake (MMI≥VI)") ///
    ytitle("ATT on P(any conflict)") ///
    title("Event Study — nb2005 (PRIMARY)") ///
    note("CS(2021), dripw, notyet. 95% CI. N=" `N_twfe' ". Corrected spec: wave_num.") ///
    yline(0, lcolor(gs8) lpattern(solid)) ///
    xline(0, lcolor(red) lpattern(dash)) ///
    graphregion(color(white)) bgcolor(white)
graph export "5. output/figures/fig_eventstudy_csdid_nb2005.pdf", replace
di "  Saved: fig_eventstudy_csdid_nb2005.pdf"

* ── Output: LaTeX summary table (nb2005 only) ──────────────────────────────
di _newline "--- Generating tab_staggered_nb2005.tex ---"

local TeX "5. output/tables/tab_staggered_nb2005.tex"
capture file close _tex
file open _tex using "`TeX'", write replace

file write _tex "\begin{table}[htbp]" _n
file write _tex "\centering" _n
file write _tex "\caption{Staggered DiD Estimates: nb2005 Primary Baseline}" _n
file write _tex "\label{tab:staggered_nb2005}" _n
file write _tex "\begin{tabular}{lcc}" _n
file write _tex "\toprule" _n
file write _tex " & TWFE & CS(2021) \\" _n
file write _tex "\midrule" _n
file write _tex "Coefficient & " string(`b_twfe', "%9.4f") " & " string(`b_cs', "%9.4f") " \\" _n
file write _tex "SE & (" string(`se_twfe', "%9.4f") ") & (" string(`se_cs', "%9.4f") ") \\" _n
file write _tex "\midrule" _n
file write _tex "N & " string(`N_twfe', "%9.0fc") " & " string(`N_twfe', "%9.0fc") " \\" _n
file write _tex "Parallel trends (Pre\_avg p) & --- & " string(`=_ev[4,1]', "%6.4f") " \\" _n
file write _tex "\bottomrule" _n
file write _tex "\multicolumn{3}{l}{\textit{Notes}: SE clustered village level.} \\" _n
file write _tex "\multicolumn{3}{l}{CS(2021): dripw, notyet, wave-ordinal time. reps=500.} \\" _n
file write _tex "\multicolumn{3}{l}{Sample: KRB Med/High in\_sample=1. g\_wave=1,2 always-treated → excluded.} \\" _n
file write _tex "\multicolumn{3}{l}{* p\$<\$0.1, ** p\$<\$0.05, *** p\$<\$0.01}" _n
file write _tex "\end{tabular}" _n
file write _tex "\end{table}" _n
file close _tex
di "  Saved: `TeX'"

di _newline _dup(70) "="
di "run_staggered_nb2005_pub.do  DONE  $S_TIME"
di "KEY RESULTS:"
di "  TWFE  D_treat: b=" %9.6f `b_twfe'  "  SE=" %8.6f `se_twfe'  "  N=" `N_twfe'
di "  CS21  ATT:     b=" %9.6f `b_cs'    "  SE=" %8.6f `se_cs'    "  z=" %6.3f `z_cs' "  p=" %6.4f `p_cs'
di "  Pre_avg:       b=" %9.6f `=_ev[1,1]' "  p=" %6.4f `=_ev[4,1]'
di _dup(70) "="

log close
