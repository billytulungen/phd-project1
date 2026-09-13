* [2026-07-28] $ctrl_base diganti kontrol BASELINE (bad-control fix);
* sumber data -> analysis_panel_nb2005.dta. Lihat
* quality_reports/2026-07-28_primary_spec_RESOLUTION.md
********************************************************************************
* 10_eventstudy_estcomp_figs_nb2005.do
* (1) REGENERATES fig_eventstudy_csdid_nb2005.pdf as a TRUE event study
*     (event-time Tm4..Tp4, composite outcome conflict_any, pre-treatment
*     visible). The previous saved figure was a stale group-ATT plot of the
*     warga outcome that did not match the paper caption.
* (2) fig_estimator_comparison_nb2005.pdf: forest plot of the 8 verified
*     estimates in tab_estimator_comparison.tex (7 original + BJS imputation).
* (Brace-free.) Output: 2. log/10_eventstudy_estcomp_figs_nb2005.log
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
log using "2. log/10_eventstudy_estcomp_figs_nb2005.log", replace text

di as text "==== Event-study + estimator-comparison figures ===="
di as text " Date: $S_DATE $S_TIME"

* Controls (2026-07-17): pop/n_hh dropped -- absent from raw PODES 2014+ (BPS stopped
* disseminating them), so they were fabricated zeros and are now honestly missing.
* Puskesmas count -> binary pusk_avail: PODES 2008 has no count (r604d_3/e_3 do not
* exist), so L_n_puskesmas alone deletes wave 2011. See session log 2026-07-17.
global ctrl_base "b0_any_hh_elec b0_rd_asph b0_internet b0_police b0_pusk_avail b0_n_schl_prm b0_dist_district_cap"

* ================= build absorbing windowed panel =================
use "4. cleandata/analysis_panel_nb2005.dta", clear
keep if in_sample == 1
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024
drop if g_wave == 2

* ================= (1) CS(2021) event study, composite outcome =================
di as text " "
di as text "==== csdid conflict_any (with controls) ===="
set seed 42
* [2026-09-13] long2 DITAMBAHKAN. Spesifikasi CS(2021) primer di
* 08_analysis_csdid_nb2005.do memakai long2, yaitu basis tetap di g-1. Tanpa
* opsi itu csdid memakai basis berjalan, sehingga pra-periode yang dihasilkan
* bukan besaran yang sama: run tanpa long2 memberi Pre_avg +0.0159 (p=0.0001)
* untuk komposit sementara spesifikasi primer memberi -0.0077 (p=0.33). Nilai
* pertama itulah yang tercetak di catatan figur dan di tabel, padahal captionnya
* menyebut konvensi long2.
csdid conflict_any $ctrl_base, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet long2
di as text "  csdid N = " e(N)

di as text "==== estat event (dynamic ATTs, pre + post) ===="
estat event
mat _ev = r(table)
di as text "  Pre_avg  = " %9.6f _ev[1,1] "  SE=" %8.6f _ev[2,1] "  p=" %6.4f _ev[4,1]
di as text "  Post_avg = " %9.6f _ev[1,2] "  SE=" %8.6f _ev[2,2] "  p=" %6.4f _ev[4,2]

* The pre-trend p in the note is COMPUTED (fix 2026-07-20). It was hardcoded as
* "p = 0.71", a pre-data-layer-fix value, so the regenerated figure carried a stale
* number baked into the PDF where no sweep of main.tex could ever catch it.
local pre_p : display %4.2f _ev[4,1]
local pre_p = trim("`pre_p'")

csdid_plot, ///
    xtitle("PODES waves relative to first MMI{&ge}VI exposure") ///
    ytitle("ATT on P(any communal conflict)") ///
    title("CS(2021) Event Study: Composite Communal Conflict") ///
    subtitle("nb2005 primary baseline; window-aligned first exposure") ///
    note("csdid dripw, not-yet-treated controls, wave-ordinal time. 95% CI." ///
         "Pre-treatment periods left of dashed line; aggregate pre-trend p = `pre_p'.") ///
    yline(0, lcolor(gs8) lpattern(solid)) ///
    xline(-0.5, lcolor(red) lpattern(dash)) ///
    graphregion(color(white)) bgcolor(white)
graph export "5. output/figures/fig_eventstudy_csdid_nb2005.pdf", replace
di as text "  Saved: fig_eventstudy_csdid_nb2005.pdf"

* ================= (2) estimator-comparison forest plot =================
* Verified numbers matching tab_estimator_comparison.tex (rows 1-3,5-8) plus the
* BJS imputation estimator (Borusyak-Jaravel-Spiess 2024; Roth et al. 2023 Table 2),
* from diag_roth2023_bjs_nb2005.log 2026-07-21 (controls, N=217,777).
* NOTE 2026-07-21: rows updated to current table values; the prior hardcode was a
* stale pre-rebuild set (TWFE -0.0194, CS -0.0117, episodic -0.0178).
*-------------------------------------------------------------------------------
* [2026-09-12] KEDELAPAN ESTIMASI DIBACA, BUKAN DIKETIK.
*
* Versi sebelumnya mengetik kedelapan titik forest sebagai konstanta dari log
* 21 Juli, dan kedelapannya sudah berbeda dari tab_estimator_comparison yang
* menurut caption figur ini digambarkannya: TWFE -0,0203 lawan -0,0213, CS
* -0,0108 lawan -0,0177, Sun-Abraham -0,0174 lawan -0,0223, dan seterusnya.
* Sumbernya kini 3. temp/estcomp_forest.csv, ditulis oleh langkah B2.6d.
*-------------------------------------------------------------------------------
capture confirm file "3. temp/estcomp_forest.csv"
if _rc {
    di as error "ERROR: 3. temp/estcomp_forest.csv tidak ada."
    di as error "  Jalankan dulu B2.6d (11_export_estimator_comparison_nb2005.do)."
    exit 601
}
import delimited "3. temp/estcomp_forest.csv", clear varnames(1) stringcols(4)
quietly count
assert r(N) == 8
quietly count if missing(b) | missing(se)
di as text "  estimasi forest terbaca = " 8 - r(N) " dari 8"
gen double lo = b - 1.96*se
gen double hi = b + 1.96*se
gen negorder = -order
label define estlbl -1 "TWFE, absorbing (controls)" ///
    -2 "TWFE, absorbing (balanced, no controls)" ///
    -3 "CS(2021) overall ATT" ///
    -4 "BJS imputation (controls)" ///
    -5 "Sun-Abraham IW, effect at t0" ///
    -6 "dCdH Effect(1), absorbing" ///
    -7 "TWFE, episodic D_interval (controls)" ///
    -8 "dCdH Effect(1), switching (episodic)"
label values negorder estlbl
twoway (rcap lo hi negorder, horizontal lcolor(navy)) ///
       (scatter negorder b, mcolor(navy) msymbol(circle)), ///
    xline(0, lcolor(gs8) lpattern(solid)) ///
    xlabel(-0.05(0.01)0) ///
    ylabel(-1(-1)-8, valuelabel angle(0) labsize(small)) ///
    ytitle("") xtitle("Estimated effect on P(any communal conflict)") ///
    title("Estimator Comparison: Eight Estimates, One Sign") ///
    subtitle("nb2005 baseline; 95% confidence intervals") ///
    legend(off) graphregion(color(white)) bgcolor(white)
graph export "5. output/figures/fig_estimator_comparison_nb2005.pdf", replace
di as text "  Saved: fig_estimator_comparison_nb2005.pdf"

di as text " "
di as text "==== DONE $S_DATE $S_TIME ===="
log close
