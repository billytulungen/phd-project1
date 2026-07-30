# Exporter verification: 14 of 15 confirmed working

Date: 2026-07-29
Follows: `2026-07-28_primary_spec_RESOLUTION.md`
Test logs: `2. log/_TEST_exporters.log`, `_TEST_exporters2.log`, `_TEST_exporters3.log`

## Why this was needed

Of the 25 tables `main.tex` inputs, 21 had no working producer: 12 had no do-file
that even mentioned their filename, and 9 had sources dated 8 May – 24 July because
the computing step ran but never exported. They had been retyped by hand from logs,
which is how they went stale.

Three agents wrote 19 exporters on 2026-07-28. They were instructed **not** to run
Stata, to avoid colliding on the single MCP session. That kept the session safe but
traded it for unverified code: **every one of the bugs below survived into the master
run precisely because the code had never been executed.**

## Pass criteria

Two conditions, not one:

1. `rc = 0`
2. the target `.tex` actually changed on disk

The second is what matters. The stale `.tex` files were already present, so
"file exists" passes a broken exporter. In the first test round all four failing
exporters reported `tabel-ada=1` while their do-files had died before writing
anything.

## Result

| Status | Count | Files |
|---|---|---|
| **Confirmed working** | **14** | A1, A3, A4, A5, B1–B6, C1–C4 |
| Design fix applied, cache building | 1 | A2 (`15_common_sample_mechanism_nb2005.do`) |

## Bugs found and fixed

| Bug | Files | Cause |
|---|---|---|
| `did_imputation` hangs | `11_export_estimator_comparison` | 42 interaction controls on 300k obs, 42,743 units. Ran 155 minutes at 2% CPU, i.e. not computing. BJS absorbs unit and time effects internally, so the interactions were redundant as well as fatal. Switched to 7 baseline levels. |
| Program cannot see caller's locals | `_starsN`, `_stars`, `_stars2`, `_stars3` (4 files) | Programs were passed local **names** and expanded them inside the program. Stata locals do not cross program boundaries, so the expansion was empty, `local t = /` followed, and the do-file died r(198) before writing a line. Changed to pass **values**. |
| Positional arguments shift | `11_export_estimator_comparison` | The csdid branch never set `df_a3`, so `_starsN` lost an argument and everything after it shifted: `star_a3` was read as degrees of freedom, r(111). Guarded every `df_*`. |
| `%+7.4f` invalid | `11_export_mechanism_windowed` | The `+` flag is C-style; Stata does not accept it. Message read "invalid %format", which is literally true, but two attempted fixes treated it as an empty-local problem and both missed. A diagnostic printing each local resolved it in one run: all six were populated; the **format** was the defect. |
| Expensive computation inside an exporter | `15_common_sample_mechanism` | `wyoung` with 500 bootstrap replications × 5 `reghdfe` fits on ~300k observations did not finish in 3 hours, holding the whole master hostage. Now cached: computed once to `3. temp/wyoung_fwer_cache.dta`, read thereafter. Delete that file or set `$FORCE_WYOUNG = 1` to recompute. |

## Method note

Two of the five bugs were diagnosed by guessing from the error message, and both
guesses were wrong, costing a test cycle each. Printing the actual values resolved
the same bug in one attempt. **When an error message does not name the offending
object, print state before patching.**

Also confirmed again: a shell launch can fail completely and still return **exit code
0**. The first test batch never ran because `stata-mp` is not on `PATH`; only checking
for the log file's existence caught it. Use the full binary path
`/Applications/StataNow/StataMP.app/Contents/MacOS/stata-mp`.

## Content comparison: the shrinkage is notes, not data

Byte size was the wrong measure. Counting **data rows** (lines containing both `&`
and `\\`) against the hand-built versions in `6. paper/tables/`:

| | Tables |
|---|---|
| Identical data-row count | **23 of 25** |
| More rows than before | 2 — `tab_composition_shocklevel` (9 → 12), `tab_balance` (11 → 12) |
| **Fewer rows than before** | **1 — `tab_composition_common` (10 → 8)** |

`tab_composition_shocklevel` gaining rows is expected and was flagged by its author:
estout matrix cells hold one number each, so the hand table's bracketed
"95% CI [lo, hi]" and "14 of 26" cells became separate numeric rows.

The whole-file shrinkage (e.g. `tab_robust_acled` 2,502 → 1,459 bytes) is therefore
**hand-written notes and preamble, not results**. That is the expected and intended
consequence of replacing typed tables with generated ones.

**One genuine gap:** `tab_composition_common` lost two data rows. That table is
produced by A2, whose `wyoung` cache was still building when this comparison ran, so
its `.tex` on disk comes from a run that died partway. Re-check it once the cache
completes before concluding anything was lost.

## LaTeX compile test: two bugs no other check would have caught

Every new table was compiled standalone with `pdflatex`. This catches a failure mode
invisible to everything above: Stata returns `rc=0`, the file is written, its size
changes, and LaTeX still refuses it. Without this test the breakage would surface
only when the paper is compiled, most likely after the table had been copied in.

| Table | Cause |
|---|---|
| `tab_main_windowed_nb2005.tex` | The table note contained `\ref{tab:mech_ctrlvars}`. `esttab` escapes the underscore to `\_`, and a LaTeX label name cannot contain it: `Missing \endcsname`. **Introduced by the note added on 2026-07-28** — a cross-reference written into an `addnotes()` string. Replaced with plain text. |
| `tab_spatial_placebo_nb2005.tex` | `14_spatial_randomization_nb2005.do:151` writes `"Placebo draws ($B$) & ..."`. In Stata `$B` is a **global macro reference**, expanded to nothing, leaving a bare `($)` and `Missing $ inserted`. Present in two do-files and never caught. Escaped as `\$B\$`. |

Two further failures were **artifacts of the test harness**, not real: `tab_pga_robust`
and `tab_snpk` use `\citet`/`\citep`, and the minimal test preamble lacked natbib.
Both compile cleanly with a faithful preamble. Verified before reporting.

Result after fixes: **25 of 26 tables compile clean**. `tab_spatial_placebo` needs
regeneration (its do-file runs 500 permutations, so it is slow).

**Rule this establishes:** a generated table is not verified until it has been
compiled. `rc=0` plus a changed file size is necessary but not sufficient.

## Final state 2026-07-30: 27 of 27 tables compile clean

Verified by compiling every regenerated table standalone, not inferred from `rc=0`.

Getting there required fixing three further defects, and **two of them were caused by
my own earlier fix**:

| Defect | Origin |
|---|---|
| De-escape swept `\_` blindly | **Self-inflicted.** The 6-pattern sweep broke two tables: `composition_shocklevel` had `D_e` in *text* mode where `\_` is correct, and `robust_extra_summary` became `$F1_D_{treat}$` = double subscript. `filefilter` cannot distinguish math from text mode, so a blind sweep is always unsafe. Narrowed back to the single documented pattern `D\_{` → `D_{`. |
| `$k$`, `$p=(k+1)/(B+1)$` unescaped | **Incomplete earlier fix.** The 2026-07-29 patch escaped only `$B$`; six further occurrences across two do-files were missed. All eight lines now escaped. |
| `capture` without `noisily` | Hid the dCdH error entirely, so the master reported `rc=693` with no cause. dCdH in fact runs fine (Effect₁ = −0.01536, SE 0.00405, N=245,601, matching the estimator-comparison table's −0.0154). |

### The recurring mistake worth recording

Three times in one day I fixed one instance of a bug and left its siblings:
`_stars` (1 of 4 files), the de-escape sweep (1 safe pattern, 5 damaging), and the
`$` escape (1 of 8 lines). Each cost a full test cycle.

**Rule: when a defect is found, sweep every occurrence before testing.** Fixing the
visible instance and assuming it is the only one has been the single most expensive
habit in this work.

Related: `capture` without `noisily` suppresses the very message needed to diagnose a
failure. It likely appears elsewhere in the codebase and should be swept during
repository cleanup — it makes runs look healthier than they are.

## Open before these tables enter the paper
2. Agent B removed three claims it could not reproduce rather than fabricate them:
   the province percentage breakdown in `tab_region_check`, the crosswalk match rates
   in `tab_snpk`, and the per-cohort description in `tab_loco`. Decide whether to
   write the code that would substantiate them or to drop them.
3. Full master re-run, then reconciliation against the 824-claim inventory in
   `2026-07-27_claim_inventory.csv`.
