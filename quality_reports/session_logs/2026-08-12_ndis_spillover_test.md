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
