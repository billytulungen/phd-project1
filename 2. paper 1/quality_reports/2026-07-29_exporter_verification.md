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

## Open before these tables enter the paper

1. **Compare content against the old hand-built versions.** Several shrank by nearly
   half (`tab_robust_acled` 2,502 → 1,459 bytes; `tab_robust_cluster` 2,492 → 1,423).
   That is expected if long hand-written notes are gone, but it could equally mean
   content was lost. This needs the author's judgement, not a size check.
2. Agent B removed three claims it could not reproduce rather than fabricate them:
   the province percentage breakdown in `tab_region_check`, the crosswalk match rates
   in `tab_snpk`, and the per-cohort description in `tab_loco`. Decide whether to
   write the code that would substantiate them or to drop them.
3. Full master re-run, then reconciliation against the 824-claim inventory in
   `2026-07-27_claim_inventory.csv`.
