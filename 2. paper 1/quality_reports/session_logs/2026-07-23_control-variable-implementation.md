# Session Log: Control-variable audit → implementation
Date: 2026-07-23

## Goal
Implement all recommendations from the control-variable data+theory audit: (1) frame
the no-covariate spec as the identification anchor (exogenous shock → controls not
needed for ID; covariates are base-period balancing/de-noise, not confounder
adjustment); (2) parsimonious base-period covariate set for CS (drop pre-trending
n_schl_prm + dist_district_cap); (3) disclose the bad-control/timing test + invariance.

## Approach
Estimate is provably invariant to the covariate set (TWFE −0.0202 no-cov vs −0.0203
full vs −0.0203 clean, same sample N=222,335). So this is about correctness of the
argument, not saving a number. Verify the CS side empirically before any edits, then
frame + disclose without destabilizing headline numbers.

## Key facts established (verified Stata, 2026-07-23)
- Outcome-relevance: 7 lagged controls jointly F(7,38324)=1.25, p=0.272 (do not predict conflict).
- Bad-control test: treatment MOVES 5/7 covariates (any_hh_elec, internet, police, n_schl_prm, dist_district_cap).
- Timing event-study: any_hh_elec & police = clean descendants (move POST only);
  n_schl_prm & dist_district_cap = strong PRE-trends (bad balancers);
  dist_district_cap changes within-village in 268,639/270,228 obs (not geography).
- Invariance: b(D_treat) = −0.0202 / −0.0203 / −0.0203 (no-cov / full / clean), same sample.

## Decisions Log
- [start] Verify CS parsimonious set before editing; if invariant, keep headline, add framing + robustness disclosure.
