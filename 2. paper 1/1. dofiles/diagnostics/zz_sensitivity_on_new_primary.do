********************************************************************************
* zz_sensitivity_on_new_primary.do
* HonestDiD and Roth (2022) pre-test power on the specification that actually
* survives its own pre-trend test.
*
* WHY THIS EXISTS
* Every sensitivity number reported so far was computed on outcomes that fail
* their own pre-trend test:
*   conflict_any  joint Wald p=0.0002 full sample, p=0.0085 even without wave 2005
*   conflict_warga joint Wald p=0.014
* The one definition-consistent specification that passes is conflict_ws
* (warga | suku, both asked in every wave) estimated on waves 2008-2024:
*   joint Wald chi2(10)=14.55, p=0.1492; ATT -0.00891 (0.00441), p=0.043
*   (2. log/zz_pretrend_drop_wave2005.log, cell B2)
* Nobody has yet asked how robust THAT estimate is to violations of parallel
* trends, which is the only sensitivity question that matters for a claim the
* paper can actually make.
*
* Wave 2005 is excluded because conflict_desa was never asked in it and
* conflict_warga used a single-choice item there while 2008+ uses any-count, so
* it is the one wave where the outcome is not comparable. The exclusion is
* mechanical and ex ante, not chosen after seeing results.
*
* WHAT IS COMPUTED
*   1. CS(2021) with long2 on conflict_ws, waves 3-8, to re-derive the event study
*      that the sensitivity tools consume.
*   2. HonestDiD under relative magnitudes (M = 0, 0.5, 1, 1.5, 2) and smoothness,
*      targeting the first post-treatment period. The breakdown value is the
*      quantity to read: Rambachan and Roth benchmark conclusions at Mbar = 1,
*      i.e. post-treatment violations no larger than the largest pre-treatment
*      violation.
*   3. Roth (2022) pre-test power: the linear pre-trend slope this test detects
*      only half the time, and the bias that slope induces CONDITIONAL on having
*      passed the test. Read bias against |effect|: a ratio near or above 1 means
*      passing the pre-test buys very little.
*
* Sun-Abraham is used for the HonestDiD input because that is the estimator the
* paper's HonestDiD exhibit uses (08_honestdid_sa_nb2005.do), and because it is
* independent of the csdid long2 machinery.
*
* Output: log only.
********************************************************************************
version 19
clear all
unicode encoding set "utf-8"
set more off
capture log close
* Akar proyek: hormati variabel lingkungan PROJECT_ROOT bila diset, jika tidak
* pakai jalur penulis. Ditambahkan 2026-08-25 supaya replikator tidak perlu
* menyunting ratusan berkas. CATATAN: Stata membaca env lewat sintaks
* `: environment NAMA`; "$PROJECT_ROOT" adalah makro global Stata, bukan env.
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/zz_sensitivity_on_new_primary.log", replace text

di as text _dup(78) "="
di as text "Sensitivity on the definition-consistent primary   $S_DATE $S_TIME"
di as text _dup(78) "="

global ctrl_base "b0_any_hh_elec b0_rd_asph b0_internet b0_police b0_pusk_avail b0_n_schl_prm b0_dist_district_cap"

use "4. cleandata/analysis_panel_nb2005.dta", clear
keep if in_sample == 1
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024

capture confirm variable conflict_suku
if _rc {
    di as error "conflict_suku absent -- cannot build the definition-consistent outcome."
    exit 111
}
gen byte conflict_ws = (conflict_warga == 1 | conflict_suku == 1) if !missing(conflict_warga)
label var conflict_ws "Communal conflict, warga or suku (asked in ALL waves)"

* the exclusion that defines this specification
drop if wave_num == 2
gen g_wave_cs = g_wave
replace g_wave_cs = 0 if missing(g_wave_cs)
replace g_wave_cs = 0 if g_wave_cs == 2      // cohort 2's only pre-period is gone

quietly count
di as text "  rows (waves 2008-2024): " r(N)
quietly summarize conflict_ws
di as text "  base rate conflict_ws  : " %7.5f r(mean)

* ── 1. CS(2021), long2 ────────────────────────────────────────────────────────
di as text _newline(2) _dup(78) "-"
di as text "CS(2021) on conflict_ws, waves 3-8"
di as text _dup(78) "-"
set seed 42
capture noisily csdid conflict_ws $ctrl_base, ///
    ivar(village_code) time(wave_num) gvar(g_wave_cs) method(dripw) notyet long2
if !_rc {
    di as text "  N = " e(N)
    quietly csdid_estat simple
    matrix S = r(table)
    di as text "  ATT       = " %10.6f S[1,1] "  se=" %9.6f S[2,1] "  p=" %6.4f S[4,1]
    quietly csdid_estat event
    matrix E = r(table)
    di as text "  Pre_avg   = " %10.6f E[1,1] "  p=" %6.4f E[4,1]
    quietly estat pretrend
    di as text "  jointWald = " %9.4f r(chi2) "  df=" r(df) "  p=" %6.4f r(pchi2)
}

* ── 2. Sun-Abraham event study, then HonestDiD ────────────────────────────────
di as text _newline(2) _dup(78) "-"
di as text "Sun-Abraham event study -> HonestDiD"
di as text _dup(78) "-"
gen cohort = g_wave
replace cohort = . if cohort == 2
gen byte never_treat = missing(cohort)
gen rel_time = wave_num - cohort
gen byte g_Tm3 = (rel_time <= -3) & !never_treat & !missing(rel_time)
gen byte g_Tm2 = (rel_time == -2) & !never_treat
gen byte g_Tp0 = (rel_time ==  0) & !never_treat
gen byte g_Tp1 = (rel_time ==  1) & !never_treat
gen byte g_Tp2 = (rel_time ==  2) & !never_treat
gen byte g_Tp3 = (rel_time >=  3) & !never_treat & !missing(rel_time)

capture noisily eventstudyinteract conflict_ws g_Tm3 g_Tm2 g_Tp0 g_Tp1 g_Tp2 g_Tp3, ///
    cohort(cohort) control_cohort(never_treat) absorb(village_code year_podes) vce(cluster village_code)
if _rc {
    di as error "  eventstudyinteract FAILED rc=" _rc
    log close
    exit
}
matrix b_iw = e(b_iw)
matrix V_iw = e(V_iw)
di as text "  SA N = " e(N)
di as text "  Tm2 = " %9.6f b_iw[1,2] "  Tp0 = " %9.6f b_iw[1,3] "  Tp1 = " %9.6f b_iw[1,4]

* l_vec targets the first post-treatment period (position 1 of 4 post columns)
matrix lvec = (1 \ 0 \ 0 \ 0)

di as text _newline "  -- RM restriction (relative magnitudes), target Tp0 --"
capture noisily honestdid, pre(1/2) post(3/6) mvec(0(0.5)2) delta(rm) ///
    b(b_iw) vcov(V_iw) l_vec(lvec)
if _rc  di as error "  honestdid RM failed rc=" _rc

di as text _newline "  -- SD restriction (smoothness), target Tp0 --"
capture noisily honestdid, pre(1/2) post(3/6) mvec(0(0.005)0.03) delta(sd) ///
    b(b_iw) vcov(V_iw) l_vec(lvec)
if _rc  di as error "  honestdid SD failed rc=" _rc

* ── 3. Roth (2022) pre-test power ─────────────────────────────────────────────
di as text _newline(2) _dup(78) "-"
di as text "Roth (2022) pre-test power on the same event study"
di as text _dup(78) "-"
local npre = 2
capture noisily pretrends, power(0.50) numpre(`npre') b(b_iw) v(V_iw)
if !_rc {
    local slope50 = r(slope)
    di as text "  slope detected with 50% power = " %9.6f `slope50'
    capture noisily pretrends, slope(`slope50') numpre(`npre') b(b_iw) v(V_iw)
    if !_rc {
        matrix PT = r(results)
        di as text "  conditional bias at Tp0      = " %9.6f PT[1,3]
        di as text "  observed Tp0                 = " %9.6f b_iw[1,3]
        di as text "  ratio |bias / effect|        = " %6.2f abs(PT[1,3]/b_iw[1,3])
    }
}
else di as error "  pretrends failed rc=" _rc

di as text _newline(2) _dup(78) "="
di as text "Read the RM breakdown against Mbar=1. Read the Roth ratio against 1."
di as text _dup(78) "="
log close
