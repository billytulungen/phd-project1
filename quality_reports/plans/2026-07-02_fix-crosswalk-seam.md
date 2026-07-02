# Plan: Fix Crosswalk ID2002↔ID2003 Seam & Regenerate Replicable Crosswalk
Date: 2026-07-02
Do-file: 1. dofiles/auxiliary/build_chain_crosswalk.do

## Goal
Fully resolve the ID2002↔ID2003 renumbering seam at the 2003→2005 boundary,
harden edge cases, and regenerate a correct, self-checking crosswalk driven
entirely from the do-file (replicable).

## Critical Finding (reframes the task)
The current output `3. temp/chain_crosswalk_to_2003.csv` is **STALE**:
- CSV output:  2026-04-27 14:08
- do-file with rescue logic (Step 1b/5c): 2026-05-04 22:03

The CSV was generated ~1 week BEFORE the rescue logic was added. The seam
problem I diagnosed (1,416 wave_ids with 2003≠2005 parent) was measured on
pre-rescue output. Part of the fix may already exist in code but was never run.

## Root Cause (empirically confirmed)
- MFD 1998-2013 has 11,418 renumbered pairs (id2002 ≠ id2003).
- 1,285 pairs have BOTH codes valid in the 2003 universe = bijective within-
  kecamatan permutation (e.g. 3-cycle 027→028→029→027).
- PODES 2003 microdata is keyed by ID2002; chains use ID2003 as parent.
- Rescue map (Step 1b) DOES include these pairs, but was never executed.

## Steps
1. **Re-run** current `build_chain_crosswalk.do` (arg b2003) via Stata MCP →
   fresh CSV. Read log, confirm no r() errors, capture Step 5c/6 rescue counts.
2. **Re-measure** seam via Python diagnostic on fresh CSV: residual seam cases,
   ghost count, balanced %. Compare to stale baseline (1,416 seam / 2,951 ghost
   / 94.1% balanced).
3. **Harden do-file** for residuals:
   a. Rescue robustness: canonical parent = ID2002 consistently; log tie-breaks
      when >1 id2002 maps to one id2003 (mergers).
   b. Fallback ghost (#2): replace silent `replace val=key` with counted/logged
      flag; report untraceable count instead of coining ID2013 parents silently.
   c. Capture block (#3): add `di as error` so MFD2021 supplement fails loudly.
   d. Remove dead dedup (lines 631 vs 633-634).
4. **Add self-check** `diag_crosswalk_seam.do`: asserts 0 seam inconsistencies,
   reports ghost/balance. Runs every rebuild.
5. **Re-run → re-verify** with real numbers from fresh CSV.
6. Regenerate per-baseline `chain_crosswalk_b2003.csv`.

## Verification
- Stata log clean (grep r(, "error").
- Python diagnostic: seam → 0 (or fully explained), balanced % from actual output.

## Downstream / Blast Radius (NOT in this task unless approved)
Changing parent codes means these must be rebuilt AFTER:
- `3. temp/peta_desa_2003.gpkg` (build_peta_2003.py — dissolve by id_parent_2003)
- `4. cleandata/podes_mmi_b2003.dta` + all b2003 analysis outputs
Will flag to user; not auto-run.

## Risks
- Re-run time: several min (34+35 DBFs + xls + 7-step chains).
- Non-bijective mergers/splits may need a documented tie-break rule.
- nb2005 baseline (primary analysis) also depends on this crosswalk.
