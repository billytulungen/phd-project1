# Session Log: External-drive (BILLY) preflight guards
Date: 2026-08-13
Plan: /Users/billytulungen/.claude/plans/linear-doodling-kurzweil.md

## Goal
Make an unmounted external drive BILLY (or a broken symlink) fail fast with a clear
message, without changing any path literal in the pipeline.

## Approach
Keep the symlinks and the existing paths; add preflight guards only to the live code
that actually reads or writes the archived folders. Guards check the **local**
(symlinked) path rather than `/Volumes/BILLY`, so a deleted symlink is caught too and
the code stays correct if the drive is renamed.

Rejected: rewriting paths to `/Volumes/BILLY/...` (brittle, breaks replication-package
portability) and introducing a `$EXTDATA` global (wider blast radius for no gain here).

## Decisions Log
- [15:50] Audit: 23 symlinks into `/Volumes/BILLY/PhD-Archive`, all resolving. **No**
  `.do`/`.py`/`.R` file references `/Volumes/BILLY` anywhere.
- [15:55] Tier B confirmed insulated: it reads `3. temp/` and `4. cleandata/`, both
  local and complete. Only Tier A + GIS builders touch the archive.
- [16:00] Found the real hazard: `download_shakemap.py:38` sets `BASE_DIR` into the
  archive (17 GB of rasters) and `process_event` calls `mkdir(parents=True)`. A deleted
  symlink would silently rebuild the tree on the internal disk.
- [16:00] Found that `00_master_tierA_only_20260806.do` has **no run flag** and its only
  existence check is post-hoc and informational; header records ~5 h runtime. An
  unmounted drive was a five-hour silent no-op.
- [16:05] Deviation from the approved preview: guard checks the local path, not a
  hard-coded `EXTROOT`. Reason: also catches broken/deleted symlinks. Recorded in the
  plan before implementing.
- [16:07] **Measured, not assumed:** Stata's `shell` does NOT propagate the child's exit
  status. A bare `shell` on a script exiting 7 left `_rc == 111`. So every python step
  run through `_pystep` was invisible on failure. Fixed with a marker-file pattern,
  verified: `T.OK` → OK, `T.FAIL` → `N_FAILED = 1`.
- [16:10] `_pystep` exists in three places and must stay identical: both masters plus
  `_reassert_pystep.do`, which re-defines it after every `_step` (children run
  `clear all`). All three updated together.
- [16:14] `exit 1` in `00_master.do` renders as `--Break--` (Stata rc 1 = user break).
  Kept anyway: the file already uses `exit 1` in ~34 existing guards, and the four
  explicit error lines print before it. Consistency over cosmetics.

## Files changed
Stata: `00_master.do`, `00_master_paper1_nb2005.do`,
`00_master_tierA_only_20260806.do`, `_reassert_pystep.do`
Python: `gis/04a_mmi_spatial_join.py`, `gis/04a_mmi_spatial_join_native.py`,
`gis/04a_pga_spatial_join.py`, `gis/09_build_polarization.py`, `gis/08_snpk_build.py`,
`00. rawdata/Earthquake/download_shakemap.py`
Docs: `.claude/rules/gis-pipeline-paper1.md`

Not touched: every Tier B do-file, `replication_package/code/`, `diagnostics/`, and all
path literals.

## Verification (all from actual runs)
| Check | Result |
|---|---|
| Python compile, 6 files | ALL COMPILE OK |
| NEG `04a_mmi_spatial_join.py`, `SHAKEMAP_ROOT` bogus | aborts immediately, exit 1, correct message |
| NEG `08_snpk_build.py`, root bogus | `SystemExit`, exit 1, correct message |
| POS `08_snpk_build.py` | guard passes; output md5 `a8baee14…` unchanged, 3,231 lines |
| POS `09_build_polarization.py` | guard logged; output md5 `f33ce386…` unchanged, 515 lines / 514 kabupaten |
| Stata `_pystep` marker pattern | bare `shell` rc = 111 (not 7); `T.FAIL` → `N_FAILED = 1`, `FAILED = T.FAIL(py)` |
| Stata guard POS (real block, drive mounted, `skip_5=0`) | "terkonfirmasi", run continues |
| Stata guard NEG (real block, sentinel unreachable) | all 4 error lines, `exit 1`, run stops (end-of-file line never printed) |
| Stata guard SKIP (no archive step enabled) | "guard dilewati", run continues |
| Write-guard `download_shakemap.py`, fake BASE_DIR | `SystemExit` before any write; directory NOT created |
| Tier B regression `08_snpk_analysis.do` | 0 `r()` errors; `D_treat` coefficients and N **identical** to pre-change log |

Sentinels used (all verified present locally and on the archive):
`gempa bumi exposure/2000an/2004/usp000cnd7/{mmi_mean.flt, pga_mean.flt}`,
`00. rawdata/SNPK/DATA SNPK 2005_JRI 30 11 2015.dta`,
`00. rawdata/IPUMS/ipumsi_00013.dta`, `00. rawdata/Bazzi/All2000Kab_Polarization_wdistances.dta`.

## Session End
Status: Done.

Open questions:
- The `--dry-run` path of `download_shakemap.py` is now also blocked when the drive is
  absent. Intended (a dry run should report the truth), but flag if you want dry-run
  exempt.
- `diagnostics/zz_fable2a_*` and 6 other diagnostic scripts read `gempa bumi exposure`
  without a guard. Out of the agreed scope; they fail loudly enough on their own.

LEARN tags:
- [LEARN:stata] `shell` never propagates the child's exit code into `_rc` (measured:
  child exit 7 → `_rc == 111`). Use `shell CMD || touch "\`marker'"` then
  `capture confirm file` to detect python failure.
- [LEARN:pipeline] `_pystep` is defined in THREE places (two masters +
  `_reassert_pystep.do`). Changing one silently gets overwritten by the others.
- [LEARN:data] Guard external-drive data through the LOCAL symlinked path, not
  `/Volumes/<name>`: it catches a broken symlink as well as an unmounted drive.
