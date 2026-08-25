********************************************************************************
* zz_decompose_quakefix_20260806.do
* The 1990s ShakeMap fix moved D_treat from -0.01717 (0.00317) to -0.02024
* (0.00328). Two things changed at once, and the aggregate cannot separate them:
*
*   (i)  1,577 villages became ever-exposed. Under the old cohorts they were
*        never-treated CONTROLS; they were in fact struck in the 1990s.
*   (ii) 246 villages moved from later cohorts to cohort 2 (all in that
*        direction: 111 from g=4, 79 from g=7, 30 from g=3, 15 from g=6,
*        10 from g=8, 1 from g=5). Cohort 2 is treated in the first wave, so
*        under TWFE D_treat is 1 in every wave: no within-village variation, no
*        contribution to beta.
*
* Whether the estimate moved because contaminated controls left the comparison
* pool, or because the identifying set changed, matters for how the paper
* justifies using pre-panel exposure at all. This decomposes it.
*
* DESIGN. Same panel, same controls, same sample frame throughout; only the
* treatment definition and the set of villages change.
*
*   S1  D_old, all villages            -> reproduces the pre-fix estimate
*   S2  D_old, drop the 1,577          -> removes contaminated controls ONLY;
*                                         nobody's cohort changes
*   S3  D_new, all villages            -> the full fix
*   S4  D_new, drop 1,577 and the 246  -> what survives when every village
*                                         touched by the fix is set aside
*
*   S1 -> S2 isolates the control-pool channel.
*   S2 -> S3 adds the cohort-reassignment channel.
*   S4 is a placebo-ish check: if the estimate holds among villages the fix
*        never touched, the movement is not being driven by a handful of units.
*
* Under TWFE, "moved to cohort 2" and "dropped" are near-equivalent for beta,
* since a village treated in every wave carries no within variation. That
* equivalence is what makes S2 a fair stand-in for the control-only change; it
* would NOT hold for CS(2021), so this decomposition is TWFE-only by design.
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
log using "2. log/zz_decompose_quakefix_20260806.log", replace text

di as text _dup(78) "="
di as text "Decompose the 1990s ShakeMap fix   $S_DATE $S_TIME"
di as text _dup(78) "="

global ctrl_base "bxw_any_hh_elec_3 bxw_any_hh_elec_4 bxw_any_hh_elec_5 bxw_any_hh_elec_6 bxw_any_hh_elec_7 bxw_any_hh_elec_8 bxw_rd_asph_3 bxw_rd_asph_4 bxw_rd_asph_5 bxw_rd_asph_6 bxw_rd_asph_7 bxw_rd_asph_8 bxw_internet_3 bxw_internet_4 bxw_internet_5 bxw_internet_6 bxw_internet_7 bxw_internet_8 bxw_police_3 bxw_police_4 bxw_police_5 bxw_police_6 bxw_police_7 bxw_police_8 bxw_pusk_avail_3 bxw_pusk_avail_4 bxw_pusk_avail_5 bxw_pusk_avail_6 bxw_pusk_avail_7 bxw_pusk_avail_8 bxw_n_schl_prm_3 bxw_n_schl_prm_4 bxw_n_schl_prm_5 bxw_n_schl_prm_6 bxw_n_schl_prm_7 bxw_n_schl_prm_8 bxw_dist_district_cap_3 bxw_dist_district_cap_4 bxw_dist_district_cap_5 bxw_dist_district_cap_6 bxw_dist_district_cap_7 bxw_dist_district_cap_8"

local NEW "3. temp/firstexp_windowed_nb2005.dta"
local OLD "3. temp/_vintage2_20260806_prequakefix/firstexp_windowed_nb2005.dta"
foreach f in "`NEW'" "`OLD'" {
    capture confirm file "`f'"
    if _rc {
        di as error "MISSING: `f'"
        exit 601
    }
}

* ---- old cohorts -------------------------------------------------------------
use "`OLD'", clear
keep id_parent_2003 g_wave
rename g_wave g_old
tempfile old
save `old'

* ---- new cohorts -------------------------------------------------------------
use "`NEW'", clear
keep id_parent_2003 g_wave
rename g_wave g_new
tempfile new
save `new'

* ---- panel -------------------------------------------------------------------
use "4. cleandata/analysis_panel_nb2005.dta", clear
keep if in_sample == 1
gen wave_num = .
replace wave_num = 2 if year_podes == 2005
replace wave_num = 3 if year_podes == 2008
replace wave_num = 4 if year_podes == 2011
replace wave_num = 5 if year_podes == 2014
replace wave_num = 6 if year_podes == 2018
replace wave_num = 7 if year_podes == 2021
replace wave_num = 8 if year_podes == 2024

merge m:1 id_parent_2003 using `old', keep(master match) nogenerate
merge m:1 id_parent_2003 using `new', keep(master match) nogenerate
replace g_old = 0 if missing(g_old)
replace g_new = 0 if missing(g_new)

gen byte D_old = (wave_num >= g_old & g_old > 0)
gen byte D_new = (wave_num >= g_new & g_new > 0)

* villages the fix touched
gen byte newly_exposed = (g_old == 0 & g_new > 0)
gen byte moved         = (g_old > 0 & g_new > 0 & g_old != g_new)

quietly {
    preserve
        contract id_parent_2003 newly_exposed moved
        count if newly_exposed == 1
        local n_new = r(N)
        count if moved == 1
        local n_moved = r(N)
    restore
}
di as text _newline "  villages newly exposed by the fix : `n_new'"
di as text "  villages that changed cohort      : `n_moved'"

capture program drop _spec
program define _spec
    args tag treat cond
    di as text _newline _dup(78) "-"
    di as text "[`tag'] `treat'   `cond'"
    di as text _dup(78) "-"
    quietly reghdfe conflict_any `treat' $ctrl_base `cond', ///
        absorb(village_code wave_num) vce(cluster village_code)
    di as text "  [`tag'] b=" %10.7f _b[`treat'] "  se=" %10.7f _se[`treat'] ///
        "  t=" %6.2f (_b[`treat']/_se[`treat']) "  N=" e(N)
end

_spec "S1" D_old ""
_spec "S2" D_old "if newly_exposed == 0"
_spec "S3" D_new ""
_spec "S4" D_new "if newly_exposed == 0 & moved == 0"

di as text _newline(2) _dup(78) "="
di as text "S1->S2 is the control-pool channel; S2->S3 adds cohort reassignment."
di as text "If S4 stays close to S3, the movement is not driven by the few units"
di as text "the fix touched, and the pre-panel-exposure choice is not decisive."
di as text _dup(78) "="
log close
