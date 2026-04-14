---
name: check-id
description: Check identification validity for DiD estimates using Stata MCP. Runs pre-trend tests, checks Oster (2019) stability, audits full robustness checklist. Use when: "check identification", "check parallel trends", "validate DiD", "run robustness checks", "check pre-trends", "identification valid?".
argument-hint: "<paper-folder>"
allowed-tools: ["Read", "Bash", "Glob", "mcp__mcp-stata__create_session", "mcp__mcp-stata__run_command", "mcp__mcp-stata__run_do_file", "mcp__mcp-stata__load_data", "mcp__mcp-stata__find_in_log", "mcp__mcp-stata__get_stored_results", "mcp__mcp-stata__describe", "mcp__mcp-stata__stop_session"]
---

# Check Identification

Runs pre-trend tests and audits the full robustness checklist using Stata MCP
for real-time results (not just static file inspection).

## Steps

### Step 1: Create Stata MCP session
```
mcp__mcp-stata__create_session → session_id
```

### Step 2: Load analysis dataset
```
mcp__mcp-stata__load_data(
  session_id=...,
  path="/Users/billytulungen/PhD Project/$0/4. cleandata/analysis_panel.dta"
)
mcp__mcp-stata__describe(session_id=...) → confirm variables: conflict_any, mmi_mean, L_mmi_mean, village_id, year, in_sample
```

### Step 3: Run pre-trend event study (LIVE via MCP)

Controls for Paper 1: population (log), elevation, distance to kabupaten capital — all lagged one period.
Define before regression:
```
mcp__mcp-stata__run_command(session_id=..., command="global controls L.ln_pop L.elevation L.dist_kab_km")
```
Then run event study:
```
mcp__mcp-stata__run_command(session_id=..., command=`
  keep if in_sample == 1
  reghdfe conflict_any L(-3/3).mmi_mean $controls, absorb(village_id year) vce(cluster village_id)
  coefplot, vertical omitted baselevels
`)
mcp__mcp-stata__get_stored_results(session_id=...) → b[], se[], p[]
```
Extract coefficients for t = -3, -2, -1.
**Pre-trend PASSES if:** all pre-period p-values > 0.1

### Step 4: Run Oster (2019) coefficient stability
```
mcp__mcp-stata__run_command(session_id=..., command=`
  psacalc delta L1_mmi_mean, mcontrol($controls) rmax(1.3*e(r2))
`)
mcp__mcp-stata__get_stored_results(session_id=...)
```
Extract implied δ. **PASSES if δ > 1.0** (robust to selection on unobservables).

### Step 5: Check staggered DiD
Run `07_analysis_staggered.do` if not already done, or check its output:
```
mcp__mcp-stata__run_do_file(
  path="/Users/billytulungen/PhD Project/$0/1. dofiles/07_analysis_staggered.do",
  session_id=...
)
mcp__mcp-stata__find_in_log(session_id=..., search="csdid")
```
Compare TWFE vs. Callaway-Sant'Anna β. Flag if direction diverges or magnitude differs >2×.

### Step 6: Audit robustness checklist
Check which of the 9 robustness checks are present in `$0/5. output/tables/`:

| # | Check | File pattern | Status |
|---|-------|-------------|--------|
| 1 | Pre-trend test | `tab_event_study*` | LIVE (just ran) |
| 2 | Oster (2019) δ | `tab_oster*` or in log | LIVE (just ran) |
| 3 | KLS bounds | `tab_kls*` | Check file |
| 4 | Alt threshold MMI≥V/VII | `tab_robust_thresh*` | Check file |
| 5 | PGA conversion | `tab_robust_pga*` | Check file |
| 6 | SUTVA placebo | `tab_placebo*` | Check file |
| 7 | Alt outcome (ACLED) | `tab_acled*` | Check file |
| 8 | Conley SEs | `tab_conley*` or in main | Check file |
| 9 | Alt clustering | `tab_cluster*` | Check file |

### Step 7: Cleanup
```
mcp__mcp-stata__stop_session(session_id=...)
```

### Step 8: Report Identification Audit
```
IDENTIFICATION AUDIT — Paper 1
===========================================
Pre-trend test:    PASS / FAIL
  t=-3: β=X.XXX (p=X.XX)
  t=-2: β=X.XXX (p=X.XX)
  t=-1: β=X.XXX (p=X.XX)

Oster (2019):      PASS / FAIL
  δ = X.XX (threshold: > 1.0)

Staggered DiD:     CONSISTENT / DIVERGENT
  TWFE: β=X.XX | CS: β=X.XX

Robustness: X/9 checks present

VERDICT: IDENTIFICATION SUPPORTED / CONCERNS FLAGGED / INCOMPLETE
Quality score: XX/100
```

## Red Flags (stop and alert user)
- Any pre-period p < 0.05
- Oster δ < 0.5
- TWFE and CS have opposite signs
- Fewer than 6/9 robustness checks present
