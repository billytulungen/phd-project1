********************************************************************************
* 08_slopebalance_nb2005.do
* ROBUSTNESS (referee, conditional-PT concern): treated villages grew faster
* before exposure. Level-conditioning (the primary spec) cannot remove a
* differential SLOPE. Since ebalance/cem are unavailable, we instead add the
* pre-treatment GROWTH slopes (Delta ln pop and Delta ln households, 2005->2008,
* time-invariant per village) as explicit covariates to the primary CS(2021)
* spec and check the ATT survives.
*   (1) main  = $ctrl_base (reference)
*   (2) slope = $ctrl_base + g_lnpop + g_lnhh
* Outcomes: conflict_any, conflict_warga.
* (Brace-free.) Output: 2. log/08_slopebalance_nb2005.log
********************************************************************************
version 19
clear all
unicode encoding set "utf-8"
set more off
capture log close
* MOVED INTO THE REPLICATION PACKAGE 2026-07-27. This file is the sole producer of
* tab_slopebalance_nb2005.csv, which main.tex cites, but it lived in "1. dofiles/"
* and was therefore absent from the shipped package: the table was unreproducible
* from the code a replicator receives. Same orphan pattern as
* 34_pretrends_power_nb2005.do. Registered in 00_master.do.
* The growth-slope controls use ln(pop) and ln(hh) at the 2005 and 2008 waves only,
* held time-invariant, so they are unaffected by the honest missingness of pop and
* n_hh in the 2014+ waves.
if "$root" == "" {
    global root "/Users/billytulungen/PhD Project/2. paper 1"
}
cd "$root"
log using "2. log/08_slopebalance_nb2005.log", replace text

di as text "==== Pre-treatment slope-balancing robustness ===="
di as text " Date: $S_DATE $S_TIME"

* Controls (2026-07-17): pop/n_hh dropped -- absent from raw PODES 2014+ (BPS stopped
* disseminating them), so they were fabricated zeros and are now honestly missing.
* Puskesmas count -> binary pusk_avail: PODES 2008 has no count (r604d_3/e_3 do not
* exist), so L_n_puskesmas alone deletes wave 2011. See session log 2026-07-17.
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

* ---- pre-treatment growth slopes (2005 -> 2008), time-invariant per village ----
gen double ln_pop = ln(pop)
gen double ln_hh  = ln(n_hh)
gen double _p05 = ln_pop if year_podes == 2005
gen double _p08 = ln_pop if year_podes == 2008
gen double _h05 = ln_hh  if year_podes == 2005
gen double _h08 = ln_hh  if year_podes == 2008
bysort village_code: egen double lp05 = max(_p05)
bysort village_code: egen double lp08 = max(_p08)
bysort village_code: egen double lh05 = max(_h05)
bysort village_code: egen double lh08 = max(_h08)
gen double g_lnpop = lp08 - lp05
gen double g_lnhh  = lh08 - lh05
drop _p05 _p08 _h05 _h08 lp05 lp08 lh05 lh08
label var g_lnpop "Pre-treatment ln(pop) growth 2005-2008"
label var g_lnhh  "Pre-treatment ln(hh) growth 2005-2008"
global ctrl_main  "$ctrl_base"
global ctrl_slope "$ctrl_base g_lnpop g_lnhh"

di as text ""
di as text "  Growth-slope coverage:"
count if !missing(g_lnpop) & wave_num == 2
di as text "  villages with 2005-2008 growth: " r(N)
summarize g_lnpop g_lnhh if wave_num == 2, detail
* compare mean growth by ever-treated status (the confound)
di as text "  mean g_lnpop by ever-treated (g_wave>2):"
gen byte ever = (g_wave > 2)
tabstat g_lnpop g_lnhh if wave_num == 2, by(ever) stat(mean sd n)

drop if g_wave == 2

tempname pf
postfile `pf' str14 outcome str8 spec double att se p pre pre_p n ///
    using "3. temp/slopebalance_nb2005.dta", replace

foreach y in conflict_any conflict_warga {
    foreach s in main slope {
        local cset "$ctrl_base"
        if "`s'" == "slope" local cset "$ctrl_base g_lnpop g_lnhh"
        di as text " "
        di as text "==== `y' | `s'  (controls: `cset') ===="
        set seed 42
        * long2: standard event-study convention, matching the rest of the
        * pipeline. Post-treatment ATTs are unchanged; the reported Pre_avg is
        * now a cumulative deviation from the omitted reference wave.
        capture noisily csdid `y' `cset', ///
            ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet long2
        if _rc {
            di as error "  csdid `y' `s' FAILED rc=" _rc
            continue
        }
        local N = e(N)
        csdid_estat simple
        matrix S = r(table)
        csdid_estat event
        matrix E = r(table)
        di as text "  RESULT `y' `s': ATT=" %8.4f S[1,1] " SE=" %7.4f S[2,1] " p=" %6.4f S[4,1] ///
            "  Pre_avg=" %8.4f E[1,1] " p=" %6.4f E[4,1] "  N=" `N'
        post `pf' ("`y'") ("`s'") (S[1,1]) (S[2,1]) (S[4,1]) (E[1,1]) (E[4,1]) (`N')
    }
}
postclose `pf'

use "3. temp/slopebalance_nb2005.dta", clear
list, sepby(outcome) noobs
export delimited using "5. output/tables/tab_slopebalance_nb2005.csv", replace

di as text " "
di as text "==== DONE ===="
log close
