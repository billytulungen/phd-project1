---
paths:
  - "**/*.do"
  - "**/1. do/**"
  - "**/1. dofiles/**"
---

# Stata Code Conventions

## Required Do-File Header
Every do-file must start with:
```stata
version 19
unicode encoding set "utf-8"    // penting untuk nama desa Indonesia
set more off
capture log close
log using "2. log/[filename].log", replace text
```

## Regression Specifications (NEVER deviate without confirmation)
- **Main estimator:** `reghdfe` (LPM) with `absorb(village_id year)`
- **SE clustering:** village level — `vce(cluster village_id)` — baseline per Abadie et al. (2023)
- **Non-linear robustness:** `xtlogit` or `clogit`
- **Staggered DiD:** `csdid` alongside TWFE — always report both

## Covariate Rules
- All covariates lagged by one period before entering any regression
- Document lag with comment: `// L1: lagged one period`
- Never enter contemporaneous controls unless explicitly justified

## Estout / Export Format
Standard `esttab` call for all main tables:
```stata
esttab m1 m2 m3 using "5. output/tables/tab_[name].tex", replace ///
    booktabs label                                    ///
    b(3) se(3) star(* 0.1 ** 0.05 *** 0.01)         ///
    stats(N r2 r2_a, fmt(%9.0fc %9.3f %9.3f)         ///
          labels("Observations" "R-squared" "Adj. R-squared")) ///
    nonotes addnotes("Standard errors clustered at village level." ///
                     "All specifications include village and year FE." ///
                     "* p<0.1, ** p<0.05, *** p<0.01")
```

## Missing Values
- Label explicitly: `.` for missing, `.a` for not applicable, `.b` for refused, `.c` for unknown
- NEVER silently drop — always document drops with inline comment and `di "Dropped N obs because..."`

## PODES-Specific Rules
- Build variable crosswalk per wave BEFORE any merge
- Harmonize village codes for pemekaran via BPS Master File Desa concordance
- After every merge, verify: `assert _merge == 3` or document exceptions

## Data Integrity Checks
After every merge, add:
```stata
count if _merge == 1   // master only
count if _merge == 2   // using only
count if _merge == 3   // matched
```
If unexpected non-matches: STOP and investigate before proceeding.

## Frame Usage (Stata 19)
Use `frames` for managing multiple datasets simultaneously:
```stata
frame create cleaned_podes
frame change cleaned_podes
// ... work here ...
frame change default
```

## Output Paths
- Tables: `5. output/tables/tab_[description].tex`
- Figures: `5. output/figures/fig_[description].pdf`
- Drafts: `5. output/drafts/draft_[description].docx`
- Logs: `2. log/[dofilename].log`

## What NOT to Do
- Never mix data cleaning and analysis in the same do-file
- Never overwrite raw data
- Never hardcode absolute paths (use relative paths from project root)
- Never edit LaTeX tables or figures manually — regenerate from Stata
