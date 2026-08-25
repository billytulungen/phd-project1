********************************************************************************
* zz_pretrend_drop_wave2005.do
* Is the joint pre-trend rejection entirely an artifact of PODES 2005?
*
* WHERE THIS COMES FROM
* Wave 2005 is the first wave of the estimation panel, so it lies in the
* pre-period of EVERY cohort, with a weight that falls monotonically as the
* cohort gets later. Anything definitionally odd about that one wave therefore
* enters CS(2021) as an apparent differential trend. Two such oddities are
* documented:
*
*   1. conflict_desa was NOT ASKED in 2005 -- zero non-missing observations,
*      verified on podes_mmi_p2005_b2005.dta. conflict_any is the composite, so
*      in 2005 it is missing a component worth about 0.013.
*   2. conflict_warga in 2005 is built from a SINGLE-CHOICE item ("most frequent
*      type"), while 2008+ uses an any-count construction
*      (.claude/rules/... paper1-quickref.md, conflict crosswalk section). It
*      therefore mechanically undercounts when several conflict types co-occur.
*
* An earlier test built conflict_ws = warga | suku to drop oddity 1. Joint Wald
* fell from chi2(15)=42.61 (p=0.0002) to 26.68 (p=0.0315) -- a 37% fall in chi2,
* but still rejecting. That test left oddity 2 in place, because warga itself is
* not definition-stable in 2005. So it could not settle the question.
*
* THE TEST. Drop wave 2005 outright and re-run. This removes both oddities at
* once. If the joint Wald collapses, the pre-trend is a wave-2005 measurement
* artifact and not evidence about villages' behaviour before earthquakes. If it
* survives, something else is generating it and the search continues.
*
* COST, stated honestly: dropping wave 2005 removes cohort 2 (already-treated at
* panel start) entirely and shortens every cohort's pre-window by one period, so
* this is a diagnostic, NOT a candidate specification. Power falls and the
* estimates are not comparable to the headline. Read the pre-trend statistics,
* not the ATT.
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
log using "2. log/zz_pretrend_drop_wave2005.log", replace text

di as text _dup(78) "="
di as text "Pre-trend with and without wave 2005   $S_DATE $S_TIME"
di as text _dup(78) "="

global ctrl_base "b0_any_hh_elec b0_rd_asph b0_internet b0_police b0_pusk_avail b0_n_schl_prm b0_dist_district_cap"

capture program drop _run
program define _run
    args tag outcome dropw
    di as text _newline(2) _dup(78) "="
    di as text "[`tag'] outcome=`outcome'  `dropw'"
    di as text _dup(78) "="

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

    * consistent composite, used where the outcome is conflict_ws
    capture confirm variable conflict_suku
    if !_rc {
        gen byte conflict_ws = (conflict_warga == 1 | conflict_suku == 1) if !missing(conflict_warga)
    }

    if "`dropw'" != "" {
        `dropw'
        * cohort 2 no longer exists once its only pre-period is gone
        replace g_wave_cs = 0 if g_wave_cs == 2
    }
    quietly count
    di as text "  rows: " r(N)
    quietly levelsof wave_num, local(wv)
    di as text "  waves present: `wv'"

    set seed 42
    capture noisily csdid `outcome' $ctrl_base, ///
        ivar(village_code) time(wave_num) gvar(g_wave_cs) method(dripw) notyet long2
    if _rc {
        di as error "  csdid FAILED rc=" _rc
        exit
    }
    di as text "  N = " e(N)
    quietly csdid_estat simple
    matrix S = r(table)
    di as text "  ATT       = " %10.6f S[1,1] "  se=" %9.6f S[2,1] "  p=" %6.4f S[4,1]
    quietly csdid_estat event
    matrix E = r(table)
    di as text "  Pre_avg   = " %10.6f E[1,1] "  p=" %6.4f E[4,1]
    quietly estat pretrend
    di as text "  jointWald = " %9.4f r(chi2) "  df=" r(df) "  p=" %6.4f r(pchi2)
end

_run "A1" conflict_any ""
_run "A2" conflict_any "drop if wave_num == 2"
_run "B1" conflict_ws  ""
_run "B2" conflict_ws  "drop if wave_num == 2"

di as text _newline(2) _dup(78) "="
di as text "A1->A2 and B1->B2 remove wave 2005. A collapse in jointWald means the"
di as text "rejection is a measurement artifact of that one wave. Survival means"
di as text "the cause is elsewhere and the search continues."
di as text _dup(78) "="
log close
