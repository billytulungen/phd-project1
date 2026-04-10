# R Rules for Econometric Analysis

## 1. Econometric Standards

### Main Estimating Equation
$$y_{v,t} = \beta \, MMI_{v,t-1} + \gamma' X_{v,t-1} + \mu_v + \lambda_t + \varepsilon_{v,t}$$

- $y_{v,t}$: binary conflict indicator, village $v$ year $t$
- $MMI_{v,t-1}$: lagged MMI (continuous or dummy ≥ VI) — **always lag by one period**
- $X_{v,t-1}$: lagged village covariates (infrastructure, markets, state capacity)
- $\mu_v$: village fixed effects; $\lambda_t$: year/wave fixed effects

### Default Estimators (NEVER deviate without explicit instruction)
- **Main:** `fixest::feols()` (LPM) with fixed effects for `village_id + year`
- **Complementary:** `fixest::feglm(..., family = binomial("logit"))` for logistic FE robustness
- **Stata equivalent:** `reghdfe` (LPM) and `xtlogit` / `clogit`
- **Standard Errors:** Cluster at **village level** as baseline (per Abadie et al. 2023)
  - Robustness: cluster at kabupaten; Conley spatial HAC SEs (`conley` package or custom)
  - Use `fixest::vcov_cluster()` for clustering; `fixest::vcov_conley()` (or `conley` package) for spatial HAC
- **Significance:** * p<0.1, ** p<0.05, *** p<0.01

### Staggered DiD Requirements
- Treatment timing varies → ALWAYS flag Callaway-Sant'Anna / Sun-Abraham problem
- Default: `did::did_imputation()` or `fixest::feols()` with Sun-Abraham (`i()`) or `did` package for staggered‑robust estimates
- Report TWFE (`fixest::feols`) and staggered‑robust estimates side by side
- Cite: Callaway & Sant'Anna (2021), Sun & Abraham (2021), Roth et al. (2023)

### Mandatory Robustness Checks (run automatically for every main spec)
1. **Pre-trend test:** Event study plot ± 3 periods (no pre-trend = identification valid)  
   – Use `fixest::feols` with `i(relative_time)` and `coefplot` or `ggplot2`
2. **Oster (2019) coefficient stability:** Report implied δ — if δ >> 1, robust to selection  
   – Use `oster::oster()` or custom function
3. **Kinky Least Squares (KLS):** Kripfganz & Kiviet (2021) — bounds on endogeneity  
   – Use `kls` package (if available) or custom implementation; fall back to sensitivity analysis if not feasible
4. **Alternative MMI thresholds:** MMI ≥ V and MMI ≥ VII (alongside baseline ≥ VI)  
   – Re‑estimate with binary treatment redefined
5. **PGA conversion:** Re‑estimate using Peak Ground Acceleration converted to MMI (Wald et al. 1999) as alternative treatment measure  
   – Use continuous PGA or derived MMI from PGA
6. **SUTVA / Spillover placebo:** Re‑estimate on volcanic hazard zone sample (KRB Map)  
   – Subset data to villages inside hazard zones
7. **Alternative outcome:** Replace PODES with ACLED conflict indicator (2018–2024 only)  
   – Merge ACLED data and re‑run main specification
8. **Conley SEs:** Spatial HAC standard errors to account for geographic correlation  
   – Use `conley` package or `fixest::vcov_conley()` with distance cutoff
9. **Alternative clustering:** Kabupaten‑level and province‑level clustering  
   – Use `fixest::vcov_cluster()` with appropriate cluster variable

### Spatial Econometrics
- Always apply Conley (1999) SEs given geographic nature of treatment
- Flag potential spatial spillovers from earthquake shocks to neighboring villages
- Packages: `conley`, `spdep`, `spatialreg` (for spatial lags if needed)

---

## 2. Research Stack

**Primary tool: R 4.3+ with RStudio.** All econometric analysis, data cleaning, table production,
and figure export are done in R first. Other tools are supplementary.

| Tool | Role | Default Packages / Functions |
|------|------|-----------------------------|
| **R** | PRIMARY: econometrics, cleaning, tables, figures | `fixest`, `data.table`, `dplyr`, `tidyr`, `ggplot2`, `modelsummary`, `kableExtra`, `sf`, `spdep` |
| **QGIS** | GIS: spatial join, zonal statistics, maps | See `GIS_PIPELINE.md` |
| **LaTeX** | Paper writing, final tables, equations | `amsmath`, `booktabs`, `siunitx`, `geometry`, `natbib` |
| **Word (.docx)** | Draft writing, advisor comments, chapter structure | Styles: Heading 1/2/3, Normal, Caption |
| **Stata** | Supplementary: legacy data checks, CSDiD if needed | Only if R implementation fails; then use `csdid` but document |
| **Python** | Supplementary: fuzzy matching, ACLED geo-prep | `pandas`, `fuzzywuzzy`, `geopandas` |

### R — Package Policy
**Essential packages** (always available, never ask to install):
- `fixest`, `data.table`, `dplyr`, `tidyr`, `ggplot2`, `modelsummary`, `kableExtra`, `sf`, `spdep`, `conley`, `did`, `oster`

All other CRAN packages: **ask before installing** (document in `renv.lock`)

### R Project Structure
- Use `renv` to manage package versions and ensure reproducibility.
- Set up project with standard folders: `R/`, `data/raw/`, `data/processed/`, `output/`, `figures/`, `tables/`, `logs/`, `scripts/`.

---

## 3. R Script Rules

### General Rules
- One script = one clear purpose. Never mix cleaning with analysis.
- Comment every logical block — explain the **why**, not just the what.
- Standard header for every script:
  ```r
  # ============================================================================
  # Script: 01_clean_podes_2003.R
  # Purpose: Clean PODES 2003 data, harmonise village codes
  # Author: [Your Name]
  # Date: [YYYY-MM-DD]
  # R version: 4.3.0
  # renv: uses project local library
  # ============================================================================
  
  # Load libraries -------------------------------------------------------------
  library(data.table)
  library(dplyr)
  library(tidyr)
  # ... other packages
  
  # Set options ----------------------------------------------------------------
  options(scipen = 999)   # avoid scientific notation
  options(stringsAsFactors = FALSE)