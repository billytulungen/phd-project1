
# STATA RULES
## 1. Econometric Standards

### Main Estimating Equation
$$y_{v,t} = \beta \, MMI_{v,t-1} + \gamma' X_{v,t-1} + \mu_v + \lambda_t + \varepsilon_{v,t}$$

- $y_{v,t}$: binary conflict indicator, village $v$ year $t$
- $MMI_{v,t-1}$: lagged MMI (continuous or dummy ≥ VI) — **always lag by one period**
- $X_{v,t-1}$: lagged village covariates (infrastructure, markets, state capacity)
- $\mu_v$: village fixed effects; $\lambda_t$: year/wave fixed effects

### Default Estimators (NEVER deviate without explicit instruction)
- **Main:** `reghdfe` (LPM) with absorb(village_id year)
- **Complementary:** `xtlogit` or `clogit` (logistic FE) for non-linear robustness
- **R equivalent:** `fixest::feols()` (LPM), `fixest::feglm(..., family=binomial)` (logit)
- **Standard Errors:** Cluster at **village level** as baseline (per Abadie et al. 2023)
  - Robustness: cluster at kabupaten; Conley spatial HAC SEs
- **Significance:** * p<0.1, ** p<0.05, *** p<0.01

### Staggered DiD Requirements
- Treatment timing varies → ALWAYS flag Callaway-Sant'Anna / Sun-Abraham problem
- Default: `csdid` (Stata) or `did` package (R) for staggered-robust estimates
- Report TWFE and staggered-robust estimates side by side
- Cite: Callaway & Sant'Anna (2021), Sun & Abraham (2021), Roth et al. (2023)

### Mandatory Robustness Checks (run automatically for every main spec)
1. **Pre-trend test:** Event study plot ± 3 periods (no pre-trend = identification valid)
2. **Oster (2019) coefficient stability:** Report implied δ — if δ >> 1, robust to selection
3. **Kinky Least Squares (KLS):** Kripfganz & Kiviet (2021) — bounds on endogeneity
4. **Alternative MMI thresholds:** MMI ≥ V and MMI ≥ VII (alongside baseline ≥ VI)
5. **PGA conversion:** Re-estimate using Peak Ground Acceleration converted to MMI
   (Wald et al. 1999) as alternative treatment measure
6. **SUTVA / Spillover placebo:** Re-estimate on volcanic hazard zone sample (KRB Map)
7. **Alternative outcome:** Replace PODES with ACLED conflict indicator (2018–2024 only)
8. **Conley SEs:** Spatial HAC standard errors to account for geographic correlation
9. **Alternative clustering:** Kabupaten-level and province-level clustering

### Spatial Econometrics
- Always apply Conley (1999) SEs given geographic nature of treatment
- Flag potential spatial spillovers from earthquake shocks to neighboring villages
- Packages: `acreg` (Stata, Conley SEs); `spdep`, `spatialreg` (R)

---

## 2. Research Stack

**Primary tool: Stata 19.** All econometric analysis, data cleaning, table production,
and figure export are done in Stata first. Other tools are supplementary.

| Tool | Role | Default Commands / Packages |
|------|------|-----------------------------|
| **Stata 19** | PRIMARY: econometrics, cleaning, tables, figures | `reghdfe`, `xtlogit`, `csdid`, `estout`, `acreg`, `coefplot`, `grstyle` |
| **QGIS** | GIS: spatial join, zonal statistics, maps | See `GIS_PIPELINE.md` |
| **LaTeX** | Paper writing, final tables, equations | `amsmath`, `booktabs`, `siunitx`, `geometry`, `natbib` |
| **Word (.docx)** | Draft writing, advisor comments, chapter structure | Styles: Heading 1/2/3, Normal, Caption |
| **R** | Supplementary: staggered DiD plots, Conley SEs if needed | `fixest`, `ggplot2`, `did`, `spdep` |
| **Python** | Supplementary: fuzzy matching, ACLED geo-prep | `pandas`, `fuzzywuzzy`, `geopandas` |

### Stata 19 — Package Policy
Pre-installed (assume always available, never ask to install):
`reghdfe`, `ftools`, `estout`, `esttab`, `csdid`, `acreg`, `coefplot`,
`xtlogit`, `grstyle`, `palettes`, `colrspace`

All other SSC packages: **ask before installing**

### Stata 19 — New Features to Use
- `frames`: use for managing multiple datasets in memory (replaces temp file juggling)
- `putdocx`: export tables and figures directly to Word (.docx) from Stata
- `putpdf`: export tables and figures directly to PDF from Stata
- `collect` / `etable`: modern table framework (supplement/replace `estout` where cleaner)
- Always use `unicode encoding utf-8` at top of do-files (penting untuk nama desa Indonesia)

---

## 3. Stata 19 Do-File Rules

### General Rules
- One do-file = one clear purpose. Never mix cleaning with analysis.
- Comment every logical block — explain the **why**, not just the what.
- Standard header for every do-file:
  ```stata
  version 19
  unicode encoding utf-8          // penting untuk nama desa Indonesia
  set more off
  capture log close
  log using "2. log/[filename].log", replace text
  ```
- Preserve raw data always — cleaning in separate do-files, never overwrite raw.
- All covariates must be lagged by one period before entering any regression.
- Use `frames` for managing multiple datasets simultaneously (Stata 19 feature).

### PODES Rules (CRITICAL — apply every time)
- Build variable crosswalk per wave BEFORE any merge (variable names change across years)
- Harmonize village codes for pemekaran daerah via BPS Master File Desa concordance
- Document ALL drops with inline comment explaining why
- Missing values: label explicitly (`.` vs `.a`, `.b`, `.c`) — never silently drop

### Do-File Naming Convention
```
00_master.do              ← runs all do-files in sequence; only file to edit for full run
01_clean_podes_[year].do  ← one file per PODES wave (2003, 2005, 2008, 2011, 2014, 2018, 2021, 2024)
02_harmonize_podes.do     ← variable crosswalk + panel construction (long format 2003–2024)
03_clean_acled.do         ← clean ACLED, aggregate to village–year (robustness outcome only)
04_mmi_merge.do           ← merge QGIS output (MMI CSV) into PODES panel
05_susenas_merge.do       ← merge Susenas (mechanism variables: income, employment)
06_analysis_main.do       ← main TWFE regressions: reghdfe (LPM) + xtlogit; export tables
07_analysis_staggered.do  ← csdid staggered DiD estimates; event study plots
08_robustness.do          ← Oster, KLS, alt MMI thresholds, ACLED outcome, alt clustering
09_mechanisms.do          ← mechanism tests (employment, income channels via Susenas/PODES)
10_figures.do             ← all figures: event study, maps, descriptive; export to output/
11_export_tables.do       ← export all final tables to LaTeX (.tex) and Word (.docx)
```
