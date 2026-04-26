---
paths:
  - "**/*.do"
  - "**/1. do/**"
  - "**/1. dofiles/**"
---

# Stata Code Conventions

Standards for all Stata do-files in this dissertation.
AEA Data Editor compliance is the baseline; top-journal replication package is the target.

---

## 1. Required Do-File Header

Every do-file must start with EXACTLY this block, in this order:

```stata
********************************************************************************
* [filename].do
* [One-line description of what this file does]
* Output: [path/to/output.dta or "none"]
********************************************************************************
version 19
unicode encoding set "utf-8"    // required for Indonesian village names (desa)
clear all
set more off
capture log close
cd "/Users/billytulungen/PhD Project/2. paper 1"   // MUST come before log using
log using "2. log/[filename].log", replace text
```

**Why `cd` before `log using`:** `log using` uses a relative path. If `cd` comes after,
the log file cannot be opened when the do-file is run standalone from a different directory.
This order makes every do-file independently executable.

**Why `clear all` not just `clear`:** `clear all` also drops frames, mata memory, and
stored results. Use `clear all` at the top of each do-file.

---

## 2. Project-Specific Identifiers (NEVER deviate)

| Concept | Variable Name | Type | Notes |
|---------|--------------|------|-------|
| Village fixed effect | `village_code` | long | Numeric BPS code, time-invariant within panel |
| Year dimension | `year_podes` | int | Actual field year: 2002, 2005, 2008, ..., 2024 (PODES 2003 BPS label → stored as 2002) |
| Actual field year | `field_year` | int | = year_podes (identical for all waves; kept for downstream compatibility) |
| Crosswalk key | `id_parent_2003` | str10 | 10-digit string, 2003 BPS boundaries |
| Sample flag | `in_sample` | byte | 1 = KRB Medium/High seismic zone |
| Panel declaration | `xtset village_code year_podes` | — | Always use this pair |

**Common wrong names to avoid:** `village_id`, `year`, `year_fe`, `desa_id`

---

## 3. Regression Specifications (NEVER deviate without explicit confirmation)

### Main Estimator (LPM)
```stata
reghdfe [outcome] [treatment_lagged] [controls_lagged],   ///
    absorb(village_code year_podes)                        ///
    vce(cluster village_code)
```
- Clustering: village level per Abadie et al. (2023) — document any deviation
- Absorb: always village + year FE — never drop one

### Treatment Variable
- **ALWAYS lag by one PODES wave** — use `L_mmi_mean` (pre-constructed) or construct via frames
- NEVER use `mmi_mean` directly in regressions
- Report both continuous (`L_mmi_mean`) and dummy (`L_D_mmi6`) side by side

### Non-Linear Robustness
```stata
xtlogit [outcome] [treatment_lagged] [controls_lagged], fe vce(cluster village_code)
```

### Staggered DiD
```stata
csdid [outcome] [controls_lagged], ivar(village_code) time(year_podes) gvar(g_year) ///
    method(dripw) reps(500) rseed(42)
```
Always report `csdid` alongside TWFE — never TWFE alone for staggered designs.

### Significance Levels (AEA standard)
```stata
* p<0.1 ** p<0.05 *** p<0.01
```

---

## 4. Covariate Rules

- All covariates **lagged by one PODES wave** before entering any regression
- Lag variable naming: `L_[varname]` (e.g., `L_pop`, `L_internet`, `L_mmi_mean`)
- Document with: `// L1: lagged one PODES wave (prev_wave mechanism via frames)`
- NEVER enter contemporaneous controls unless explicitly justified in writing

---

## 5. esttab / Export Format

Standard call for all main regression tables:
```stata
esttab m1 m2 m3 m4 using "5. output/tables/tab_[name].tex", replace ///
    booktabs label                                                     ///
    b(3) se(3) star(* 0.1 ** 0.05 *** 0.01)                          ///
    stats(N r2_a, fmt(%9.0fc %9.3f)                                   ///
          labels("Observations" "Adj. R-squared"))                    ///
    nonotes addnotes(                                                  ///
        "Standard errors clustered at village level in parentheses."  ///
        "All specifications include village and year fixed effects."   ///
        "Treatment (MMI) lagged one PODES wave."                      ///
        "* p$<$0.1, ** p$<$0.05, *** p$<$0.01")
```

For event study / coefficient plots: use `coefplot` with `grstyle` palette.

---

## 6. Missing Value Protocol

| Situation | Code | Example |
|-----------|------|---------|
| Truly unknown | `.` | Survey non-response |
| Not applicable | `.a` | Lag for first wave |
| Refused | `.b` | Sensitive question |
| Structural zero | `0` | No hospital in village |

- NEVER silently drop observations — always document:
  ```stata
  di "Dropping N=" r(N) " obs: [reason]"
  drop if [condition]   // [reason]
  ```

---

## 7. Merge Protocol

After **every** merge:
```stata
count if _merge == 1   // master only — investigate if unexpected
count if _merge == 2   // using only — investigate if unexpected
count if _merge == 3   // matched
assert _merge == 3     // OR: document why non-3 merges are acceptable
drop _merge
```

If >5% unmatched: STOP and investigate before proceeding.
If >20% unmatched: flag to user — do not continue without explicit sign-off.

---

## 8. Frame Usage (Stata 19) — Lag Construction

Use frames for uneven-panel lag construction (PODES waves are unequally spaced):
```stata
frame copy default lag_frame
frame change lag_frame
keep village_code year_podes [varlist]
rename [varlist] L_[varlist]
gen year_podes_next = [next_wave_mapping]   // see prev_wave logic in clean_podes_0024.do
frame change default
frlink m:1 village_code year_podes_next, frame(lag_frame village_code year_podes)
frget L_[varlist], from(lag_frame)
cap frame drop lag_frame
```

Do NOT use `L.varname` with `tsset` for PODES data — waves are unequally spaced (3 years,
then 3, then 2, then ...). The frame method is the only correct approach.

---

## 9. Panel Setup

Always declare panel before any xt* command or lag operation:
```stata
xtset village_code year_podes
```

For event study, verify balance:
```stata
xtdescribe
```

---

## 10. Output Paths

| Output type | Path | Naming |
|-------------|------|--------|
| Regression tables | `5. output/tables/tab_[description].tex` | `tab_main`, `tab_robust`, `tab_mechanism` |
| Figures | `5. output/figures/fig_[description].pdf` | `fig_eventstudy`, `fig_map_mmi` |
| Advisor drafts | `5. output/drafts/draft_[description].docx` | `draft_results_v1` |
| Logs | `2. log/[dofilename].log` | Match do-file name exactly |
| Clean data | `4. cleandata/[name].dta` | Use descriptive names |

NEVER edit LaTeX tables or figures manually — always regenerate from Stata.

---

## 11. AEA Replication Package Standards

Before any output is considered final:
- [ ] All paths relative to project root (no absolute paths in production do-files)
- [ ] `00_master.do` runs end-to-end without manual intervention
- [ ] Raw data never modified — all changes documented in do-files
- [ ] Every `drop` and `keep` has an inline comment explaining why
- [ ] Random seeds set and documented: `set seed 42` before any bootstrap/simulation
- [ ] Package versions logged: `which reghdfe`, `which csdid`, etc.
- [ ] Log files saved for every do-file run

---

## 12. What NOT to Do

- Never mix data cleaning and analysis in the same do-file
- Never overwrite raw data in `00. rawdata/`
- Never hardcode absolute paths in analysis do-files
- Never run `xtlogit` without `fe` for main spec (within estimator required)
- Never use `xtreg, fe` when `reghdfe` is available (reghdfe is strictly better)
- Never report only TWFE for staggered DiD — always pair with `csdid`
- Never use `L.varname` for PODES lags — use frames (uneven spacing)
- Never commit a do-file that hasn't been run and verified via log
