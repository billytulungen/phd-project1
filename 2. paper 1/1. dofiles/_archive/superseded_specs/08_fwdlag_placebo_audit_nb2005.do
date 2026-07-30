********************************************************************************
* 08_fwdlag_placebo_audit_nb2005.do
* Small audit of the marginal forward-lag placebo (F1_D_treat, t=-1.79 full sample):
* is it driven by one cohort/region, does it survive definition-consistent warga,
* and does it appear on theft/assault/robbery (i.e., is it a systematic anticipatory
* pattern)? Absorbing windowed first-exposure design, headline controls.
* Output: log only (appendix note).
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/08_fwdlag_placebo_audit_nb2005.log", replace text

* Controls (2026-07-17): pop/n_hh dropped -- absent from raw PODES 2014+ (BPS stopped
* disseminating them), so they were fabricated zeros and are now honestly missing.
* Puskesmas count -> binary pusk_avail: PODES 2008 has no count (r604d_3/e_3 do not
* exist), so L_n_puskesmas alone deletes wave 2011. See session log 2026-07-17.
global ctrl_base "L_any_hh_elec L_rd_asph L_internet L_police L_pusk_avail L_n_schl_prm L_dist_district_cap"

* crime vars
import delimited "3. temp/mech_fresh_nb2005.csv", clear stringcols(1)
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
gen byte D_treat    = (wave_num >= g_wave & g_wave > 0)
gen byte F1_D_treat = (wave_num == g_wave - 1) & g_wave > 0
gen prov = real(substr(id_parent_2003,1,2))
merge m:1 id_parent_2003 year_podes using `mech', ///
    keepusing(crime_assault crime_robbery crime_theft) keep(master match) nogenerate

* helper: run forward-lag placebo, print ONLY F1 coefficient
capture program drop _fl
program define _fl
    args tag y ifcond
    quietly reghdfe `y' D_treat F1_D_treat $ctrl_base `ifcond', absorb(village_code wave_num) vce(cluster village_code)
    local b   = _b[F1_D_treat]
    local se  = _se[F1_D_treat]
    local t   = `b'/`se'
    local bd  = _b[D_treat]
    di as text "  [`tag']  F1_D_treat b=" %8.4f `b' " SE=" %6.4f `se' " t=" %6.2f `t' "   (D_treat=" %7.4f `bd' ", N=" %9.0fc e(N) ")"
end

di as text _newline "==== (A) conflict_any: full + region/cohort exclusions ===="
_fl "any FULL"          conflict_any ""
_fl "any drop Aceh(11)" conflict_any "if prov!=11"
_fl "any drop WSum(13)" conflict_any "if prov!=13"
_fl "any drop G4=Padang" conflict_any "if g_wave!=4"
_fl "any drop G6"       conflict_any "if g_wave!=6"
_fl "any drop Aceh+G6"  conflict_any "if prov!=11 & g_wave!=6"

di as text _newline "==== (B) leave-one-cohort-out on F1 (conflict_any) ===="
forvalues g = 3/8 {
    _fl "any drop G`g'" conflict_any "if g_wave!=`g'"
}

di as text _newline "==== (C) definition-consistent warga ===="
_fl "warga FULL"        conflict_warga ""
_fl "warga drop Aceh"   conflict_warga "if prov!=11"
_fl "warga drop G6"     conflict_warga "if g_wave!=6"

di as text _newline "==== (D) crime outcomes (is anticipation systematic?) ===="
_fl "theft FULL"        crime_theft ""
_fl "assault FULL"      crime_assault ""
_fl "robbery FULL"      crime_robbery ""

di as text _newline "==== DONE $S_DATE $S_TIME ===="
log close
