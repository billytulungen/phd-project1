********************************************************************************
* 09_mech_socialcapital_nb2005.do
* SOCIAL-CAPITAL / ORGANIZATIONAL-CAPACITY battery (anti-confounder test:
* post-disaster solidarity vs mobilization-capacity collapse), from
* 09_build_mech_socialcapital.py -> 3. temp/mech_socialcapital_nb2005.csv.
* Complements existing verified results: gotong_any ATT +0.003 (p=.41, PT
* clean, precise null) and ln_worship null (09_mech_fresh_firststage log).
* Absorbing windowed first exposure, NO controls (mechanism convention).
* Outcomes & hypotheses:
*   sport_any / n_sport (7 waves)   organized recreational groups = active
*                                   organizational fabric; DOWN = capacity
*                                   destroyed; UP/0 = no solidarity surge
*   karang_taruna (2018-2024 only)  youth organization presence; 3 waves,
*                                   t0 identified by G7/G8 -> appendix grade
*   n_lembaga (2018-2024 only)      total community institutions (PKK, KT,
*                                   adat, tani, air, pokmas)
* (Brace-free.) Output: 2. log/09_mech_socialcapital_nb2005.log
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
log using "2. log/09_mech_socialcapital_nb2005.log", replace text

di as text "==== Social-capital / organizational battery (raw PODES) ===="
di as text " Date: $S_DATE $S_TIME"

import delimited "3. temp/mech_socialcapital_nb2005.csv", clear stringcols(1)
* builder writes 0 (not missing) for n_lembaga in waves without the item
replace n_lembaga = . if year_podes < 2018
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
gen double ihs_lembaga = asinh(n_lembaga)
summarize sport_any n_sport karang_taruna n_lembaga

di as text " "
di as text "==== pre-treatment means, ever-treated villages ===="
foreach y in sport_any n_sport karang_taruna n_lembaga {
    quietly summarize `y' if g_wave > 2 & wave_num < g_wave
    di as text "  PREMEAN `y': " %7.4f r(mean) "  (N=" r(N) ")"
}

di as text " "
di as text "==== TWFE (village+wave FE, cluster village) ===="
foreach y in sport_any n_sport karang_taruna ihs_lembaga {
    reghdfe `y' D_treat, absorb(village_code wave_num) vce(cluster village_code)
    di as text "  RESULT TWFE `y': b=" %8.4f _b[D_treat] "  SE=" %7.4f _se[D_treat] "  t=" %6.2f _b[D_treat]/_se[D_treat] "  N=" e(N)
}

foreach y in sport_any n_sport karang_taruna ihs_lembaga {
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
    di as text "  RESULT csdid_N `y' = " e(N)
    * [2026-09-11] Rata-rata pra-paparan pada desa yang PERNAH terpapar. Kolom
    * ini dipakai tabel mekanisme apendiks dan sebelumnya diketik tangan di
    * build_mech_tables.py dari log 8 Agustus, jadi tidak pernah ikut berubah
    * ketika panel dibangun ulang. Dicetak ke log supaya bisa di-parse.
    quietly summarize `y' if g_wave >= 2 & wave_num < g_wave
    di as text "  RESULT premean `y' = " %9.5f r(mean) "   N= " r(N)
    csdid_estat event
    matrix EV = r(table)
    di as text "  RESULT `y' Pre_avg b=" %8.4f EV[1,1] " p=" %6.4f EV[4,1] "   Post_avg b=" %8.4f EV[1,2] " p=" %6.4f EV[4,2]
}

di as text " "
di as text "==== DONE ===="
log close
