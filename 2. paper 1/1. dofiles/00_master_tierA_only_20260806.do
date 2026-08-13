version 19
clear all
unicode encoding set "utf-8"
set more off
capture log close
capture log close tierA

********************************************************************************
* 00_master_tierA_only_20260806.do
* TIER-A ONLY rebuild: raw BPS microdata + USGS/KRB GIS -> clean village panel.
*
* Derived from 00_master_paper1_nb2005.do (canonical master, UNCHANGED). This copy
* runs section [A] alone, with every Tier-B flag off, so the raw -> clean chain can
* be executed and diffed against the archived baseline without touching analysis.
*
* TWO DELIBERATE DIFFERENCES FROM THE CANONICAL MASTER
*
* 1. NEW STEP A.0 (build_chain_crosswalk.do), which the canonical master never runs.
*    The canonical order is wrong relative to the actual data dependencies:
*    clean_podes_0024.do reads "3. temp/chain_crosswalk_to_2003.csv" at line 17434
*    with no guard, but the only producer of that file is
*    auxiliary/build_chain_crosswalk.do, which the master invokes indirectly at A.2
*    -- i.e. AFTER A.1 has already consumed it. On a machine that has run before,
*    A.1 silently picks up the previous run's crosswalk and nobody notices. Running
*    A.0 first makes the crosswalk genuinely rebuilt from the raw BPS MFD .dbf files
*    in this run, which is the point of a from-raw rebuild.
*
* 2. NO Tier-B input guard. The canonical master's guard (lines 145-154) requires
*    "3. temp/exposure_windowed_nb2005.csv" with an uncaptured `error 601`, but that
*    file is written by step B0.0 (M1_dropin_2005_inputs.do), which runs AFTER the
*    guard. The guard is therefore unsatisfiable on a clean slate. It is irrelevant
*    here because this master stops at the end of Tier A.
*
* BOOTSTRAP LINKS THAT ARE **NOT** REBUILT BY THIS RUN (seeded from baseline;
* see 2026-08-06_tierA_dependency_map notes in the session log):
*   3. temp/crosswalk_all_waves_to_2003.dta   <- read by A.1:13415 BEFORE A.1 writes
*                                                it at 17517 (circular; prior-run
*                                                dependency that cannot be broken
*                                                without editing clean_podes_0024.do)
*   3. temp/manual_corrections_to_2003.csv    <- read by A.1:17479 inside `cap {}`;
*                                                producer no longer in the repo. If
*                                                absent the crosswalk SILENTLY loses
*                                                ~9,981 villages, with no error.
*   3. temp/peta_desa_2003.gpkg               <- input to A.4; producer
*                                                (04_build_peta_b2003.do) is outside
*                                                Tier A
*   3. temp/peta_desa_2005_OLD_2011shp.gpkg.bak <- L2 source for A.4; NO producer
*                                                anywhere in the repo
*   3. temp/chain_crosswalk_to_2005.csv       <- input to A.9; producer
*                                                auxiliary/build_chain_crosswalk_2005.do
*                                                is an orphan, called by nothing
*   4. cleandata/podes_mmi_b2005.dta          <- hard prereq of A.7's nested
*                                                04_mmi_merge_native.do:93; producer
*                                                gis/04_mmi_merge.do is not in any master
*
* PREREQUISITE ALREADY SATISFIED (2026-08-06): 4. cleandata/district_crosswalk.dta,
*   read WITHOUT a guard by A.1 at lines 6521, 8013 and 9722, was missing from disk
*   entirely. Rebuilt from 00. rawdata/Crosswalks/District_Proliferation_Crosswalk_
*   Revised_YearEndBPS_v2.xlsx via _archive/helpers_unused/clean_raw/
*   clean_district_crosswalk.do. Verified 548 obs; bps_1998..bps_2005 and year_est
*   means match district_crosswalk_complete_2025.dta exactly.
*
* RUNTIME: measured 2026-08-06, A.5a zonal statistics = 4.12 s/event over a 12-event
*   random sample (seed 42) x 2,102 events = ~145 min. Whole run estimated ~5 h.
********************************************************************************

local root       "/Users/billytulungen/PhD Project/2. paper 1"
local GIS_PYTHON "/Users/billytulungen/gis-env/bin/python3"
cd "`root'"
capture mkdir "2. log"

local ts = subinstr(subinstr("$S_DATE $S_TIME"," ","_",.),":","-",.)
log using "2. log/00_master_tierA_only_20260806_`ts'.log", replace text name(tierA)
di as text _newline(2) _dup(78) "="
di as text "00_master_tierA_only_20260806.do  START  $S_DATE $S_TIME"
di as text "Root: `root'"
di as text _dup(78) "="

global FAILED   ""
global N_FAILED = 0

capture program drop _step
program define _step
    args tag file
    di as text _newline _dup(78) "-"
    di as text "[`tag'] do `file'   ($S_TIME)"
    di as text _dup(78) "-"
    * Child do-files run `unicode encoding set "utf-8"` before `clear all`, which
    * errors r(4) if any data is in memory from the previous step. `clear` (not
    * `clear all`) so _step and the run flags survive.
    clear
    capture noisily do "`file'"
    if _rc {
        di as error "[`tag'] FAILED rc=" _rc "  (`file')"
        global FAILED "$FAILED `tag'(rc=`_rc')"
        global N_FAILED = $N_FAILED + 1
    }
    else {
        di as text "[`tag'] OK   ($S_TIME)"
    }
    capture do "1. dofiles/_reassert_pystep.do"
end

* RETURN CODES (fixed 2026-08-13). Stata's -shell- does NOT propagate the child's
* exit status into _rc; measured, a bare `shell` after a script exiting 7 leaves
* _rc == 111. So a python step that DIED looked identical to one that succeeded:
* never recorded in $FAILED, and the summary at the end reported "All steps OK"
* while A.5a/A.6a/A.8 had produced nothing. The shell now touches a marker file on
* non-zero exit and we test for that marker. Kept byte-identical to the definition
* in _reassert_pystep.do, which replaces this one after every _step.
capture program drop _pystep
program define _pystep
    args tag pyexe file
    di as text _newline "[`tag'] python `file'   ($S_TIME)"
    tempfile pyfail
    shell "`pyexe'" "`file'" || touch "`pyfail'"
    capture confirm file "`pyfail'"
    if !_rc {
        di as error "[`tag'] FAILED (python exited non-zero)  (`file')"
        global FAILED "$FAILED `tag'(py)"
        global N_FAILED = $N_FAILED + 1
    }
    else {
        di as text "[`tag'] OK   ($S_TIME)"
    }
end

********************************************************************************
* [A] TIER A — raw BPS microdata + GIS  ->  clean analysis panel
********************************************************************************

* -- EXTERNAL DATA GUARD (drive BILLY) ---------------------------------------
* The ShakeMap raster tree read by A.5a lives on the external drive BILLY
* (/Volumes/BILLY/PhD-Archive); only a symlink is left at the old location.
* Without this guard an unmounted drive is not an error: A.5a is launched via
* _pystep, every _step is `capture`d, and the only existence check in this file
* runs at the END (line ~150) and is informational. The measured runtime is ~5 h
* (header, RUNTIME note), so a missing mount costs a five-hour silent no-op.
* Deliberately checked through the LOCAL path rather than /Volumes/BILLY: that
* also catches a symlink that has been broken or deleted, and stays correct if
* the drive is renamed and the symlink repointed.
local EXT_SENTINEL "../0. dataset/gis/gempa bumi/gempa bumi exposure/2000an/2004/usp000cnd7/mmi_mean.flt"
capture confirm file "`EXT_SENTINEL'"
if _rc {
    di as error _newline "ERROR: ShakeMap raster tree tidak terbaca."
    di as error "  sentinel : `EXT_SENTINEL'"
    di as error "  External drive BILLY kemungkinan tidak ter-mount, atau symlink putus."
    di as error "  Mount /Volumes/BILLY lalu jalankan ulang. Tier B tidak terpengaruh."
    exit 601
}
di as text "[guard] sumber data eksternal terkonfirmasi (drive BILLY ter-mount)."

_step   "A.0"  "1. dofiles/auxiliary/build_chain_crosswalk.do"                // raw BPS MFD .dbf -> chain_crosswalk_to_2003.csv  (see header note 1)
_step   "A.1"  "1. dofiles/clean_raw/clean_podes_0024.do"                     // raw PODES 2005-2024 -> harmonized panel
_step   "A.2"  "1. dofiles/02_build_crosswalk_nb2005.do"                      // chain crosswalk -> chain_crosswalk_nb2005.csv
_step   "A.3"  "1. dofiles/03_clean_podes_nb2005.do"                          // clean outcome/covariate panel
_step   "A.4"  "1. dofiles/04b_build_peta_nb2005.do"                          // village boundary polygons (baseline map)
_pystep "A.5a" "`GIS_PYTHON'" "1. dofiles/gis/04a_mmi_spatial_join_native.py" // ShakeMap MMI raster -> village (~145 min)
_step   "A.5b" "1. dofiles/05c_mmi_join_nb2005.do"                            // mean-then-max -> annual village MMI
_pystep "A.6a" "`GIS_PYTHON'" "1. dofiles/gis/04b_krb_spatial_join_native.py" // KRB seismic zone -> village
_step   "A.6b" "1. dofiles/06c_krb_join_nb2005.do"                            // in_sample (KRB Med/High) flag
_step   "A.7"  "1. dofiles/07b_merge_nb2005.do"                               // -> 4. cleandata/podes_mmi_native_b2005.dta
_pystep "A.8"  "`GIS_PYTHON'" "1. dofiles/gis/10_build_event_assignment.py"   // event-village assignment
_step   "A.9"  "1. dofiles/12_reanchor2005/12a_collapse_podes_p2005.do"       // collapse to id_parent_2005
_step   "A.10" "1. dofiles/12_reanchor2005/12b_merge_mmi_p2005.do"            // merge MMI -> podes_mmi_p2005_b2005.dta
_step   "A.11" "1. dofiles/12_reanchor2005/12d_build_firstexp_p2005.do"       // windowed first exposure (p2005)

********************************************************************************
* SUMMARY — an empty $FAILED is the only acceptable outcome
********************************************************************************
di as text _newline(2) _dup(78) "="
di as text "TIER-A RUN COMPLETE  $S_DATE $S_TIME"
di as text _dup(78) "="
if $N_FAILED == 0 {
    di as result "All steps OK. FAILED = (none)"
}
else {
    di as error "$N_FAILED step(s) FAILED: $FAILED"
}

* Existence check on the headline outputs (informational, never fatal).
foreach f in "4. cleandata/podes_panel_b2005_harmonized.dta" ///
             "4. cleandata/podes_mmi_native_b2005.dta"       ///
             "4. cleandata/podes_mmi_p2005_b2005.dta"        ///
             "4. cleandata/krb_flag_native_b2005.csv"        ///
             "3. temp/chain_crosswalk_to_2003.csv"           ///
             "3. temp/mmi_annual_raster_native_b2005.csv"    ///
             "3. temp/mmi_event_native_b2005.csv"            ///
             "3. temp/peta_desa_2005.gpkg"                   ///
             "3. temp/firstexp_windowed_p2005.dta" {
    capture confirm file "`f'"
    if _rc  di as error  "  MISSING : `f'"
    else    di as text   "  present : `f'"
}

capture log close tierA
