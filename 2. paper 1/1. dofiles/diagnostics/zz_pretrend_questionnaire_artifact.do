********************************************************************************
* zz_pretrend_questionnaire_artifact.do
* Is the CS(2021) joint pre-trend rejection an earthquake story or a
* questionnaire story?
*
* MOTIVATION. Earthquakes cannot be anticipated, so a genuine differential
* pre-trend in villages that are later struck is hard to rationalise. A
* mechanical explanation exists and is verifiable in the data:
*
*   conflict_desa has ZERO non-missing observations in wave 2005 -- PODES 2005
*   did not ask it. Verified on podes_mmi_p2005_b2005.dta, in_sample==1:
*     wave 2005: warga 0.01799, desa  n=0 , suku 0.00062 -> conflict_any 0.02394
*     wave 2008: warga 0.01629, desa 0.01269, suku 0.00067 -> conflict_any 0.02697
*
*   conflict_any is the composite, so in 2005 it is missing a component worth
*   about 0.013 -- more than half the size of the outcome itself.
*
*   Wave 2005 is the FIRST wave of the estimation panel, so it sits in the
*   pre-period of EVERY cohort, but with a share that falls monotonically with
*   cohort: cohort 2008 has one pre-period and it is the truncated wave; cohort
*   2011 has two, one truncated; cohort 2014 has three, one truncated. Under
*   CS(2021) with not-yet-treated controls, a definitional difference whose
*   weight varies across cohorts enters as an apparent differential trend.
*
* TEST. Rebuild a composite that is defined IDENTICALLY in every wave --
* warga and suku only, dropping the component the 2005 questionnaire lacks --
* and re-run the same csdid specification. If the pre-trend rejection is a
* questionnaire artifact, it should weaken sharply on the consistent composite
* while the post-treatment ATT stays in the same region.
*
* This drops no observations and changes no sample: only the outcome definition.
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
log using "2. log/zz_pretrend_questionnaire_artifact.log", replace text

di as text _dup(78) "="
di as text "Pre-trend: earthquake story or questionnaire story?  $S_DATE $S_TIME"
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
gen g_wave_cs = g_wave
replace g_wave_cs = 0 if missing(g_wave_cs)

* ---- document the gap that motivates the test --------------------------------
di as text _newline "  component availability by wave (count non-missing):"
foreach v in conflict_warga conflict_desa conflict_suku conflict_any {
    capture confirm variable `v'
    if !_rc {
        di as text "   `v':"
        tabulate year_podes if !missing(`v'), matcell(cc)
    }
}

* ---- consistent composite: identical definition in every wave ---------------
capture confirm variable conflict_suku
if _rc {
    di as error "conflict_suku absent -- cannot build the consistent composite."
    exit 111
}
gen byte conflict_ws = (conflict_warga == 1 | conflict_suku == 1) if !missing(conflict_warga)
label var conflict_ws "Communal conflict, warga or suku (asked in ALL waves)"
di as text _newline "  mean conflict_ws by wave:"
tabulate year_podes, summarize(conflict_ws) means freq

* ---- same csdid spec on each outcome ----------------------------------------
* long2 is mandatory here: without it estat pretrend tests the wrong quantity
* (see 08_analysis_csdid_nb2005.do and the 2026-08-06 session log).
foreach y in conflict_any conflict_ws {
    di as text _newline(2) _dup(78) "="
    di as text " csdid — outcome = `y'"
    di as text _dup(78) "="
    set seed 42
    capture noisily csdid `y' $ctrl_base, ///
        ivar(village_code) time(wave_num) gvar(g_wave_cs) method(dripw) notyet long2
    if _rc {
        di as error "  csdid FAILED rc=" _rc
        continue
    }
    di as text "  N = " e(N)
    quietly csdid_estat simple
    matrix S = r(table)
    di as text "  ATT      = " %9.6f S[1,1] "  se=" %9.6f S[2,1] "  p=" %6.4f S[4,1]
    quietly csdid_estat event
    matrix E = r(table)
    di as text "  Pre_avg  = " %9.6f E[1,1] "  p=" %6.4f E[4,1]
    quietly estat pretrend
    di as text "  jointWald= " %9.4f r(chi2) "  df=" r(df) "  p=" %6.4f r(pchi2)
}

di as text _newline(2) _dup(78) "="
di as text "Compare the two jointWald lines. A large fall on conflict_ws means the"
di as text "rejection is carried by the component PODES 2005 never asked, not by"
di as text "villages anticipating earthquakes."
di as text _dup(78) "="
log close
