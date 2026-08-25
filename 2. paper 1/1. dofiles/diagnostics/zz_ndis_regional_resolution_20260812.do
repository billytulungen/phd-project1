********************************************************************************
* zz_ndis_regional_resolution_20260812.do
* Resolves the open question left by 09_ndis_spillover_nb2005.do (B4.6d): with a
* CONTINUOUS neighbour treated-share in the equation, D_treat collapsed to
* insignificance at all four radii (-0.000554 to -0.006169) while the share
* carried -0.023 to -0.029. Two readings were possible and that test could not
* separate them:
*
*   (i)  the effect is genuinely REGIONAL, and assigning it to individual desa
*        is a misattribution; or
*   (ii) nshare is near-COLLINEAR with own treatment and absorbs it mechanically.
*
* This file separates them with three pieces of evidence:
*
*   BLOCK 1  D_treat alone under progressively stronger regional fixed effects.
*            If the effect is purely regional it dies here, with no neighbour
*            variable present at all. This is the decisive test: it cannot be
*            contaminated by collinearity with nshare, because nshare is absent.
*   BLOCK 2  Partial correlation between D_treat and nshare after both are
*            residualised on the FE and controls. Quantifies reading (ii).
*   BLOCK 3  The continuous-share specification re-run under province x wave FE.
*   BLOCK 4  Binary NDIS under province x wave FE, for comparability with the
*            main table.
*
* Diagnostic only. Not registered in the master; writes no table.
* Output: 2. log/zz_ndis_regional_resolution_20260812.log
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
* Akar proyek: hormati variabel lingkungan PROJECT_ROOT bila diset, jika tidak
* pakai jalur penulis. Ditambahkan 2026-08-25 supaya replikator tidak perlu
* menyunting ratusan berkas. CATATAN: Stata membaca env lewat sintaks
* `: environment NAMA`; "$PROJECT_ROOT" adalah makro global Stata, bukan env.
local _root : environment PROJECT_ROOT
if "`_root'" == "" local _root "/Users/billytulungen/PhD Project/2. paper 1"
cd "`_root'"
log using "2. log/zz_ndis_regional_resolution_20260812.log", replace text

di as text "==== NDIS regional resolution — $S_DATE $S_TIME ===="

global ctrl_base "bxw_any_hh_elec_3 bxw_any_hh_elec_4 bxw_any_hh_elec_5 bxw_any_hh_elec_6 bxw_any_hh_elec_7 bxw_any_hh_elec_8 bxw_rd_asph_3 bxw_rd_asph_4 bxw_rd_asph_5 bxw_rd_asph_6 bxw_rd_asph_7 bxw_rd_asph_8 bxw_internet_3 bxw_internet_4 bxw_internet_5 bxw_internet_6 bxw_internet_7 bxw_internet_8 bxw_police_3 bxw_police_4 bxw_police_5 bxw_police_6 bxw_police_7 bxw_police_8 bxw_pusk_avail_3 bxw_pusk_avail_4 bxw_pusk_avail_5 bxw_pusk_avail_6 bxw_pusk_avail_7 bxw_pusk_avail_8 bxw_n_schl_prm_3 bxw_n_schl_prm_4 bxw_n_schl_prm_5 bxw_n_schl_prm_6 bxw_n_schl_prm_7 bxw_n_schl_prm_8 bxw_dist_district_cap_3 bxw_dist_district_cap_4 bxw_dist_district_cap_5 bxw_dist_district_cap_6 bxw_dist_district_cap_7 bxw_dist_district_cap_8"

* ---- assemble exactly as B4.6d does ----------------------------------------
import delimited "3. temp/exposure_windowed_nb2005.csv", clear stringcols(1)
keep id_parent_2003 year_podes d6_w1
tempfile expo
save `expo'

import delimited "3. temp/ndis_spatial_nb2005.csv", clear stringcols(1)
tempfile ndis
save `ndis'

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

merge m:1 id_parent_2003 year_podes using `expo', keep(master match) nogenerate
replace d6_w1 = 0 if missing(d6_w1)
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen byte D_treat = (wave_num >= g_wave & g_wave > 0)
merge 1:1 id_parent_2003 wave_num using `ndis', keep(match) nogenerate
di as text "  analysis rows: " _N

* geography
gen str2 dprov = substr(id_parent_2003, 1, 2)
gen str4 kabu  = substr(id_parent_2003, 1, 4)
egen dprov_id = group(dprov)
egen kab_id   = group(kabu)
egen prov_wave = group(dprov_id wave_num)
egen kab_wave  = group(kab_id wave_num)

quietly levelsof dprov_id, local(P)
di as text "  provinces: " `: word count `P''
quietly levelsof kab_id, local(K)
di as text "  kabupaten: " `: word count `K''

* ============================================================================
* BLOCK 1 — the decisive test. D_treat alone, no neighbour variable present,
* under progressively stronger regional fixed effects. If the earthquake effect
* is purely a regional shock misattributed to desa, it dies HERE.
* ============================================================================
di as text ""
di as text "==== BLOCK 1: D_treat alone under stronger regional FE (conflict_any) ===="

quietly reghdfe conflict_any D_treat $ctrl_base, ///
    absorb(village_code wave_num) vce(cluster village_code)
di as text "  village + wave FE          : D_treat=" %9.6f _b[D_treat] ///
    " (SE " %8.6f _se[D_treat] ")  t=" %6.2f _b[D_treat]/_se[D_treat] "  N=" e(N)

quietly reghdfe conflict_any D_treat $ctrl_base, ///
    absorb(village_code prov_wave) vce(cluster village_code)
di as text "  village + province x wave  : D_treat=" %9.6f _b[D_treat] ///
    " (SE " %8.6f _se[D_treat] ")  t=" %6.2f _b[D_treat]/_se[D_treat] "  N=" e(N)

quietly reghdfe conflict_any D_treat $ctrl_base, ///
    absorb(village_code kab_wave) vce(cluster village_code)
di as text "  village + kabupaten x wave : D_treat=" %9.6f _b[D_treat] ///
    " (SE " %8.6f _se[D_treat] ")  t=" %6.2f _b[D_treat]/_se[D_treat] "  N=" e(N)

di as text ""
di as text "  same three, kabupaten-clustered:"
foreach fe in wave_num prov_wave kab_wave {
    quietly reghdfe conflict_any D_treat $ctrl_base, ///
        absorb(village_code `fe') vce(cluster kab_id)
    di as text "    absorb(village_code `fe'): D_treat=" %9.6f _b[D_treat] ///
        " (SE " %8.6f _se[D_treat] ")  t=" %6.2f _b[D_treat]/_se[D_treat] ///
        "  clusters=" e(N_clust)
}

di as text ""
di as text "  focal outcome conflict_desa (waves 3-8):"
foreach fe in wave_num prov_wave kab_wave {
    quietly reghdfe conflict_desa D_treat $ctrl_base, ///
        absorb(village_code `fe') vce(cluster village_code)
    di as text "    absorb(village_code `fe'): D_treat=" %9.6f _b[D_treat] ///
        " (SE " %8.6f _se[D_treat] ")  t=" %6.2f _b[D_treat]/_se[D_treat] "  N=" e(N)
}

* ============================================================================
* BLOCK 2 — how much of D_treat is left once nshare is partialled out?
* Residualise both on the FE and controls, then correlate. A partial |rho| near
* 1 means reading (ii): the share is mechanically absorbing own treatment.
* ============================================================================
di as text ""
di as text "==== BLOCK 2: partial correlation of D_treat with nshare_abs ===="
quietly reghdfe D_treat $ctrl_base, absorb(village_code wave_num) resid
quietly predict double rD, resid
quietly summarize rD
di as text "  residual SD of D_treat (village+wave FE) = " %8.5f r(sd)

foreach r in 10 25 50 100 {
    quietly reghdfe nshare_abs_r`r' $ctrl_base, absorb(village_code wave_num) resid
    quietly predict double rS`r', resid
    quietly corr rD rS`r'
    local rho = r(rho)
    quietly summarize rS`r'
    di as text "  r=`r' km: partial corr(D_treat, nshare) = " %7.4f `rho' ///
        "   residual SD(nshare) = " %8.5f r(sd) ///
        "   shared variance = " %5.1f 100*`rho'^2 "%"
    drop rS`r'
}
drop rD

* ============================================================================
* BLOCK 3 — the continuous-share specification under province x wave FE
* ============================================================================
di as text ""
di as text "==== BLOCK 3: continuous share + province x wave FE (conflict_any) ===="
foreach r in 10 25 50 100 {
    quietly reghdfe conflict_any D_treat nshare_abs_r`r' $ctrl_base, ///
        absorb(village_code prov_wave) vce(cluster village_code)
    di as text "  r=`r' km: D_treat=" %9.6f _b[D_treat] " (SE " %8.6f _se[D_treat] ")" ///
        "  t=" %6.2f _b[D_treat]/_se[D_treat] ///
        "  share=" %9.6f _b[nshare_abs_r`r'] " (SE " %8.6f _se[nshare_abs_r`r'] ")" ///
        "  N=" e(N)
}

* ============================================================================
* BLOCK 4 — binary NDIS under province x wave FE, comparable to the main table
* ============================================================================
di as text ""
di as text "==== BLOCK 4: binary NDIS + province x wave FE (conflict_any) ===="
foreach r in 10 25 50 100 {
    quietly reghdfe conflict_any D_treat ndis_abs_r`r' $ctrl_base, ///
        absorb(village_code prov_wave) vce(cluster village_code)
    di as text "  r=`r' km: D_treat=" %9.6f _b[D_treat] " (SE " %8.6f _se[D_treat] ")" ///
        "  t=" %6.2f _b[D_treat]/_se[D_treat] ///
        "  NDIS=" %9.6f _b[ndis_abs_r`r'] " (SE " %8.6f _se[ndis_abs_r`r'] ")" ///
        "  N=" e(N)
}

di as text ""
di as text "==== BLOCK 4b: binary NDIS + province x wave FE (conflict_desa) ===="
foreach r in 10 25 50 100 {
    quietly reghdfe conflict_desa D_treat ndis_abs_r`r' $ctrl_base, ///
        absorb(village_code prov_wave) vce(cluster village_code)
    di as text "  r=`r' km: D_treat=" %9.6f _b[D_treat] " (SE " %8.6f _se[D_treat] ")" ///
        "  t=" %6.2f _b[D_treat]/_se[D_treat] ///
        "  NDIS=" %9.6f _b[ndis_abs_r`r'] " (SE " %8.6f _se[ndis_abs_r`r'] ")" ///
        "  N=" e(N)
}

di as text ""
di as text "zz_ndis_regional_resolution_20260812.do DONE $S_DATE $S_TIME"
log close
