********************************************************************************
* GENERATED FILE - do not edit by hand.
* Source   : 1. dofiles/35_honestdid_csdid_nb2005.do
* Generator: 1. dofiles/12_reanchor_native/make_version_dofiles.py
* Version  : baseline anchor 2003 (waves 2003 2005 2008 2011 2014 2018 2021 2024)
*
* wave_num, g_wave and D_treat are NOT rebuilt here: they are carried by
* 4. cleandata/analysis_panel_v2003.dta, which is the only artifact that knows
* this version's anchor year. $ctrl_bxw is read off the panel with `unab`.
*
* The merge key is still named id_parent_2003 for compatibility with the 2005-era
* battery, but it HOLDS 2003 values. Check anchor_year, never the variable name.
*
* OUTCOMES: this version estimates conflict_communal (primary) and conflict_gate,
* replacing the source file's conflict_warga and conflict_any. Some inherited
* prose may still read as if describing the old pair.
********************************************************************************
* [2026-07-28] $ctrl_base diganti kontrol BASELINE (bad-control fix);
* sumber data -> analysis_panel_v2003.dta. Lihat
* quality_reports/2026-07-28_primary_spec_RESOLUTION.md
********************************************************************************
* 35_honestdid_csdid_v2003.do
* HonestDiD (Rambachan & Roth 2023) on the PRIMARY estimator, CS(2021).
*
* Created 2026-07-20. The paper's HonestDiD analysis was run on the Sun-Abraham
* event study (08_honestdid_sa_v2003.do), justified in the text as the estimator
* "which has the cleanest lead structure". That is a weak justification for
* running the headline sensitivity analysis on a SECONDARY estimator while
* CS(2021) is the primary one, and a referee will ask.
*
* The real obstacle was that csdid leaves the raw group-time ATT(g,t) vector in
* e(b) (50 cells here), not the aggregated event study. But csdid_estat event
* DOES store the aggregate: r(bb) is the 1 x K event-study vector and r(vv) its
* K x K variance matrix. Feeding those to honestdid runs the sensitivity analysis
* on the primary estimator directly.
*
* Input:  4. cleandata/podes_mmi_p2003_b2003.dta, 3. temp/firstexp_windowed_p2003.dta
* Output: 2. log/35_honestdid_csdid_v2003.log
*         5. output/tables/tab_honestdid_csdid_v2003.csv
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
log using "2. log/35_honestdid_csdid_v2003.log", replace text

di as text "==== HonestDiD on CS(2021), the primary estimator — $S_DATE $S_TIME ===="

capture which honestdid
if _rc {
    di as error "honestdid not installed"
    log close
    exit 199
}

use "4. cleandata/analysis_panel_v2003.dta", clear
* [version build] build the baseline-x-wave control list from what this
* version's panel actually carries (7 controls x however many waves).
capture unab _bxw_list : bxw_*
if _rc == 0 {
    if "$ctrl_bxw"  == "" global ctrl_bxw  "`_bxw_list'"
    if "$ctrl_base" == "" global ctrl_base "`_bxw_list'"
}
di as text "[version build] baseline x wave controls: " wordcount("$ctrl_bxw")
keep if in_sample == 1
* [version build] wave_num comes from the version analysis panel when that
* is what was loaded; rebuilt here from this version's wave list otherwise.
capture confirm variable wave_num
if _rc {
    gen wave_num = .
    replace wave_num = 2 if year_podes == 2003
    replace wave_num = 3 if year_podes == 2005
    replace wave_num = 4 if year_podes == 2008
    replace wave_num = 5 if year_podes == 2011
    replace wave_num = 6 if year_podes == 2014
    replace wave_num = 7 if year_podes == 2018
    replace wave_num = 8 if year_podes == 2021
    replace wave_num = 9 if year_podes == 2024
    label var wave_num "PODES wave index (2 = 2003 ... 9 = 2024)"
}
* [version build] g_wave is already in the version analysis panel; files
* that loaded the raw MMI panel still need the merge, on the anchor key.
capture confirm variable g_wave
if _rc {
    merge m:1 id_parent_2003 using "3. temp/firstexp_windowed_p2003.dta", ///
        keepusing(g_wave) keep(master match) nogenerate
    replace g_wave = 0 if missing(g_wave)
}
drop if g_wave == 2

global ctrl_base "b0_any_hh_elec b0_rd_asph b0_internet b0_police b0_pusk_avail b0_n_schl_prm b0_dist_district_cap"

tempname pf
postfile `pf' str16 outcome double mbar double lb double ub ///
    using "3. temp/honestdid_csdid_v2003.dta", replace

foreach y in conflict_gate conflict_communal {

    di as text ""
    di as text "════════════════════════════════════════════════════════"
    di as text " HonestDiD on CS(2021) — outcome = `y'"
    di as text "════════════════════════════════════════════════════════"

    set seed 42
    * long2 added 2026-08-06 -- Stage 1 of the long2 migration, same reason as in
    * 08_analysis_csdid_v2003.do and 11_export_staggered_windowed_v2003.do.
    * HonestDiD consumes the aggregated event-study leads from csdid_estat event
    * (r(bb)/r(vv)), which is exactly the aggregation long2 governs, so this file
    * must match the primary csdid spec or its sensitivity results are stale.
    capture noisily csdid `y' $ctrl_base, ivar(village_code) time(wave_num) ///
        gvar(g_wave) method(dripw) notyet long2
    if _rc {
        di as error "  csdid failed for `y' rc=" _rc
        continue
    }
    di as text "  csdid N = " e(N)

    * window(-3 3): leads at -3 and -2 (reference -1), lags at 0..3
    capture noisily csdid_estat event, window(-3 3)
    if _rc {
        di as error "  csdid_estat event failed rc=" _rc
        continue
    }

    matrix bagg = r(bb)
    matrix vagg = r(vv)
    local K = colsof(bagg)
    local cn : colnames bagg
    di as text "  aggregated event-study vector (K = `K'):"
    di as text "    colnames: `cn'"
    matrix list bagg

    * Identify how many of the K columns are PRE-treatment. The names carry the
    * relative period, so count the negative ones rather than assuming.
    local npre = 0
    forvalues j = 1/`K' {
        local nm : word `j' of `cn'
        if strpos("`nm'", "m") | strpos("`nm'", "-") local ++npre
    }
    di as text "  detected numpre = `npre'  (numpost = " `K'-`npre' ")"

    if `npre' == 0 {
        di as error "  could not detect pre-periods from colnames; inspect above"
        continue
    }

    local npost = `K' - `npre'

    * The paper's headline estimand is the AGGREGATED ATT, not the first post
    * period. honestdid defaults to the latter, so we set l_vec to equal weights
    * across the post periods, which is the object the paper actually reports.
    matrix lvec = J(`npost', 1, 1/`npost')
    di as text "  l_vec = equal weights over `npost' post periods (the aggregated ATT)"

    di as text ""
    di as text "  ---- (A) target = first post period (honestdid default) ----"
    capture noisily honestdid, numpre(`npre') b(bagg) vcov(vagg) ///
        mvec(0 0.5 1 1.5 2) omit

    di as text ""
    di as text "  ---- (B) target = aggregated ATT (the paper's estimand) ----"
    capture noisily honestdid, numpre(`npre') b(bagg) vcov(vagg) ///
        l_vec(lvec) mvec(0 0.5 1 1.5 2) omit matasave(HD_`y')
    if _rc {
        di as error "  honestdid failed for `y' rc=" _rc
        continue
    }

    * BUG FIX 2026-07-22: this honestdid install (v1.3.4) never populates
    * r(table) for delta(rm)/delta(sd), so the old `matrix hd = r(table)' path
    * silently produced an all-missing hd and a header-only CSV. Pull the CI
    * matrix from the Mata results object instead.
    capture mata: st_matrix("hd", HD_`y'.CI)
    if !_rc {
        matrix list hd
        local nr = rowsof(hd)
        forvalues r = 1/`nr' {
            post `pf' ("`y'") (hd[`r',1]) (hd[`r',2]) (hd[`r',3])
        }
    }
}

postclose `pf'

preserve
    use "3. temp/honestdid_csdid_v2003.dta", clear
    format mbar lb ub %9.4f
    list, noobs clean
    export delimited using "5. output/tables/tab_honestdid_csdid_v2003.csv", replace
    di as text "  Saved: 5. output/tables/tab_honestdid_csdid_v2003.csv"
restore

di as text ""
di as text "35_honestdid_csdid_v2003.do DONE $S_DATE $S_TIME"
log close
