# Session Log: Block1 — Spatial Randomization Placebo (S1-4)
Date: 2026-07-17
Plan: /Users/billytulungen/.claude/plans/partitioned-dreaming-waffle.md

## Goal
Close S1-4 from the 2026-07-16 multi-agent audit: the spatial-randomization placebo
had a broken audit trail (log printed p=0.165, paper cited p<0.005; coefs dta held
700 rows mixing 2 vintages).

## Approach
Fix the code so it actually produces the cited numbers, then rewrite the prose from
the verified log. Chosen over "just re-run with B=500" because investigation showed
the defect was deeper than the audit described.

Sequencing: Block1 before Block0 (author decision). Block1 is independent of the data
layer, so the two large changes do not mix in one run.

## Decisions Log

- [11:38] Explore fan-out (3 agents) found the audit's premise was incomplete. The
  do-file **never computed either cited p-value**. Lines 86-101 only computed a naive
  two-sided k/B = 33/200 = 0.165. Both "one-sided p<0.005" and "recentered p<0.005"
  were hand-typed from a console that no longer exists. That, not the mixed dta, is
  the root of S1-4.
- [11:38] Also found: line 27 `keep if draw <= 200` capped B at 200 although the CSV
  has 500 draws and the do-file header claims 500. And the dta timestamp (13:48) is
  3 min AFTER the log closed (13:45:29): the file on disk was never the file the log
  described.
- [11:40] Regenerated spatial_placebo_assignments.csv via the Python builder:
  **byte-identical** to the Jul-13 file (md5 fad08e0b...). Seed-42 provenance PROVEN,
  and the CSV rebuilds in 14 seconds. Builder verified correct; not modified.
- [11:40] Builder log gives the truncation figure directly: 9,158 treated villages,
  3,843,652 rows / 500 draws = 7,687 per draw -> truncation **16.1%**, not the "about
  15 percent" the appendix claimed. Updated to 16.
- [11:41] Archived contaminated dta to scratchpad before deleting (forensics). The
  700-row provenance remains unexplained: `postfile ... replace` should overwrite, so
  a 200-run + 500-run append should not be possible. Not pursued; clean re-run gives
  exactly 500 and the assert now guards it.
- [11:43] Rewrote the p-value block: one-sided p=(k+1)/(B+1) as the reported statistic
  (naive k/B can report exactly zero, which no finite B licenses). Added an assert that
  draw runs 1..B exactly once. Captured `_se[D_treat]`, which the appendix's "2.3 times"
  ratio depends on and which was previously never stored.
- [11:43] Added audit-trail export (tab_spatial_placebo_nb2005.tex + .csv). This is the
  actual fix for S1-4: the paper's numbers now have a file, not a console. NOT wired
  into main.tex via \input; that stays an author decision.
- [11:48] First clean run: B=500, actual -0.011143 (SE 0.002570, N=296,093 = canonical
  in_sample, good cross-check), min -0.009311, mean +0.004335, sd 0.005895,
  sd/SE=2.29, k_one=0, **p_one=0.002**.
- [11:50] **Reversed my own recommendation and raised it with the author.** I had advised
  dropping the recentered claim. With verified numbers that looked wrong: the appendix
  acknowledges the null is right-shifted (mean +0.004) and the recentered test is the
  direct answer to "does the shift drive the result?". The shift genuinely helps the
  result (recentering moves min to ~-0.0133 < actual -0.0111). Deleting a test that
  weakened after we computed it, while keeping the acknowledgment, has the same shape
  as the defect being fixed. Author agreed: report both.
- [11:52] Added recentered block to the do-file and re-ran in full rather than
  computing it off the existing dta, so the number is code-produced.
- [11:55] Verified recentered: **k=4, p=0.010** (not the k=5/p=0.012 my pre-run preview
  from the contaminated dta suggested; k_two also 71 not 72). Two independent misses
  confirm insisting on the clean run was right. Original "p<0.005" was indeed false;
  p=0.010 still holds at 1%.
- [12:20] Registered `gis/11_build_spatial_randomization.py` as master step B4.4a. The
  live master previously consumed whatever CSV happened to be on disk without producing
  it. replication_package/code/00_master.do already had it (A.27).
- [12:23] main.tex compiles clean, 119pp (was ~118; +1 from slightly longer appendix).

## Verified Numbers (source: 2. log/14_spatial_randomization_nb2005.log,
   5. output/tables/tab_spatial_placebo_nb2005.csv)

| Statistic | Value | Paper's old claim |
|---|---|---|
| B | 500 | 200 |
| actual | -0.011143 (SE 0.002570, N=296,093) | -0.0111 (ok) |
| placebo min | -0.009311 | -0.0091 |
| placebo mean | +0.004335 | +0.005 |
| placebo sd | 0.005895 | 0.006 (ok) |
| sd / clustered SE | 2.294 | 2.3 (ok) |
| k_one | 0 | — |
| **p_one** | **0.001996** | "p<0.005" |
| dev from null mean | 0.015478 | — |
| k_recentered | 4 | — |
| **p_recentered** | **0.009980** | "p<0.005" (FALSE) |
| k_two_raw / p_two_raw | 71 / 0.1437 | (0.165 was the logged 200-draw value) |

## Session End
Status: **Done**

Files changed:
- `1. dofiles/14_spatial_randomization_nb2005.do` (uncapped B, correct p-values, assert, audit export)
- `1. dofiles/00_master_paper1_nb2005.do` (added B4.4a builder step)
- `replication_package/code/14_spatial_randomization_nb2005.do` (mirrored)
- `6. paper/main.tex` (L1542-1544 main; L2951, L2963, L2967-2972 appendix)
- NEW: `5. output/tables/tab_spatial_placebo_nb2005.{tex,csv}`
- DELETED: `3. temp/spatial_placebo_coefs.dta` (contaminated) -> regenerated clean, 500 rows

Open questions:
- Wire `tab_spatial_placebo_nb2005.tex` into main.tex via \input? (author call; prose
  currently carries the numbers and they now have a source file either way)
- The 700-row dta provenance is still unexplained. Harmless now, but if `postfile,
  replace` can silently append in this setup, other postfile-based do-files share the risk.

LEARN tags:
- [LEARN:verification] A pre-run "preview" computed off a contaminated artifact missed
  BOTH k_recentered (4 vs 5) and k_two (71 vs 72). Previews orient; only the clean run
  counts. Never let a preview reach the paper.
- [LEARN:disclosure] When a robustness test weakens after being computed correctly,
  deleting it is not neutral if the paper still acknowledges the threat it addressed.
  Report the honest number instead. p=0.010 defends the paper better than a missing test.
- [LEARN:audit-trail] The deep fix for a hand-transcribed number is not re-running it;
  it is making the code export a file. ~7 Paper-1 tables are still hand-typed from log
  scalars and carry this same risk.
