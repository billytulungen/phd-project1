********************************************************************************
* 12c_audit_core_p2005.do
* AUDIT: compare core Paper-1 results under the 2003-hybrid anchor (existing
* podes_mmi_native_b2005.dta) vs the new 2005-parent anchor (podes_mmi_p2005_b2005.dta).
*
* Isolates the anchor change:
*   PRIMARY  : TWFE calendar treatment (L_D_mmi6, L_mmi_mean) — fully native,
*              same estimator/controls/outcome on BOTH panels. Only the boundary
*              anchor differs.
*   SECONDARY: window-aligned absorbing D_treat + CS(2021). For the 2005 panel the
*              cohort g_wave is bridged from the 2003 window-aligned cohort
*              (firstexp_windowed_nb2005.dta) via id_parent_2005->id_parent_2003
*              (borrows real event-date timing), restricted to natively-exposed
*              villages. Labelled approximate.
*
* NOTE: the paper's PUBLISHED headline uses survey-windowed d6_w1 (exposure_windowed
*   CSV, id_parent_2003). Rebuilding that at 2005 needs native event-level data
*   (Phase B). This audit therefore compares the native-calendar spec, which is
*   available identically at both resolutions.
*
* Output: 3. temp/reanchor2005_audit_results.dta (posted comparison)
********************************************************************************
version 19
unicode encoding set "utf-8"
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"
log using "2. log/12c_audit_core_p2005.log", replace text

di as text "========================================================"
di as text " AUDIT: 2003-hybrid vs 2005-parent anchor — core results"
di as text " Date: $S_DATE $S_TIME"
di as text "========================================================"

* Controls (2026-07-17): pop/n_hh dropped -- absent from raw PODES 2014+ (BPS stopped
* disseminating them), so they were fabricated zeros and are now honestly missing.
* Puskesmas count -> binary pusk_avail: PODES 2008 has no count (r604d_3/e_3 do not
* exist), so L_n_puskesmas alone deletes wave 2011. See session log 2026-07-17.
global ctrl_base "L_any_hh_elec L_rd_asph L_internet L_police L_pusk_avail L_n_schl_prm L_dist_district_cap"

* ── Build 2005 bridged window-aligned cohort (id_parent_2005 -> g_wave) ──────────
* map id_parent_2005 -> id_parent_2003 (unique), then borrow 2003 g_wave.
import delimited "3. temp/chain_crosswalk_to_2005.csv", clear stringcols(_all) varnames(1)
keep id_parent_2005 id_parent_2003
replace id_parent_2005 = string(real(id_parent_2005), "%010.0f") if !mi(real(id_parent_2005))
replace id_parent_2003 = string(real(id_parent_2003), "%010.0f") if !mi(real(id_parent_2003))
duplicates drop id_parent_2005 id_parent_2003, force
* keep one 2003 parent per 2005 parent (modal-ish: first)
bysort id_parent_2005 (id_parent_2003): keep if _n == 1
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
rename g_wave g_wave_bridge
keep id_parent_2005 g_wave_bridge
tempfile cohort2005
save `cohort2005'
qui count if !mi(g_wave_bridge)
di as text "  2005 parents with a bridged g_wave: " r(N)

* ── Results postfile ─────────────────────────────────────────────────────────────
tempname pf
postfile `pf' str8 anchor str20 spec str16 outcome double b se n using ///
    "3. temp/reanchor2005_audit_results.dta", replace

* ════════════════════════════════════════════════════════════════════════════════
* Program to run the full battery on a loaded, in_sample-restricted panel
* ════════════════════════════════════════════════════════════════════════════════
program define _runbattery
    args anchor
    * anchor is passed for labelling; panel already in memory + in_sample==1
    * wave_num
    cap drop wave_num
    gen wave_num = .
    replace wave_num = 2 if year_podes == 2005
    replace wave_num = 3 if year_podes == 2008
    replace wave_num = 4 if year_podes == 2011
    replace wave_num = 5 if year_podes == 2014
    replace wave_num = 6 if year_podes == 2018
    replace wave_num = 7 if year_podes == 2021
    replace wave_num = 8 if year_podes == 2024

    di as text ""
    di as text "==================== ANCHOR = `anchor' ===================="
    qui count
    di as text "  N (in_sample==1): " r(N)
    qui count if year_podes == 2005
    di as text "  villages: " r(N)
    qui summ conflict_any
    di as text "  base conflict_any:   " %7.4f r(mean)
    qui summ conflict_warga
    di as text "  base conflict_warga: " %7.4f r(mean)
end

* ════════════════════════════════════════════════════════════════════════════════
* PANEL A: 2003-HYBRID (existing analysis panel)
* ════════════════════════════════════════════════════════════════════════════════
use "4. cleandata/podes_mmi_native_b2005.dta", clear
keep if in_sample == 1
_runbattery "hybrid03"
* cohort (existing 2003 window-aligned)
merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_nb2005.dta", ///
    keepusing(g_wave) keep(master match) nogenerate
replace g_wave = 0 if missing(g_wave)
gen byte D_treat = (wave_num >= g_wave & g_wave > 0)

* PRIMARY: TWFE calendar
foreach y in conflict_any conflict_warga {
    qui reghdfe `y' L_D_mmi6 $ctrl_base, absorb(village_code year_podes) vce(cluster village_code)
    post `pf' ("hybrid03") ("TWFE_LD6") ("`y'") (_b[L_D_mmi6]) (_se[L_D_mmi6]) (e(N))
    di as text "  [hybrid03] TWFE L_D_mmi6 `y': b=" %8.4f _b[L_D_mmi6] " se=" %7.4f _se[L_D_mmi6] " N=" e(N)
}
qui reghdfe conflict_any L_mmi_mean $ctrl_base, absorb(village_code year_podes) vce(cluster village_code)
post `pf' ("hybrid03") ("TWFE_Lmmi") ("conflict_any") (_b[L_mmi_mean]) (_se[L_mmi_mean]) (e(N))
di as text "  [hybrid03] TWFE L_mmi_mean any: b=" %8.5f _b[L_mmi_mean] " se=" %7.5f _se[L_mmi_mean]

* SECONDARY: absorbing D_treat
foreach y in conflict_warga conflict_any {
    qui reghdfe `y' D_treat $ctrl_base, absorb(village_code year_podes) vce(cluster village_code)
    post `pf' ("hybrid03") ("TWFE_Dtreat") ("`y'") (_b[D_treat]) (_se[D_treat]) (e(N))
    di as text "  [hybrid03] TWFE D_treat `y': b=" %8.4f _b[D_treat] " se=" %7.4f _se[D_treat]
}
* SECONDARY: CS(2021)
foreach y in conflict_warga conflict_any {
    set seed 42
    capture noisily csdid `y' $ctrl_base, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
    if !_rc {
        qui csdid_estat simple
        mat T = r(table)
        post `pf' ("hybrid03") ("CS_ATT") ("`y'") (T[1,1]) (T[2,1]) (e(N))
        di as text "  [hybrid03] CS ATT `y': b=" %8.4f T[1,1] " se=" %7.4f T[2,1]
        qui csdid_estat event
        mat E = r(table)
        local pcols : colnames E
        local jj = 1
        foreach cn of local pcols {
            if "`cn'" == "Pre_avg" {
                post `pf' ("hybrid03") ("CS_Preavg") ("`y'") (E[1,`jj']) (E[2,`jj']) (e(N))
                di as text "  [hybrid03] CS Pre_avg `y': b=" %8.4f E[1,`jj'] " se=" %7.4f E[2,`jj']
            }
            local ++jj
        }
    }
    else di as error "  [hybrid03] csdid `y' FAILED rc=`_rc'"
}

* ════════════════════════════════════════════════════════════════════════════════
* PANEL B: 2005-PARENT (new coherent anchor)
* ════════════════════════════════════════════════════════════════════════════════
use "4. cleandata/podes_mmi_p2005_b2005.dta", clear
keep if in_sample == 1
_runbattery "parent05"
* native ever-exposed flag (WHO)
bysort village_code: egen byte _ever_native = max(inlist(1, L1_D_mmi6, L2_D_mmi6, L3_D_mmi6, D_exposure_interval))
* bridged window-aligned cohort (WHEN), restricted to natively-exposed
merge m:1 id_parent_2005 using `cohort2005', keepusing(g_wave_bridge) keep(master match) nogenerate
gen g_wave = g_wave_bridge
replace g_wave = 0 if missing(g_wave) | _ever_native == 0
gen byte D_treat = (wave_num >= g_wave & g_wave > 0)
qui count if g_wave > 2 & year_podes == 2005
di as text "  [parent05] estimable ever-treated villages (bridged cohorts 3-8): " r(N)

* PRIMARY: TWFE calendar (fully native)
foreach y in conflict_any conflict_warga {
    qui reghdfe `y' L_D_mmi6 $ctrl_base, absorb(village_code year_podes) vce(cluster village_code)
    post `pf' ("parent05") ("TWFE_LD6") ("`y'") (_b[L_D_mmi6]) (_se[L_D_mmi6]) (e(N))
    di as text "  [parent05] TWFE L_D_mmi6 `y': b=" %8.4f _b[L_D_mmi6] " se=" %7.4f _se[L_D_mmi6] " N=" e(N)
}
qui reghdfe conflict_any L_mmi_mean $ctrl_base, absorb(village_code year_podes) vce(cluster village_code)
post `pf' ("parent05") ("TWFE_Lmmi") ("conflict_any") (_b[L_mmi_mean]) (_se[L_mmi_mean]) (e(N))
di as text "  [parent05] TWFE L_mmi_mean any: b=" %8.5f _b[L_mmi_mean] " se=" %7.5f _se[L_mmi_mean]

* SECONDARY: absorbing D_treat (bridged cohort)
foreach y in conflict_warga conflict_any {
    qui reghdfe `y' D_treat $ctrl_base, absorb(village_code year_podes) vce(cluster village_code)
    post `pf' ("parent05") ("TWFE_Dtreat") ("`y'") (_b[D_treat]) (_se[D_treat]) (e(N))
    di as text "  [parent05] TWFE D_treat `y': b=" %8.4f _b[D_treat] " se=" %7.4f _se[D_treat]
}
* SECONDARY: CS(2021) with bridged cohort
foreach y in conflict_warga conflict_any {
    set seed 42
    capture noisily csdid `y' $ctrl_base, ivar(village_code) time(wave_num) gvar(g_wave) method(dripw) notyet
    if !_rc {
        qui csdid_estat simple
        mat T = r(table)
        post `pf' ("parent05") ("CS_ATT") ("`y'") (T[1,1]) (T[2,1]) (e(N))
        di as text "  [parent05] CS ATT `y': b=" %8.4f T[1,1] " se=" %7.4f T[2,1]
        qui csdid_estat event
        mat E = r(table)
        local pcols : colnames E
        local jj = 1
        foreach cn of local pcols {
            if "`cn'" == "Pre_avg" {
                post `pf' ("parent05") ("CS_Preavg") ("`y'") (E[1,`jj']) (E[2,`jj']) (e(N))
                di as text "  [parent05] CS Pre_avg `y': b=" %8.4f E[1,`jj'] " se=" %7.4f E[2,`jj']
            }
            local ++jj
        }
    }
    else di as error "  [parent05] csdid `y' FAILED rc=`_rc'"
}

postclose `pf'

* ── Display comparison ───────────────────────────────────────────────────────────
use "3. temp/reanchor2005_audit_results.dta", clear
gen t = b/se
format b se t %9.4f
di as text ""
di as text "==================== AUDIT COMPARISON ===================="
list anchor spec outcome b se t n, sepby(spec) noobs
di as text ""
di as text "12c_audit_core_p2005.do  DONE  $S_DATE $S_TIME"
log close
