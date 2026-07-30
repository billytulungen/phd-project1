********************************************************************************
* 12c2_parent05_cs_any.do
* Fill the one gap from 12c: parent05 CS(2021) ATT + Pre_avg for conflict_any.
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/12c2_parent05_cs_any.log", replace text

* Controls (2026-07-17): pop/n_hh dropped -- absent from raw PODES 2014+ (BPS stopped
* disseminating them), so they were fabricated zeros and are now honestly missing.
* Puskesmas count -> binary pusk_avail: PODES 2008 has no count (r604d_3/e_3 do not
* exist), so L_n_puskesmas alone deletes wave 2011. See session log 2026-07-17.
global ctrl_base "L_any_hh_elec L_rd_asph L_internet L_police L_pusk_avail L_n_schl_prm L_dist_district_cap"

* bridged cohort id_parent_2005 -> g_wave
import delimited "3. temp/chain_crosswalk_to_2005.csv", clear stringcols(_all) varnames(1)
keep id_parent_2005 id_parent_2003
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
replace id_parent_2003 = string(real(id_parent_2003), "%010.0f") if !mi(real(id_parent_2003))
duplicates drop id_parent_2005 id_parent_2003, force
bysort id_parent_2005 (id_parent_2003): keep if _n == 1
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
rename g_wave g_wave_bridge
keep id_parent_2005 g_wave_bridge
tempfile cohort2005
save `cohort2005'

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
bysort village_code: egen byte _ever_native = max(inlist(1, L1_D_mmi6, L2_D_mmi6, L3_D_mmi6, D_exposure_interval))
merge m:1 id_parent_2005 using `cohort2005', keepusing(g_wave_bridge) keep(master match) nogenerate
gen g_wave = g_wave_bridge
replace g_wave = 0 if missing(g_wave) | _ever_native == 0

set seed 42
csdid conflict_any $ctrl_base, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
csdid_estat simple
mat T = r(table)
di as text "  [parent05] CS ATT conflict_any: b=" %8.4f T[1,1] " se=" %7.4f T[2,1]
csdid_estat event
mat E = r(table)
local pcols : colnames E
local jj = 1
foreach cn of local pcols {
    if "`cn'" == "Pre_avg" {
        di as text "  [parent05] CS Pre_avg conflict_any: b=" %8.4f E[1,`jj'] " se=" %7.4f E[2,`jj']
    }
    local ++jj
}
di as text "12c2 DONE $S_DATE $S_TIME"
log close
