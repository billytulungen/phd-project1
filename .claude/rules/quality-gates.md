---
paths:
  - "**/*.do"
  - "**/*.tex"
  - "**/5. output/**"
---

# Quality Gates

## Prime Directive

**All scores and checklist items must be based on verified tool output.**
A do-file that "looks correct" but hasn't been run scores 0 on dynamic items.
Read the Stata MCP log before assigning any score.

---

## Score Rubric (0–100)

Start at 100. Deduct points for verified issues only.

### Identification & Estimation (most critical)

| Issue | Deduction |
|-------|-----------|
| Pre-trend test significant (identification fails) | −25 |
| Missing Oster (2019) stability check | −15 |
| Wrong clustering level (not village_code baseline) | −15 |
| Regression output missing standard errors | −15 |
| Missing FE (village_code or year_podes) | −10 |
| Covariates not lagged by one PODES wave | −8 |
| `L.varname` used for PODES lags (wrong — uneven spacing) | −10 |
| TWFE reported without CS(2021) for staggered design | −8 |

### Data & Pipeline

| Issue | Deduction |
|-------|-----------|
| Merge losing >20% observations (unexplained) | −10 |
| Missing merge count verification (`count if _merge == X`) | −5 |
| LaTeX table edited manually (not from Stata) | −10 |
| `mmi_mean` used directly in regression (not lagged) | −15 |

### Code Standards

| Issue | Deduction |
|-------|-----------|
| Do-file missing standard header (version, unicode, cd, log) | −5 |
| `cd` after `log using` (not standalone-safe) | −5 |
| Missing log file for a do-file run | −5 |
| Missing significance stars or wrong thresholds | −8 |
| Missing inline comment on data drop | −3 |
| Notation inconsistency (e.g., village_id vs village_code) | −3 |

---

## Score Thresholds

| Score | Meaning | Action |
|-------|---------|--------|
| 92+ | Submission-ready | Commit + push; target for top journal |
| 85–91 | Commit-ready | `git commit` OK; flag remaining issues |
| 70–84 | Needs work | Fix before committing |
| < 70 | Critical issues | Do not commit; fix first |

---

## Mandatory Robustness Checklist

Before any regression output is considered "done", all items must be
verified from actual Stata output — not assumed from code structure.

### Identification

- [ ] **Pre-trend test** (event study ±3 periods): no significant pre-trends — verified from log
- [ ] **Parallel trends** plausible given seismic zone sample restriction

### Coefficient Stability

- [ ] **Oster (2019)** δ: reported and δ > 1 confirmed
- [ ] **KLS bounds** (Kripfganz & Kiviet 2021): computed and discussed

### Staggered DiD

- [ ] **CS(2021)** (`csdid`): estimated and reported alongside TWFE
- [ ] TWFE and CS(2021) estimates compared — heterogeneity discussed if they diverge

### Alternative Specifications

- [ ] **Alternative MMI threshold**: MMI ≥ V and MMI ≥ VII alongside baseline ≥ VI
- [ ] **Alternative outcome**: ACLED vs. PODES comparison (waves 2018–2024)
- [ ] **PGA conversion**: re-estimate using PGA-derived MMI (Wald et al. 1999)

### Standard Errors

- [ ] **Conley spatial HAC SEs**: reported alongside clustered SEs
- [ ] **Alternative clustering**: kabupaten-level results reported

### Placebo / Falsification

- [ ] **Volcanic hazard placebo** (SUTVA test): re-estimate on KRB volcanic zone sample
- [ ] Pre-period placebo: no significant treatment effect in pre-treatment periods

---

## Verified N Benchmarks (from confirmed Stata MCP run)

Use these as reference points — flag if actual run deviates substantially:

| Dataset | Confirmed N | Source |
|---------|------------|--------|
| `podes_mmi_b2003.dta` (all obs) | **489,824** | MCP live run 2026-06-22 |
| `podes_mmi_b2003.dta` (in_sample==1) | **298,704** | MCP live run 2026-06-22 |
| `podes_panel_harmonized.dta` (all obs) | **489,824** | MCP live run 2026-06-22 |
| `podes_panel_harmonized.dta` (balanced, 61,228 villages × 8 waves) | **489,824** | MCP live run 2026-06-22 |
| `podes_panel_unbalanced.dta` (all obs) | **547,370** | MCP live run 2026-06-22 |
| Analysis regression N (in_sample==1, balanced) | TBC — run `06_analysis_main.do` | Update after first full regression run |

---

## Quality Report Format

Save assessment to: `quality_reports/YYYY-MM-DD_[task]_quality.md`

```markdown
# Quality Report: [Task]
Date: YYYY-MM-DD
Do-file: [filename]
MCP log verified: YES / NO

## Score: XX/100

### Deductions
| Issue | Points |
|-------|--------|
| [issue] | −X |

### Robustness Checklist
- [x] Pre-trend test: no significant pre-trends (β_pre = X, SE = X — from log)
- [ ] Oster (2019): PENDING
...

### Actual Numbers from MCP Log
- N in regression: XX,XXX
- Main coefficient (L_mmi_mean): β = X.XXX (SE = X.XXX)
- adj. R²: X.XXX

### Issues to Fix
1. [Critical]: ...
2. [Major]: ...
```
