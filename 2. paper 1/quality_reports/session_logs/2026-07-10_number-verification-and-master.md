# Session Log: Verify all Paper 1 numbers + build replication master
Date: 2026-07-10
Plan: /Users/billytulungen/.claude/plans/inherited-beaming-wozniak.md

## Goal
Cross-check every number in main.tex (14 tables, 12 figures, inline coefficients/δ/p/N)
against actual Stata output; fix stale numbers; build an ordered Tier-B master do-file
(`00_master_paper1_nb2005.do`) + REPLICATION.md so the paper replicates start→finish from
`4. cleandata/podes_mmi_native_b2005.dta`.

## Approach
Tier B only (from clean panel; temp exposure/firstexp files already present). Re-run the
canonical do-file battery via Stata MCP, read every log, extract exact values, diff vs
manuscript. Old 00_master*.do are stale — build a fresh canonical master, leave old ones.

## Alternatives rejected
- Full Tier-A re-run (raw GIS/PODES): user chose from-clean-panel; Tier A documented only.
- Report-only (no fixes): user chose "fix stale numbers".

## Key assumptions
- `podes_mmi_native_b2005.dta` + `3. temp/*windowed*` are the current canonical inputs.
- 7 tables are hand-built from logs (must reconcile cells vs scalars).
- Maps/timeline are Tier-A assets, not regenerated.

## Decisions Log
- [start] Plan approved. Tier B + full verification. Beginning Stage 0 inventory.
- Paper tables are HAND-POLISHED post-generation; 8/14 hand-assembled from log scalars. True
  producers found via `%` provenance comments in each .tex (more reliable than esttab basename).
- Session-based mcp-stata bg runner LEAKS state across runs (fails "dataset changed"). Switched
  to stateless stata_do with timeout 1500-2400; reliable.
- Deprecated do-files (not paper producers): 08_robustness_alt_outcome, 08_acled_windowed.
- User chose "full autonomous" mid-session: run entire battery, verify, fix stale, commit.
- Conley acreg prohibitive (>90min O(n²)); killed. Point estimate verified; spatial-HAC SE not reproduced.
- RI p and low-int placebo computed by external scripts; base estimates verified.

## Session End
Status: DONE (verification) — 1 finding needs author decision; deliverables built.
Accomplished:
- Verified 13/14 paper tables + full abstract/intro chain + estimator-comparison (7 rows) +
  robustness/mechanism battery, ALL MATCH via live MCP runs.
- Built 00_master_paper1_nb2005.do (Tier B) + REPLICATION.md + verification report.
CRITICAL open item:
- tab_mechanism_het NOT reproducible from committed code (Cols 1-2 = monitoring & contact
  mechanism claims). Non-absorbing do-file → nulls; absorbing variant → xRoad opposite sign.
  N=214,965 unmatched. NOT auto-fixed. Author must locate correct spec, regenerate, or soften.
Not re-computed (infra): Conley spatial-HAC SE; RI p<0.0005 (external); low-int placebo.
LEARN tags:
- [LEARN:replication] Paper 1 tables hand-polished + 8/14 hand-built from logs; verify numbers, don't overwrite .tex.
- [LEARN:verification] tab_mechanism_het is stale/unreproducible — the one number-integrity gap in Paper 1.
