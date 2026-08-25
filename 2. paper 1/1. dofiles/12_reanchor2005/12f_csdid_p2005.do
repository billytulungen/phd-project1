* [2026-07-28] $ctrl_base diganti kontrol BASELINE (bad-control fix);
* sumber data -> analysis_panel_nb2005.dta. Lihat
* quality_reports/2026-07-28_primary_spec_RESOLUTION.md
********************************************************************************
* 12f_csdid_p2005.do
* CS(2021) staggered DiD on the NATIVE 2005-parent panel with the native-2005
* window-aligned cohort (firstexp_windowed_p2005.dta). Primary = conflict_warga.
* Also: drop-G6 (cohort 6 = Aceh 2016) sensitivity.
*
* Output: 3. temp/p2005_csdid.dta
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
log using "2. log/12f_csdid_p2005.log", replace text

di as text "==== 2005-parent CS(2021) — $S_DATE $S_TIME ===="
* Controls (2026-07-17): pop/n_hh dropped -- absent from raw PODES 2014+ (BPS stopped
* disseminating them), so they were fabricated zeros and are now honestly missing.
* Puskesmas count -> binary pusk_avail: PODES 2008 has no count (r604d_3/e_3 do not
* exist), so L_n_puskesmas alone deletes wave 2011. See session log 2026-07-17.
global ctrl_base "b0_any_hh_elec b0_rd_asph b0_internet b0_police b0_pusk_avail b0_n_schl_prm b0_dist_district_cap"

use "4. cleandata/analysis_panel_nb2005.dta", clear   // [2026-07-28] kontrol baseline
keep if in_sample == 1
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024
merge m:1 id_parent_2005 using "3. temp/firstexp_windowed_p2005.dta", keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
xtset village_code wave_num

di as text ""
di as text "g_wave distribution (0=never, 2=always-treated dropped, 3-8=cohorts):"
tab g_wave, missing
count if g_wave > 2 & year_podes == 2005
di as text "Estimable ever-treated villages (cohorts 3-8): " r(N)

tempname pf
postfile `pf' str16 spec str14 outcome str10 stat double b se n using "3. temp/p2005_csdid.dta", replace

foreach y in conflict_warga conflict_any {
    di as text ""
    di as text "──── csdid `y' (full) ────"
    set seed 42
    capture noisily csdid `y' $ctrl_base, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
    if !_rc {
        qui csdid_estat simple
        mat T = r(table)
        post `pf' ("cs_full") ("`y'") ("ATT") (T[1,1]) (T[2,1]) (e(N))
        di as text "  CS ATT `y': b=" %8.4f T[1,1] " se=" %7.4f T[2,1] " N=" e(N)
        qui csdid_estat event
        mat E = r(table)
        local cn : colnames E
        local j = 1
        foreach c of local cn {
            if "`c'" == "Pre_avg" {
                post `pf' ("cs_full") ("`y'") ("Preavg") (E[1,`j']) (E[2,`j']) (e(N))
                di as text "  CS Pre_avg `y': b=" %8.4f E[1,`j'] " se=" %7.4f E[2,`j']
            }
            if "`c'" == "Post_avg" {
                post `pf' ("cs_full") ("`y'") ("Postavg") (E[1,`j']) (E[2,`j']) (e(N))
            }
            local ++j
        }
    }
    else di as error "  csdid `y' FAILED rc=`_rc'"
}

* ── drop-G6 sensitivity (conflict_any) ───────────────────────────────────────
di as text ""
di as text "──── csdid conflict_any dropping cohort G6 (2018 wave) ────"
preserve
    drop if g_wave == 6
    set seed 42
    capture noisily csdid conflict_any $ctrl_base, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
    if !_rc {
        qui csdid_estat simple
        mat T = r(table)
        post `pf' ("cs_dropG6") ("conflict_any") ("ATT") (T[1,1]) (T[2,1]) (e(N))
        di as text "  CS ATT dropG6 any: b=" %8.4f T[1,1] " se=" %7.4f T[2,1]
    }
restore

postclose `pf'
use "3. temp/p2005_csdid.dta", clear
gen t = b/se
format b se t %9.4f
di as text ""
di as text "==================== 2005 CS RESULTS ===================="
list spec outcome stat b se t n, sepby(spec) noobs
di as text ""
di as text "12f_csdid_p2005.do DONE $S_DATE $S_TIME"
log close
