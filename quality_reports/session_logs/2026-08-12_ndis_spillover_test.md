# Session Log: NDIS spatial-spillover test at 10/25/50/100 km
Date: 2026-08-12
Plan: /Users/billytulungen/.claude/plans/piped-swimming-crab.md

## Goal
Estimate own treatment and neighbour treatment (`NDIS`) in the same equation at radii
10/25/50/100 km, so Paper 1's SUTVA assumption is defended with evidence rather than
assertion, following Amarasinghe et al. (2026, EER 181) Table B.12.

## Approach
A parallel chain (B4.6b/c/d), not an extension of the existing SUTVA chain.

Reason: `08_sutva_spatial.py` is registered as B4.4c and feeds B4.5, whose numbers are
already in the paper. Its input `08_sutva_export_nb2005.do:44` also does
`drop if g_wave == 2`, which would omit the always-treated 2004-05 Aceh/Nias cohort from
the neighbour set. Those are exactly the treated neighbours whose spillover must be
counted. Editing that chain would change published output as a side effect; a parallel
chain is additive and reversible.

## Alternatives rejected
- **Extend `08_sutva_spatial.py` with a 100 km radius.** Rejected: mutates a producer whose
  output is already in the paper, and inherits the g_wave==2 drop.
- **Reuse `09_build_displacement_rings.py` rings as-is.** Rejected: rings are mutually
  exclusive bands estimated on never-treated villages only, with no own-treatment term in
  the equation. That answers "does conflict rise near treated villages?" but not "is the
  headline coefficient contaminated?", which is what the referee threat requires.
- **Continuous share only.** Rejected: the user asked for NDIS, which in Amarasinghe is the
  binary "at least one neighbour treated". Share is emitted as a secondary variable since it
  costs one extra count query.

## Key assumptions
- `id_parent_2003` in the nb2005 battery carries native-2005 values (renamed by
  `M1_dropin_2005_inputs.do:39`). Centroids must come from `village_centroids_p2005.csv`.
- `conflict_desa` is unavailable in wave 2 (not in the 2005 questionnaire), so its panels
  run waves 3-8. This is a stated sample change, not a silent one.
- Reference for stability: `D_treat` = -0.0202359 (0.0032841), N = 292,712, Tier-B run
  2026-08-09.

## Decisions Log
- [18:5x] Outcomes chosen with user: `conflict_any` + `conflict_desa`. Treatment definitions:
  both absorbing (`D_treat`) and episodic (`d6_w1`). Four panels total.
- [18:5x] Binary NDIS built from a single k=2 cKDTree query per wave against the treated set,
  self-match dropped, then compared to all four cut-offs. Avoids materialising a 100 km
  adjacency over ~43k villages, which would be hundreds of millions of nonzeros.
- [20:31] Export ran clean, 303,457 rows, centroid match 100%. Second run added the two
  conflict outcomes so the Python step could also build Amarasinghe's NConflict lag.
- [20:33] Python build 8s. Neighbour density: 56 villages within 10 km, 1,640 within 100 km.
  Amarasinghe's 518 neighbours at 500 km corresponds to our **50 km**, not our 100 km.
  Indonesian desa are about an order of magnitude denser than African ADM2 districts.
- [20:33] `r(4)` on the second Stata run: the MCP session holds data across calls, and the
  project header puts `unicode encoding set` before `clear all`. Fixed by clearing the
  session, NOT by reordering the header, which is the documented project convention.
- [20:39] Pre-flight gate PASSED: no NDIS indicator saturates; within-village SD 0.117-0.282.
- [20:39] `A0` reproduces the Tier-B anchor exactly: −0.020236 (0.003284), N = 292,712.
- [20:39] **Unexpected and important.** Absorbing NDIS is NEGATIVE at every radius
  (diffusion, not displacement), the opposite sign to the source paper. Episodic NDIS is
  POSITIVE and decays to zero by 100 km, which IS their pattern. So both results hold, on
  different treatment definitions.
- [20:39] **Adverse result, must not be buried.** With the CONTINUOUS neighbour share,
  D_treat collapses to −0.0006 to −0.0062, insignificant at all four radii, while the share
  carries −0.023 to −0.029 significant. Either the effect is genuinely regional or the share
  is near-collinear with own treatment. This test cannot separate the two.

## Session End
Status: Done for the requested scope; one follow-up identified.

Delivered: three new files (`08_ndis_export_nb2005.do`, `gis/09b_build_ndis.py`,
`09_ndis_spillover_nb2005.do`), registered as master steps B4.6b/c/d, plus
`5. output/tables/tab_ndis_spillover_nb2005.tex` (4 panels) and
`2. paper 1/quality_reports/2026-08-12_ndis_spillover_REPORT.md`.

Open questions for next session:
- Resolve the continuous-share result: re-run with province x wave FE, and report the
  partial correlation between `D_treat` and `nshare_abs_r*`. Until then the paper cannot
  claim the local effect is separable from a regional one.
- At 10 km with kabupaten clustering, D_treat is t = −1.48. Decide whether that column
  belongs in the paper or the appendix.
- Panel C (`conflict_desa`) is the most robust of the four. That supports the 2026-08-12
  focal-outcome decision and is worth a sentence in the paper.

LEARN tags:
- [LEARN:econometrics] Spillover sign depends on the treatment definition, not just the
  radius. Absorbing exposure gives diffusion (negative neighbour effect); episodic exposure
  gives displacement (positive, decaying to zero by 100 km). Reporting only one definition
  would have produced a confident and wrong conclusion in either direction.
- [LEARN:stata-mcp] The MCP Stata session persists data between calls, so any project
  do-file whose header runs `unicode encoding set` before `clear all` fails `r(4)` on the
  second run. Clear the session; do not reorder the header.
- [LEARN:spatial] Match spatial designs on neighbour COUNT, not on kilometres. Amarasinghe's
  500 km in Africa is our 50 km in Indonesia by connectivity.
