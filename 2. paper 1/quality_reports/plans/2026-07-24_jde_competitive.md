# Revision Plan: Q1-credible → JDE-competitive
Date: 2026-07-24
Author: Billy Tulungen (with Claude Code)

## Goal
Raise Paper 1 ("Motive Without Mobilization") from Q1-credible to JDE-competitive.
Binding constraints are NOT identification (already strong) but, in order of impact:
(1) mechanism still "suggestive", (2) headline precision/pre-trend, (3) framing & length.
The single largest lever is a direct opportunity-cost (welfare) mechanism.

## BLOCK 1 — Pin the "MOTIVE" side (highest impact)
Convert "motive without mobilization" from asserted to shown with direct
opportunity-cost evidence.
- 1a. RE-VERIFY INDO_DAPOER district welfare (memory: ln per-capita expenditure
  -0.063 to -0.073, p≈0.046-0.047, clean pre-trend, dose-responsive) with the
  current pipeline via Stata MCP. Memory is 15 days old; this is the GATE step.
  Do-files: exploratory_kab_welfare.do, exploratory_kab_welfare_thr.do.
  Data: 3. temp/kab_welfare_panel.dta, kab_welfare_thr0.dta, kab_welfare_thr25.dta.
- 1b. If replicates: integrate as motive evidence (welfare falls -> motive rises ->
  collective violence still falls because mobilization capacity degrades). Sharpens
  the thesis rather than weakening it.
- 1c. Susenas household welfare/labor (BLOCKED on pending BPS data). INDO_DAPOER is
  the fallback.
- Impact: +10-15 pts JDE odds. Collateral: district-level aggregation caveat; verify
  welfare-vs-conflict timing.

## BLOCK 2 — Headline inference (second)
Neutralize the "effect is fragile" referee attack.
- 2a. Elevate warga (definition-stable, clean pre-trend) to explicit co-primary;
  now supported by the warga-salvage added 2026-07-24 (concentrates where religious
  polarization is high).
- 2b. Foreground event-level treated-village-weighted inference as the primary
  uncertainty statement; state that pooled village-clustered SE understates.
- 2c. Confront the composite joint pre-trend Wald failure (p=0.007) head-on.
- Impact: +5-8 pts. Parallel with Block 1.

## BLOCK 3 — Contribution framing for JDE (third)
- 3a. Reframe contribution in development-economics terms (identification +
  mechanism + disaster-governance policy).
- 3b. Cite recent JDE disaster/conflict papers (fit signal; Bellemare §10).
- Impact: +3-5 pts (desk survival + referee selection).

## BLOCK 4 — Length & polish (last)
- Trim ~1,800 words to JDE norms; detail -> appendix. AFTER Blocks 1-3 settle.

## Sequencing (DAG)
Block 1a (gate) -> 1b ; Block 2 ; Block 3 all feed Block 4 (trim).
Block 1c blocked on data.

## Conflicts / collateral risks
- 1b x 2: welfare falls + warga co-primary are SYNERGISTIC (both support motive up,
  mobilization down). Not a conflict.
- All x 4: do not trim before content is final.
- Largest risk: Block 1a fails to replicate (memory is 15 days old). If -6-7% does
  not replicate, the motive lever weakens and the paper falls back to the
  composition argument alone. Hence 1a is the first step and the gate.

## Verification
Every number integrated must come from an actual MCP re-run, not the memory.

## BLOCK 1a RESULT — VERIFIED 2026-07-24 (MCP re-run, GATE PASSED)
INDO_DAPOER district (kabupaten x year 2005-2020) CS(2021), not-yet-treated control:
- ln per-capita expenditure ATT = -0.0629 (SE 0.0315, p=0.046); Pre_avg +0.0050
  (p=0.67, CLEAN); Post_avg -0.0751 (p=0.020). Event study: near-zero t0-t2, then
  -0.10 to -0.12 significant at t+3..t+8 = DELAYED/persistent welfare decline.
- Dose-response: thr25 (high exposure) -0.0730 (p=0.047, clean pre-trend);
  thr0 (trivial exposure) -0.0163 (p=0.62, NULL). Monotone, supports causality.
- Poverty rate: +0.11 (p=0.89) noisy/null -> UNUSABLE (confirms memory).
CONCLUSION: motive/opportunity-cost lever is REAL, robust to threshold,
dose-responsive, clean pre-trend. Memory (-6-7%) replicates. Gate PASSED -> Block 1b.
Caveat: district-level (coarser than village); timing is delayed (medium-run).
Interpretation payoff: welfare/motive falls in the MEDIUM run while collective
violence falls IMMEDIATELY = mobilization disruption is fast, motive channel is
slow -> sharpens "motive without mobilization" rather than muddying it.
