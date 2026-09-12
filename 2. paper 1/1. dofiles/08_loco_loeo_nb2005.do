********************************************************************************
* 08_loco_loeo_nb2005.do
* LEAVE-ONE-COHORT-OUT (drop each cohort G3..G8) and LEAVE-ONE-EVENT-OUT
* (drop villages whose FIRST exposure comes from one major earthquake) for
* the Q1 cohort-dependence concern. csdid, dripw, notyet, NO CONTROLS so all
* six cohorts are estimable (mirrors the no-controls benchmark, simple ATT
* -0.019***). Event attribution from gis/08_build_firstexp_loeo_lowint.py.
* (Brace-free.) Output: 2. log/08_loco_loeo_nb2005.log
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
log using "2. log/08_loco_loeo_nb2005.log", replace text

di as text "==== LOCO + LOEO battery (no controls, all cohorts) ===="
di as text " Date: $S_DATE $S_TIME"

import delimited "3. temp/firstexp_loeo_nb2005.csv", clear stringcols(1)
rename g_wave6 g_wave_chk
tempfile loeo
save `loeo'

use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
merge m:1 id_parent_2003 using `loeo', keep(master match) nogenerate
replace event_group = "never" if missing(event_group)

* cross-check python attribution vs existing g_wave build
quietly count if g_wave > 0 & !missing(g_wave_chk) & g_wave != g_wave_chk
di as text "  CHECK g_wave mismatch (python vs dta): " r(N)

gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024
drop if g_wave == 2
tempfile base
save `base'

* ================= baseline (full sample, no controls) =================
di as text " "
di as text "==== RUN baseline_full ===="
set seed 42
csdid conflict_any, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
csdid_estat simple
mat RS = r(table)
local att_full = el(RS,1,1)
local se_full  = el(RS,2,1)
local p_full   = el(RS,4,1)
local N_full   = e(N)
di as text "  RESULT baseline_full: ATT=" %8.4f el(RS,1,1) " SE=" %7.4f el(RS,2,1) " p=" %6.4f el(RS,4,1) " N=" e(N)

* [2026-09-12] DIPERBAIKI. Baris GAverage dari csdid_estat group BUKAN rata-rata
* sederhana. Di csdid_estat.ado, csdid_group menghitung rx1=rowsum(bw:*iii):/rowsum(iii)
* lalu rx1=rx1':/sum(rx1) dan xbb=rx1*bbb, yaitu rata-rata ATT(g) yang DITIMBANG
* pangsa kohort. Melaporkannya sebagai "equal-weight" justru menghapus isi ujinya:
* pertanyaannya adalah apakah hasil utama artefak pembobotan, dan statistik yang
* dipakai untuk menjawab memakai pembobotan yang sama.
*
* Rata-rata setara yang sebenarnya dihitung di sini dari r(bb) dan r(vv), yakni
* vektor ATT(g) dan kovariansnya, dengan bobot 1/K dan SE delta method. Baris
* GAverage tetap dilaporkan, dengan namanya yang benar.
csdid_estat group
mat RG = r(table)
mat GB = r(bb)
mat GV = r(vv)
local kg = colsof(GB)
di as text "  kohort dalam rata-rata = `kg'"
assert `kg' >= 2
mat W    = J(1, `kg', 1/`kg')
mat EQB  = W * GB'
mat EQV  = W * GV * W'
local att_eq = EQB[1,1]
local se_eq  = sqrt(EQV[1,1])
local p_eq   = 2*normal(-abs(`att_eq'/`se_eq'))
local att_gw = el(RG,1,1)
local se_gw  = el(RG,2,1)
local p_gw   = el(RG,4,1)
di as text "  RESULT cohortshare_weighted_avg (GAverage): ATT=" %8.4f `att_gw' " SE=" %7.4f `se_gw' " p=" %6.4f `p_gw'
di as text "  RESULT equal_weight_avg (1/K, delta method): ATT=" %8.4f `att_eq' " SE=" %7.4f `se_eq' " p=" %6.4f `p_eq'

* ================= LOCO: drop each cohort =================
use `base', clear
drop if g_wave == 3
di as text "==== RUN loco_G3 ===="
set seed 42
csdid conflict_any, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
csdid_estat simple
mat RS = r(table)
local att_G3 = el(RS,1,1)
local se_G3  = el(RS,2,1)
local p_G3   = el(RS,4,1)
local N_G3   = e(N)
di as text "  RESULT loco_G3: ATT=" %8.4f el(RS,1,1) " SE=" %7.4f el(RS,2,1) " p=" %6.4f el(RS,4,1) " N=" e(N)

use `base', clear
drop if g_wave == 4
di as text "==== RUN loco_G4_padangcohort ===="
set seed 42
csdid conflict_any, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
csdid_estat simple
mat RS = r(table)
local att_G4 = el(RS,1,1)
local se_G4  = el(RS,2,1)
local p_G4   = el(RS,4,1)
local N_G4   = e(N)
di as text "  RESULT loco_G4: ATT=" %8.4f el(RS,1,1) " SE=" %7.4f el(RS,2,1) " p=" %6.4f el(RS,4,1) " N=" e(N)

use `base', clear
drop if g_wave == 5
di as text "==== RUN loco_G5 ===="
set seed 42
csdid conflict_any, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
csdid_estat simple
mat RS = r(table)
local att_G5 = el(RS,1,1)
local se_G5  = el(RS,2,1)
local p_G5   = el(RS,4,1)
local N_G5   = e(N)
di as text "  RESULT loco_G5: ATT=" %8.4f el(RS,1,1) " SE=" %7.4f el(RS,2,1) " p=" %6.4f el(RS,4,1) " N=" e(N)

use `base', clear
drop if g_wave == 6
di as text "==== RUN loco_G6_positivecohort ===="
set seed 42
csdid conflict_any, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
csdid_estat simple
mat RS = r(table)
local att_G6 = el(RS,1,1)
local se_G6  = el(RS,2,1)
local p_G6   = el(RS,4,1)
local N_G6   = e(N)
di as text "  RESULT loco_G6: ATT=" %8.4f el(RS,1,1) " SE=" %7.4f el(RS,2,1) " p=" %6.4f el(RS,4,1) " N=" e(N)

use `base', clear
drop if g_wave == 7
di as text "==== RUN loco_G7 ===="
set seed 42
csdid conflict_any, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
csdid_estat simple
mat RS = r(table)
local att_G7 = el(RS,1,1)
local se_G7  = el(RS,2,1)
local p_G7   = el(RS,4,1)
local N_G7   = e(N)
di as text "  RESULT loco_G7: ATT=" %8.4f el(RS,1,1) " SE=" %7.4f el(RS,2,1) " p=" %6.4f el(RS,4,1) " N=" e(N)

use `base', clear
drop if g_wave == 8
di as text "==== RUN loco_G8 ===="
set seed 42
csdid conflict_any, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
csdid_estat simple
mat RS = r(table)
local att_G8 = el(RS,1,1)
local se_G8  = el(RS,2,1)
local p_G8   = el(RS,4,1)
local N_G8   = e(N)
di as text "  RESULT loco_G8: ATT=" %8.4f el(RS,1,1) " SE=" %7.4f el(RS,2,1) " p=" %6.4f el(RS,4,1) " N=" e(N)

* ================= LOEO: drop villages first-exposed by each major event ====
use `base', clear
drop if event_group == "yogya2006"
di as text "==== RUN loeo_yogya2006 ===="
set seed 42
csdid conflict_any, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
csdid_estat simple
mat RS = r(table)
di as text "  RESULT loeo_yogya2006: ATT=" %8.4f el(RS,1,1) " SE=" %7.4f el(RS,2,1) " p=" %6.4f el(RS,4,1) " N=" e(N)

use `base', clear
drop if event_group == "padang2009"
di as text "==== RUN loeo_padang2009 ===="
set seed 42
csdid conflict_any, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
csdid_estat simple
mat RS = r(table)
di as text "  RESULT loeo_padang2009: ATT=" %8.4f el(RS,1,1) " SE=" %7.4f el(RS,2,1) " p=" %6.4f el(RS,4,1) " N=" e(N)

use `base', clear
drop if event_group == "lombok2018"
di as text "==== RUN loeo_lombok2018 ===="
set seed 42
csdid conflict_any, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
csdid_estat simple
mat RS = r(table)
di as text "  RESULT loeo_lombok2018: ATT=" %8.4f el(RS,1,1) " SE=" %7.4f el(RS,2,1) " p=" %6.4f el(RS,4,1) " N=" e(N)

use `base', clear
drop if event_group == "palu2018"
di as text "==== RUN loeo_palu2018 ===="
set seed 42
csdid conflict_any, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
csdid_estat simple
mat RS = r(table)
di as text "  RESULT loeo_palu2018: ATT=" %8.4f el(RS,1,1) " SE=" %7.4f el(RS,2,1) " p=" %6.4f el(RS,4,1) " N=" e(N)

use `base', clear
drop if event_group == "cianjur2022"
di as text "==== RUN loeo_cianjur2022 ===="
set seed 42
csdid conflict_any, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
csdid_estat simple
mat RS = r(table)
di as text "  RESULT loeo_cianjur2022: ATT=" %8.4f el(RS,1,1) " SE=" %7.4f el(RS,2,1) " p=" %6.4f el(RS,4,1) " N=" e(N)

* ── LaTeX table export ────────────────────────────────────────────────────────
* Rows are separate csdid models (samples), columns are ATT/SE/p/N -- a
* "one-model-per-row" layout, not the standard one-coefficient-per-row esttab
* layout, so built directly with file write (as in 11_export_staggered_windowed).
local rows "full G3 G4 G5 G6 G7 G8"
foreach r of local rows {
    local star_`r' = cond(`p_`r''<0.01,"***",cond(`p_`r''<0.05,"**",cond(`p_`r''<0.1,"*","")))
}
local star_eq = cond(`p_eq'<0.01,"***",cond(`p_eq'<0.05,"**",cond(`p_eq'<0.1,"*","")))
local star_gw = cond(`p_gw'<0.01,"***",cond(`p_gw'<0.05,"**",cond(`p_gw'<0.1,"*","")))

capture file close fh
file open fh using "5. output/tables/tab_loco_nb2005.tex", write replace
file write fh "% Auto-generated by 08_loco_loeo_nb2005.do." _n
file write fh "% csdid dripw notyet, NO controls (all six cohorts estimable), simple ATT." _n
file write fh "% Equal-weight average = mean 1/K atas ATT(g) dari r(bb)/r(vv), SE delta method." _n
file write fh "% Cohort-share weighted = baris GAverage csdid_estat group (BUKAN rata-rata sederhana)." _n
file write fh "\def\sym#1{\ifmmode^{#1}\else\(^{#1}\)\fi}" _n
file write fh "\begin{tabular}{lcccc}" _n
file write fh "\toprule" _n
file write fh "Sample & ATT & SE & \(p\) & \(N\) \\" _n
file write fh "\midrule" _n
file write fh "Full sample (no-controls benchmark) & \(" %7.4f (`att_full') "\)\sym{`star_full'} & (\(" %6.4f (`se_full') "\)) & \(" %5.3f (`p_full') "\) & " %9.0fc (`N_full') " \\" _n
file write fh "\addlinespace" _n
file write fh "\multicolumn{5}{l}{\textit{Leave-one-cohort-out}} \\" _n
file write fh "Drop G3 (2008) & \(" %7.4f (`att_G3') "\)\sym{`star_G3'} & (\(" %6.4f (`se_G3') "\)) & \(" %5.3f (`p_G3') "\) & " %9.0fc (`N_G3') " \\" _n
file write fh "Drop G4 (2011; Padang cohort) & \(" %7.4f (`att_G4') "\)\sym{`star_G4'} & (\(" %6.4f (`se_G4') "\)) & \(" %5.3f (`p_G4') "\) & " %9.0fc (`N_G4') " \\" _n
file write fh "Drop G5 (2014) & \(" %7.4f (`att_G5') "\)\sym{`star_G5'} & (\(" %6.4f (`se_G5') "\)) & \(" %5.3f (`p_G5') "\) & " %9.0fc (`N_G5') " \\" _n
file write fh "Drop G6 (2018; positive cohort) & \(" %7.4f (`att_G6') "\)\sym{`star_G6'} & (\(" %6.4f (`se_G6') "\)) & \(" %5.3f (`p_G6') "\) & " %9.0fc (`N_G6') " \\" _n
file write fh "Drop G7 (2021) & \(" %7.4f (`att_G7') "\)\sym{`star_G7'} & (\(" %6.4f (`se_G7') "\)) & \(" %5.3f (`p_G7') "\) & " %9.0fc (`N_G7') " \\" _n
file write fh "Drop G8 (2024) & \(" %7.4f (`att_G8') "\)\sym{`star_G8'} & (\(" %6.4f (`se_G8') "\)) & \(" %5.3f (`p_G8') "\) & " %9.0fc (`N_G8') " \\" _n
file write fh "Cohort-share weighted average & \(" %7.4f (`att_gw') "\)\sym{`star_gw'} & (\(" %6.4f (`se_gw') "\)) & \(" %5.3f (`p_gw') "\) & --- \\" _n
file write fh "Equal-weight cohort average & \(" %7.4f (`att_eq') "\)\sym{`star_eq'} & (\(" %6.4f (`se_eq') "\)) & \(" %5.3f (`p_eq') "\) & --- \\" _n
file write fh "\bottomrule" _n
file write fh "\multicolumn{5}{p{0.92\textwidth}}{\footnotesize \textit{Notes:} CS(2021)" _n
file write fh "simple ATT (Callaway--Sant'Anna, doubly-robust, not-yet-treated controls," _n
file write fh "wave-ordinal time), outcome: any communal conflict, no controls so that all six" _n
file write fh "cohorts are estimable; the with-controls headline ATT is reported in" _n
file write fh "Table~\ref{tab:staggered_nb2005} and the no-controls full-sample benchmark" _n
file write fh "here is \(" %7.4f (`att_full') "\)\sym{`star_full'}. Each row drops one treatment cohort at a time" _n
file write fh "(the treated villages of that cohort are removed). This is a leave-one-cohort" _n
file write fh "check, not a clean leave-one-event check: a single first-exposure cohort can" _n
file write fh "bundle more than one earthquake (the 2018 Lombok and Palu events both fall in" _n
file write fh "G7), so dropping a cohort can remove more than one event. The last two rows" _n
file write fh "separate two ways of averaging the same six cohort ATT(g)s. The cohort-share" _n
file write fh "weighted average is csdid\_estat group's GAverage row, which weights each" _n
file write fh "cohort by its share of treated units. The equal-weight average gives every" _n
file write fh "cohort weight 1/6 and is computed from the cohort ATT vector and its" _n
file write fh "covariance matrix, with a delta-method standard error; it is the row that" _n
file write fh "speaks to whether the pooled estimate is a cohort-weighting artifact." _n
file write fh "SE clustered at village level." _n
file write fh " \sym{*} p\(<\)0.1, \sym{**} p\(<\)0.05, \sym{***} p\(<\)0.01.}\\" _n
file write fh "\end{tabular}" _n
file close fh

capture confirm file "5. output/tables/tab_loco_nb2005.tex"
if _rc {
    di as error _newline "  GAGAL: tab_loco_nb2005.tex tidak terbentuk"
}
else {
    di _newline "  tabel terkonfirmasi: 5. output/tables/tab_loco_nb2005.tex"
}

di as text " "
di as text "==== DONE $S_DATE $S_TIME ===="
log close
