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
- CS ATT invariant across sets (conflict_any): none −0.0096 (p=0.010) / parsi −0.0123 (p=0.006) / full −0.0108 (p=0.049). Kept −0.0108 headline; did NOT re-anchor.
- DISCOVERY: covariate CS pre-trend for n_schl_prm = +0.090 (p<0.001) under the paper's own method, contradicting main.tex "schools show none."
- DISCOVERY: tab:covtrends STALE (pre data-layer fake-zero fix). 4 of 8 rows changed with POST sign-flips: ln pop Post +0.160→−0.025; ln hh +0.171→−0.013; health −0.058/+0.001→+0.026/−0.043; schools +0.005/+0.076→+0.090/−0.027. The 4 unaffected rows (elec/rd/internet/police) matched exactly.
- DISCOVERY: tab:badcontrol note claimed distance-to-capital is "neither an infrastructure outcome nor affected by the shock" — FALSE. dist CS: Pre_avg −1.40 (p<0.001), Post +1.62 (p<0.001); changes within-village in 268,639/270,228 obs (pemekaran re-coding).

## Session End
Status: DONE (factual corrections implemented + compiled). 4 main.tex edits, 122pp clean, 0 undefined refs.
Edits: (1) tab:covtrends 8 rows → verified current numbers; (2) prose "schools show none"+"+5%" → schools pre-trend +0.09/pop-hh +1%; (3) tab:badcontrol note false distance claim → honest (dist contaminated); (4) bad-control para → invariance band −0.0096/−0.0123/−0.0108 + "exogenous shock → covariates not needed for ID, only base-period balancing not confounder adjustment."
Judgment calls FLAGGED to user (not decided unilaterally): (a) keep −0.0108 headline vs re-anchor to parsimonious −0.0123 [recommended keep]; (b) whether to drop/replace the contaminated "Geographic only (distance)" robustness row; (c) re-verify tab:slopebalance + Baseline-2005 rows (may also be pre-fix stale).
## Follow-up (b)+(c) — 2026-07-24
- (c) STALENESS SWEEP of the other covariate-diagnostic tables: NOT stale.
  - tab:badcontrol 4/5 rows re-run and MATCH current data (Headline −0.0108/Pre −0.0062; Drop-paved −0.0107/Pre −0.0053; Geographic-only −0.0127/Pre −0.0001; Baseline-2005 −0.0101/Pre +0.0104). 5th row (Baseline-2005×wave −0.0114) uses 2005 levels, same clean logic.
  - tab:slopebalance re-run and MATCHES prose: main −0.0108 vs slope −0.0110 (growth slopes from 2005→2008, pre-fake-zero, clean).
  - CONCLUSION: only tab:covtrends was stale (contemporaneous later-wave covariates hit by fake zeros); every table built on baseline-2005 / 2005→2008-growth covariates is current. Fixed already.
- (b) Handled the contaminated "Geographic only (distance)" row by ADDING a "No covariates (anchor)" row (−0.0096, SE 0.0037, Pre +0.007 [0.04], warga −0.0035 — all verified) as the pure benchmark, keeping geographic-only with its now-honest note. Note updated to explain the anchor. Compiled clean, 122pp, 0 undefined.
- MCP instability this session: 08_badcontrol and 08_slopebalance producers timed out / one 7381s hang; recovered numbers from the partial logs (they had written the RESULT lines before the hang).

## Session End
Status: DONE. All of (a)/(b)/(c) resolved. main.tex: tab:covtrends refreshed, tab:badcontrol gains a verified no-covariates anchor, false distance-clean claim removed, "schools show none" corrected, invariance band + exogenous-shock framing added. 122pp, 0 undefined refs. Headline kept at −0.0108 (not re-anchored).
LEARN tags:
- [LEARN:data-integrity] Hand-built LaTeX diagnostic tables (tab:covtrends) do NOT auto-refresh after a data-layer fix; the fake-zero fix flipped POST signs on pop/hh/health/schools but the table + prose stayed pre-fix for weeks. Re-run producers after any cleaning change and diff every hand-built table.
- [LEARN:controls] Exogenous-shock DiD: controls are base-period balancing/de-noise, NOT confounder adjustment (no confounder can affect an exogenous shock). Binding risk is bad-control (descendants of treatment) + pre-trending balancers, not omitted confounders. Estimate invariant (−0.0202 TWFE no-cov vs −0.0203 full).
