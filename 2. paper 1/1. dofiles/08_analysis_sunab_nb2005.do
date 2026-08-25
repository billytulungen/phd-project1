********************************************************************************
* 08_analysis_sunab_nb2005.do
* Sun & Abraham (2021) interaction-weighted event study — nb2005 baseline
* (heterogeneity-robust cross-check of CS(2021) csdid). Requires eventstudyinteract + avar.
*
* Treatment: WINDOW-ALIGNED FIRST EXPOSURE (identical cohort to csdid), from
*   08_build_firstexp_windowed_nb2005.do. Same absorbing first-exposure design;
*   drops always-treated (first observed at wave 2005). Never-treated = control.
*
* Outcomes side by side: conflict_warga (PRIMARY, definition-consistent) + conflict_any.
* Spec: NO controls (baseline wave has no lagged controls; matches dCdH). Village
*   + year FE; cluster village. Window: leads Tm3(<=-3), Tm2; ref=-1; lags Tp0..Tp2, Tp3(>=3).
* Output: 2. log/08_analysis_sunab_nb2005.log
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
log using "2. log/08_analysis_sunab_nb2005.log", replace text

di as text "========================================================"
di as text " Sun & Abraham (2021) IW — nb2005 (WINDOW-ALIGNED FIRST EXPOSURE)"
di as text " Date: $S_DATE $S_TIME"
di as text "========================================================"

capture which eventstudyinteract
if _rc {
    di as error "eventstudyinteract not installed — ssc install eventstudyinteract"
    exit 111
}
capture which avar
if _rc {
    di as error "avar not installed — ssc install avar"
    exit 111
}
capture confirm file "3. temp/firstexp_windowed_nb2005.dta"
if _rc {
    di as error "Missing 3. temp/firstexp_windowed_nb2005.dta — run 08_build_firstexp_windowed_nb2005.do"
    exit 601
}

* ── Load panel + merge window-aligned cohort ─────────────────────────────────
use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
di as text "N in_sample: " _N

merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate

xtset village_code year_podes
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024

gen cohort = g_wave                 // 2..8 for treated; missing = never treated
gen byte never_treat = missing(cohort)

di as text ""
di as text "Cohort distribution (one row per village):"
preserve
    bysort village_code: keep if _n == 1
    tab cohort, missing
restore

* Drop always-treated (cohort 2 = first observed at wave 2005, no pre-period)
count if cohort == 2 & year_podes == 2005
di as text "Always-treated villages (cohort==2) dropped: " r(N)
drop if cohort == 2

gen rel_time = wave_num - cohort
gen byte g_Tm3 = (rel_time <= -3) & !never_treat & !missing(rel_time)
gen byte g_Tm2 = (rel_time == -2) & !never_treat
gen byte g_Tp0 = (rel_time == 0)  & !never_treat
gen byte g_Tp1 = (rel_time == 1)  & !never_treat
gen byte g_Tp2 = (rel_time == 2)  & !never_treat
gen byte g_Tp3 = (rel_time >= 3)  & !never_treat & !missing(rel_time)

di as text ""
di as text "Event-time dummy sums:"
foreach v in g_Tm3 g_Tm2 g_Tp0 g_Tp1 g_Tp2 g_Tp3 {
    quietly count if `v' == 1
    di as text "  `v': " r(N)
}

* ── Sun-Abraham IW, both outcomes ────────────────────────────────────────────
foreach y in conflict_warga conflict_any {
    di as text ""
    di as text "════════════════════════════════════════════════════════"
    di as text " Sun-Abraham IW — outcome = `y'  " cond("`y'"=="conflict_warga","(PRIMARY)","(composite)")
    di as text "════════════════════════════════════════════════════════"
    di as text "  Reference period: rel_time == -1 (omitted)"
    eventstudyinteract `y' g_Tm3 g_Tm2 g_Tp0 g_Tp1 g_Tp2 g_Tp3, ///
        cohort(cohort) control_cohort(never_treat) ///
        absorb(village_code year_podes) vce(cluster village_code)
    mat b_sa = e(b_iw)
    mat V_sa = e(V_iw)
    di as text ""
    di as text "  IW coefficients (Tm* pre-trends ~0; Tp* dynamic effects):"
    local names "g_Tm3 g_Tm2 g_Tp0 g_Tp1 g_Tp2 g_Tp3"
    local i = 1
    foreach nm of local names {
        local b  = b_sa[1,`i']
        local se = sqrt(V_sa[`i',`i'])
        di as text "    `nm' = " %8.4f `b' "  SE = " %7.4f `se' "  z = " %6.2f `b'/`se'
        local ++i
    }
}

di as text ""
di as text "========================================================"
di as text " DONE: $S_DATE $S_TIME"
di as text "========================================================"
log close
