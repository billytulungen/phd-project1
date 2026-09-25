********************************************************************************
* 104b_fig_eventstudy_history_nb2005.do   (baru, 2026-09-25)
* Gambar 2 saja, dari koefisien yang disimpan 104 (3. temp/es_history_coefs.dta).
* Dipisah agar perbaikan tampilan tidak perlu menjalankan ulang estimasi 104.
* Output: 5. output/figures/fig_eventstudy_history_nb2005.pdf
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/104b_fig_eventstudy_history_nb2005.log", replace text
* ── Gambar 2 ─────────────────────────────────────────────────────────────────
use "3. temp/es_history_coefs.dta", clear
gen lo = b - 1.96*se
gen hi = b + 1.96*se
gen kx = k + cond(hist == "none", -0.08, 0.08)
foreach y in conflict_gate conflict_any {
    local ttl = cond("`y'" == "conflict_gate", "Mass-brawl gate", "Subtype composite")
    twoway (rcap lo hi kx if outcome == "`y'" & hist == "none", lcolor(gs9)) ///
           (connected b kx if outcome == "`y'" & hist == "none", lcolor(gs9) mcolor(gs9) msymbol(O) lpattern(dash) sort) ///
           (rcap lo hi kx if outcome == "`y'" & hist == "S", lcolor(black)) ///
           (connected b kx if outcome == "`y'" & hist == "S", lcolor(black) mcolor(black) msymbol(D) sort), ///
        yline(0, lcolor(gs12)) xline(-0.5, lcolor(gs12) lpattern(dot)) ///
        xlabel(-4 "{&le}-4" -3 "-3" -2 "-2" -1 "-1" 0 "0" 1 "1" 2 "{&ge}2") ///
        title("`ttl'", size(medium)) xtitle("Waves relative to first exposure") ytitle("Effect") ///
        legend(order(2 "No history control" 4 "Full pre-exposure history") rows(1) size(small) position(6)) ///
        graphregion(color(white)) name(`y', replace)
}
graph combine conflict_gate conflict_any, cols(2) graphregion(color(white)) ysize(3) xsize(7)
graph export "5. output/figures/fig_eventstudy_history_nb2005.pdf", replace
di as text "  RESULT figure 2 written"
log close
