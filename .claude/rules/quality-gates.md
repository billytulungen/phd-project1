---
paths:
  - "**/*.do"
  - "**/*.tex"
  - "**/5. output/**"
---

# Quality Gates

## Score Rubric (0–100)

Start at 100. Deduct points for issues:

| Issue | Deduction |
|-------|-----------|
| Pre-trend test significant (identification fails) | -25 |
| Missing Oster (2019) stability check | -15 |
| Wrong clustering level (not village-level baseline) | -15 |
| Regression output missing standard errors | -15 |
| Merge losing >20% observations (unexplained) | -10 |
| Missing FE (village or year) | -10 |
| LaTeX table not generated from Stata (manual edits) | -10 |
| Missing significance stars or wrong thresholds | -8 |
| Covariates not lagged | -8 |
| Do-file missing standard header | -5 |
| Missing log file for a do-file run | -5 |
| Notation inconsistency (e.g., N vs n, β vs b) | -3 |
| Missing inline comment on data drop | -3 |

## Thresholds

| Score | Meaning | Action |
|-------|---------|--------|
| 92+ | Submission-ready | Can commit + push; target for top journal |
| 85–91 | Commit-ready | `git commit` OK, flag remaining issues |
| 70–84 | Needs work | Fix before committing |
| < 70 | Critical issues | Must fix; do not commit |

## Mandatory Robustness Checklist (for main results)
Before any output is "done", confirm:
- [ ] Pre-trend test (event study ± 3 periods): **no significant pre-trends**
- [ ] Oster (2019): δ reported and discussed
- [ ] KLS bounds: computed and discussed
- [ ] Alternative threshold: ± 1 unit from baseline
- [ ] Alternative outcome: at least one secondary outcome
- [ ] Conley SEs: reported alongside clustered SEs
- [ ] Alternative clustering: kabupaten-level results

## Quality Report
Save quality assessment to: `quality_reports/YYYY-MM-DD_[task]_quality.md`
Include: score, deductions, checklist status, issues to fix.
