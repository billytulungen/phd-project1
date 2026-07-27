********************************************************************************
* 08_drop_prov13_nb2005.do
* ROBUSTNESS: headline CS(2021) estimate excluding West Sumatra (province 13).
*
* Motivation. Province 13 retains only 292 of its 2005-universe villages in the
* balanced panel, against 85-99% retention in every other large province
* (diag_prov13_coverage_nb2005.do). The cause is mechanical: the PODES 2011
* nagari branch of clean_podes_0024.do renames `year` to `year_2011` through
* `foreach v of varlist type-conflict_intergroup`, which breaks the 2011 match and
* causes balance enforcement to drop the affected villages from ALL waves. The
* loss is therefore whole-village and uniform across waves, not a 2011-specific
* hole: province 13 has exactly 292 villages in each of the seven waves.
*
* The cause is orthogonal to treatment and outcome, so this is a coverage problem
* rather than selection. This file bounds it directly: if the headline is stable
* once province 13 is removed entirely, the estimate does not hinge on the
* province whose coverage is compromised. It mirrors the existing drop-Aceh
* robustness in structure.
*
* Both outcomes, csdid dripw / notyet / long2, same $ctrl_base as the headline.
* Output: 2. log/08_drop_prov13_nb2005.log
*         5. output/tables/tab_drop_prov13_nb2005.csv
********************************************************************************
version 19
clear all
unicode encoding set "utf-8"
set more off
capture log close

if "$root" == "" {
    global root "/Users/billytulungen/PhD Project/2. paper 1"
}
cd "$root"
log using "2. log/08_drop_prov13_nb2005.log", replace text

di as text "============================================================"
di as text " Headline excluding province 13 (West Sumatra)"
di as text " Date: $S_DATE $S_TIME"
di as text "============================================================"

global ctrl_base "L_any_hh_elec L_rd_asph L_internet L_police L_pusk_avail L_n_schl_prm L_dist_district_cap"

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
xtset village_code year_podes

gen str2 prov = substr(id_parent_2003, 1, 2)
destring prov, gen(prov_num) force

save "3. temp/prov13_panel_nb2005.dta", replace

tempname pf
postfile `pf' str14 outcome str10 spec double att se p pre pre_p n ///
    using "3. temp/drop_prov13_nb2005.dta", replace

foreach y in conflict_any conflict_warga {
    foreach s in full drop13 {

        di as text ""
        di as text "════════════════════════════════════════════════════"
        di as text " `y' | `s'"
        di as text "════════════════════════════════════════════════════"

        use "3. temp/prov13_panel_nb2005.dta", clear
        if "`s'" == "drop13" {
            quietly count if prov_num == 13
            di as text "  dropping " r(N) " province-13 rows"
            drop if prov_num == 13
        }
        quietly count
        di as text "  rows in estimation input: " r(N)

        set seed 42
        capture noisily csdid `y' $ctrl_base, ivar(village_code) time(wave_num) ///
            gvar(g_wave) method(dripw) notyet long2
        if _rc {
            di as error "  csdid `y' `s' FAILED rc=" _rc
            continue
        }
        local N = e(N)

        csdid_estat simple
        matrix S = r(table)
        csdid_estat event
        matrix E = r(table)

        di as text "  RESULT `y' `s': ATT=" %8.4f S[1,1] " SE=" %7.4f S[2,1] ///
            " p=" %6.4f S[4,1] "  Pre_avg=" %8.4f E[1,1] " p=" %6.4f E[4,1] "  N=" `N'
        post `pf' ("`y'") ("`s'") (S[1,1]) (S[2,1]) (S[4,1]) (E[1,1]) (E[4,1]) (`N')
    }
}
postclose `pf'

use "3. temp/drop_prov13_nb2005.dta", clear
list, noobs clean
export delimited using "5. output/tables/tab_drop_prov13_nb2005.csv", replace

di as text ""
di as text "============================================================"
di as text " DONE: $S_DATE $S_TIME"
di as text "============================================================"
log close
