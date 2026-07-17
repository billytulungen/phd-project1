********************************************************************************
* 32_fullsample_noKRB_nb2005.do
* EXPLORATORY (referee #10 / KRB vintage): the KRB Medium/High map dates from 2010 and
* is applied to cohorts partly treated before 2010, so sample selection on a
* post-treatment map is a concern. Test: re-estimate the windowed CS(2021) on the FULL
* national sample (NO in_sample==1 restriction). If the effect survives, the KRB
* restriction is not manufacturing it. Reported side by side with the KRB in-sample.
* NOT written into the paper. Output: 2. log/32_fullsample_noKRB_nb2005.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/32_fullsample_noKRB_nb2005.log", replace text

* Controls (2026-07-17): pop/n_hh dropped -- absent from raw PODES 2014+ (BPS stopped
* disseminating them), so they were fabricated zeros and are now honestly missing.
* Puskesmas count -> binary pusk_avail: PODES 2008 has no count (r604d_3/e_3 do not
* exist), so L_n_puskesmas alone deletes wave 2011. See session log 2026-07-17.
global ctrl_base "L_any_hh_elec L_rd_asph L_internet L_police L_pusk_avail L_n_schl_prm L_dist_district_cap"

use "4. cleandata/podes_mmi_native_b2005.dta", clear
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

foreach samp in KRB_INSAMPLE FULL_NATIONAL {
    preserve
    if "`samp'" == "KRB_INSAMPLE" keep if in_sample == 1
    di as text _newline(2) _dup(72) "#"
    di as text "SAMPLE: `samp'"
    di as text _dup(72) "#"
    quietly count
    di as text "  N obs = " r(N)
    quietly count if g_wave_cs > 0
    di as text "  treated village-waves = " r(N)
    foreach y in conflict_any conflict_warga {
        di as text _newline "=== `samp' :: `y' ==="
        set seed 42
        capture noisily csdid `y' $ctrl_base, ivar(village_code) time(wave_num) ///
            gvar(g_wave_cs) method(dripw) notyet
        if _rc {
            di as error "  csdid failed (rc=`=_rc')"
            continue
        }
        estat simple
        capture noisily estat pretrend
    }
    restore
}

di as text _newline "32_fullsample_noKRB_nb2005.do DONE $S_DATE $S_TIME"
log close
