# Session Log: Fix Crosswalk ID2002↔ID2003 Seam (Completion Pass)
Date: 2026-07-03
Plan: quality_reports/plans/2026-07-02_fix-crosswalk-seam.md

## Goal
Complete the approved crosswalk-seam plan: measure the residual seam on the
fresh (2026-07-02) crosswalk CSVs, harden `build_chain_crosswalk.do` only if
the seam is material, and add a permanent self-check so every rebuild
self-validates.

## Approach
Measure-first (cheap Python diagnostic on the CSVs) before touching the
do-file or triggering the expensive rebuild chain (KRB ~124 min, MMI ~245 min).
The decision rule: hardening + re-run only if the cross-file seam is material;
otherwise add the self-check and document. Alternative rejected: hardening the
do-file unconditionally — rejected because any do-file edit forces a re-run +
downstream re-verification for what would be purely cosmetic logging changes.

## Decisions Log
- [20:55] Verified current state: `chain_crosswalk_to_2003.csv` and
  `chain_crosswalk_b2003.csv` regenerated 2026-07-02 12:51 (621,925 lines incl.
  header = 621,924 rows); `chain_crosswalk_nb2005.csv` (May 5) has 553,108 rows.
- [20:57] Column-name assumption in task brief was wrong: nb2005 CSV does NOT
  have `id_parent_2005` — it has the same schema (`wave_id, id_parent_2003,
  year_podes, match_method`) and is simply the waves ≥ 2005 subset of the full
  crosswalk (per-baseline export branch of `build_chain_crosswalk.do`).
- [21:00] Read `2. log/build_chain_crosswalk_b2003.log` (Jul 2 run): clean, no
  r(NNN). Rescue map = 9,773 entries; 94,711 crosswalk rows remapped in Step 5c;
  Step 6 diagnostics: base 68,816 / balanced 64,771 (94.1%) / ghosts 2,951 /
  orphans 1,879.
- [21:03] DISCOVERY: fresh `chain_crosswalk_to_2003.csv` is BYTE-IDENTICAL
  (md5 7a92c384b76c641667a629cf2f0b5c1f) to the Apr 27 "stale" backup
  (`chain_crosswalk_to_2003_STALE_20260427.csv.bak`) and to
  `chain_crosswalk_b2003.csv`.
- [21:06] Git archaeology explains it: rescue Step 1b/5c was ALREADY in the
  Apr 27 do-file version (commit 4d3fa69). The May 4 edit (47ea797) only added
  the per-baseline export block (+23 lines). The plan's premise "stale CSV =
  pre-rescue" was wrong — the Apr 27 CSV was already post-rescue output.
- [21:08] Step A Python diagnostic (gis-env pandas) on the fresh CSVs:
  - Cross-file seam (to_2003 vs nb2005, wave_id×year on waves ≥2005):
    **0 rows differ; 0 unmatched either direction** (553,108 matched).
  - Ghosts (parents with no 2003-wave entry): **2,951** (16,558 crosswalk rows;
    by method: chain_bps 13,921 / chain_bps_2013_2018 2,625 / fallback 12).
  - Balanced (all 8 waves): **64,771 = 94.1%** of 68,816 base.
  - Plan's "1,416 seam" metric reproduced EXACTLY: 1,416 = 2005-wave wave_ids
    whose code exists in the 2003 base but maps to a different parent. These
    are the intended ID2002↔ID2003 permutation remaps produced by the rescue
    (only 22 of 1,416 end at ghost parents) — NOT inconsistencies.
- [21:09] DECISION: seam per the operative definition = 0 → skip plan step 3
  (hardening) and step 5 (re-run). `build_chain_crosswalk.do` left untouched
  (mtime still 2026-05-04). Hardening items 3a–3d remain valid code-quality
  ideas but would change no output and would force expensive re-verification.
- [21:09] Created `1. dofiles/auxiliary/diag_crosswalk_seam.do` (plan step 4):
  asserts unique wave_id×year, valid 10-digit IDs, 0 seam vs
  `chain_crosswalk_nb2005.csv` (incl. coverage drift), b2003 copy identical to
  full crosswalk; reports ghost/balanced/orphan and the reused-code metric.
- [21:10] Ran it via Stata MCP; read `2. log/diag_crosswalk_seam.log`: all
  checks PASSED, no r(NNN). Numbers from log: 621,924 rows; base 68,816; seam
  0/0/0; balanced 64,771 (94.1%); ghosts 2,951; orphans 1,879; reused-code
  remaps 1,416.

## Session End
Status: Done (measure + self-check); hardening intentionally skipped per
decision rule.

Downstream verdict: **NO rebuild required.** Parent codes did not change —
the Jul 2 CSV is byte-identical to the Apr 27 CSV that
`peta_desa_2003.gpkg` / `podes_mmi_b2003.dta` were built from, and the nb2005
crosswalk is fully consistent with it (0 seam). KRB/MMI/analysis pipelines for
both baselines stay valid.

Open questions:
- The 2,951 ghosts (parents never observed in PODES 2003 raw) are beyond the
  rescue's reach. Decide whether to (a) accept as documented attrition
  (they are outside the 2003 base, so they never enter the balanced b2003
  panel), or (b) attempt name-based tracing. Low priority — does not affect
  nb2005 primary analysis.
- Plan step 3 hardening (log tie-breaks, loud capture-block failure, counted
  fallback flag, dead dedup at lines 629–635) can be bundled into the NEXT
  intentional crosswalk change, when a re-run is needed anyway.
- Consider deleting `chain_crosswalk_to_2003_STALE_20260427.csv.bak`
  (identical to current output, 23 MB).

LEARN tags:
- [LEARN:verification] mtime-based staleness reasoning failed here: the CSV
  predated the do-file mtime, yet was already post-rescue because the later
  do-file edit was output-neutral. Before scheduling a rebuild, diff/md5 the
  output of a fresh run (or git-diff the code between the two dates) instead of
  trusting timestamps.
- [LEARN:crosswalk] The "1,416 seam" figure = 2005 wave_ids whose code is
  reused in the 2003 base with a different parent. Post-rescue these are
  correct permutation remaps, not errors. `diag_crosswalk_seam.do` now asserts
  the real invariants (0 cross-baseline divergence) on every rebuild.
