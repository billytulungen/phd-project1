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
