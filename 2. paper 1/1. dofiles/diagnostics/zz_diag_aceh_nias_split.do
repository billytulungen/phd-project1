********************************************************************************
* zz_diag_aceh_nias_split.do
* Is the headline an EARTHQUAKE effect, or an ACEH effect?
*
* After the 2026-08-01 rebuild the absorbing D_treat strengthened to -0.0172
* (t=-5.43), but drop-Aceh fell to -0.0063 (t=-1.53) and the dose at the MMI>=VI
* threshold went insignificant. Meanwhile 74% of all MMI>=VI exposure comes from
* M>=7.5 events, and the 2004-12-26 Aceh M9.1 plus the 2005-03-28 Nias M8.6
* dominate the g_wave==2 cohort.
*
* That matters because Aceh 2004 is not a clean shaking shock. It arrives with
* the tsunami, the largest reconstruction inflow in Indonesian history, the end
* of the GAM insurgency and the August 2005 Helsinki peace agreement. A village
* fixed-effects absorbing design on post-2004 Aceh will pick up the peace
* process. This file asks how much of the estimate survives once that region,
* and then that cohort, is removed.
*
* Read-only. Output: log + 5. output/tables/aceh_nias_split.csv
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
log using "2. log/zz_diag_aceh_nias_split.log", replace text

global ctrl_base "bxw_any_hh_elec_3 bxw_any_hh_elec_4 bxw_any_hh_elec_5 bxw_any_hh_elec_6 bxw_any_hh_elec_7 bxw_any_hh_elec_8 bxw_rd_asph_3 bxw_rd_asph_4 bxw_rd_asph_5 bxw_rd_asph_6 bxw_rd_asph_7 bxw_rd_asph_8 bxw_internet_3 bxw_internet_4 bxw_internet_5 bxw_internet_6 bxw_internet_7 bxw_internet_8 bxw_police_3 bxw_police_4 bxw_police_5 bxw_police_6 bxw_police_7 bxw_police_8 bxw_pusk_avail_3 bxw_pusk_avail_4 bxw_pusk_avail_5 bxw_pusk_avail_6 bxw_pusk_avail_7 bxw_pusk_avail_8 bxw_n_schl_prm_3 bxw_n_schl_prm_4 bxw_n_schl_prm_5 bxw_n_schl_prm_6 bxw_n_schl_prm_7 bxw_n_schl_prm_8 bxw_dist_district_cap_3 bxw_dist_district_cap_4 bxw_dist_district_cap_5 bxw_dist_district_cap_6 bxw_dist_district_cap_7 bxw_dist_district_cap_8"

* Replicate 12e_battery_p2005.do's setup EXACTLY so the baseline row here is
* directly comparable to the published battery. wave_num, the windowed exposure
* and g_wave are all built at run time there, not stored in the panel.
import delimited "3. temp/exposure_windowed_p2005.csv", clear stringcols(1)
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
tempfile expo
save `expo'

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
merge m:1 id_parent_2005 year_podes using `expo', keep(master match) nogenerate
merge m:1 id_parent_2005 using "3. temp/firstexp_windowed_p2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen byte D_treat = (wave_num >= g_wave & g_wave > 0)

* ── Geography, from the native 2005 boundary id ───────────────────────────────
gen str2 _p = substr(id_parent_2005, 1, 2)
gen str4 _k = substr(id_parent_2005, 1, 4)
gen byte aceh = (_p == "11")
* Nias sits in North Sumatra: kabupaten Nias (1204) and Nias Selatan (1214) at
* 2005 boundaries; the later splits (Nias Utara/Barat/Gunungsitoli, 2008) carve
* out of those two and inherit the 12xx prefix, so both codes are listed.
gen byte nias = inlist(_k, "1204", "1214")

di _dup(74) "="
di "WHERE IS THE TREATMENT?  $S_DATE $S_TIME"
di _dup(74) "="
qui count if D_treat == 1
local tot = r(N)
di "  D_treat==1 village-waves total: `tot'"
foreach g in aceh nias {
    qui count if D_treat == 1 & `g' == 1
    di "    of which `g': " r(N) "  (" %5.1f 100*r(N)/`tot' "%)"
}
qui count if D_treat == 1 & (aceh == 1 | nias == 1)
di "    Aceh or Nias combined: " r(N) "  (" %5.1f 100*r(N)/`tot' "%)"

di _newline "  ever-treated villages by cohort wave:"
preserve
    bysort village_code: keep if _n == 1
    tab g_wave, missing
restore

di _newline "  share of the g_wave==2 cohort that is Aceh or Nias:"
preserve
    bysort village_code: keep if _n == 1
    qui count if g_wave == 2
    local n2 = r(N)
    qui count if g_wave == 2 & (aceh == 1 | nias == 1)
    di "    " r(N) " / `n2' (" %5.1f 100*r(N)/`n2' "%)"
restore

*───────────────────────────────────────────────────────────────────────────────
* The sequence of exclusions
*───────────────────────────────────────────────────────────────────────────────
* `distinct` is not installed here, and a tempfile handle is not visible inside a
* program, so results are printed and accumulated in a matrix instead of posted.
matrix R = J(7, 5, .)
local rown ""

capture program drop _run
program define _run
    args label cond row
    qui reghdfe conflict_any D_treat $ctrl_base `cond', ///
        absorb(village_code wave_num) vce(cluster village_code)
    local b  = _b[D_treat]
    local se = _se[D_treat]
    local t  = `b'/`se'
    local n  = e(N)
    * villages = number of clusters, which reghdfe already stores
    local nv = e(N_clust)
    di as text "  " %-26s "`label'" "  b=" %8.5f `b' "  se=" %7.5f `se' ///
       "  t=" %6.2f `t' "  N=" %9.0fc `n' "  desa=" %7.0fc `nv'
    matrix R[`row', 1] = `b'
    matrix R[`row', 2] = `se'
    matrix R[`row', 3] = `t'
    matrix R[`row', 4] = `n'
    matrix R[`row', 5] = `nv'
end

di _newline _dup(74) "="
di "D_treat ON conflict_any, PROGRESSIVE EXCLUSIONS"
di _dup(74) "="
_run "1 full sample"            ""                              1
_run "2 drop Aceh"              "if aceh==0"                    2
_run "3 drop Nias"              "if nias==0"                    3
_run "4 drop Aceh AND Nias"     "if aceh==0 & nias==0"          4
_run "5 drop 2004-05 cohort"    "if g_wave!=2"                  5
_run "6 Aceh+Nias ONLY"         "if aceh==1 | nias==1"          6
_run "7 drop all Sumatra"       "if real(_p)>21"                7

matrix colnames R = b se t N villages
matrix rownames R = full dropAceh dropNias dropBoth drop0405cohort acehNiasOnly dropSumatra
matrix list R

di _newline "  READING: if row 4 is near zero and insignificant while row 6 is"
di "  large, the estimate is an Aceh-Nias effect, not a general earthquake"
di "  effect, and Aceh 2004 is confounded with the tsunami and the peace process."

log close
