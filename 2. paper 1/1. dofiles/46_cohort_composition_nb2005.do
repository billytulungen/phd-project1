********************************************************************************
* 46_cohort_composition_nb2005.do
*
* PERTANYAAN. Paper menyatakan pencurian dan konflik komunal "move in opposite
* directions within every cohort configuration we can inspect", tetapi tidak ada
* tabel atau figur yang mendukungnya. Klaim ini memikul beban: karena modul
* kejahatan absen di 2011 dan 2014, ATT pencurian tertimbang ke kohort terbaru
* sementara ATT konflik memakai semua kohort, sehingga perbedaan keduanya bisa
* saja mencerminkan komposisi kohort, bukan komposisi gangguan.
*
* DESAIN. Pada SAMPEL BERSAMA yang sama persis dipakai kontras komposisi,
* estimasi ATT per kohort untuk kedua outcome, memakai desa never-treated
* sebagai pembanding. Kalau tandanya berlawanan di tiap kohort, klaim itu
* terdukung. Kalau tidak, klaim harus dicabut.
*
* Output: 2. log/46_cohort_composition_nb2005.log
*         5. output/cohort_composition.csv
********************************************************************************
version 19
clear all
* [2026-09-21] crime module is fielded in ALL SEVEN waves; see
* 1. dofiles/auxiliary/crimewaves.do. Override the global to reproduce the
* retired five-wave sample.
if "$CRIMEWAVES" == "" global CRIMEWAVES 2005, 2008, 2011, 2014, 2018, 2021, 2024
unicode encoding set "utf-8"
set more off
capture log close
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/46_cohort_composition_nb2005.log", replace text

di _dup(78) "="
di "46_cohort_composition_nb2005.do  START  $S_DATE  $S_TIME"
di _dup(78) "="

* ===================== sampel bersama, replika 15_common_sample ==============
import delimited "3. temp/mech_fresh_p2005.csv", clear stringcols(1)
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
foreach v in crime_theft crime_robbery crime_assault {
    capture confirm variable `v'
    if _rc gen `v' = .
}
keep id_parent_2005 year_podes crime_theft crime_robbery crime_assault
tempfile crime
save `crime'

use "4. cleandata/podes_mmi_p2005_b2005.dta", clear
keep if in_sample == 1
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024
merge m:1 id_parent_2005 using "3. temp/firstexp_windowed_p2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen byte D_treat = (wave_num >= g_wave) & g_wave >= 2
merge 1:1 id_parent_2005 year_podes using `crime', keep(master match) nogenerate
keep if inlist(year_podes, $CRIMEWAVES)
rename conflict_any   communal
rename crime_theft    theft
rename conflict_warga warga
keep id_parent_2005 village_code wave_num g_wave D_treat communal theft warga crime_robbery crime_assault
drop if missing(communal) | missing(theft) | missing(warga) | ///
        missing(crime_robbery) | missing(crime_assault)
di as text "  sampel bersama: N = " _N

* ---------------------------------------------------- komposisi kohort ------
di _n _dup(78) "-"
di "PART 1: kohort apa saja yang ada di sampel bersama"
di _dup(78) "-"
preserve
    bysort village_code: keep if _n == 1
    tab g_wave, missing
restore

* ------------------------------------------------- ATT per kohort -----------
di _n _dup(78) "-"
di "PART 2: ATT per kohort, kedua outcome, pembanding never-treated"
di _dup(78) "-"
di as text ""
di as text "  kohort  desa      komunal (SE)         pencurian (SE)        tanda"
tempname C
postfile `C' double gw double nvil double bcom double scom double bthe double sthe ///
    using "3. temp/_cohortcomp.dta", replace

quietly levelsof g_wave if g_wave >= 2, local(GW)
foreach g of local GW {
    preserve
        keep if g_wave == `g' | g_wave == 0
        quietly count if g_wave == `g' & wave_num == 2
        local nv = r(N)
        if `nv' < 20 {
            restore
            continue
        }
        capture quietly reghdfe communal D_treat, absorb(village_code wave_num) vce(cluster village_code)
        if _rc {
            restore
            continue
        }
        local bc = _b[D_treat]
        local sc = _se[D_treat]
        capture quietly reghdfe theft D_treat, absorb(village_code wave_num) vce(cluster village_code)
        if _rc {
            restore
            continue
        }
        local bt = _b[D_treat]
        local st = _se[D_treat]
        local sign = cond(`bc' < 0 & `bt' > 0, "berlawanan", "SEARAH")
        di as text "    G`g'  " %6.0fc `nv' "   " %8.4f `bc' " (" %6.4f `sc' ")   " ///
            %8.4f `bt' " (" %6.4f `st' ")   `sign'"
        post `C' (`g') (`nv') (`bc') (`sc') (`bt') (`st')
    restore
}
postclose `C'

* -------------------------------------------------------- ringkasan ---------
di _n _dup(78) "-"
di "PART 3: apakah klaim paper terdukung?"
di _dup(78) "-"
use "3. temp/_cohortcomp.dta", clear
quietly count
local ntot = r(N)
quietly count if bcom < 0 & bthe > 0
local nopp = r(N)
di as text "  kohort yang bisa diestimasi         : `ntot'"
di as text "  kohort dengan tanda berlawanan      : `nopp'"
if `nopp' == `ntot' di as text "  KLAIM TERDUKUNG: berlawanan di setiap kohort."
else                di as error "  KLAIM TIDAK TERDUKUNG: `=`ntot'-`nopp'' kohort tidak berlawanan."
list, noobs sep(0)
export delimited "5. output/cohort_composition.csv", replace

di _n _dup(78) "="
di "46_cohort_composition_nb2005.do  DONE  $S_DATE  $S_TIME"
di _dup(78) "="
log close
