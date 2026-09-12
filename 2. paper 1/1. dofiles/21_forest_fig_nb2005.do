********************************************************************************
* 21_forest_fig_nb2005.do
* Referee (main51): Figure 6 must show the treated-village-weighted estimate
* (-0.0192) and make the individual earthquakes legible (onset year, cohort size).
* Rebuilds fig_event_forest_nb2005.pdf from the saved per-event estimates: one row
* per earthquake, ordered by treated-cohort size, marker area proportional to
* cohort, 95% CI whiskers, a dashed line at the pooled (variance-weighted) -0.0172,
* and a solid line with a shaded band at the treated-village-weighted -0.0192
* [event-level bootstrap 95% CI -0.039, +0.0004].
* Input:  3. temp/stacked_event_specific.dta
* Output: 5. output/figures/fig_event_forest_nb2005.pdf (+ copy to 6. paper/figures/)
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
log using "2. log/21_forest_fig_nb2005.log", replace text

* The event count is echoed below from the data, not asserted here: this header
* read "(26 events)" while the file held 19 (fixed 2026-08-12).
di as text "==== Forest figure — $S_DATE $S_TIME ===="

use "3. temp/stacked_event_specific.dta", clear
count
local NE = r(N)
di as text "  events = " r(N)

* region labels (nearest USGS place + event year), merged on stackid
preserve
    import delimited "3. temp/event_region_labels.csv", clear varnames(1) stringcols(2)
    rename stack_id stackid
    tempfile rl
    save `rl'
restore
merge 1:1 stackid using `rl', keep(master match) nogenerate

* 95% CI per event
gen lo = b_event - 1.96*se_event
gen hi = b_event + 1.96*se_event

* order by treated-cohort size (largest events at top)
gsort -n_treat_event
gen row = _N - _n + 1                      // largest cohort -> highest row
* marker area proportional to cohort (sqrt for visual area)
summ n_treat_event
gen msz = 1.0 + 3.0*sqrt(n_treat_event/r(max))

* y-axis label: region 'YY (cohort size shown by marker area; see caption)
gen yy = string(mod(ev_year, 100), "%02.0f")
gen ylab = region_short + " '" + yy
replace ylab = "Event '" + yy if missing(region_short) | region_short == ""
capture label drop rowlab
local NN = _N
forvalues i = 1/`NN' {
    local rv = row[`i']
    local lv = ylab[`i']
    label define rowlab `rv' "`lv'", modify
}
label values row rowlab

* Summary lines. These used to be hardcoded at tvw=-0.0179 with CI [-0.0364, 0.0004],
* values that predated the 2026-08-09 Tier-B re-run: the drawn interval contained zero
* while the actual bootstrap interval excludes it, so the figure understated the
* result it was citing (found 2026-08-12). They are now read from the bootstrap's own
* output file, and the do-file refuses to draw stale reference lines silently.
* [2026-09-12] Garis navy dulu juga dipatok keras, di -0.0172. Perbaikan
* 2026-08-12 di atas hanya menyentuh garis maroon, sehingga cacat yang sama
* tertinggal pada pasangannya: 13_stacked_event menghasilkan -0.0257 dan tabel
* tab_event_inference memuat angka itu, sementara gambar menggambar -0.0172 dan
* keterangannya di naskah menulis -0.0237. Tiga nilai untuk satu garis. Kini
* dibaca dari kontribusi 13, dengan kegagalan keras kalau berkasnya tidak ada.
capture confirm file "3. temp/tab_evinf_panelA_stacked.dta"
if _rc {
    di as error "  3. temp/tab_evinf_panelA_stacked.dta missing:"
    di as error "  run 13_stacked_event_nb2005.do before this file."
    log close
    exit 601
}
preserve
    use "3. temp/tab_evinf_panelA_stacked.dta", clear
    qui count if roworder == 1
    assert r(N) == 1
    qui summarize estimate if roworder == 1, meanonly
    local pooled = r(mean)
restore
di as text "  garis pooled dari 13_stacked_event: " %8.5f `pooled'

capture confirm file "3. temp/tab_evinf_panelA_bootstrap.dta"
if _rc {
    di as error "  3. temp/tab_evinf_panelA_bootstrap.dta missing:"
    di as error "  run 20_event_bootstrap_nb2005.do before this file."
    log close
    exit 601
}
preserve
    use "3. temp/tab_evinf_panelA_bootstrap.dta", clear
    local tvw    = estimate[1]
    local tvw_lo = cilo[1]
    local tvw_hi = cihi[1]
    local tvw_ne = events[1]
restore
di as text "  reference lines from 20_event_bootstrap: tvw=" %8.5f `tvw' ///
    "  CI [" %8.5f `tvw_lo' ", " %8.5f `tvw_hi' "]  events=" `tvw_ne'
if `tvw_ne' != `NE' {
    di as error "  WARNING: forest plots `NE' events but the bootstrap used `tvw_ne'."
}

twoway ///
    (rspike lo hi row, horizontal lcolor(gs9) lwidth(thin)) ///
    (scatter row b_event [aw=msz], mcolor(navy%70) msymbol(circle)), ///
    yscale(range(0.5 `=`NE'+0.5')) ylabel(1(1)`NE', valuelabel labsize(vsmall) angle(0)) ///
    ytitle("") xtitle("Effect on communal conflict (probability)", size(medium)) ///
    xline(0, lcolor(gs8) lpattern(solid)) ///
    xline(`pooled', lcolor(navy) lpattern(dash)) ///
    xline(`tvw', lcolor(maroon) lpattern(solid) lwidth(medthick)) ///
    xline(`tvw_lo' `tvw_hi', lcolor(maroon%40) lpattern(shortdash)) ///
    xlabel(-0.20(0.10)0.10, labsize(medsmall) format(%4.2f)) ///
    legend(order(2 "Per-earthquake estimate (marker area {&prop} treated cohort)") ///
        size(small) position(6) rows(1) region(lstyle(none))) ///
    graphregion(color(white) margin(l=20 r=4 t=3 b=3)) plotregion(color(white)) ///
    ysize(8) xsize(8.5)

graph export "5. output/figures/fig_event_forest_nb2005.pdf", replace

di as text "  wrote fig_event_forest_nb2005.pdf (copy to 6. paper/figures/ done in shell)"
di as text "21_forest_fig_nb2005.do DONE $S_DATE $S_TIME"
log close
