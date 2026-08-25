********************************************************************************
* 09_ndis_spillover_nb2005.do
* Neighbour-treatment spillover test, Amarasinghe, Raschky, Zenou & Zhou (2026,
* European Economic Review 181, 105194), Tables 1 and B.12.
*
* Own treatment and neighbour treatment enter the SAME equation, one column per
* distance cut-off r in {10, 25, 50, 100} km:
*
*     y_it = beta*OWN_it + gamma*NDIS_it(r) + X_it + mu_i + lambda_t + e_it
*
* NDIS_it(r) = 1 if at least one OTHER village within r km is treated at wave t.
*
* The question is NOT whether gamma is large. It is whether beta MOVES. If the
* direct coefficient is stable once neighbour exposure is controlled, the
* untreated comparison villages are not contaminated and SUTVA is defended with
* evidence. Reference to beat: D_treat = -0.0202359 (0.0032841), N = 292,712,
* Tier-B run 2026-08-09.
*
* Four panels:
*   A  conflict_any   on D_treat (absorbing) + ndis_abs
*   B  conflict_any   on d6_w1   (episodic)  + ndis_epi
*   C  conflict_desa  on D_treat (absorbing) + ndis_abs   [waves 3-8]
*   D  conflict_desa  on d6_w1   (episodic)  + ndis_epi   [waves 3-8]
*
* conflict_desa is not in the 2005 questionnaire, so Panels C-D lose wave 2.
* That is a stated sample change, not a silent one.
*
* Input:  4. cleandata/analysis_panel_nb2005.dta
*         3. temp/exposure_windowed_nb2005.csv   (d6_w1)
*         3. temp/firstexp_windowed_nb2005.dta   (g_wave)
*         3. temp/ndis_spatial_nb2005.csv        (ndis_*, nshare_*, nconf_*)
* Output: 5. output/tables/tab_ndis_spillover_nb2005.tex
*         2. log/09_ndis_spillover_nb2005.log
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
log using "2. log/09_ndis_spillover_nb2005.log", replace text

di as text "==== NDIS spillover test (10/25/50/100 km) — $S_DATE $S_TIME ===="

* Baseline x wave controls, identical to 06_analysis_main_windowed_nb2005.do:31
global ctrl_base "bxw_any_hh_elec_3 bxw_any_hh_elec_4 bxw_any_hh_elec_5 bxw_any_hh_elec_6 bxw_any_hh_elec_7 bxw_any_hh_elec_8 bxw_rd_asph_3 bxw_rd_asph_4 bxw_rd_asph_5 bxw_rd_asph_6 bxw_rd_asph_7 bxw_rd_asph_8 bxw_internet_3 bxw_internet_4 bxw_internet_5 bxw_internet_6 bxw_internet_7 bxw_internet_8 bxw_police_3 bxw_police_4 bxw_police_5 bxw_police_6 bxw_police_7 bxw_police_8 bxw_pusk_avail_3 bxw_pusk_avail_4 bxw_pusk_avail_5 bxw_pusk_avail_6 bxw_pusk_avail_7 bxw_pusk_avail_8 bxw_n_schl_prm_3 bxw_n_schl_prm_4 bxw_n_schl_prm_5 bxw_n_schl_prm_6 bxw_n_schl_prm_7 bxw_n_schl_prm_8 bxw_dist_district_cap_3 bxw_dist_district_cap_4 bxw_dist_district_cap_5 bxw_dist_district_cap_6 bxw_dist_district_cap_7 bxw_dist_district_cap_8"

* ---- episodic exposure -----------------------------------------------------
import delimited "3. temp/exposure_windowed_nb2005.csv", clear stringcols(1)
keep id_parent_2003 year_podes d6_w1
tempfile expo
save `expo'

* ---- NDIS spatial objects --------------------------------------------------
import delimited "3. temp/ndis_spatial_nb2005.csv", clear stringcols(1)
di as text "  ndis_spatial rows: " _N
tempfile ndis
save `ndis'

* ---- panel -----------------------------------------------------------------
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

merge 1:1 id_parent_2003 wave_num using `ndis'
count if _merge == 1
di as text "  master-only (no NDIS row): " r(N)
count if _merge == 2
di as text "  using-only (NDIS row, no panel row): " r(N)
count if _merge == 3
di as text "  matched: " r(N)
keep if _merge == 3
drop _merge

* kabupaten id for the alternative clustering row
gen str4 kabu = substr(id_parent_2003, 1, 4)
egen kab_id = group(kabu)

label var D_treat "Ever exposed MMI\(\geq\)VI (absorbing)"
label var d6_w1   "MMI\(\geq\)VI (window \(t{-}1\))"
foreach r in 10 25 50 100 {
    label var ndis_abs_r`r' "Neighbour treated within `r' km"
    label var ndis_epi_r`r' "Neighbour treated within `r' km"
}

* ============================================================================
* PRE-FLIGHT GATE. If an NDIS indicator approaches 1 for nearly every village in
* the later waves it is absorbed by the wave fixed effects and its column is
* uninformative. A null must then be reported as "no identifying variation", not
* as "no spillover". This is the same failure Amarasinghe hit with their
* contiguity network (their Table B.13), where too few units were connected but
* untreated.
* ============================================================================
di as text ""
di as text "==== PRE-FLIGHT: NDIS exposure means by wave ===="
di as text "  absorbing:"
tabstat ndis_abs_r10 ndis_abs_r25 ndis_abs_r50 ndis_abs_r100, ///
    by(wave_num) stat(mean) format(%9.4f)
di as text "  episodic:"
tabstat ndis_epi_r10 ndis_epi_r25 ndis_epi_r50 ndis_epi_r100, ///
    by(wave_num) stat(mean) format(%9.4f)

di as text ""
di as text "  WITHIN-VILLAGE variation (SD of the within transform; zero => absorbed by FE):"
foreach v of varlist ndis_abs_r10 ndis_abs_r25 ndis_abs_r50 ndis_abs_r100 ///
                     ndis_epi_r10 ndis_epi_r25 ndis_epi_r50 ndis_epi_r100 {
    quietly egen double _m_`v' = mean(`v'), by(id_parent_2003)
    quietly gen double _w_`v' = `v' - _m_`v'
    quietly summarize _w_`v'
    di as text "    `v': within-SD = " %8.5f r(sd)
    drop _m_`v' _w_`v'
}

quietly summarize conflict_any
local base_any = r(mean)
quietly summarize conflict_desa
local base_desa = r(mean)
di as text ""
di as text "  baseline conflict_any  = " %6.4f `base_any'
di as text "  baseline conflict_desa = " %6.4f `base_desa'

* ============================================================================
* PANEL A — conflict_any, absorbing own treatment
* ============================================================================
di as text ""
di as text "==== PANEL A: conflict_any ~ D_treat + ndis_abs ===="
eststo clear
eststo A0: reghdfe conflict_any D_treat $ctrl_base, ///
    absorb(village_code wave_num) vce(cluster village_code)
estadd scalar basemean = `base_any'
di as text "  A0 (no NDIS): D_treat=" %9.6f _b[D_treat] " (SE " %8.6f _se[D_treat] ")  N=" e(N)
local ref_b = _b[D_treat]

foreach r in 10 25 50 100 {
    eststo A`r': reghdfe conflict_any D_treat ndis_abs_r`r' $ctrl_base, ///
        absorb(village_code wave_num) vce(cluster village_code)
    estadd scalar basemean = `base_any'
    local pct = 100 * (_b[D_treat] - `ref_b') / abs(`ref_b')
    di as text "  A`r': D_treat=" %9.6f _b[D_treat] " (SE " %8.6f _se[D_treat] ")" ///
        "  NDIS=" %9.6f _b[ndis_abs_r`r'] " (SE " %8.6f _se[ndis_abs_r`r'] ")" ///
        "  N=" e(N) "  shift vs A0=" %6.2f `pct' "%"
}

* ============================================================================
* PANEL B — conflict_any, episodic own treatment
* ============================================================================
di as text ""
di as text "==== PANEL B: conflict_any ~ d6_w1 + ndis_epi ===="
eststo B0: reghdfe conflict_any d6_w1 $ctrl_base, ///
    absorb(village_code wave_num) vce(cluster village_code)
estadd scalar basemean = `base_any'
di as text "  B0 (no NDIS): d6_w1=" %9.6f _b[d6_w1] " (SE " %8.6f _se[d6_w1] ")  N=" e(N)
local ref_b = _b[d6_w1]

foreach r in 10 25 50 100 {
    eststo B`r': reghdfe conflict_any d6_w1 ndis_epi_r`r' $ctrl_base, ///
        absorb(village_code wave_num) vce(cluster village_code)
    estadd scalar basemean = `base_any'
    di as text "  B`r': d6_w1=" %9.6f _b[d6_w1] " (SE " %8.6f _se[d6_w1] ")" ///
        "  NDIS=" %9.6f _b[ndis_epi_r`r'] " (SE " %8.6f _se[ndis_epi_r`r'] ")" ///
        "  N=" e(N)
}

* ============================================================================
* PANEL C — conflict_desa, absorbing own treatment (waves 3-8)
* ============================================================================
di as text ""
di as text "==== PANEL C: conflict_desa ~ D_treat + ndis_abs (waves 3-8) ===="
eststo C0: reghdfe conflict_desa D_treat $ctrl_base, ///
    absorb(village_code wave_num) vce(cluster village_code)
estadd scalar basemean = `base_desa'
di as text "  C0 (no NDIS): D_treat=" %9.6f _b[D_treat] " (SE " %8.6f _se[D_treat] ")  N=" e(N)
local ref_b = _b[D_treat]

foreach r in 10 25 50 100 {
    eststo C`r': reghdfe conflict_desa D_treat ndis_abs_r`r' $ctrl_base, ///
        absorb(village_code wave_num) vce(cluster village_code)
    estadd scalar basemean = `base_desa'
    local pct = 100 * (_b[D_treat] - `ref_b') / abs(`ref_b')
    di as text "  C`r': D_treat=" %9.6f _b[D_treat] " (SE " %8.6f _se[D_treat] ")" ///
        "  NDIS=" %9.6f _b[ndis_abs_r`r'] " (SE " %8.6f _se[ndis_abs_r`r'] ")" ///
        "  N=" e(N) "  shift vs C0=" %6.2f `pct' "%"
}

* ============================================================================
* PANEL D — conflict_desa, episodic own treatment (waves 3-8)
* ============================================================================
di as text ""
di as text "==== PANEL D: conflict_desa ~ d6_w1 + ndis_epi (waves 3-8) ===="
eststo D0: reghdfe conflict_desa d6_w1 $ctrl_base, ///
    absorb(village_code wave_num) vce(cluster village_code)
estadd scalar basemean = `base_desa'
di as text "  D0 (no NDIS): d6_w1=" %9.6f _b[d6_w1] " (SE " %8.6f _se[d6_w1] ")  N=" e(N)

foreach r in 10 25 50 100 {
    eststo D`r': reghdfe conflict_desa d6_w1 ndis_epi_r`r' $ctrl_base, ///
        absorb(village_code wave_num) vce(cluster village_code)
    estadd scalar basemean = `base_desa'
    di as text "  D`r': d6_w1=" %9.6f _b[d6_w1] " (SE " %8.6f _se[d6_w1] ")" ///
        "  NDIS=" %9.6f _b[ndis_epi_r`r'] " (SE " %8.6f _se[ndis_epi_r`r'] ")" ///
        "  N=" e(N)
}

* ============================================================================
* SECONDARY 1 — kabupaten clustering (logged, not tabled unless it moves)
* ============================================================================
di as text ""
di as text "==== SECONDARY: kabupaten-clustered SEs, conflict_any + ndis_abs ===="
foreach r in 10 25 50 100 {
    quietly reghdfe conflict_any D_treat ndis_abs_r`r' $ctrl_base, ///
        absorb(village_code wave_num) vce(cluster kab_id)
    di as text "  r=`r' km: D_treat=" %9.6f _b[D_treat] " (SE " %8.6f _se[D_treat] ")" ///
        "  t=" %6.2f _b[D_treat]/_se[D_treat] ///
        "  NDIS=" %9.6f _b[ndis_abs_r`r'] " (SE " %8.6f _se[ndis_abs_r`r'] ")" ///
        "  clusters=" e(N_clust)
}

* ============================================================================
* SECONDARY 2 — adding the neighbour-conflict spatial lag (Amarasinghe's
* NConflict). It is mechanically endogenous, so it is reported alongside the
* clean specification, never instead of it.
* ============================================================================
di as text ""
di as text "==== SECONDARY: adding neighbour-conflict lag (endogenous) ===="
foreach r in 10 25 50 100 {
    quietly reghdfe conflict_any D_treat ndis_abs_r`r' nconf_any_r`r' $ctrl_base, ///
        absorb(village_code wave_num) vce(cluster village_code)
    di as text "  r=`r' km: D_treat=" %9.6f _b[D_treat] " (SE " %8.6f _se[D_treat] ")" ///
        "  NDIS=" %9.6f _b[ndis_abs_r`r'] ///
        "  NConflict=" %9.6f _b[nconf_any_r`r'] " (SE " %8.6f _se[nconf_any_r`r'] ")" ///
        "  N=" e(N)
}

* ============================================================================
* SECONDARY 3 — continuous neighbour share instead of the binary indicator
* ============================================================================
di as text ""
di as text "==== SECONDARY: continuous neighbour treated share ===="
foreach r in 10 25 50 100 {
    quietly reghdfe conflict_any D_treat nshare_abs_r`r' $ctrl_base, ///
        absorb(village_code wave_num) vce(cluster village_code)
    di as text "  r=`r' km: D_treat=" %9.6f _b[D_treat] " (SE " %8.6f _se[D_treat] ")" ///
        "  share=" %9.6f _b[nshare_abs_r`r'] " (SE " %8.6f _se[nshare_abs_r`r'] ")" ///
        "  N=" e(N)
}

* ============================================================================
* EXPORT
* ============================================================================
local mt `""No neighbour control" "10 km" "25 km" "50 km" "100 km""'

esttab A0 A10 A25 A50 A100 using "5. output/tables/tab_ndis_spillover_nb2005.tex", ///
    replace booktabs label keep(D_treat ndis_abs_r10 ndis_abs_r25 ndis_abs_r50 ndis_abs_r100) ///
    mgroups("Panel A: any communal conflict, absorbing exposure", pattern(1 0 0 0 0) ///
        prefix(\multicolumn{@span}{c}{) suffix(}) span erepeat(\cmidrule(lr){@span})) ///
    mtitles(`mt') b(4) se(4) star(* 0.1 ** 0.05 *** 0.01) ///
    stats(basemean N, fmt(%9.4f %9.0fc) labels("Baseline mean" "Observations")) ///
    nonotes fragment

esttab B0 B10 B25 B50 B100 using "5. output/tables/tab_ndis_spillover_nb2005.tex", ///
    append booktabs label keep(d6_w1 ndis_epi_r10 ndis_epi_r25 ndis_epi_r50 ndis_epi_r100) ///
    mgroups("Panel B: any communal conflict, episodic exposure", pattern(1 0 0 0 0) ///
        prefix(\multicolumn{@span}{c}{) suffix(}) span erepeat(\cmidrule(lr){@span})) ///
    mtitles(`mt') b(4) se(4) star(* 0.1 ** 0.05 *** 0.01) ///
    stats(basemean N, fmt(%9.4f %9.0fc) labels("Baseline mean" "Observations")) ///
    nonotes fragment

esttab C0 C10 C25 C50 C100 using "5. output/tables/tab_ndis_spillover_nb2005.tex", ///
    append booktabs label keep(D_treat ndis_abs_r10 ndis_abs_r25 ndis_abs_r50 ndis_abs_r100) ///
    mgroups("Panel C: inter-village conflict, absorbing exposure (waves 3--8)", pattern(1 0 0 0 0) ///
        prefix(\multicolumn{@span}{c}{) suffix(}) span erepeat(\cmidrule(lr){@span})) ///
    mtitles(`mt') b(4) se(4) star(* 0.1 ** 0.05 *** 0.01) ///
    stats(basemean N, fmt(%9.4f %9.0fc) labels("Baseline mean" "Observations")) ///
    nonotes fragment

esttab D0 D10 D25 D50 D100 using "5. output/tables/tab_ndis_spillover_nb2005.tex", ///
    append booktabs label keep(d6_w1 ndis_epi_r10 ndis_epi_r25 ndis_epi_r50 ndis_epi_r100) ///
    mgroups("Panel D: inter-village conflict, episodic exposure (waves 3--8)", pattern(1 0 0 0 0) ///
        prefix(\multicolumn{@span}{c}{) suffix(}) span erepeat(\cmidrule(lr){@span})) ///
    mtitles(`mt') b(4) se(4) star(* 0.1 ** 0.05 *** 0.01) ///
    stats(basemean N, fmt(%9.4f %9.0fc) labels("Baseline mean" "Observations")) ///
    nonotes addnotes( ///
        "Each column adds a neighbour-exposure indicator equal to one if at least one other" ///
        "village within the stated radius is exposed in that wave, following Amarasinghe et al." ///
        "(2026). Column (1) omits it and reproduces the corresponding main specification. All" ///
        "specifications include village and wave fixed effects and baseline-by-wave controls." ///
        "Standard errors clustered at village level in parentheses. Inter-village conflict is" ///
        "not in the 2005 questionnaire, so Panels C and D use waves 3--8." ///
        "* p\$<\$0.1, ** p\$<\$0.05, *** p\$<\$0.01") ///
    fragment

capture confirm file "5. output/tables/tab_ndis_spillover_nb2005.tex"
if _rc {
    di as error _newline "  GAGAL: tab_ndis_spillover_nb2005.tex tidak terbentuk"
}
else {
    di as text _newline "  tabel terkonfirmasi: 5. output/tables/tab_ndis_spillover_nb2005.tex"
}

di as text "09_ndis_spillover_nb2005.do DONE $S_DATE $S_TIME"
log close
