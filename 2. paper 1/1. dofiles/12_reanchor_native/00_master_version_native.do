********************************************************************************
* 00_master_version_native.do
* Year-generic master for one baseline version of Paper 1.
*
* Usage: do "1. dofiles/12_reanchor_native/00_master_version_native.do" 2008
*        (valid anchor: 2003, 2008, 2011; 2005 is the canonical pipeline and has
*         its own master, 00_master_paper1_nb2005.do)
*
* ARCHITECTURE. There is no separate version directory. Every Tier-A artifact is
* year-suffixed (chain_crosswalk_to_2008.csv, peta_desa_2008.gpkg,
* podes_mmi_p2008_b2008.dta, analysis_panel_v2008.dta) and every Tier-B output
* carries a _v<year> suffix, so all four versions coexist in the canonical
* folders with no path rewrites and no duplicated shared inputs.
*
* WHAT IS SHARED AND MUST ALREADY EXIST (built once, read by every version):
*   3. temp/podes_full_preaggregate.dta      raw village x wave PODES
*   3. temp/chain_crosswalk_to_2003.csv      the wave-village universe
*   3. temp/peta_desa_2003.gpkg              L3 geometry donor, and the 2003 map
*   00. rawdata/...                          PODES, MFD crosswalks, 2014 shapefile
*   0. dataset/gis/gempa bumi/...            ShakeMap rasters, KRB vector
*
* THE KEY-NAME TRAP. From 00b onward the merge key is named id_parent_2003 for
* compatibility with the 2005-era battery, but it HOLDS this version's anchor
* values. Every panel carries anchor_year; read that, never the variable name.
********************************************************************************
version 19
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
args ANCHOR
if !inlist("`ANCHOR'", "2003", "2008", "2011") {
    di as error "00_master_version_native.do requires an anchor year (2003/2008/2011)"
    di as error "The 2005 baseline has its own master: 00_master_paper1_nb2005.do"
    exit 198
}

local ts = subinstr("$S_DATE", " ", "_", .) + "_" + subinstr("$S_TIME", ":", "-", .)
log using "2. log/00_master_v`ANCHOR'_`ts'.log", replace text

local GIS_PYTHON "/Users/billytulungen/gis-env/bin/python3"
local NAT "1. dofiles/12_reanchor_native"
local VDO "1. dofiles/versions/v`ANCHOR'"

* ── run switches ─────────────────────────────────────────────────────────────
local run_tierA 1     // crosswalk, map, spatial joins, panel build
local run_tierB 1     // DiD battery

global FAILED ""

capture program drop _step
program define _step
    args tag file arg
    di as text _newline(2) _dup(78) "="
    di as text "[`tag']  `file' `arg'"
    di as text _dup(78) "="
    capture noisily do "`file'" `arg'
    if _rc {
        di as error ">>> [`tag'] FAILED with rc = " _rc
        global FAILED "$FAILED `tag'"
    }
end

capture program drop _pystep
program define _pystep
    args tag script arg
    di as text _newline(2) _dup(78) "="
    di as text "[`tag']  (python) `script' `arg'"
    di as text _dup(78) "="
    capture noisily shell bash -c "source '/Users/billytulungen/gis-env/bin/activate' && python3 '`script'' `arg'"
    if _rc {
        di as error ">>> [`tag'] FAILED with rc = " _rc
        global FAILED "$FAILED `tag'"
    }
end

di _dup(78) "="
di "MASTER — baseline version `ANCHOR'    $S_DATE $S_TIME"
di _dup(78) "="

* ── shared prerequisites ─────────────────────────────────────────────────────
foreach f in "3. temp/podes_full_preaggregate.dta" ///
             "3. temp/chain_crosswalk_to_2003.csv" ///
             "3. temp/peta_desa_2003.gpkg"          ///
             "4. cleandata/podes_panel_harmonized.dta" {
    capture confirm file "`f'"
    if _rc {
        di as error "MISSING SHARED INPUT: `f'"
        di as error "Run the canonical Tier-A pipeline before building a version."
        log close
        exit 601
    }
}
di "  shared inputs present."

********************************************************************************
* TIER A — data layer for this anchor
********************************************************************************
if `run_tierA' {

    * A.1 native anchor crosswalk. 2003 already has one (chain_crosswalk_to_2003)
    if "`ANCHOR'" != "2003" {
        _step "A.1" "1. dofiles/auxiliary/build_chain_crosswalk_native.do" `ANCHOR'
    }
    else di as text "[A.1] skipped: chain_crosswalk_to_2003.csv is the shared universe file"

    * A.2 boundary map. 2003 already has one from auxiliary/build_peta_2003.py
    if "`ANCHOR'" != "2003" {
        _pystep "A.2" "1. dofiles/gis/build_peta_native_from2014.py" `ANCHOR'
    }
    else di as text "[A.2] skipped: peta_desa_2003.gpkg already built by build_peta_2003.py"

    * A.3 KRB seismic-hazard join -> in_sample
    _pystep "A.3" "1. dofiles/gis/04b_krb_spatial_join_native.py" `ANCHOR'

    * A.4 ShakeMap MMI join (the long one: a full raster pass over ~2,100 events)
    _pystep "A.4" "1. dofiles/gis/04a_mmi_spatial_join_native.py" `ANCHOR'

    * A.5 collapse PODES onto the anchor identity
    _step "A.5" "`NAT'/12a_collapse_podes_native.do" `ANCHOR'

    * A.6 merge MMI + KRB onto the anchor panel
    _step "A.6" "`NAT'/12b_merge_mmi_native.do" `ANCHOR'

    * A.7 survey-window-aligned exposure
    _pystep "A.7" "`NAT'/06_build_exposure_windowed_native.py" `ANCHOR'

    * A.8 window-aligned first-exposure cohorts
    _step "A.8" "`NAT'/12d_build_firstexp_native.do" `ANCHOR'

    * A.9 event-level first-exposure assignment (backbone of the stacked design)
    _pystep "A.9" "`NAT'/10_build_event_assignment_native.py" `ANCHOR'

    * A.10 analysis panel: baseline controls + this version's wave arithmetic
    _step "A.10" "`NAT'/00b_build_analysis_panel_native.do" `ANCHOR'
}

* guard: Tier B cannot run without the analysis panel
capture confirm file "4. cleandata/analysis_panel_v`ANCHOR'.dta"
if _rc {
    di as error "MISSING: 4. cleandata/analysis_panel_v`ANCHOR'.dta — Tier A did not complete."
    di as error "Failed steps so far:$FAILED"
    log close
    exit 601
}

********************************************************************************
* TIER B — DiD battery, generated by make_version_dofiles.py
********************************************************************************
if `run_tierB' {
    * B.1 main TWFE + descriptives
    _step "B.1" "`VDO'/06_analysis_main_windowed_v`ANCHOR'.do"

    * B.2 staggered estimators. The user's requirement is depth here: CS(2021)
    * with the joint-Wald pre-trend test, plus Sun-Abraham and dCdH so no single
    * estimator carries the result.
    _step "B.2.1" "`VDO'/08_analysis_csdid_v`ANCHOR'.do"
    _step "B.2.2" "`VDO'/08_analysis_sunab_v`ANCHOR'.do"
    _step "B.2.3" "`VDO'/08_dcdh_absorbing_v`ANCHOR'.do"
    _step "B.2.4" "`VDO'/13_stacked_event_v`ANCHOR'.do"

    * B.3 pre-trend evidence: power to detect a trend, and sensitivity to
    * violating it. A pre-trend test that passes without power says nothing.
    _step "B.3.1" "`VDO'/34_pretrends_power_v`ANCHOR'.do"
    _step "B.3.2" "`VDO'/35_honestdid_csdid_v`ANCHOR'.do"
    _step "B.3.3" "`VDO'/08_honestdid_sa_v`ANCHOR'.do"

    * B.4 exhibits
    _step "B.4.1" "`VDO'/10_eventstudy_estcomp_figs_v`ANCHOR'.do"
    _step "B.4.2" "`VDO'/11_export_staggered_windowed_v`ANCHOR'.do"
}

********************************************************************************
di _newline(2) _dup(78) "="
if "$FAILED" == "" {
    di "MASTER v`ANCHOR' COMPLETE — every step returned rc = 0.   $S_TIME"
}
else {
    di as error "MASTER v`ANCHOR' finished WITH FAILURES:$FAILED"
    di as error "Read the step logs before using any output from this run."
}
di _dup(78) "="
log close
