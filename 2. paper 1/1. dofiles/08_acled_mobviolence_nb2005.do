********************************************************************************
* 08_acled_mobviolence_nb2005.do
* DECISIVE ACLED test on the scripted event-level rebuild (08_acled_event_join.py):
* exact May-window outcomes, precision-1 events, direct id_parent_2003 join.
* Key outcome: MOB VIOLENCE (ACLED sub-event = communal analogue) vs VIOLENT
* DEMONSTRATION (protest-type). If mob violence is flat/down while any rise
* comes from demonstrations -> tension resolved, consistent with mechanism.
* (Brace-free.) Output: 2. log/08_acled_mobviolence_nb2005.log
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
log using "2. log/08_acled_mobviolence_nb2005.log", replace text

di as text "==== ACLED mob-violence test (scripted May-window rebuild) ===="
di as text " Date: $S_DATE $S_TIME"

import delimited "3. temp/acled_event_wave_nb2005.csv", clear stringcols(1)
tempfile acl
save `acl'

use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
keep if inlist(year_podes, 2018, 2021, 2024)
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen wave_num = .
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024
drop if g_wave == 2
gen byte D_treat = (wave_num >= g_wave & g_wave > 0)
merge m:1 id_parent_2003 year_podes using `acl', keep(master match) nogenerate
foreach v of varlist d_any d_riots d_mobviol d_vdemo d_vac d_battles {
    replace `v' = 0 if missing(`v')
}
di as text "  N: " _N
quietly summarize conflict_any
local base_podes = r(mean)
di as text "  base PODES=" %6.4f `base_podes'
quietly summarize d_any
local base_dany = r(mean)
di as text "  base any=" %6.4f `base_dany'
quietly summarize d_mobviol
local base_mobviol = r(mean)
di as text "  base mobviol=" %6.4f `base_mobviol'

* ── helper: two-sided p-value + stars from a reghdfe estimate already in memory ──
capture program drop _stars
program define _stars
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

di as text " "
di as text "==== TWFE (village+wave FE, cluster village) — May-window outcomes ===="
reghdfe d_any D_treat, absorb(village_code wave_num) vce(cluster village_code)
local b_dany = _b[D_treat]
local se_dany = _se[D_treat]
local df_dany = e(df_r)
local n_acled = e(N)
di as text "  [any]          b=" %8.4f `b_dany' "  SE=" %7.4f `se_dany' "  t=" %6.2f `b_dany'/`se_dany' "  N=" `n_acled'

reghdfe d_riots D_treat, absorb(village_code wave_num) vce(cluster village_code)
di as text "  [riots]        b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat]

reghdfe d_mobviol D_treat, absorb(village_code wave_num) vce(cluster village_code)
local b_mobviol = _b[D_treat]
local se_mobviol = _se[D_treat]
local df_mobviol = e(df_r)
di as text "  [MOB VIOLENCE] b=" %8.4f `b_mobviol' "  SE=" %7.4f `se_mobviol' "  t=" %6.2f `b_mobviol'/`se_mobviol'

reghdfe d_vdemo D_treat, absorb(village_code wave_num) vce(cluster village_code)
local b_vdemo = _b[D_treat]
local se_vdemo = _se[D_treat]
local df_vdemo = e(df_r)
di as text "  [violent demo] b=" %8.4f `b_vdemo' "  SE=" %7.4f `se_vdemo' "  t=" %6.2f `b_vdemo'/`se_vdemo'

reghdfe d_vac D_treat, absorb(village_code wave_num) vce(cluster village_code)
local b_vac = _b[D_treat]
local se_vac = _se[D_treat]
local df_vac = e(df_r)
di as text "  [VAC]          b=" %8.4f `b_vac' "  SE=" %7.4f `se_vac' "  t=" %6.2f `b_vac'/`se_vac'

reghdfe d_battles D_treat, absorb(village_code wave_num) vce(cluster village_code)
local b_battles = _b[D_treat]
local se_battles = _se[D_treat]
local df_battles = e(df_r)
di as text "  [battles]      b=" %8.4f `b_battles' "  SE=" %7.4f `se_battles' "  t=" %6.2f `b_battles'/`se_battles'

reghdfe conflict_any D_treat, absorb(village_code wave_num) vce(cluster village_code)
local b_podes = _b[D_treat]
local se_podes = _se[D_treat]
local df_podes = e(df_r)
local n_podes = e(N)
di as text "  [PODES any]    b=" %8.4f `b_podes' "  SE=" %7.4f `se_podes' "  t=" %6.2f `b_podes'/`se_podes' "  N=" `n_podes'

* ── significance stars (project convention: * .1 ** .05 *** .01) ─────────────
_stars `b_podes' `se_podes' `df_podes' star_podes
_stars `b_dany' `se_dany' `df_dany' star_dany
_stars `b_mobviol' `se_mobviol' `df_mobviol' star_mobviol
_stars `b_vdemo' `se_vdemo' `df_vdemo' star_vdemo
_stars `b_vac' `se_vac' `df_vac' star_vac
_stars `b_battles' `se_battles' `df_battles' star_battles

* ── pre-format numbers into locals (avoids file-write format-spec pitfalls) ──
local fmt_b_podes    : di %6.4f `b_podes'
local fmt_se_podes   : di %6.4f `se_podes'
local fmt_b_dany     : di %6.4f `b_dany'
local fmt_se_dany    : di %6.4f `se_dany'
local fmt_b_mobviol  : di %6.4f `b_mobviol'
local fmt_se_mobviol : di %6.4f `se_mobviol'
local fmt_b_vdemo    : di %6.4f `b_vdemo'
local fmt_se_vdemo   : di %6.4f `se_vdemo'
local fmt_b_vac      : di %6.4f `b_vac'
local fmt_se_vac     : di %6.4f `se_vac'
local fmt_b_battles  : di %6.4f `b_battles'
local fmt_se_battles : di %6.4f `se_battles'
local fmt_base_podes   : di %5.3f `base_podes'
local fmt_base_dany    : di %5.3f `base_dany'
local fmt_base_mobviol : di %5.3f `base_mobviol'
local fmt_n_acled : di %9.0fc `n_acled'

* ── LaTeX export ──────────────────────────────────────────────────────────────
* Structural spec: 6. paper/tables/tab_robust_acled_nb2005.tex (6-column
* comparison of PODES communal conflict vs five ACLED outcome definitions,
* all on the identical village-wave subsample restricted to PODES waves
* overlapping ACLED coverage, 2018/2021/2024).
* NOTE: use \$ for literal dollar signs in file-write strings ($ expands
* Stata globals otherwise) -- see 11_export_dcdh_table_nb2005.do.
file open fh using "5. output/tables/tab_robust_acled_nb2005.tex", write replace
file write fh `"{"' _n
file write fh `"\def\sym#1{\ifmmode^{#1}\else\(^{#1}\)\fi}"' _n
file write fh `"\begin{tabular}{lcccccc}"' _n
file write fh `"\toprule"' _n
file write fh `" & (1) & (2) & (3) & (4) & (5) & (6) \\"' _n
file write fh `" & PODES & ACLED & ACLED mob & ACLED violent & ACLED & ACLED \\"' _n
file write fh `" & communal & any & violence & demonstration & VAC & battles \\"' _n
file write fh `"\midrule"' _n
file write fh `"\$D_{\text{treat}}\$ & `fmt_b_podes'\sym{`star_podes'} & `fmt_b_dany'\sym{`star_dany'} & `fmt_b_mobviol'\sym{`star_mobviol'} & `fmt_b_vdemo'\sym{`star_vdemo'} & `fmt_b_vac'\sym{`star_vac'} & `fmt_b_battles'\sym{`star_battles'} \\"' _n
file write fh `" & (`fmt_se_podes') & (`fmt_se_dany') & (`fmt_se_mobviol') & (`fmt_se_vdemo') & (`fmt_se_vac') & (`fmt_se_battles') \\"' _n
file write fh `"\midrule"' _n
file write fh `"Baseline mean & `fmt_base_podes' & `fmt_base_dany' & `fmt_base_mobviol' & --- & --- & --- \\"' _n
file write fh `"Observations & \multicolumn{6}{c}{`fmt_n_acled' (identical subsample)} \\"' _n
file write fh `"Village + wave FE & \multicolumn{6}{c}{Yes} \\"' _n
file write fh `"\bottomrule"' _n
file write fh `"\multicolumn{7}{p{0.95\linewidth}}{\footnotesize\textit{Notes:} TWFE on the"' _n
file write fh `" three PODES waves overlapping ACLED coverage (2018, 2021, 2024); within this"' _n
file write fh `" subsample identification comes from cohorts first exposed in 2021 and 2024."' _n
file write fh `" ACLED outcomes are built by a scripted event-level pipeline: events filtered"' _n
file write fh `" to Riots, Violence against civilians, and Battles with exact geolocation"' _n
file write fh `" (highest geo-precision only), point-in-polygon matched to village-parent"' _n
file write fh `" boundaries, and assigned to the exact 12-month May-to-May PODES conflict"' _n
file write fh `" reference window. \textit{Mob violence} is ACLED's closest analogue"' _n
file write fh `" to communal violence but also includes vigilante mob justice, moral-policing"' _n
file write fh `" raids, and looting mobs. SE clustered at village level."' _n
file write fh `" \sym{*} \$p<0.1\$, \sym{**} \$p<0.05\$,"' _n
file write fh `" \sym{***} \$p<0.01\$.} \\"' _n
file write fh `"\end{tabular}"' _n
file write fh `"}"' _n
file close fh

capture confirm file "5. output/tables/tab_robust_acled_nb2005.tex"
if _rc {
    di as error _newline "  GAGAL: tab_robust_acled_nb2005.tex tidak terbentuk"
}
else {
    di as text _newline "  tabel terkonfirmasi: 5. output/tables/tab_robust_acled_nb2005.tex"
}

di as text " "
di as text "==== DONE $S_DATE $S_TIME ===="
log close
