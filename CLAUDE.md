# PANDUAN UTAMA: DISERTASI & ANALISIS DATA

Standar ini berlaku untuk semua paper dalam disertasi.
Untuk konteks spesifik per paper, lihat CLAUDE.md di folder masing-masing paper.

---

## 1. Econometric Standards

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
4. **Alternative thresholds:** vary treatment cutoff (± 1 unit from baseline)
5. **Alternative outcome:** robustness check with secondary outcome measure
6. **Conley SEs:** Spatial HAC standard errors to account for geographic correlation
7. **Alternative clustering:** kabupaten-level and province-level clustering

### Spatial Econometrics
- Always apply Conley (1999) SEs given geographic nature of treatment
- Flag potential spatial spillovers
- Packages: `acreg` (Stata, Conley SEs); `spdep`, `spatialreg` (R)

---

## 2. Research Stack

**Primary tool: Stata 19.** All econometric analysis, data cleaning, table production,
and figure export are done in Stata first. Other tools are supplementary.

| Tool | Role | Default Commands / Packages |
|------|------|-----------------------------|
| **Stata 19** | PRIMARY: econometrics, cleaning, tables, figures | `reghdfe`, `xtlogit`, `csdid`, `estout`, `acreg`, `coefplot`, `grstyle` |
| **QGIS** | GIS: spatial join, zonal statistics, maps | per-paper PIPELINE.md |
| **LaTeX** | Paper writing, final tables, equations | `amsmath`, `booktabs`, `siunitx`, `geometry`, `natbib` |
| **Word (.docx)** | Draft writing, advisor comments | Styles: Heading 1/2/3, Normal, Caption |
| **R** | Supplementary: staggered DiD plots, Conley SEs if needed | `fixest`, `ggplot2`, `did`, `spdep` |
| **Python** | Supplementary: fuzzy matching, GIS prep | `pandas`, `fuzzywuzzy`, `geopandas` |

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
- Always use `unicode encoding set "utf-8"` at top of do-files (penting untuk nama desa Indonesia)

---

## 3. Stata 19 Do-File Rules

### General Rules
- One do-file = one clear purpose. Never mix cleaning with analysis.
- Comment every logical block — explain the **why**, not just the what.
- Standard header for every do-file:
  ```stata
  version 19
  unicode encoding set "utf-8"    // penting untuk nama desa Indonesia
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
01_clean_podes_[year].do  ← one file per PODES wave
02_harmonize_podes.do     ← variable crosswalk + panel construction
03_clean_acled.do         ← clean ACLED, aggregate to village–year
04_mmi_merge.do           ← merge GIS output (MMI CSV) into PODES panel
05_susenas_merge.do       ← merge Susenas (mechanism variables)
06_analysis_main.do       ← main TWFE regressions; export tables
07_analysis_staggered.do  ← csdid staggered DiD estimates; event study plots
08_robustness.do          ← robustness checks
09_mechanisms.do          ← mechanism tests
10_figures.do             ← all figures; export to output/
11_export_tables.do       ← export all final tables to LaTeX (.tex) and Word (.docx)
```

---

## 4. Output Integration: Stata → LaTeX → Word

### Workflow
```
Stata 19
  ├── Regresi → esttab / collect   ──→ 5. output/tables/tab_main.tex
  ├── Figures → graph export       ──→ 5. output/figures/fig_event_study.pdf
  └── Draft → putdocx              ──→ 5. output/drafts/draft_tables.docx
                                               │
                              copy ke LaTeX paper folder
                                               │
    6. paper/  (LaTeX)
      ├── tables/tab_main.tex      ← dari 5. output/tables/
      ├── figures/fig_*.pdf        ← dari 5. output/figures/
      └── main.tex  \input + \includegraphics
                                               │
                              compile → PDF final paper
```

### Stata → LaTeX (estout)
```stata
esttab m1 m2 m3 using "5. output/tables/tab_main.tex", replace ///
    booktabs label                        ///
    b(3) se(3) star(* 0.1 ** 0.05 *** 0.01)  ///
    stats(N r2 r2_a, fmt(%9.0fc %9.3f %9.3f) ///
          labels("Observations" "R-squared" "Adj. R-squared")) ///
    nonotes addnotes("Standard errors clustered at village level." ///
                     "All specifications include village and year FE." ///
                     "* p<0.1, ** p<0.05, *** p<0.01")
```

### Stata → Word (putdocx)
```stata
putdocx begin
putdocx paragraph, style(Heading1)
putdocx text ("Table 1: ...")
putdocx table tbl = etable
putdocx save "5. output/drafts/draft_tables.docx", replace
```

### LaTeX Paper Structure
```
6. paper/
├── main.tex                        ← master file (\input semua bagian)
├── preamble.tex                    ← packages: amsmath, booktabs, siunitx, natbib, geometry
├── sections/
│   ├── 01_intro.tex
│   ├── 02_literature.tex
│   ├── 03_theory.tex
│   ├── 04_data.tex
│   ├── 05_empirics.tex
│   ├── 06_results.tex
│   ├── 07_mechanisms.tex
│   └── 08_conclusion.tex
├── tables/                         ← SUMBER: 5. output/tables/ (jangan edit manual)
├── figures/                        ← SUMBER: 5. output/figures/ (jangan edit manual)
└── references.bib
```

### Rules: LaTeX ↔ Word
- **Tables:** Generate dari Stata via `esttab` → `.tex`. Jangan pernah ketik tabel manual.
- **Figures:** `graph export fig.pdf, replace` → `\includegraphics[width=\linewidth]{figures/fig.pdf}`
- **Equations:** LaTeX only.
- **Version control:** LaTeX = versi final. Word = draft advisor only. Jangan sinkronisasi manual.

---

## 5. Academic Output Rules

- **Language:** Formal academic English for all outputs. Indonesian acceptable for in-session planning only.
- **Math:** ALWAYS LaTeX.
- **Literature review structure:** (1) Research question, (2) Identification strategy, (3) Key finding, (4) Relevance/limitation for this paper
- **Results discussion:** Always cover: (i) magnitude + economic significance, (ii) identification validity, (iii) alternative explanations ruled out
- **Avoid:** "proves", "shows that", dramatic causal language.
  **Prefer:** "consistent with", "suggests", "provides evidence that", "is associated with"

---

## 6. Analytical Mindset (Top PhD Standard)

When reviewing code, literature, or results, always ask:
1. **What is the identifying variation?** Is it credible and quasi-random?
2. **What is the estimand?** Be precise about ITT vs. ATT, local vs. average effects
3. **Is parallel trends satisfied?** Check pre-period event study
4. **What are the threats to identification?** Spillovers (SUTVA), omitted time-varying confounders, measurement error
5. **What is the economic mechanism?** Name the channel explicitly
6. **What would a skeptical referee say?** Anticipate and address: reverse causality, selection on observables, measurement error, SUTVA violation
