* [2026-07-28] $ctrl_base diganti kontrol BASELINE (bad-control fix);
* sumber data -> analysis_panel_nb2005.dta. Lihat
* quality_reports/2026-07-28_primary_spec_RESOLUTION.md
********************************************************************************
* 08_notyet_only_nb2005.do
* Never-treated validity for the absorbing windowed first-exposure design (nb2005).
* Part A: baseline comparability of never-treated vs eventually-treated villages.
* Part B: NOT-YET-TREATED-ONLY robustness — drop never-treated, identify the ATT
*         purely from treatment-timing variation among eventually-treated cohorts
*         (CS(2021) with not-yet-treated controls). If the effect survives without
*         never-treated, it is not an artifact of the never-treated counterfactual.
* Both outcomes. (Brace-free — stata-mcp mishandles foreach here.)
* Output: 2. log/08_notyet_only_nb2005.log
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
log using "2. log/08_notyet_only_nb2005.log", replace text

di as text "==== Never-treated validity + not-yet-treated-only (windowed) ===="
di as text " Date: $S_DATE $S_TIME"

* Controls (2026-07-17): pop/n_hh dropped -- absent from raw PODES 2014+ (BPS stopped
* disseminating them), so they were fabricated zeros and are now honestly missing.
* Puskesmas count -> binary pusk_avail: PODES 2008 has no count (r604d_3/e_3 do not
* exist), so L_n_puskesmas alone deletes wave 2011. See session log 2026-07-17.
global ctrl_base "b0_any_hh_elec b0_rd_asph b0_internet b0_police b0_pusk_avail b0_n_schl_prm b0_dist_district_cap"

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
gen byte ever = (g_wave >= 3)
gen byte D_treat = (wave_num >= g_wave & g_wave > 0)

* ================= Part A: baseline comparability =================
di as text " "
di as text "==== Part A: never-treated (ever=0) vs eventually-treated (ever=1) ===="
di as text "  N villages by group (at wave 2005):"
count if wave_num == 2 & ever == 0
di as text "    never-treated: " r(N)
count if wave_num == 2 & ever == 1
di as text "    eventually-treated: " r(N)

di as text " "
di as text "  Baseline (2005) conflict rates:"
ttest conflict_any if wave_num == 2, by(ever)
ttest conflict_warga if wave_num == 2, by(ever)

di as text " "
di as text "  Covariate means by group (wave 2008, lagged controls observed):"
tabstat L_pop L_internet L_police L_n_puskesmas L_dist_district_cap if wave_num == 3, ///
    by(ever) statistics(mean sd) columns(statistics) format(%9.3f)

* ================= Part B: not-yet-treated-only csdid =================
di as text " "
di as text "==== Part B: NOT-YET-TREATED-ONLY (drop never-treated) ===="
drop if g_wave == 0
di as text "  N after dropping never-treated: " _N
tab g_wave if wave_num == 2

di as text " "
di as text "---- csdid conflict_any (not-yet-treated controls only) ----"
set seed 42
capture noisily csdid conflict_any $ctrl_base, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
capture noisily csdid_estat simple
capture noisily csdid_estat event

di as text " "
di as text "---- csdid conflict_warga (not-yet-treated controls only) ----"
set seed 42
capture noisily csdid conflict_warga $ctrl_base, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
capture noisily csdid_estat simple
capture noisily csdid_estat event

di as text " "
di as text "==== DONE $S_DATE $S_TIME ===="
* [2026-09-12] Pembandingnya dulu dipatok keras pada "-0.029***, -0.012", nilai
* yang sudah tidak dihasilkan panel mana pun. Sebuah baris pembanding yang
* tidak ikut berubah ketika yang dibandingkan berubah adalah jebakan, bukan
* bantuan, jadi sekarang hanya menunjuk ke sumbernya.
di as text " Bandingkan dengan spesifikasi UTAMA (memakai never-treated):"
di as text "   lihat 3. temp/preferred_nb2005.csv dan tab_staggered_nb2005.tex."
log close
