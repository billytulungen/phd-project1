********************************************************************************
* 08_bacon_absorbing_nb2005.do
* Goodman-Bacon (2021) decomposition of the ABSORBING TWFE (window-aligned
* first exposure) — diagnostic that motivates the CS/SA/dCdH battery.
* Decomposes the absorbing D_treat TWFE into (i) treated vs never-treated,
* (ii) earlier-vs-later, (iii) later-vs-earlier (the forbidden already-treated
* control comparisons). High forbidden weight => TWFE bias risk.
* Requires a strongly balanced panel + binary absorbing treatment.
* Output: 2. log/08_bacon_absorbing_nb2005.log
*         5. output/figures/fig_bacon_nb2005.pdf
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
log using "2. log/08_bacon_absorbing_nb2005.log", replace text

di as text "========================================================"
di as text " Goodman-Bacon decomposition — absorbing first exposure (windowed)"
di as text " Date: $S_DATE $S_TIME"
di as text "========================================================"

capture confirm file "3. temp/firstexp_windowed_nb2005.dta"
if _rc {
    di as error "Run 08_build_firstexp_windowed_nb2005.do first."
    exit 601
}

use "4. cleandata/podes_mmi_native_b2005.dta", clear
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

* absorbing treatment; drop always-treated (g_wave==2, no pre-period)
drop if g_wave == 2
gen byte D_treat = (wave_num >= g_wave & g_wave > 0)

* enforce strongly balanced panel (bacondecomp requirement)
xtset village_code wave_num
by village_code: gen _nw = _N
quietly count if _nw != 7
di as text "Obs in villages without all 7 waves (dropped for balance): " r(N)
drop if _nw != 7
drop _nw
xtset village_code wave_num
quietly count
di as text "Balanced sample N: " r(N) "  villages: " r(N)/7

foreach y in conflict_any conflict_warga {
    di as text ""
    di as text "════════════════════════════════════════════════════════"
    di as text " Bacon decomposition — outcome = `y'"
    di as text "════════════════════════════════════════════════════════"
    capture drop Bacon_*
    capture noisily bacondecomp `y' D_treat, ///
        gropt(title("Goodman-Bacon decomposition: `y'"))
    * aggregate weight on the forbidden 'Late vs Early' (already-treated control) term
    capture matrix Bsum = e(sumdd)
    capture matrix list e(sumdd)
    if _rc {
        di as error "  bacondecomp `y' FAILED rc=" _rc
        continue
    }
    di as text ""
    di as text "  Overall TWFE (e(twfe)) = " %8.4f e(twfe)
    * summarize weights by comparison type
    di as text "  (See component table above: 'T vs Never treated' should carry"
    di as text "   the bulk of weight; 'Later vs Earlier' is the forbidden term.)"
    if "`y'" == "conflict_any" {
        graph export "5. output/figures/fig_bacon_nb2005.pdf", replace
        di as text "  Saved: 5. output/figures/fig_bacon_nb2005.pdf"
    }
}

di as text ""
di as text "========================================================"
di as text " DONE: $S_DATE $S_TIME"
di as text "========================================================"
log close
