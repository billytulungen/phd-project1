version 19
clear all
unicode encoding set "utf-8"
set more off
capture log close
capture log close master   // in case a previous master run was interrupted

********************************************************************************
* 00_master_paper1_nb2005.do
* CANONICAL replication master for Paper 1:
*   "Earthquakes and Communal Conflict: Evidence from Indonesia's Seismic Zones"
*   (title updated 2026-09-21; the live title is the 6. paper/paper1_journal.tex title page)
*
* FULL FLOW: Tier A (raw BPS/GIS -> clean village panel) + Tier B (analysis ->
*   robustness -> mechanisms -> tables -> figures). Every do-file is self-contained
*   (sets its own cd, log, loads its own data); this master runs them in
*   dependency order.
*
* CANONICAL ANALYSIS PANEL (2005 baseline):
*   4. cleandata/podes_mmi_p2005_b2005.dta   <- constant 2005 parent boundaries
*                                               (id_parent_2005), 12_reanchor2005/
*   Unit-equivalent to 4. cleandata/podes_mmi_native_b2005.dta (identical 61,828
*   villages / village_code universe, in_sample=296,093; verified 2026-07-16). The
*   Tier-B analysis do-files load the native panel and produce numbers IDENTICAL to
*   the id_parent_2005 anchor; section [B0] re-verifies the core directly on
*   id_parent_2005. Estimation uses PODES waves 2005-2024 only (no earlier wave).
*
* PRIMARY SPEC: absorbing window-aligned first exposure, LPM (reghdfe),
*   absorb(village_code wave_num) vce(cluster village_code).
*   (Diperbarui 2026-09-13. EMPAT angka di bawah basi lagi sesudah panel
*   dibangun ulang 2026-09-11 14:19: -0.0202/N=292,712 dan CS -0.0150/N=227,045
*   dengan warga -0.0060 tidak cocok dengan log mana pun. Ini kali KETIGA blok
*   komentar yang sama menjadi basi, jadi jangan lagi memperlakukannya sebagai
*   sumber: angka yang berlaku ada di 6. paper/numbers_auto.tex, yang
*   dibangkitkan Z.1c, dan di tabel yang dirujuknya. Nilai di bawah hanya
*   orientasi kasar dan wajib dicocokkan ulang sebelum dikutip.)
*   Headline TWFE: D_treat on conflict_any = -0.0217 (SE 0.0034), N=292,712,
*   yaitu konvensi yang MEMPERTAHANKAN kohort always-treated
*   (06_analysis_main_windowed_nb2005.do kolom m0c). Konvensi yang MEMBUANGnya
*   memberi -0.0213 (SE 0.0034), N=225,372. Keduanya dipakai di proyek ini dan
*   keduanya pernah disebut "headline"; sebut konvensinya setiap kali.
*   CS(2021) overall ATT on conflict_any = -0.0177 (SE 0.0047), N=225,372
*   (~28% dari laju pra-paparan). Companion warga ATT = -0.0075 (SE 0.0037).
*   (Fable audit 2026-07-21: the previous version of this comment, -0.0194/
*   N=225,325 and -0.0117/N=220,575, was stale and did not match any current
*   log or table; reproduced fresh via 08_robust_extra_absorbing_nb2005.do and
*   12_reanchor2005/12f_csdid_p2005.do on 2026-07-21.)
*   (Corrected 2026-08-13: FOUR numbers above were still stale after the
*   2026-08-09 Tier-B re-run. N=222,335 and the CS pair -0.0108/N=217,506
*   matched no log on disk; the headline SE rounded 0.0032841 up to 0.0034.
*   Verified fresh: m0c re-run of 06_analysis_main_windowed_nb2005.do on
*   2026-08-13 gives -0.0202359 (0.0032841), t=-6.16, N=292,712; CS figures
*   read from 2. log/08_analysis_csdid_nb2005.log (2026-08-08) lines 456-526
*   (conflict_any composite) and 344-414 (conflict_warga). Both agree with
*   CLAUDE.md section 8. NOT re-verified here: the 4.8% pre-treatment rate,
*   which is carried over unchanged from the earlier comment.)
*
* PORTABILITY: set `root' and `GIS_PYTHON' below to local paths before running.
* RUNTIME: several csdid steps are slow (5-20 min); full Tier-B run ~ a few hours.
*   Tier A needs licensed BPS microdata + USGS rasters + Python GIS env
*   (run_tierA default 0; see REPLICATION.md).
*
* OUTPUT: tab_ tables and fig_ figures under 5. output; logs under 2. log.
*   (Earlier this comment wrote the glob "log/" followed by "*", whose slash-star
*   sequence Stata reads as a block-comment opener; with no closer the entire
*   master body became one comment and NOTHING ran. Fixed 2026-07-18 by rewording.)
*   The paper tables under 6. paper are HAND-POLISHED copies (labels/notes/math);
*   re-running reproduces the NUMBERS, not the polish. See REPLICATION.md.
********************************************************************************

* -- Portable paths (EDIT for your machine) -----------------------------------
local root       "/Users/billytulungen/PhD Project/2. paper 1"
local GIS_PYTHON "/Users/billytulungen/gis-env/bin/python3"
cd "`root'"
capture mkdir "2. log"
capture mkdir "5. output/tables"
capture mkdir "5. output/figures"

local ts = subinstr(subinstr("$S_DATE $S_TIME"," ","_",.),":","-",.)
* NAMED log (fix 2026-07-20). Every child do-file opens with `capture log close`
* per the project header convention. That command closes the UNNAMED log, which
* is the master's own -- so from the first child onward the master silently
* stopped recording, and this file could not be used to verify that the run
* completed. A named log is independent of the children's unnamed ones.
log using "2. log/00_master_paper1_nb2005_`ts'.log", replace text name(master)

********************************************************************************
* KUNCI SATU-PELARI. Ditambahkan 2026-09-11.
*
* Pada 10 September dua sesi master berjalan bersamaan selama 6,5 jam, instance
* Stata St71598 dan St71673, keduanya menuntaskan 175 langkah ke jalur keluaran
* yang sama. Sebagian besar langkah deterministik sehingga penulis terakhir
* menang tanpa kerusakan, tetapi tujuh berkas `postfile` berakhir GANDA, karena
* postfile memotong berkas saat DIBUKA dan baru mengomit isinya saat
* `postclose`: komit sesi kedua mendarat di atas baris yang sudah dikomit sesi
* pertama. Satu-satunya yang membuatnya terlihat adalah asersi di B4.4.
*
* Kunci ini bukan kunci sempurna; ada jendela balapan beberapa milidetik antara
* pemeriksaan dan penulisan. Jendela itu tidak berarti dibanding run enam jam.
********************************************************************************
local LOCK "3. temp/.master_running.lock"
capture confirm file "`LOCK'"
if _rc == 0 {
    di as error _newline _dup(78) "="
    di as error "MASTER SUDAH BERJALAN (atau run sebelumnya mati tanpa melepas kunci)."
    di as error "  kunci : `LOCK'"
    type "`LOCK'"
    di as error "  Jalankan hanya SATU master pada satu waktu. Kalau yakin tidak ada"
    di as error "  proses lain, hapus berkas kunci itu lalu jalankan ulang."
    di as error _dup(78) "="
    capture log close master
    exit 601
}
file open LK using "`LOCK'", write replace text
file write LK "master dimulai $S_DATE $S_TIME" _n
file write LK "log: 2. log/00_master_paper1_nb2005_`ts'.log" _n
file close LK
di as text _newline(2) _dup(78) "="
di as text "00_master_paper1_nb2005.do  START  $S_DATE $S_TIME"
di as text "Root: `root'"
di as text _dup(78) "="

* -- Section run flags (1 = run, 0 = skip) ------------------------------------
local run_tierA   = 0   // [A]  raw BPS/GIS -> clean panel (needs licensed data)
local run_prep    = 1   // [B0] windowed first-exposure key + id_parent_2005 core check
local run_main    = 1   // [B1] main TWFE + descriptive
local run_stagg   = 1   // [B2] CS(2021) + Sun-Abraham + dCdH + estimator comparison
local run_event   = 1   // [B2b] event-level inference (stacked, bootstrap, matched)
local run_robust  = 1   // [B3] robustness battery
local run_ident   = 1   // [B4] identification / falsification
local run_mech    = 1   // [B5] mechanisms
local run_fig     = 1   // [B6] figures (Stata part)
local run_paper   = 1   // [B7] lapisan paper: estimasi hulu + pembangun tabel 6. paper/tables

* -- helpers ------------------------------------------------------------------
global FAILED   ""
global N_FAILED = 0

capture program drop _step
program define _step
    args tag file
    di as text _newline _dup(78) "-"
    di as text "[`tag'] do `file'"
    di as text _dup(78) "-"
    * Empty the data before each child. The child do-files run `unicode encoding
    * set "utf-8"` before `clear all` (project header convention), and that command
    * errors r(4) if any data is in memory -- which the PREVIOUS step leaves behind.
    * Chaining them via `do` therefore died at the second heavy step until this was
    * added (2026-07-18). `clear` (not `clear all`) so _step and the run-flags survive.
    clear
    * RESILIENT (2026-07-28). Previously this was a bare `do`, so the FIRST child
    * error aborted the entire master. On 28 Jul that cost five hours: the run died
    * at step 4 of ~92 on a single missing variable and never resumed, while the
    * log looked merely "quiet". Each step is now captured; failures are recorded
    * and the run continues, so ONE pass surfaces EVERY failure instead of one per
    * run. The summary at the end is the authoritative pass/fail list -- an empty
    * $FAILED is the only acceptable outcome.
    capture noisily do "`file'"
    if _rc {
        di as error "[`tag'] FAILED rc=" _rc "  (`file')"
        global FAILED "$FAILED `tag'(rc=`_rc')"
        global N_FAILED = $N_FAILED + 1
    }
    * The child just ran `clear all`, which drops the sibling program _pystep
    * (_step itself survives because it is on the execution stack). Re-establish
    * _pystep so the next python step is recognised. See _reassert_pystep.do.
    capture do "1. dofiles/_reassert_pystep.do"
end
* RETURN CODES (fixed 2026-08-13). Stata's -shell- does NOT propagate the child's
* exit status into _rc; measured, a bare `shell` after a script exiting 7 leaves
* _rc == 111. So a python step that DIED looked identical to one that succeeded:
* never recorded in $FAILED, so the "All steps OK" summary could be printed while
* A.5a/A.6a/A.8 had produced nothing. The shell now touches a marker file on
* non-zero exit and we test for that marker. Kept byte-identical to the definition
* in _reassert_pystep.do, which replaces this one after every _step.
capture program drop _pystep
program define _pystep
    args tag pyexe file
    di as text _newline "[`tag'] python `file'"
    tempfile pyfail
    shell "`pyexe'" "`file'" || touch "`pyfail'"
    capture confirm file "`pyfail'"
    if !_rc {
        di as error "[`tag'] FAILED (python exited non-zero)  (`file')"
        global FAILED "$FAILED `tag'(py)"
        global N_FAILED = $N_FAILED + 1
    }
    else {
        di as text "[`tag'] OK"
    }
end

********************************************************************************
* [A] TIER A — raw BPS microdata + GIS  ->  clean analysis panel
*     Needs licensed PODES microdata, USGS ShakeMap rasters, KRB layers, GIS env.
*     Builds podes_mmi_native_b2005.dta AND the id_parent_2005 canonical panel.
********************************************************************************
if `run_tierA' {
    * -- EXTERNAL DATA GUARD (drive BILLY) ------------------------------------
    * The ShakeMap raster tree read by A.5a lives on the external drive BILLY
    * (/Volumes/BILLY/PhD-Archive); only a symlink is left at the old location.
    * Without this guard an unmounted drive is not an error: A.5a runs via
    * _pystep, every _step is `capture`d, and the Tier-B guard below fires much
    * later with a misleading "MISSING Tier-A input" message that points at the
    * wrong cause. Deliberately checked through the LOCAL path rather than
    * /Volumes/BILLY: that also catches a symlink broken or deleted, and stays
    * correct if the drive is renamed and the symlink repointed.
    * Placed INSIDE this branch on purpose, so the default run_tierA = 0 run
    * still works with the drive unplugged (Tier B reads only local 3. temp/
    * and 4. cleandata/).
    local EXT_SENTINEL "../0. dataset/gis/gempa bumi/gempa bumi exposure/2000an/2004/usp000cnd7/mmi_mean.flt"
    capture confirm file "`EXT_SENTINEL'"
    if _rc {
        di as error _newline "ERROR [A]: ShakeMap raster tree tidak terbaca."
        di as error "  sentinel : `EXT_SENTINEL'"
        di as error "  External drive BILLY kemungkinan tidak ter-mount, atau symlink putus."
        di as error "  Mount /Volumes/BILLY lalu jalankan ulang, atau set run_tierA = 0."
        exit 601
    }
    di as text "[guard] sumber data eksternal terkonfirmasi (drive BILLY ter-mount)."

    * A.0 (registered 2026-09-21): the 2003-parent chain crosswalk. A.1 READS
    * 3. temp/chain_crosswalk_to_2003.csv (clean_podes_0024.do L17815, to build
    * crosswalk_all_waves_to_2003.dta) and A.2 only filters it, yet the builder
    * ran in no master: A.2 invoked it conditionally, only when the CSV was absent.
    * Needs the raw BPS MFD crosswalk DBFs and the PODES 2003 id file (00. rawdata).
    _step   "A.0"  "1. dofiles/auxiliary/build_chain_crosswalk.do"            // -> 3. temp/chain_crosswalk_to_2003.csv
    _step   "A.1"  "1. dofiles/clean_raw/clean_podes_0024.do"                 // raw PODES 2005-2024 -> harmonized panel
    _step   "A.2"  "1. dofiles/02_build_crosswalk_nb2005.do"                  // chain crosswalk -> chain_crosswalk_to_2005.csv
    _step   "A.3"  "1. dofiles/03_clean_podes_nb2005.do"                      // clean outcome/covariate panel
    _step   "A.4"  "1. dofiles/04b_build_peta_nb2005.do"                      // village boundary polygons (baseline map)
    * A.4b (registered 2026-09-21): one representative point per id_parent_2005
    * village. The CSV had NO producer in the live tree although Conley SEs (B4.2),
    * the SUTVA donut (B4.4b), displacement rings (B4.3c), NDIS spillover (B4.6b),
    * the spatial placebo (B4.4a) and the local calipers (V.33) all read it.
    * Reconstructed from the file itself: representative_point() of A.4's polygons
    * matches all 72,744 rows to the millimetre (verified 2026-09-21).
    _pystep "A.4b" "`GIS_PYTHON'" "1. dofiles/gis/07_build_village_centroids.py"  // -> 3. temp/village_centroids_p2005.csv
    _pystep "A.5a" "`GIS_PYTHON'" "1. dofiles/gis/04a_mmi_spatial_join_native.py"  // ShakeMap MMI raster -> village
    _step   "A.5b" "1. dofiles/05c_mmi_join_nb2005.do"                        // mean-then-max -> annual village MMI
    _pystep "A.6a" "`GIS_PYTHON'" "1. dofiles/gis/04b_krb_spatial_join_native.py"  // KRB seismic zone -> village
    _step   "A.6b" "1. dofiles/06c_krb_join_nb2005.do"                        // in_sample (KRB Med/High) flag
    _step   "A.7"  "1. dofiles/07b_merge_nb2005.do"                           // -> 4. cleandata/podes_mmi_native_b2005.dta
    _pystep "A.8"  "`GIS_PYTHON'" "1. dofiles/gis/10_build_event_assignment.py"    // event-village assignment -> tab_event_audit
    * A.8b (registered 2026-09-21): re-anchor the chain crosswalk to id_parent_2005.
    * A.9, B0.0pre, B0.0b and B4.13b all read chain_crosswalk_to_2005.csv; its
    * builder ran in no master. Needs A.0's output and the raw MFD DBFs.
    _step   "A.8b" "1. dofiles/auxiliary/build_chain_crosswalk_2005.do"       // -> 3. temp/chain_crosswalk_to_2005.csv
    * id_parent_2005 canonical panel (2005 parent boundaries; unit-equivalent):
    _step   "A.9"  "1. dofiles/12_reanchor2005/12a_collapse_podes_p2005.do"   // collapse to id_parent_2005
    * A.9b REGISTERED 2026-08-15. This producer existed but ran in no master --
    * the fifth instance of that pattern here. Its output, the May-aligned 12-month
    * exposure bins (w0..w3), is what A.10 now builds D_exposure_interval from, so
    * it must run BEFORE A.10. Do NOT substitute gis/06_build_exposure_windowed.py:
    * that is the retired b2003 script; it reads mmi_event_raw.csv (66,734 villages,
    * May vintage) and would overwrite the current native-2005 file (71,755).
    _pystep "A.9b" "`GIS_PYTHON'" "1. dofiles/12_reanchor2005/06_build_exposure_windowed_p2005.py"  // -> 3. temp/exposure_windowed_p2005.csv
    _step   "A.10" "1. dofiles/12_reanchor2005/12b_merge_mmi_p2005.do"        // merge MMI -> podes_mmi_p2005_b2005.dta
    _step   "A.11" "1. dofiles/12_reanchor2005/12d_build_firstexp_p2005.do"   // windowed first exposure (p2005)

    * -- [A.INT] Tier-A intermediate builders (registered 2026-09-21) -----------
    * Each reads raw or licensed microdata and writes a 3. temp/ input that a
    * Tier-B step consumes. None ran in any master before today, so the files on
    * disk could not be rebuilt by shipped code (AEA replication audit, item 2).
    * Consumers in brackets. Each script guards its own external-drive inputs.
    _pystep "A.12" "`GIS_PYTHON'" "1. dofiles/gis/09_build_polarization.py"       // Bazzi + IPUMS -> polarization_kab.csv [B5.0b, B5.9, W.9, W.10]
    _pystep "A.13" "`GIS_PYTHON'" "1. dofiles/gis/08_snpk_build.py"              // SNPK/NVMS -> snpk_panel_kab_2005_2014.csv [B3.9, W.16-W.19]
    _pystep "A.14" "`GIS_PYTHON'" "1. dofiles/mechanism/build_gotong.py"         // raw PODES 2018/21/24 -> gotong_panel.csv [B7.10]
    _pystep "A.15" "`GIS_PYTHON'" "1. dofiles/gis2025/08_build_placebo_admin.py"  // raw PODES -> placebo_admin_nb2005.csv [B7.7, V.30, W.36]
    _pystep "A.16" "`GIS_PYTHON'" "1. dofiles/gis2025/08_build_altmmi_zonal.py"   // ShakeMap zonal stats -> firstexp_altmmi_nb2005.csv, village_area_2003.csv [B7.8]
}

* -- Guard: required inputs for Tier B ----------------------------------------
foreach f in "4. cleandata/podes_mmi_native_b2005.dta" ///
             "4. cleandata/mmi_event_raw.csv"           ///
             "3. temp/exposure_windowed_nb2005.csv" {
    capture confirm file "`f'"
    if _rc {
        di as error "MISSING Tier-A input: `f'"
        di as error "  Run [A] (set run_tierA=1) or build it per REPLICATION.md."
        error 601
    }
}

********************************************************************************
* [B0] PREREQUISITE + id_parent_2005 core cross-check
********************************************************************************
if `run_prep' {
    * B0.0 (added 2026-07-17): M1 is the native-2005 MIGRATION. It renames the
    * id_parent_2005 artifacts to the legacy nb2005 key names so the whole nb2005
    * battery runs unchanged on native-2005 exposure. It was never registered here,
    * so the master silently ran without it.
    * B0.0pre (added 2026-09-21): REBUILD the crime/mechanism outcomes from raw
    * PODES before B0.0 consumes them. Until today the only producer of
    * 3. temp/mech_fresh_p2005.csv lived in _archive/helpers_unused/ and was
    * registered in NO master, so the file on disk (12 Jul) was older than its own
    * input crosswalk (11 Aug) and could not be rebuilt by any shipped code.
    * The rebuilt producer also recovers the PODES 2011 and 2014 crime module,
    * which the old dictionary dropped silently through a column-naming miss.
    * Requires the BILLY drive (raw PODES). See auxiliary/crimewaves.do.
    _pystep "B0.0pre" "`GIS_PYTHON'" "1. dofiles/mechanism/09_build_mech_fresh_p2005.py"  // -> 3. temp/mech_fresh_p2005.csv (7 waves)
    _step "B0.0" "1. dofiles/12_reanchor2005/M1_dropin_2005_inputs.do"        // -> native panel + firstexp/exposure/mech drop-ins
    * B0.0b (added 2026-07-28): builds analysis_panel_nb2005.dta = native panel
    * PLUS baseline covariates from PODES 2003 (enumerated August 2002). The old
    * $ctrl_base was all LAGGED covariates, which (a) deleted the entire first
    * wave, 17.9% of the panel, doubling the estimate, and (b) contained three
    * variables that earthquakes move (primary schools, asphalt road, police),
    * i.e. bad controls. Every downstream step now loads this panel.
    * See quality_reports/2026-07-28_primary_spec_RESOLUTION.md.
    _step "B0.0b" "1. dofiles/00b_build_analysis_panel_nb2005.do"             // -> analysis_panel_nb2005.dta (b0_*, bxw_*)
    * B0.0c (2026-08-25): panel nasional penuh untuk B5.11. Tanpa langkah ini
    * B5.11 mati r(601) di mesin bersih, karena berkasnya hanya lahir bila 00b
    * dijalankan dengan $FULLSAMPLE=1 dan tidak ada langkah yang melakukannya.
    _step "B0.0c" "1. dofiles/00c_build_fullnational_panel_nb2005.do"          // -> analysis_panel_fullnational_nb2005.dta
    * B0.1 DISABLED 2026-07-17. It rebuilt firstexp_windowed_nb2005.dta from
    * "4. cleandata/mmi_event_raw.csv" (5 May, 2003-anchored, 1,676,710 rows) and so
    * OVERWROTE B0.0's native-2005 cohort (built from mmi_event_native_b2005.csv,
    * 1,783,653 rows) on the very first Tier B step. That left the 81 do-files which
    * consume firstexp_windowed_nb2005.dta on a DIFFERENT exposure vintage from the
    * headline anchors B0.2/B0.3, which read firstexp_windowed_p2005.dta directly.
    * Two exposures in one paper. M1 is the single producer; do not re-enable without
    * deciding which exposure the nb2005 battery should use.
    * _step "B0.1" "1. dofiles/08_build_firstexp_windowed_nb2005.do"          // DISABLED: clobbers B0.0
    * id_parent_2005 canonical core — reproduces the headline to the digit:
    _step "B0.2" "1. dofiles/12_reanchor2005/12f_csdid_p2005.do"             // CS -0.0117 / drop-G6 -0.0202
    _step "B0.3" "1. dofiles/12_reanchor2005/12e_battery_p2005.do"           // TWFE -0.0194 / warga -0.0085
    * B0.4 REGISTERED 2026-08-17. Province x wave headline + event-FE decay table.
    * This is the specification that answers BOTH standard objections at once:
    * province x wave FE clears the joint pre-trend test (p=0.0039 -> 0.79 on
    * conflict_any) and dropping the always-treated cohort removes the de
    * Chaisemartin / Goodman-Bacon forbidden comparisons (measured weight 23.79%,
    * not the 96.2%-clean figure in main.tex) by construction. csdid cannot do
    * this because it does not accept region x time fixed effects.
    * Registered here rather than left in diagnostics/ so it cannot become the
    * fifth "producer exists but never runs in master" defect.
    _step "B0.4" "1. dofiles/12_reanchor2005/12h_main_provwave_p2005.do"     // -> tab_main_provwave, tab_decay_eventfe
}

********************************************************************************
* [B1] MAIN RESULTS  ->  tab_main_windowed, tab_descriptive
********************************************************************************
if `run_main' {
    * B1.0 (2026-09-21): the outcome the design actually intends. The paper
    * describes its outcome as "whether any mass brawl occurred", which is the
    * survey gate, identical in wording 2005-2024. Estimation had run on
    * conflict_any = the communal SUBTYPE UNION, which equals the gate in 2005
    * and is 33.7 percent narrower by 2024. This step estimates the core level
    * result on all three measures so they can be read together.
    _step "B1.0" "1. dofiles/17_gate_primary_nb2005.do"                        // -> tab_gate_primary_nb2005.tex
    * B1.0b: earthquake-level inference on the gate. Treatment is assigned by
    * shocks, not villages, so village clustering overstates precision.
    _step "B1.0b" "1. dofiles/18_gate_shocklevel_nb2005.do"                     // -> tab_gate_shocklevel_nb2005.tex
    * B1.0c: capacity inputs as outcomes, on all seven waves. The mechanism
    * section previously judged these on the five-wave panel; with 2011 and
    * 2014 restored each has two more periods and a longer pre-window.
    _step "B1.0c" "1. dofiles/19_mechanism_inputs_7wave_nb2005.do"               // -> tab_mech_inputs7_nb2005.tex
    * B1.0d: does the ShakeMap treatment predict the village's OWN report that an
    * earthquake occurred? PODES asks this in every wave from 2008 and the
    * project had never used it. It is the only independent check available on
    * the pre-2013 reconstructed ShakeMap products.
    _step "B1.0d" "1. dofiles/20_quake_selfreport_validation_nb2005.do"         // -> tab_quake_selfreport_nb2005.tex
    * B1.0e: the dCdH weight decomposition. The paper answers the negative-
    * weighting critique with Goodman-Bacon alone, which decomposes by comparison
    * TYPE. This reports the weights on the individual ATTs, which is the object
    * the critique is actually stated in terms of.
    _step "B1.0e" "1. dofiles/21_twfe_weights_nb2005.do"                        // -> tab_twfe_weights_nb2005.tex
    * B1.0f: HonestDiD on the gate. The paper names the HonestDiD bounds, not the
    * pre-trend tests, as its binding constraint, and the gate had never been put
    * through them. Mirrors 36_honestdid_preferred so the two are comparable.
    _step "B1.0f" "1. dofiles/22_honestdid_gate_nb2005.do"                      // -> log only

    _step "B1.1" "1. dofiles/06_analysis_main_windowed_nb2005.do"
}

********************************************************************************
* [B2] STAGGERED DiD + ESTIMATOR COMPARISON  (SLOW — csdid)
*      -> tab_staggered_windowed, tab_dcdh; tab_estimator_comparison (hand from logs)
********************************************************************************
if `run_stagg' {
    _step "B2.1" "1. dofiles/08_analysis_csdid_nb2005.do"                     // CS(2021) + event-study fig
    _step "B2.2" "1. dofiles/08_analysis_sunab_nb2005.do"                     // Sun-Abraham IW
    _step "B2.3" "1. dofiles/08_dcdh_absorbing_nb2005.do"                     // dCdH (absorbing)
    _step "B2.4" "1. dofiles/08_robustness_dcdh_dinterval_nb2005.do"          // dCdH (switching) + D_interval
    * B2.4b REGISTERED 2026-08-15. This file existed and produced
    * tab_recurrent_shock.csv but ran in NO master -- the fifth instance of that
    * pattern. It is the switching-treatment counterpart to the absorbing design:
    * exposure turns on and off, so recurrence is handled by construction and no
    * never-treated group is needed (which matters, because "never treated" is not
    * verifiable -- the ShakeMap Atlas only reaches ~1970). Its earlier "precise
    * nulls" were attenuation from the D_exposure_interval defect fixed today; it
    * now carries a staleness guard that skips any panel still holding the old build.
    _step "B2.4b" "1. dofiles/12_reanchor_native/96_recurrent_shock.do"        // recurrent/switching exposure -> tab_recurrent_shock.csv
    _step "B2.4c" "1. dofiles/31_warga_shocklevel_nb2005.do"                   // -> warga_event_specific (feeds B2.5 Panel C)
    * [2026-08-08] B2.4d HOISTED from B2b.1. B2.5 Panel C reads
    * 3. temp/stacked_event_specific.dta, which this step writes, but the step
    * used to sit 18 lines LATER at B2b.1. So B2.5 silently exported whatever
    * stacked file happened to be on disk from a previous run. In the 08-08 run
    * that produced a Panel C reading "22 events" while the same run's own
    * 13_stacked log said 19. B2b.1 keeps a copy for when [B2] is skipped.
    _step "B2.4d" "1. dofiles/13_stacked_event_nb2005.do"                      // -> stacked_event_specific (feeds B2.5 Panel C)
    _step "B2.5" "1. dofiles/11_export_staggered_windowed_nb2005.do"          // -> tab_staggered_windowed
    _step "B2.6" "1. dofiles/11_export_dcdh_table_nb2005.do"                  // -> tab_dcdh
    _step "B2.6c" "1. dofiles/08_export_dcdh_for_r_nb2005.do"                 // -> dcdh_betahat/sigma for the HonestDiD R fig (run manually: Rscript 08_honestdid_r_dcdh_nb2005.R)
    // Registered 2026-07-28: tab_estimator_comparison.tex was "hand from logs"
    // (see this section's header comment above) -- assembled by reading eight
    // separate do-files' di output and typing numbers into LaTeX by hand, which
    // is exactly how the 06-29 vintage went stale. This new file re-runs all
    // eight specs itself (TWFE/balanced-TWFE/CS/BJS/SA/dCdH-absorbing in Panel A,
    // TWFE/dCdH-switching in Panel B) and writes the table in one pass. Depends
    // on 3. temp/D_interval_nb2005_temp.dta, built above at B2.4.
    _step "B2.6d" "1. dofiles/11_export_estimator_comparison_nb2005.do"       // -> tab_estimator_comparison
}

********************************************************************************
* [B2b] EVENT-LEVEL INFERENCE  (earthquake as unit of assignment)
*       -> tab_event_inference, tab_local_stacked (hand from logs); fig_event_forest
********************************************************************************
if `run_event' {
    * [2026-08-08] Now runs at B2.4d (inside [B2]) because B2.5 depends on it.
    * Repeated here only when [B2] was skipped, so [B2b] stays self-sufficient.
    if !`run_stagg' ///
    _step "B2b.1" "1. dofiles/13_stacked_event_nb2005.do"                     // stacked event design
    _pystep "B2b.1c" "`GIS_PYTHON'" "1. dofiles/gis/12_build_local_control_stacks.py" // -> local_control_stacks (feeds B2b.2/B2b.3)
    _step "B2b.2" "1. dofiles/16_local_stacked_nb2005.do"                     // same-earthquake local -> tab_local_stacked
    _step "B2b.3" "1. dofiles/22_local_matched_nb2005.do"                     // matched same-quake (never-prior null)
    * [2026-09-13] B2b.3b DIDAFTARKAN. coverage/build_onset_table.py membaca
    * 2. log/22b_onset_base_nb2005.log untuk Panel B tab_onset_nb2005.tex, tetapi
    * berkasnya tidak pernah terdaftar di master mana pun, jadi tabel itu
    * bergantung pada run manual. Kriteria konsolidasi 2026-07-30 mencari do-file
    * yang MENULIS exhibit; berkas yang menyalurkan hasilnya lewat log yang
    * diparsing pembangun Python tidak terlihat oleh uji itu.
    _step "B2b.3b" "1. dofiles/22b_onset_base_nb2005.do"                      // basis onset -> tab_onset Panel B
    _step "B2b.4" "1. dofiles/23_disjoint_controls_nb2005.do"                 // disjoint-control repartition
    _step "B2b.5" "1. dofiles/20_event_bootstrap_nb2005.do"                   // event-block bootstrap -> tab_event_inference
    _pystep "B2b.5c" "`GIS_PYTHON'" "1. dofiles/gis/13b_event_region_labels.py" // -> event_region_labels (feeds B2b.6)
    _step "B2b.6" "1. dofiles/21_forest_fig_nb2005.do"                        // -> fig_event_forest
}

********************************************************************************
* [B3] ROBUSTNESS BATTERY
*      -> tab_robust_cluster, tab_robust_alt_outcome, tab_robust_extra_summary,
*         tab_robust_mmi (intensity gradient), tab_robust_acled, tab_loco,
*         tab_pga_robust, tab_snpk  (hand-assembled from logs)
********************************************************************************
if `run_robust' {
    // Fixed 2026-07-28: this file computed cluster/alt_outcome/extra_summary
    // numbers via `di` only and never called esttab/file write for any of the
    // three -- all three now have a real export block (see file header).
    _step "B3.1" "1. dofiles/08_robust_extra_absorbing_nb2005.do"            // -> tab_robust_cluster, tab_robust_alt_outcome, tab_robust_extra_summary
    // NOTE: M2b's own "-> tab_robust_mmi" claim is stale/misleading -- it only
    // `di`s (writes no .tex) and only computes CS at MMI>=VII, not all three
    // thresholds the table needs. B3.3 below is the actual producer (fixed
    // 2026-07-28: also had a bxw_/b0_ control-set bug in its reghdfe calls).
    _step "B3.2" "1. dofiles/12_reanchor2005/M2b_intensity_gradient_p2005.do" // diagnostic only, does NOT write tab_robust_mmi
    _pystep "B3.2c" "`GIS_PYTHON'" "1. dofiles/gis/08_build_thresholds.py"    // -> firstexp_thresholds (feeds B3.3)
    _step "B3.3" "1. dofiles/08_doseresponse_nb2005.do"                      // -> tab_robust_mmi (V/VI/VII TWFE+CS; ctrl bug fixed 2026-07-28)
    _step "B3.4" "1. dofiles/08_bacon_absorbing_nb2005.do"                   // Goodman-Bacon + fig_bacon
    _pystep "B3.4c" "`GIS_PYTHON'" "1. dofiles/gis/08_acled_event_join.py"    // -> acled_event_wave (feeds B3.5)
    _step "B3.5" "1. dofiles/08_acled_mobviolence_nb2005.do"                 // ACLED -> tab_robust_acled
    _pystep "B3.5c" "`GIS_PYTHON'" "1. dofiles/gis/08_build_firstexp_loeo_lowint.py" // -> firstexp_loeo (feeds B3.6)
    _step "B3.6" "1. dofiles/08_loco_loeo_nb2005.do"                         // LOCO/LOEO -> tab_loco
    _step "B3.7" "1. dofiles/diag_g6_nocontrols_nb2005.do"                   // G6 panel for tab_loco Panel B
    * B3.7b (2026-08-25): produser pga_event_raw.csv. Sampai hari ini
    * gis/04a_pga_spatial_join.py tidak terdaftar di master mana pun, sehingga
    * keluarannya lahir dari run manual lalu hilang, dan B3.8 mati r(601) pada
    * run 25 Agustus. Dijaga: hanya jalan bila berkasnya belum ada, karena
    * zonal join PGA mahal dan rasternya butuh drive arsip.
    capture confirm file "4. cleandata/pga_event_raw.csv"
    if _rc {
        _pystep "B3.7b" "`GIS_PYTHON'" "1. dofiles/gis/04a_pga_spatial_join.py"
    }
    else di as text "[B3.7b] SKIP: pga_event_raw.csv sudah ada"
    _step "B3.8" "1. dofiles/33_pga_windowed_robust_nb2005.do"              // PGA-derived MMI -> tab_pga_robust
    _step "B3.9" "1. dofiles/08_snpk_analysis.do"                            // SNPK companion -> tab_snpk
    * B3.10 (2026-09-13): produser tab_dropaceh_g6. Berkas ini sempat diarsipkan
    * sebagai usang oleh gerbang konsolidasi 30 Juli, padahal tabelnya masih
    * di-\input supplement dan disertasi. Gerbang itu mencari do-file yang menulis
    * exhibit LANGSUNG, sedangkan berkas ini menyalurkan hasilnya lewat postfile
    * yang dibaca coverage/build_dropaceh_table.py, jadi ia tak terlihat. Sudah
    * dipulihkan; didaftarkan di sini supaya tidak hilang lagi dan supaya
    * postfile-nya ikut segar setiap master dijalankan.
    _step "B3.10" "1. dofiles/08_dropaceh_g6_nb2005.do"                      // drop G6 / Aceh -> tab_dropaceh_g6
}

********************************************************************************
* [B4] IDENTIFICATION / FALSIFICATION
*      -> tab_balance, tab_region_check, tab_timing_clean, tab_displacement
*         (hand from logs); inline Oster delta, Conley p, RI, SUTVA
********************************************************************************
if `run_ident' {
    _step   "B4.1"  "1. dofiles/08_oster_absorbing_nb2005.do"                // Oster (2019) delta
    * Conley spatial-HAC via scalable FWL + Python KD-tree (acreg is O(n^2)):
    _step   "B4.2"  "1. dofiles/08_conley_fwl_export_nb2005.do"              // FWL residualize -> csv
    _pystep "B4.2b" "`GIS_PYTHON'" "1. dofiles/gis/08_conley_kdtree.py"      // Conley SEs 50/100/150km
    _step   "B4.3"  "1. dofiles/08_permutation_export_nb2005.do"             // export perm input
    _pystep "B4.3b" "`GIS_PYTHON'" "1. dofiles/gis/08_permutation.py"        // randomization inference p<0.0005
    _step   "B4.3c" "1. dofiles/08_displacement_export_nb2005.do"            // -> displacement_input (feeds B4.4a + B4.6)
    _pystep "B4.4a" "`GIS_PYTHON'" "1. dofiles/gis/11_build_spatial_randomization.py" // build placebo geographies (B=500, seed 42)
    _step   "B4.4"  "1. dofiles/14_spatial_randomization_nb2005.do"          // spatial placebo (relocations)
    * [2026-08-08] B4.4b ADDED. It was missing from every master: B4.4c reads
    * 3. temp/sutva_input_nb2005.csv, but no registered step produced it. The
    * pipeline only worked while a manual run's output happened to sit on disk;
    * once 99_cleanup_temp.py removed it as "regenerable", B4.4c died silently
    * and B4.5 failed r(601). Same trap as exposure_windowed_nb2005.csv
    * (see session log 2026-08-06): a producer existing somewhere is not the
    * same as a producer running in the master.
    _step   "B4.4b" "1. dofiles/08_sutva_export_nb2005.do"                    // -> sutva_input (feeds B4.4c)
    _pystep "B4.4c" "`GIS_PYTHON'" "1. dofiles/gis/08_sutva_spatial.py"       // -> sutva_spatial (feeds B4.5)
    _step   "B4.5"  "1. dofiles/08_sutva_estimate_nb2005.do"                 // SUTVA / spillover donut
    _pystep "B4.5c" "`GIS_PYTHON'" "1. dofiles/gis/09_build_displacement_rings.py" // -> displacement_rings (feeds B4.6)
    _step   "B4.6"  "1. dofiles/09_displacement_rings_nb2005.do"             // -> tab_displacement (spatial rings)
    * [2026-08-12] B4.6b/c/d ADDED. Neighbour-treatment spillover (NDIS) at
    * 10/25/50/100 km, per Amarasinghe, Raschky, Zenou & Zhou (2026, EER 181),
    * Tables 1 and B.12. This is a PARALLEL chain to B4.4b/c/B4.5 on purpose:
    * 08_sutva_export_nb2005.do:44 does `drop if g_wave == 2`, which would omit
    * the always-treated 2004-05 Aceh/Nias cohort from the neighbour set, and
    * B4.5's output is already in the paper. Registered here on the first run so
    * it cannot become another "producer exists but never runs in master" defect.
    _step   "B4.6b" "1. dofiles/08_ndis_export_nb2005.do"                     // -> ndis_input (feeds B4.6c)
    _pystep "B4.6c" "`GIS_PYTHON'" "1. dofiles/gis/09b_build_ndis.py"         // -> ndis_spatial (feeds B4.6d)
    _step   "B4.6d" "1. dofiles/09_ndis_spillover_nb2005.do"                  // -> tab_ndis_spillover
    _step   "B4.7"  "1. dofiles/08_notyet_only_nb2005.do"                    // never-/not-yet-treated only
    _pystep "B4.7c" "`GIS_PYTHON'" "1. dofiles/gis/13d_timing_audit.py"       // -> partial_events (feeds B4.8)
    _step   "B4.8"  "1. dofiles/28_timing_clean_nb2005.do"                   // -> tab_timing_clean
    _step   "B4.9"  "1. dofiles/30_region_trends_clean_nb2005.do"            // -> tab_region_check
    _step   "B4.10" "1. dofiles/08_balance_boottest_nb2005.do"              // -> tab_balance + wild bootstrap
    // Registered 2026-07-19: both were unregistered orphans whose numbers are
    // published in Appendix Table tab:badcontrol and cited at main.tex L1421,
    // L1674, L1686. Their logs had gone stale (12 Jul, pre-data-layer-fix) while
    // the paper still quoted them.
    _step   "B4.11" "1. dofiles/08_badcontrol_baseline_nb2005.do"           // -> tab:badcontrol rows 1-4
    _step   "B4.12" "1. dofiles/08_baseline_x_wave_nb2005.do"               // -> tab:badcontrol row 5
    // Registered 2026-07-19: supplies the in-sample event breakdown quoted in the
    // tab_event_audit note (439 of Padang's 852; 3,502 staggered in-sample), which
    // the GIS-side event_summary CSV cannot give because it is unrestricted by KRB.
    _step   "B4.13" "1. dofiles/diag_event_audit_insample_nb2005.do"        // -> tab_event_audit note figures
    // Registered 2026-07-20: unregistered orphan (log was 12 Jul, pre-data-layer-fix)
    // feeding the Village Boundary Harmonization appendix (main.tex L2490-2499:
    // -0.0161, N 207,116, CS -0.0148, fallback-drop -0.0191). Uses no controls.
    * B4.13b (registered 2026-09-21): rebuild the pemekaran/fallback flags that
    * B4.14 merges on. The builder has existed since 2026-08-04 but ran in no
    * master, so the appendix rested on a leftover CSV. Reads 4. cleandata + 3. temp only.
    _step   "B4.13b" "1. dofiles/auxiliary/build_crosswalk_flags_nb2005.do"   // -> 3. temp/crosswalk_flags_nb2005.csv (feeds B4.14)
    _step   "B4.14" "1. dofiles/08_crosswalk_robust_nb2005.do"              // -> crosswalk/harmonization appendix
    // Registered 2026-07-20: unregistered orphan (log 13 Jul, pre-fix) and the sole
    // source of the 300-random-partition claim in the event-inference appendix
    // (main.tex L2641-2642). No controls, reads the regenerated panel.
    _step   "B4.15" "1. dofiles/23b_disjoint_repartition_nb2005.do"         // -> 300-partition distribution
}

********************************************************************************
* [B5] MECHANISMS
*      -> tab_mechanism_crime, tab_mechanism_het, tab_composition_common,
*         tab_composition_shocklevel  (hand from logs)
********************************************************************************
if `run_mech' {
    * B5.0 (added 2026-07-28): the seven variables formerly used as controls,
    * now estimated as OUTCOMES. Three respond to exposure (primary schools
    * +0.114, asphalt road +0.038, police -0.013), which is why they cannot serve
    * as controls -- and the response is itself a reportable mechanism:
    * reconstruction arrives while police presence falls.
    _step "B5.0" "1. dofiles/09_mech_ctrlvars_firststage_nb2005.do"           // -> tab_mech_ctrlvars_nb2005
    * B5.0b (registered 2026-07-28): unregistered orphan that nonetheless carries
    * a WORKING esttab export, and is the sole producer of two tables the paper
    * \input{}s. Without it those tables could only be retyped by hand from logs,
    * which is how they went stale in the first place.
    _step "B5.0b" "1. dofiles/09_het_warga_and_pvsf_nb2005.do"                // -> tab_het_warga, tab_het_pvsf
    * B5.0c UN-registered 2026-07-28 (was registered 2026-07-20 on a wrong
    * assumption; never fixed the guard because fixing it would not have helped --
    * see below). 08_robustness_alt_outcome_nb2005.do is guarded by a hard
    * error 601 whose OWN comment claims the file "feeds no paper table". That
    * claim is false: main.tex L2503 does \input{tables/tab_robust_alt_outcome_nb2005.tex}.
    * But porting this file's control set (as its guard comment suggests) would
    * NOT fix that table, because this file's 3-column MMI-lag-1 structure
    * (Baseline/Warga-only/2005-2024) is not what 6. paper/tables/tab_robust_alt_outcome_nb2005.tex
    * actually contains any more: that table is a 2-column Composite/Warga
    * comparison at the absorbing D_treat spec, which 08_robust_extra_absorbing_nb2005.do
    * (B3.1) already computes (section A, cluster(village) rows) and NOW also
    * exports (fixed 2026-07-28). Reviving this file to the SAME output path
    * would silently overwrite B3.1's correct table with the wrong structure,
    * since B5.0c runs after B3.1 in this master. Left disabled; the guard's
    * false "feeds no paper table" claim is corrected here and in the file itself.
    * _step "B5.0c" "1. dofiles/08_robustness_alt_outcome_nb2005.do"          // DISABLED: wrong table structure, would clobber B3.1's output
    _step "B5.1" "1. dofiles/09_mech_fresh_firststage_nb2005.do"             // theft/assault first stage
    _step "B5.2" "1. dofiles/09_mech_crime_split_nb2005.do"                  // individual vs collective split
    // Registered 2026-07-20 on the claim "SOLE source of tab_mechanism_crime_nb2005".
    // CORRECTED 2026-07-28: this file only builds an intermediate temp file,
    // 3. temp/p2005_crime_all.dta (via postfile), via `list`, not `esttab`/`file
    // write` -- it never writes any .tex, and nothing downstream consumes that
    // temp file either. It does NOT feed tab_mechanism_crime_nb2005.tex. Kept
    // registered because it is still a useful no-controls crime-outcome
    // cross-check on the id_parent_2005 anchor, but the label below no longer
    // claims it produces the table.
    _step "B5.2b" "1. dofiles/12_reanchor2005/12g2_mech_crime_all_p2005.do"  // diagnostic only -> 3. temp/p2005_crime_all.dta (NOT a paper table)
    // Registered 2026-07-20: unregistered orphan (log 12 Jul, pre-fix) that
    // decomposes conflict_any into its warga / desa / suku subtypes. Its results
    // are not currently in the paper but answer a natural referee question about
    // which kind of communal conflict drives the composite decline.
    _step "B5.2c" "1. dofiles/08_composite_decomp_nb2005.do"                 // subtype decomposition of conflict_any
    // Fixed 2026-07-28: this file's header claimed to output
    // tab_mechanism_crime_nb2005.tex but contained NO export command at all --
    // only `di`-echoed numbers to its log. It is the ACTUAL sole producer (see
    // correction above); now has a real file-write export, and the controls
    // asymmetry the table itself documents (Yes for conflict_any, No for the
    // three crime outcomes) is now what the code actually runs, not just what
    // the table caption claimed.
    _step "B5.3" "1. dofiles/11_export_mechanism_windowed_nb2005.do"         // -> tab_mechanism_crime_nb2005 (fixed)
    _step "B5.4" "1. dofiles/09_mechanism_het_nb2005.do"                     // -> tab_mechanism_het
    _step "B5.5" "1. dofiles/15_common_sample_mechanism_nb2005.do"           // -> tab_composition_common
    _step "B5.6" "1. dofiles/25_composition_shocklevel_nb2005.do"            // -> tab_composition_shocklevel
    * B5.6b (registered 2026-09-21): fig_composition_nb2005.pdf, the two-panel
    * composition figure the manuscript includes. Its builder ran in no master and
    * carried Panel A and the bootstrap CI as typed constants; it now reads them
    * from B5.5's and B5.6's tables and Panel B from B5.6's comp_event.dta.
    _pystep "B5.6b" "`GIS_PYTHON'" "1. dofiles/build_composition_fig.py"       // -> 5. output/figures/fig_composition_nb2005.pdf
    _step "B5.7" "1. dofiles/09_mech_mobilization_nb2005.do"                 // mobilization channel
    _step "B5.8" "1. dofiles/09_mech_socialcapital_nb2005.do"               // social capital channel
    _step "B5.9" "1. dofiles/09_mech_polarization_het_nb2005.do"             // polarization heterogeneity
    _step "B5.10" "1. dofiles/09_mech_direct_nb2005.do"                      // direct capacity inputs: gotong, worship venues, linmas
    _step "B5.11" "1. dofiles/33_fullsample_twfe_nb2005.do"                  // full national sample vs KRB (perlu panel FULLSAMPLE, lihat header)
    _step "B5.12" "1. dofiles/35_guardianship_het_nb2005.do"                 // uji pembeda: theft x pos kamling pra-paparan
}

********************************************************************************
* [B6] FIGURES (Stata part)
*      fig_eventstudy_csdid, fig_estimator_comparison, fig_bacon (from B3.4),
*      HonestDiD (Sun-Abraham). HonestDiD publication figs finalized in R.
********************************************************************************
if `run_fig' {
    * B6.1b DITAMBAHKAN 2026-08-28. Event study yang menjadi Figure 2. Ia satu-
    * satunya spesifikasi yang sekaligus menyerap counterfactual province x wave
    * (dipilih di 4.1 atas dasar ekonomi) DAN kebal terhadap heterogenitas efek
    * pada desain staggered. csdid tidak punya opsi absorb() sehingga tidak bisa
    * memenuhi syarat pertama. Menulis 3. temp/es_sa_provwave_nb2005.csv, yang
    * dibaca coverage/build_es_sa_provwave_fig.py.
    _step "B6.1b" "1. dofiles/41_eventstudy_robust_provwave_nb2005.do"
    _pystep "B6.1c" "`GIS_PYTHON'" "1. dofiles/coverage/build_es_sa_provwave_fig.py"
    _step "B6.1" "1. dofiles/10_eventstudy_estcomp_figs_nb2005.do"           // event study + estimator comparison figs
    _step "B6.2" "1. dofiles/08_honestdid_sa_nb2005.do"                      // HonestDiD (Sun-Abraham; the version in the paper)
    // Added 2026-07-20: Roth (2022) pre-test power. HonestDiD asks how large a
    // violation the sign survives; this asks whether the pre-test could have
    // detected one, and what conditioning on passing does to the estimate.
    _step "B6.2b" "1. dofiles/34_pretrends_power_nb2005.do"                   // -> tab_pretrends_power
    // Added 2026-07-20: HonestDiD on CS(2021), the PRIMARY estimator. The paper's
    // existing HonestDiD (B6.2) runs on Sun-Abraham. csdid_estat event stores the
    // aggregated event study in r(bb)/r(vv), so the primary estimator can be used.
    _step "B6.2c" "1. dofiles/35_honestdid_csdid_nb2005.do"                   // -> tab_honestdid_csdid
    // Registered 2026-07-20: unregistered orphan producing THREE figures that are in
    // the paper (fig_map_sample, fig_map_treated, fig_timeline_cohorts). It reads
    // podes_mmi_native_b2005.dta, so its 14-Jul outputs predate the data-layer fix,
    // and the sample map PRINTS the village count in its legend -- a stale number
    // baked inside a PDF, invisible to any sweep of main.tex.
    _pystep "B6.3" "`GIS_PYTHON'" "1. dofiles/gis/10_maps_timeline_nb2005.py"    // -> fig_map_sample / fig_map_treated / fig_timeline_cohorts
    // Registered 2026-09-29 AT BIRTH. Variasi MMI antar-desa bertetangga dalam satu
    // gempa (Palu 2018): peta regional + isoseismal, zoom Kota Palu, histogram
    // |dMMI| pasangan bertetangga. Butuh drive BILLY (gpkg + raster ShakeMap), sama
    // seperti B6.3. Belum di-\includegraphics di naskah mana pun.
    _pystep "B6.3b" "`GIS_PYTHON'" "1. dofiles/gis/138_fig_event_mmi_palu_nb2005.py" // -> fig_event_mmi_palu_nb2005.pdf/.png
    // Registered 2026-08-09 AT BIRTH, deliberately. Empat diagnostik zz_* yang ada
    // (pretrend_questionnaire_artifact, pretrend_drop_wave2005, sensitivity_on_new_primary,
    // within_event_dose) tidak terdaftar di master mana pun, sehingga lognya berasal
    // dari run manual dan bisa jadi stale tanpa ada yang tahu. Yang ini tidak
    // mengulangi pola itu. Ia menguji outcome GATE (perkelahian massal apa pun
    // jenisnya) terhadap conflict_any dan conflict_ws pada panel yang sama.
    * B6.4 DIKELUARKAN 2026-08-25. zz_gate_outcome_battery.do adalah skrip
    * DIAGNOSTIK (awalan zz_), bukan tahap analisis, dan tidak memproduksi tabel
    * atau figur yang dipakai main.tex. Pada run 25 Agustus ia memulai, selesai
    * normal menurut lognya sendiri (ditutup 21:30:53), tetapi _step tidak pernah
    * melaporkan OK dan master berhenti di situ: [B7] dan blok ringkasan tidak
    * pernah dieksekusi, sehingga run 3 jam berakhir tanpa vonis $FAILED.
    * Sebabnya tidak berhasil dipastikan di tingkat semantik Stata; hipotesis
    * `clear all` gugur karena skrip yang berhasil pun memakainya. Karena ia
    * diagnostik murni, biayanya nol dan risikonya terbukti fatal, ia dijalankan
    * manual bila diperlukan:  do "1. dofiles/diagnostics/zz_gate_outcome_battery.do"
    * _step "B6.4" "1. dofiles/diagnostics/zz_gate_outcome_battery.do"          // gate/non-komunal vs komposit (log only)
    * NOTE: 08_honestdid_dcdh_nb2005.do is intentionally NOT called — it errors
    *   (r199, malformed /// continuation) and feeds no displayed exhibit; the
    *   paper's HonestDiD table uses the Sun-Abraham run above.
    * HonestDiD publication figures: Rscript "1. dofiles/08_honestdid_r_dcdh_nb2005.R"
    * Maps (fig_map_sample, fig_map_treated) and fig_timeline_cohorts are Tier-A
    *   GIS assets (see REPLICATION.md); not regenerated here.
}

di as text _newline(2) _dup(78) "="
di as text "00_master_paper1_nb2005.do  DONE  $S_DATE $S_TIME"
di as text "Tables -> 5. output/tables/   Figures -> 5. output/figures/   Logs -> 2. log/"
di as text "Reconcile numbers into the 6. paper hand-polished tables per REPLICATION.md."
di as text _dup(78) "="
* ── PASCA-EKSPOR: de-escape garis bawah di mode matematika ───────────────────
* esttab meng-escape "_" menjadi "\_" di SEMUA label. Di dalam $...$ itu salah:
* menghasilkan garis bawah harfiah, bukan subskrip, sehingga $D\_{treat}$ tercetak
* "D_{treat}". LaTeX tidak mengeluh -- sintaksnya sah, cetakannya salah. Sapuan
* 2026-07-29 menemukan 11 kemunculan di 4 tabel. Langkah ini WAJIB berjalan
* setelah semua pengekspor, kalau tidak perbaikannya hilang setiap run.
********************************************************************************
* [B7] LAPISAN PAPER: estimasi hulu + pembangun tabel 6. paper/tables
********************************************************************************
* DITAMBAHKAN 2026-08-25. Sampai hari ini SELURUH lapisan ini berjalan di luar
* master: 18 pembangun Python di 1. dofiles/coverage/ menulis .tex langsung ke
* 6. paper/tables/, dan belasan do-file hulu yang memberi mereka input juga tak
* terdaftar. Akibatnya 17 tabel paper plus numbers_auto.tex membeku setiap kali
* pipeline dijalankan ulang, persis kegagalan yang sudah tercatat tiga kali
* (09_mech_direct, 33_fullsample, tabel altmmi, 08_sutva_export).
*
* Urutan penting: do-file hulu dulu (menulis CSV ke "3. temp" atau log ke
* "2. log"; tanda bintang setelah garis miring SENGAJA dihindari di sini,
* karena "/" diikuti "*" membuka komentar blok Stata yang menelan sisa file),
* baru pembangunnya. Pembangun yang masih transkripsi statis ditandai [STATIS];
* itu utang teknis, bukan produser sesungguhnya.
if `run_paper' {
    * --- hulu: estimasi yang belum terdaftar di blok mana pun ----------------
    _step "B7.0"  "1. dofiles/23_preferred_nb2005.do"                 // -> 3. temp/preferred_nb2005.csv
    _step "B7.1"  "1. dofiles/11_descriptive_nb2005.do"               // -> 3. temp/descriptive_nb2005.csv
    _step "B7.2"  "1. dofiles/22_convergence_nb2005.do"
    _step "B7.3"  "1. dofiles/29_covtrends_nb2005.do"
    _step "B7.4"  "1. dofiles/08_slopebalance_nb2005.do"
    _step "B7.5"  "1. dofiles/31_lookback_nb2005.do"
    _step "B7.6"  "1. dofiles/31b_lookback_cs_nb2005.do"
    _step "B7.7"  "1. dofiles/33_placebo_reporting_nb2005.do"
    _step "B7.8"  "1. dofiles/34_altmmi_nb2005.do"
    _step "B7.9"  "1. dofiles/36_honestdid_preferred_nb2005.do"

    * B7.9b-c: ekspor b dan V event-study untuk latihan restriksi tanda HonestDiD
    * dan analisis daya pre-test. DIDAFTARKAN 2026-09-23. Keduanya hanya menulis
    * 3. temp/hd37*.csv; yang mengonsumsinya adalah skrip R, karena paket Stata
    * `honestdid` hanya punya delta(rm) dan delta(sd) (honestdid.ado:53) dan
    * `pretrends` tidak ada versi Stata-nya.
    *
    * LANGKAH R MANUAL, sama polanya dengan 08_honestdid_r_dcdh (lihat B2.6c):
    *   Rscript "1. dofiles/37b_honestdid_signrestrict.R"        (~40 mnt)
    *   Rscript "1. dofiles/37c_honestdid_refine_ceiling.R"
    *   Rscript "1. dofiles/37e_honestdid_signrestrict_noctrl.R" (~40 mnt)
    *   Rscript "1. dofiles/37f_honestdid_refine_noctrl.R"
    *   Rscript "1. dofiles/38_pretrends_power_nb2005.R"
    * Tabelnya TIDAK bergantung pada langkah manual itu saat build: Z.1c
    * membangunnya dari CSV lewat coverage/build_honest_signrestrict_table.py dan
    * coverage/build_pretrends_power_table.py. Yang masih bergantung pada R hanya
    * fig_pretrends_power_nb2005.pdf, dan deposit menandainya apa adanya.
    _step "B7.9b" "1. dofiles/37_honestdid_signrestrict_nb2005.do"              // -> 3. temp/hd37_{b,V}_*.csv
    _step "B7.9c" "1. dofiles/37d_honestdid_noctrl_export_nb2005.do"            // -> 3. temp/hd37n_{b,V}_*.csv
    _step "B7.10" "1. dofiles/mechanism/09_gotong_mechanism_nb2005.do"
    _step "B7.11" "1. dofiles/12_cohort_paths_nb2005.do"              // -> fig_cohort_paths

}


* ── Tier V: verifikasi rantai data (ditambahkan 2026-09-05) ─────────────────
* Menghitung ulang angka struktural langsung dari berkas datanya, bukan dari
* tabel yang sudah jadi, supaya setiap klaim jumlah di paper punya log sendiri.
* V.3 dan V.5 memasok Tabel cakupan ShakeMap; menjalankan Z.1c tanpa keduanya
* akan membuat build_shakemap_coverage_table.py gagal keras, dan itu memang
* disengaja: lebih baik berhenti daripada memakai tabel yang basi.
_step   "V.1"  "1. dofiles/audit/AUDIT_01_chain_nb2005.do"          // jumlah per tahap rantai data
_step   "V.2"  "1. dofiles/audit/AUDIT_04_export_insample.do"       // -> 3. temp/insample_ids_p2005.csv
_step   "V.2b" "1. dofiles/audit/AUDIT_04b_export_evertreated.do"   // -> 3. temp/evertreated_p2005.csv
_pystep "V.3"  "`GIS_PYTHON'" "1. dofiles/audit/AUDIT_03_missing_shakemap.py"  // gempa tanpa ShakeMap
_step   "V.4"  "1. dofiles/audit/AUDIT_08_outcome_break.do"         // patahan definisi hasil 2008
_step   "V.4b" "1. dofiles/audit/AUDIT_08b_p08_subtypes.do"         // subtipe PODES 2008 dari mentah
_step   "V.5"  "1. dofiles/audit/AUDIT_05_reestimate_nb2005.do"     // estimasi ulang + ketahanan cakupan
_step   "V.6"  "1. dofiles/audit/AUDIT_06_onset_share_nb2005.do"    // pangsa desa terpapar tanpa riwayat
_step   "V.7"  "1. dofiles/audit/AUDIT_09_crosswalk.do"             // kolaps pemekaran per gelombang
_step   "V.8"  "1. dofiles/audit/AUDIT_10_rawcounts.do"             // jumlah desa PODES mentah
_step   "V.9"  "1. dofiles/audit/AUDIT_11_cohort_counts.do"         // ukuran kohort
_step   "V.10" "1. dofiles/audit/AUDIT_12_descriptive_vars.do"    // rata-rata varian paparan
_step   "V.11" "1. dofiles/audit/AUDIT_13_krb_coverage.do"        // cakupan zona KRB
_step   "V.12" "1. dofiles/audit/AUDIT_14_controls.do"            // kontrol: baseline, cakupan, kontaminasi
_step   "V.13" "1. dofiles/audit/AUDIT_15_contam_overlap.do"       // irisan baseline tercemar x always-treated
_step   "V.14" "1. dofiles/audit/AUDIT_16_verify_critique.do"     // uji balik terhadap keberatan wasit
_step   "V.15" "1. dofiles/audit/AUDIT_17_warga_stability.do"      // seberapa stabil definisi warga
_step   "V.16" "1. dofiles/71_composition_preferred_shocklevel_nb2005.do"  // divergensi tingkat-gempa di bawah counterfactual preferensi
_step   "V.17" "1. dofiles/72_onset_preferred_nb2005.do"            // onset di bawah counterfactual yang sama
_step   "V.18" "1. dofiles/audit/AUDIT_18_onset_riskset_nb2005.do"  // himpunan berisiko ala Bazzi-Blattman + uji selisih antar lengan
_step   "V.19" "1. dofiles/audit/AUDIT_19_contrast_shocklevel_nb2005.do" // selisih antar lengan di bawah klaster gempa
_step   "V.20" "1. dofiles/audit/AUDIT_20_contrast_wildboot_nb2005.do"  // wild cluster bootstrap pada selisih
_step   "V.21" "1. dofiles/audit/AUDIT_21_onset_wildboot_control_nb2005.do" // kontrol: wild bootstrap pada sampel paper
_step   "V.22" "1. dofiles/audit/AUDIT_22_onset_agg_riskset_nb2005.do"  // agregasi per gempa pada kedua definisi sampel
* URUTAN DIPERBAIKI 2026-09-11. V.23 (73) MEMBACA 3. temp/onset_ri_draws.dta
* yang diproduksi V.27 (74), tetapi dulu berjalan LEBIH DULU. Barisnya tetap
* terisi karena berkas sisa run sebelumnya tergeletak di disk, jadi tabel
* memuat draw dari run LAIN tanpa gejala apa pun. Ini jebakan "produsen ada
* tapi berjalan sesudah konsumen" yang sudah tercatat di CLAUDE.md.
_step   "V.27" "1. dofiles/74_onset_randomization_inference_nb2005.do"  // uji randomisasi dalam-gempa untuk margin konflik pertama kali
_step   "V.23" "1. dofiles/73_onset_inference_table_nb2005.do"          // -> tab_onset_inference_nb2005.tex
_step   "V.28" "1. dofiles/75_onset_trigger_mechanism_nb2005.do"      // apakah pencurian naik di lengan onset (jalur pemicu)
_step   "V.29" "1. dofiles/76_signal_moderator_table_nb2005.do"     // -> tab_signal_moderator_nb2005.tex (menggantikan 56/56b sebagai sumber tabel)
_step   "V.30" "1. dofiles/77_placebo_admin_table_nb2005.do"       // -> tab_placebo_admin_nb2005.tex (menggantikan builder Python yang berkoefisien keras)
* V.31b (2026-09-21): descriptive incidence of the four acts by wave. The
* manuscript's title outcomes previously appeared in no descriptive table.
_step   "V.31b" "1. dofiles/mechanism/16_crime_bywave_table_nb2005.do"  // -> tab_crime_bywave_nb2005.tex
_step   "V.31" "1. dofiles/78_composition_provwave_table_nb2005.do"  // -> tab_composition_provwave_nb2005.tex (memperbaiki blok ringkasan 50 yang r(table)-nya kosong)
_step   "V.32" "1. dofiles/79_onset_fullhistory_nb2005.do"          // -> tab_onset_fullhistory_nb2005.tex (klasifikasi onset dari SELURUH gelombang pra-gempa)
_pystep "V.33" "`GIS_PYTHON'" "1. dofiles/gis/12_build_local_calipers.py"    // jarak episentrum, caliper tetangga berlawanan, grid 25 km, bearing
_step   "V.34" "1. dofiles/80_onset_local_geography_nb2005.do"      // onset di bawah pembanding lokal spasial
_step   "V.35" "1. dofiles/81_onset_support_decomposition_nb2005.do" // dekomposisi A/B/C, silang warga dan pita, desain bin jarak -> tab_onset_spatial_nb2005.tex
_step   "V.36" "1. dofiles/82_local_balance_mde_nb2005.do"           // -> tab_local_balance_nb2005.tex (keseimbangan sampel lokal + efek terkecil terdeteksi)
_step   "V.37" "1. dofiles/83_onset_site_conditions_nb2005.do"       // -> tab_onset_site_nb2005.tex (paparan dari PGA instrumental, penyerapan respons situs)
* V.37b/V.37c ditambahkan 2026-09-11. V.37 menguji kondisi tapak lewat selisih
* MMI terpadu dikurangi MMI-turunan-PGA DI DALAM produk ShakeMap, dan itu bukan
* amplifikasi tapak: grid PGA ShakeMap sendiri sudah dikoreksi Vs30 oleh USGS.
* Vs30 dari grid provinsial 2022 adalah sumber yang independen, jadi kondisi
* tapak baru benar-benar bisa diuji di sini.
_pystep "V.37b" "`GIS_PYTHON'" "1. dofiles/gis/13_vs30_village_join.py"       // -> 4. cleandata/vs30_village.csv (butuh drive BILLY)
_step   "V.37c" "1. dofiles/86_onset_vs30_site_nb2005.do"
* [2026-09-14] V.37d. Baker, Callaway, Cunningham, Goodman-Bacon dan Sant'Anna
* (2025) Bagian 5.1.3: interval titik-demi-titik tidak sah untuk menyimpulkan
* sesuatu tentang SELURUH lintasan event study, dan paper ini memang membuat
* pernyataan tentang sekumpulan lead sekaligus. Langkah ini menghitung pita
* serentak sup-t lewat multiplier bootstrap dan melaporkannya berdampingan.
_step   "V.37d" "1. dofiles/87_eventstudy_uniform_bands_nb2005.do"                // pita serentak event study
* [2026-09-14] V.37e. Tabel 7 panduan Baker et al. (2025) melaporkan regression
* adjustment, IPW, dan doubly robust BERDAMPINGAN, karena ketiganya bersandar pada
* model kerja yang berbeda: reg bias kalau model tren luaran salah, IPW bias kalau
* propensity score yang salah, dan DR konsisten kalau salah satunya benar.
* Melaporkan dripw sendirian membuat pembaca tidak bisa menilai apakah penyesuaian
* kovariat yang menghasilkan hasilnya.
_step   "V.37e" "1. dofiles/88_covariate_estimators_nb2005.do"                    // reg/ipw/dripw berdampingan             // -> tab_onset_vs30_nb2005.tex (keseimbangan tanah, penyerapan desil Vs30, interaksi tanah lunak)
_step   "V.38" "1. dofiles/84_onset_placebo_timing_nb2005.do"        // -> tab_onset_placebo_timing_nb2005.tex (plasebo timing untuk lengan onset; GAGAL, dilaporkan)
_step   "V.39" "1. dofiles/85_composition_placebo_timing_nb2005.do"  // -> tab_comp_placebo_timing_nb2005.tex (plasebo timing kontras komposisi; lolos di lead interior, bin jauh tetap menolak)
_step   "V.24" "1. dofiles/39b_robbery_pretrend_nb2005.do"             // pra-tren perampokan, penganiayaan, dan selisih theft-robbery
_step   "V.25" "1. dofiles/39c_robbery_pretrend_window_nb2005.do"      // diagnostik: lead mana yang menggerakkan penolakan
_step   "V.26" "1. dofiles/39d_robbery_pretrend_trace_nb2005.do"       // telusuri: isi sel lead, patahan kalender, blok bersambung

*-------------------------------------------------------------------------------
* TIER W: analisis pendukung yang hasilnya DIKUTIP di naskah.
* Sebelumnya tidak terdaftar, sehingga klaim keterlacakan di Data Availability
* tidak benar untuk kelompok ini. Didaftarkan 2026-09-07.
* Dikecualikan: 52_reversion_matched (belum pernah dijalankan),
* 52/52b_spatial_divergence (digantikan 54), 44b/44c (rincian scratch).
*-------------------------------------------------------------------------------
_step   "W.1" "1. dofiles/30_pretreat_growth_nb2005.do"
_step   "W.2" "1. dofiles/32_lowint_nocontrols_nb2005.do"
_step   "W.3" "1. dofiles/37_pretrend_decomp_nb2005.do"
_step   "W.4" "1. dofiles/38_eventstudy_provwave_nb2005.do"
_step   "W.5" "1. dofiles/39_diffoutcome_eventstudy_nb2005.do"
_step   "W.6" "1. dofiles/40_coverage_robust_nb2005.do"
_step   "W.7" "1. dofiles/42_event_threshold_nb2005.do"
_step   "W.8" "1. dofiles/42b_event_threshold_table_nb2005.do"
_step   "W.9" "1. dofiles/43_polar_mechanical_check_nb2005.do"
_step   "W.10" "1. dofiles/43b_polar_mechanical_refine_nb2005.do"
_step   "W.11" "1. dofiles/44_footprint_gradient_nb2005.do"
_step   "W.12" "1. dofiles/45_proportional_composition_nb2005.do"
_step   "W.13" "1. dofiles/46_cohort_composition_nb2005.do"
_step   "W.14" "1. dofiles/48_depopulation_firststage_nb2005.do"
_step   "W.15" "1. dofiles/48b_depop_magnitude_nb2005.do"
_step   "W.16" "1. dofiles/49_snpk_padang_validation_nb2005.do"
_step   "W.17" "1. dofiles/49b_snpk_padang_rawmeans_nb2005.do"
_step   "W.18" "1. dofiles/49c_snpk_coverage_check_nb2005.do"
_step   "W.19" "1. dofiles/49d_snpk_scale_test_nb2005.do"
_step   "W.20" "1. dofiles/50_composition_provwave_nb2005.do"
_step   "W.21" "1. dofiles/51_provwave_absorption_nb2005.do"
_step   "W.22" "1. dofiles/53_attrition_current_nb2005.do"
_step   "W.23" "1. dofiles/54_spatial_divergence_corrected.do"
_step   "W.24" "1. dofiles/55_composition_notyet_only_nb2005.do"
_step   "W.25" "1. dofiles/55b_notyet_absorption.do"
_step   "W.26" "1. dofiles/56_signal_interaction_nb2005.do"
_step   "W.27" "1. dofiles/56b_signal_horserace_nb2005.do"
_step   "W.28" "1. dofiles/57_timing_artifact_nb2005.do"
_step   "W.29" "1. dofiles/59_dose_response_cgbs_nb2005.do"
_step   "W.30" "1. dofiles/60_dose_robust_nb2005.do"
_step   "W.31" "1. dofiles/62_dose_bins_nb2005.do"
_step   "W.32" "1. dofiles/63_csdid_province_nb2005.do"
_step   "W.33" "1. dofiles/64_csdid_region_nb2005.do"
_step   "W.34" "1. dofiles/65_csdid_provreg_nb2005.do"
_step   "W.35" "1. dofiles/66_local_composition_nb2005.do"
_step   "W.36" "1. dofiles/67_recover_untraced_nb2005.do"
_step   "W.37" "1. dofiles/68_cs_province_cluster_nb2005.do"
_step   "W.38" "1. dofiles/69_onset_capacity_test_nb2005.do"
_step   "W.39" "1. dofiles/70_onset_shocklevel_nb2005.do"

_step "Z.1" "1. dofiles/_deescape_math_tables.do"

* Z.1b: sinkronkan tabel ke folder yang dibaca paper.
* HARUS sesudah Z.1: Z.1 memperbaiki escape matematika di 5. output/tables/,
* dan menyalin sebelum itu akan membawa versi mentah ke paper (terbukti
* 2026-08-25). 83 eksportir menulis ke 5. output/, main.tex membaca 6. paper/.
* [2026-09-13] W.30 DIDAFTARKAN. 08_dropaceh_g6_nb2005.do dipulihkan dari
* _archive/superseded_specs hari ini. Tabel tab_dropaceh_g6_nb2005.tex dan delapan
* makro \attDA* di numbers_auto.tex dikutip naskah, tetapi lognya bertanggal
* 23 Agustus, tiga minggu sebelum panel dibangun ulang, dan master tidak pernah
* menjalankannya. Sama seperti 22b: outputnya menjangkau naskah lewat pembangun
* Python yang memparsing log, sehingga gerbang konsolidasi tidak melihatnya.
* Dipecah per luaran: delapan csdid dengan long2 memakan sekitar enam menit
* masing-masing, jadi satu invokasi menembus batas satu jam sesi server Stata
* dan dibunuh di tengah jalan. Terjadi tiga kali 13 September, berhenti di 5, 3,
* dan 7 hasil dari 8, sekali meninggalkan CSV tergandakan. Tiap luaran juga
* menulis ke jalur postfile sendiri, jadi tidak ada dua penulis berbagi berkas.
_step   "W.40a" "1. dofiles/_run_dropaceh_any.do"                             // conflict_any saja
_step   "W.40b" "1. dofiles/_run_dropaceh_warga.do"                           // conflict_warga saja
_step   "W.40c" "1. dofiles/_combine_dropaceh.do"                             // gabung -> tab_dropaceh_g6

_pystep "Z.1b" "`GIS_PYTHON'" "1. dofiles/coverage/sync_paper_tables.py"

* Z.1c: pembangun tabel coverage/ dan numbers_auto.tex.
* HARUS paling akhir dari rantai tabel: build_numbers_auto.py MEMBACA
* 6. paper/tables/, jadi ia hanya benar setelah Z.1 (de-escape) dan Z.1b (sync).
* Runner gagal keras bila satu pembangun error, supaya tabel yang diam-diam
* tidak diperbarui tidak bisa lolos tanpa suara.
_pystep "Z.1c" "`GIS_PYTHON'" "1. dofiles/coverage/run_all_builders.py"


* ── Z.1d: GERBANG VERIFIKASI ANGKA ───────────────────────────────────────────
* Ditambahkan 2026-09-08 sesudah tiga cacat angka ditemukan yang semuanya lolos
* berbulan-bulan karena tidak ada satu langkah pun yang membandingkan naskah
* dengan log. Gerbang ini mengadu tiap koefisien di tabel dengan log do-file
* yang membangkitkannya, menandai angka prosa yang tak bertabel, do-file yang
* tidak menulis log, dan pembangkit yang mengetik koefisien. HARUS jalan paling
* akhir, sesudah semua tabel dibangun ulang. Keluar dengan kode 1 kalau ada
* temuan BLOCK, sehingga runner menghentikan pipeline.
_pystep "Z.1d" "`GIS_PYTHON'" "1. dofiles/coverage/verify_manuscript.py"

* -- Z.1e: GERBANG PERINTAH STATA -------------------------------------------
* Didaftarkan 2026-09-10. Z.1d memeriksa apakah ANGKA di naskah punya sumber;
* ia tidak bisa melihat perintah yang berhasil sambil menghitung hal yang salah.
* Yang dicari di sini adalah pola diam: _b[] dipakai sesudah `capture` estimasi
* tanpa cek _rc (nilainya dari estimasi sebelumnya), r(table) sesudah
* `estimates restore` (matriksnya kosong, terbukti di log 50_composition_provwave
* 9 Sep 2026 yang mencetak titik untuk kelima luaran), _rc warisan dari perintah
* tanpa capture, reghdfe tanpa vce() yang SE-nya tetap dilaporkan, operator lag
* L. pada gelombang PODES yang tidak berjarak sama, dan mmi_mean tanpa lag.
* Ketiganya pernah benar-benar terjadi di proyek ini.
_pystep "Z.1e" "`GIS_PYTHON'" "1. dofiles/coverage/scan_stata_commands.py"

* -- Z.1f: GERBANG KELUARAN POSTFILE ----------------------------------------
* Didaftarkan 2026-09-11. `postfile , replace` memotong berkas saat DIBUKA dan
* baru mengomit isinya saat `postclose`, jadi dua sesi yang menulis jalur yang
* sama menghasilkan berkas dua kali lipat, bukan berkas yang saling menimpa.
* Terjadi 10 September: tujuh dari 25 target postfile tergandakan dan hanya satu
* yang ketahuan, itu pun karena kebetulan ada asersi di B4.4. Gerbang ini
* memeriksa semuanya.
_pystep "Z.1f" "`GIS_PYTHON'" "1. dofiles/coverage/check_postfile_outputs.py"

* -- Z.1g: GERBANG KESEGARAN ANGKA PROSA -------------------------------------
* Didaftarkan 2026-09-12. Panel dibangun ulang 11 September dan tabel ikut
* disegarkan, tetapi prosa tidak; puluhan angka di naskah lalu menjadi basi
* tanpa satu pun langkah gagal. Memeriksa "apakah angka ini pernah dihasilkan"
* tidak menangkapnya, karena log lama masih tersimpan dan angkanya memang pernah
* benar. Gerbang ini menguji KESEGARAN: tiap angka mirip-koefisien di prosa
* harus muncul di tabel terkirim atau di log pasca-rebuild, bukan hanya di log
* lama. Hasilnya batas bawah, jadi bersih di sini bukan berarti bebas masalah.
_pystep "Z.1g" "`GIS_PYTHON'" "1. dofiles/coverage/check_prose_numbers.py"

* -- Z.1h: GERBANG PROVENANS TABEL -------------------------------------------
* Didaftarkan 2026-09-13. Tiap tabel yang di-\input naskah harus punya produsen
* yang hidup, terdaftar di master ini, dan log yang menyuplainya harus
* pasca-rebuild panel. Dua cacat terburuk yang ditemukan hari ini keduanya kelas
* ini dan lolos setiap gerbang lain: tab_dropaceh_g6 bersandar pada do-file yang
* sudah diarsipkan dengan log 23 Agustus, dan 22b menyuplai Panel B tab_onset
* tanpa pernah terdaftar. Gerbang konsolidasi 2026-07-30 mencari do-file yang
* MENULIS exhibit, jadi berkas yang menyalurkan hasilnya lewat log yang diparsing
* pembangun Python tak terlihat olehnya; rantai itu ikut ditelusuri di sini.
_pystep "Z.1h" "`GIS_PYTHON'" "1. dofiles/coverage/check_table_provenance.py"

* -- Z.1i: PARAGRAF LAWAN TABEL (peringatan) ---------------------------------
* Didaftarkan 2026-09-13. Kalau sebuah paragraf merujuk satu tabel, angka
* mirip-koefisien di dalamnya harus ada di tabel itu. Gerbang kesegaran Z.1g
* hanya bertanya apakah angka masih diproduksi di suatu tempat, dan hampir semua
* kesalahan yang ditemukan hari ini lolos uji itu: prosa mengutip -0.0198 untuk
* tabel yang memuat -0.0213, dan -0.0198 memang masih ada di log lain. Gerbang ini
* berjalan sebagai PERINGATAN, bukan kegagalan, karena angka yang dihitung dari
* tabel (selisih, persentase) atau berasal dari berkas lain akan ikut tertandai.
_pystep "Z.1i" "`GIS_PYTHON'" "1. dofiles/coverage/check_prose_vs_table.py"

* [2026-09-21] Z.1c-pkg dipindah KE BAWAH seluruh gerbang verifikasi.
* Paket replikasi harus dibangun dari keluaran yang SUDAH lolos Z.1d-Z.1i,
* bukan dari keluaran yang belum diperiksa; kalau dibangun lebih dulu, deposit
* bisa berisi tabel yang kemudian ditolak gerbang.
* -- Z.1c-pkg: REBUILD THE REPLICATION DEPOSIT --------------------------------
* Registered 2026-09-21. replication_package/ is derived from the live tree and
* froze every time it was synced by hand: the deposit master called "1. dofiles/"
* 204 times while shipping its scripts in code/ (every child failed silently
* with r(601) under `capture noisily`), 16 registered steps were missing, and the
* docs named a config.do and setup.do that did not exist. Must run AFTER Z.1c
* because it copies numbers_auto.tex and 6. paper/tables/ and pulls the headline
* numbers from numbers_auto.tex. It rewrites deposit paths (1. dofiles/ -> code/),
* fixes the manuscript graphicspath, and generates config.do, setup.do and run.sh.
_pystep "Z.1c-pkg" "`GIS_PYTHON'" "1. dofiles/coverage/rebuild_replication_package.py"

* ── Z.2: bersihkan scratch di 3. temp ────────────────────────────────────────
* `3. temp/` bukan folder scratch meski namanya begitu: di dalamnya bercampur
* file DURABLE (keluaran Tier A yang mahal, dipakai lintas sesi) dengan file
* SCRATCH (ditulis satu step, dibaca step berikutnya dalam run yang sama).
* 99_cleanup_temp.py memisahkannya lewat whitelist durable yang dikurasi plus
* pemindaian rujukan ke seluruh korpus skrip, lalu hanya membuang yang pasti
* dibangun ulang oleh skrip live. Default-nya DRY RUN, jadi baris di bawah
* aman; ganti ke --apply kalau ingin ruang benar-benar dibebaskan tiap run.
* CATATAN: setelah --apply, run Tier B berikutnya WAJIB mulai dari B0.0
* (M1_dropin_2005_inputs.do) supaya input drop-in ditulis ulang.
* Tidak dibungkus _step karena bukan tahap analisis dan tidak boleh menambah
* $FAILED kalau lingkungan python tidak aktif.
capture noisily shell bash -c "source '/Users/billytulungen/gis-env/bin/activate' && python3 '1. dofiles/99_cleanup_temp.py'"

di as text _newline "STEP FAILURE SUMMARY (authoritative; added 2026-07-28)"
di as text _dup(78) "-"
if $N_FAILED == 0 {
    di as text "  All steps completed with rc=0."
}
else {
    di as error "  $N_FAILED step(s) FAILED:"
    di as error "  $FAILED"
    di as error "  -> fix these before trusting any table or figure from this run."
}
di as text _dup(78) "="
capture erase "3. temp/.master_running.lock"
capture log close master
