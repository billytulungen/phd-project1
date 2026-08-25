********************************************************************************
* 09_mech_direct_nb2005.do
* DIRECT capacity-input mechanism outcomes: collective activity (gotong_any,
* gotong_high), contact venues (ln_worship) and village monitoring capacity
* (ihs_linmas), from 3. temp/mech_fresh_nb2005.csv.
*
* REWRITTEN 2026-08-25. The previous version lived in
* _archive/superseded_specs/, was registered in no master, and its only log
* (12 Jul 2026) predated three pipeline corrections: the bad-control fix
* (28 Jul), long2 (6 Aug) and the ShakeMap decade-folder fix (9 Aug). Its
* numbers reached main.tex and could not be reproduced. This version follows
* the live mechanism convention of B5.7/B5.8 exactly, so the estimates are
* comparable with the other capacity-input outcomes reported alongside them:
* absorbing windowed first exposure, village + wave FE, NO controls,
* csdid dripw + notyet (no long2, matching the mechanism battery).
*
* Outcomes & hypotheses:
*   gotong_any    any customary mutual-help collective action (7 waves)
*                 DOWN = routine collective organisation weakens
*   gotong_high   high-involvement mutual help; sharper capacity margin
*   ln_worship    log(1 + worship venues): contact venues where inter-group
*                 contact occurs; DOWN = contact opportunity destroyed
*   siskam_build  community security post (poskamling) present: DIRECT measure
*                 of the night-watch guardianship the capacity story rests on;
*                 6 of 7 waves (absent 2011)
*   ihs_linmas    asinh(village security personnel): local monitoring capacity
* Output: 2. log/09_mech_direct_nb2005.log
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
log using "2. log/09_mech_direct_nb2005.log", replace text

di as text "==== DIRECT capacity-input mechanism battery ===="
di as text " Date: $S_DATE $S_TIME"

import delimited "3. temp/mech_fresh_nb2005.csv", clear stringcols(1)
keep id_parent_2003 year_podes gotong_any gotong_high siskam_build n_worship n_linmas
tempfile mech
save `mech'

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

merge m:1 id_parent_2003 year_podes using `mech', keep(master match) nogenerate
di as text "  N analysis: " _N
gen double ln_worship = ln(1 + n_worship)
gen double ihs_linmas = asinh(n_linmas)
summarize gotong_any gotong_high siskam_build n_worship n_linmas

di as text " "
di as text "==== pre-treatment means, ever-treated villages ===="
foreach y in gotong_any gotong_high siskam_build n_worship n_linmas {
    quietly summarize `y' if g_wave > 2 & wave_num < g_wave
    di as text "  PREMEAN `y': " %7.4f r(mean) "  (N=" r(N) ")"
}

di as text " "
di as text "==== TWFE (village+wave FE, cluster village) ===="
foreach y in gotong_any gotong_high siskam_build ln_worship ihs_linmas {
    reghdfe `y' D_treat, absorb(village_code wave_num) vce(cluster village_code)
    di as text "  RESULT TWFE `y': b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat] "  N=" e(N)
}

foreach y in gotong_any gotong_high siskam_build ln_worship ihs_linmas {
    di as text " "
    di as text "==== csdid `y' (dripw, notyet, no controls) ===="
    set seed 42
    capture noisily csdid `y', ivar(village_code) time(wave_num) gvar(g_wave) ///
        method(dripw) notyet
    if _rc {
        di as error "  csdid `y' FAILED rc=" _rc
        continue
    }
    csdid_estat simple
    matrix S = r(table)
    di as text "  RESULT csdid `y' ATT: b=" %8.4f S[1,1] "  SE=" %7.4f S[2,1] "  p=" %6.4f S[4,1]
    csdid_estat event
    matrix EV = r(table)
    di as text "  RESULT `y' Pre_avg b=" %8.4f EV[1,1] " p=" %6.4f EV[4,1] "   Post_avg b=" %8.4f EV[1,2] " p=" %6.4f EV[4,2]
}

di as text " "
di as text "==== DONE ===="
log close
