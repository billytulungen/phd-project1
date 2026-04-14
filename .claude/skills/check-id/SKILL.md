---
name: check-id
description: Check identification validity for difference-in-differences estimates. Runs pre-trend tests, reviews Oster (2019) stability, and audits the full robustness checklist. Use when: "check identification", "check parallel trends", "validate DiD", "run robustness checks", "check pre-trends", "identification valid?".
argument-hint: "<paper-folder>"
allowed-tools: ["Read", "Bash", "Glob"]
---

# Check Identification

Reviews pre-trend tests, coefficient stability, and the full robustness checklist
for the main estimates in a paper.

## Steps

### Step 1: Find event study output
Look for:
- Event study figure: `5. output/figures/fig_event_study*.pdf`
- Event study do-file: `07_analysis_staggered.do` or similar
- Coefficient table: `5. output/tables/tab_eventstudy*.tex`

### Step 2: Check pre-trends
Read the event study LaTeX table or log output from `07_analysis_staggered.do`:
- Pre-period estimates (t = -3, -2, -1): should be near zero and insignificant
- If ANY pre-period estimate is significant at p < 0.1: FLAG as identification concern
- Report: max |pre-period β|, p-values for pre-period estimates

### Step 3: Check Oster (2019)
Look for `psacalc` output in the robustness log (`08_robustness.log`):
- Find implied δ — if δ >> 1.0, estimate is robust to selection on unobservables
- If δ < 1.0: Flag as potential concern
- Report: δ value and interpretation

### Step 4: Check staggered DiD
Look for `csdid` output alongside TWFE:
- Are both TWFE and Callaway-Sant'Anna estimates in the same direction?
- Is the staggered-robust estimate qualitatively similar to TWFE?
- Flag if they diverge substantially (different sign or magnitude > 2x)

### Step 5: Robustness Checklist
Check which of these are present in the output files:
- [ ] Pre-trend test (event study plot ± 3 periods)
- [ ] Oster (2019) δ reported
- [ ] KLS bounds computed
- [ ] Alternative threshold results
- [ ] Alternative outcome results
- [ ] Conley SEs reported
- [ ] Alternative clustering (kabupaten-level)

### Step 6: Report
Produce identification summary:
```
IDENTIFICATION AUDIT — [Paper Name]
=====================================
Pre-trend test:    PASS / FAIL / NOT FOUND
  Max |pre-β| = X.XXX (p = X.XX)

Oster (2019):      PASS / FAIL / NOT FOUND
  δ = X.XX (robust if δ >> 1)

Staggered DiD:     CONSISTENT / DIVERGENT / NOT FOUND
  TWFE: β = X.XX | CS: β = X.XX

Robustness checklist: X/7 items present

Overall: IDENTIFICATION SUPPORTED / CONCERNS FLAGGED / INCOMPLETE
```

## Red Flags (stop and alert user)
- Pre-trend significant at p < 0.05 in any pre-period
- Oster δ < 0.5
- TWFE and CS estimates have opposite signs
- Fewer than 4/7 robustness checks present
