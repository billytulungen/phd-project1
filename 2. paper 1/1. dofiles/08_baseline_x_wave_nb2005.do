********************************************************************************
* 08_baseline_x_wave_nb2005.do
* Referee M1: the minimal, uncontroversially pre-determined controls the referee
* asked for -- 2005 BASELINE covariates INTERACTED WITH WAVE indicators, allowing
* villages with different initial characteristics to follow different flexible
* trends, with NO post-baseline time-varying controls. Does the absorbing ATT
* survive, and is the pre-trend clean, under this specification?
* Absorbing windowed first-exposure design. Log only.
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
log using "2. log/08_baseline_x_wave_nb2005.log", replace text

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
drop if g_wave == 2
gen byte D_treat = (wave_num >= g_wave & g_wave > 0)

* ---- 2005 baseline (pre-determined) covariate levels, one per village ----
local rawvars pop n_hh any_hh_elec rd_asph internet police n_puskesmas n_schl_prm dist_district_cap
foreach v of local rawvars {
    capture drop _tmp
    gen double _tmp = `v' if wave_num == 2
    bysort village_code (_tmp): egen double b05_`v' = max(_tmp)
    drop _tmp
}
* keep villages with non-missing 2005 baseline on all vars
egen _miss = rowmiss(b05_*)
di as text "villages dropped for missing 2005 baseline: "
count if _miss>0
drop if _miss>0
drop _miss

di as text _newline "==== (1) ATT with baseline-2005 covariates x wave FE (no time-varying controls) ===="
reghdfe conflict_any D_treat i.wave_num#c.(b05_pop b05_n_hh b05_any_hh_elec b05_rd_asph b05_internet b05_police b05_n_puskesmas b05_n_schl_prm b05_dist_district_cap), ///
    absorb(village_code wave_num) vce(cluster village_code)
di as text "  D_treat = " %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat] "  N=" e(N)

di as text _newline "==== (2) PRE-TREND: add pre-period leads, test jointly ===="
gen rel = wave_num - g_wave if g_wave > 0
gen byte Tm2 = (rel == -2)
gen byte Tm3 = (rel <= -3) & !missing(rel)
* reference = Tm1 (rel==-1) and all post captured by D_treat
reghdfe conflict_any D_treat Tm2 Tm3 i.wave_num#c.(b05_pop b05_n_hh b05_any_hh_elec b05_rd_asph b05_internet b05_police b05_n_puskesmas b05_n_schl_prm b05_dist_district_cap), ///
    absorb(village_code wave_num) vce(cluster village_code)
di as text "  D_treat = " %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat]
di as text "  Tm2     = " %8.4f _b[Tm2] "  SE=" %7.4f _se[Tm2] "  p=" %6.4f (2*ttail(e(df_r),abs(_b[Tm2]/_se[Tm2])))
di as text "  Tm3     = " %8.4f _b[Tm3] "  SE=" %7.4f _se[Tm3] "  p=" %6.4f (2*ttail(e(df_r),abs(_b[Tm3]/_se[Tm3])))
test Tm2 Tm3
di as text "  Joint pre-trend F-test p = " %6.4f r(p)

di as text _newline "==== (3) same for definition-consistent warga ===="
reghdfe conflict_warga D_treat Tm2 Tm3 i.wave_num#c.(b05_pop b05_n_hh b05_any_hh_elec b05_rd_asph b05_internet b05_police b05_n_puskesmas b05_n_schl_prm b05_dist_district_cap), ///
    absorb(village_code wave_num) vce(cluster village_code)
di as text "  warga D_treat = " %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat]
test Tm2 Tm3
di as text "  warga joint pre-trend F-test p = " %6.4f r(p)

di as text _newline "==== DONE $S_DATE $S_TIME ===="
log close
