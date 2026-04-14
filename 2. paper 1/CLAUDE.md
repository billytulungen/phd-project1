# Paper 1: "Crack Beneath and Between: Earthquakes and Communal Conflict in Indonesia's Seismic Zone"

Konteks spesifik Paper 1. Standar umum (econometrics, do-file rules, stack, output) ada di root CLAUDE.md.

---

## Lokasi Folder

| Folder | Path |
|--------|------|
| Root | `/Users/billytulungen/PhD Project/2. paper 1` |
| Literature | `0. literature/` |
| Raw Data | `00. rawdata/` |
| Do Files | `1. dofiles/` |
| Log Files | `2. log/` |
| Temporary | `3. temp/` |
| Clean Data | `4. cleandata/` |
| Stata Output | `5. output/` → `tables/`, `figures/`, `drafts/` |
| LaTeX Paper | `6. paper/` → `main.tex`, `sections/`, `tables/`, `figures/`, `references.bib` |
| Map Desa BPS | `00. rawdata/Map Indonesia (village)/Admin_Desa_Indonesia_BPS_2011` |
| Earthquake Exposure | `/Users/billytulungen/PhD Project/0. dataset/gis/gempa bumi/gempa bumi exposure` |
| KRB Raster | `/Users/billytulungen/PhD Project/0. dataset/gis/gempa bumi/kawasan rawan gempa/raster` |
| KRB Vector | `/Users/billytulungen/PhD Project/0. dataset/gis/gempa bumi/kawasan rawan gempa/vector` |

---

## 1. Research Design

### Identification Strategy
- **Design:** Two-Way Fixed Effects (TWFE), Linear Probability Model (LPM) as primary
- **Complementary model:** Logistic fixed-effects (non-linear robustness)
- **Unit of Analysis:** Village–year (desa × tahun); robustness at kecamatan/kabupaten
- **Time Dimension:**
  - PODES (conflict primary + covariates): 2003, 2005, 2008, 2011, 2014, 2018, 2021, 2024
  - Susenas (mechanisms): match to PODES waves where available
  - ACLED (conflict robustness): 2015–2024, annual
- **Estimand:** Intent-to-Treat (ITT) effect of strong shaking on conflict probability

### Main Estimating Equation
$$y_{v,t} = \beta \, MMI_{v,t-1} + \gamma' X_{v,t-1} + \mu_v + \lambda_t + \varepsilon_{v,t}$$

- $y_{v,t}$: binary conflict indicator, village $v$ year $t$
- $MMI_{v,t-1}$: lagged MMI (continuous or dummy ≥ VI) — **always lag by one period**
- $X_{v,t-1}$: lagged village covariates (infrastructure, markets, state capacity)
- $\mu_v$: village fixed effects; $\lambda_t$: year/wave fixed effects

### Treatment Variable: MMI
- **Source:** USGS ShakeMap raster (`mmi_mean.flt`) — via `download_shakemap.py`
- **Aggregation (ALWAYS follow this order):**
  1. Within each earthquake event: compute **MEAN** MMI across pixels intersecting village
  2. Within each year: take **MAXIMUM** across all events → village-year MMI
- **Continuous treatment:** village-year MMI (mean-then-max)
- **Dummy treatment:** `D_mmi6 = 1` if MMI ≥ VI ("Strong"), 0 otherwise
- **Always report both** side by side in main tables
- **Sample restriction:** villages in KRB Medium/High seismic hazard zones (`in_sample == 1`)
- **Treatment must be lagged:** use `L1_mmi_mean`, `L2_mmi_mean`, `L3_mmi_mean` — never `mmi_mean` directly

### Outcome Variables
- **Primary:** PODES — binary "any intergroup conflict or mass brawl" in past 12 months
  - Variable names differ per wave — always crosswalk before merge
  - Self-reported at village level by kepala desa
- **Robustness:** ACLED — binary indicator (any communal event in village × year)
  - Available: 2015–2024 (covers PODES waves 2018, 2021, 2024 only)
  - Always cross-validate PODES and ACLED; discuss discrepancies explicitly

### Economic Mechanisms (Susenas + PODES)
Primary channel: **Economic Opportunity-Cost** (Becker 1968; Dube & Vargas 2013)
1. Asset destruction → reduced household income → lower opportunity cost of violence
2. Labor market disruption → unemployment → increased conflict participation
3. Reconstruction activity → employment recovery → mitigates conflict risk
- Channels NOT tested (data limitation, acknowledge in paper):
  - Institutional disruption (De Juan et al., 2020)
  - Distributional grievances (Ray & Esteban, 2017)

### Key Identification Assumptions
1. **Parallel Trends:** test with pre-period event study (no pre-trend required)
2. **Physical Exogeneity:** MMI determined by tectonic parameters — uncorrelated with social factors
3. **No Anticipation:** villages do not adjust behavior before earthquake
4. **SUTVA:** validate with volcanic hazard zone placebo (KRB Map)

### Mandatory Robustness Checks (Paper 1 specific)
1. Pre-trend test: event study ± 3 periods
2. Oster (2019) coefficient stability: report implied δ
3. Kinky Least Squares (KLS): Kripfganz & Kiviet (2021)
4. Alternative MMI thresholds: MMI ≥ V and MMI ≥ VII
5. PGA conversion: re-estimate using PGA converted to MMI (Wald et al. 1999)
6. SUTVA placebo: re-estimate on volcanic hazard zone sample
7. Alternative outcome: replace PODES with ACLED (2018–2024 only)
8. Conley SEs: spatial HAC
9. Alternative clustering: kabupaten and province level

---

## 2. Data Sources

| Dataset | Provider | Coverage | Role |
|---------|----------|----------|------|
| PODES | BPS | 2003, 2005, 2008, 2011, 2014, 2018, 2021, 2024 | **Primary** conflict outcome + covariates |
| Susenas | BPS | Annual | Mechanism: income, employment |
| ACLED | ACLED Project | 2015–2024, event-level | **Robustness** conflict outcome |
| USGS ShakeMap (MMI) | USGS | Per-earthquake, raster | Treatment variable |
| KRB Map | PVMBG/ESDM | 2010 | Sample restriction |
| Peta Desa | BPS | 2011 (base), harmonized | Village spatial boundary |

### PODES Wave & Field Month (CRITICAL)

| Wave Label | Bulan Pencacahan | Tahun Field |
|------------|-----------------|-------------|
| PODES 2000 | Sep–Okt | **1999** |
| PODES 2003 | Agustus | **2002** |
| PODES 2005 | Apr–Mei | **2005** |
| PODES 2008 | Mei | **2008** |
| PODES 2011 | Mei | **2011** |
| PODES 2014 | Mei | **2014** |
| PODES 2018 | Mei | **2018** |
| PODES 2021 | Mei | **2021** |
| PODES 2024 | Mei | **2024** |

- PODES 2003 adalah survei **2002** — label BPS adalah tahun rilis, bukan tahun pencacahan
- PODES 2000 dicacah tahun **1999** — sesuaikan window MMI jika dipakai sebagai baseline
- MMI treatment di-assign berdasarkan **tanggal pencacahan aktual**, bukan label wave

### PODES-Specific Warnings (CRITICAL)
- Variable definitions and names **change across waves** — build crosswalk before any merge
- Village codes change due to **pemekaran daerah** — never assume 1-to-1 ID match
- Apply **fuzzy string matching** on village + subdistrict names, then manual verify
- Use BPS **Master File Desa** as ground truth for harmonization
- Missing values: document explicitly (`.` vs `.a`, `.b`) — do NOT silently drop
- 2011 peta desa is the spatial base; aggregate to earlier waves using concordance table

### ACLED-Specific Notes (Robustness Only)
- Filter to Indonesia only, event types: "Riots", "Violence against civilians", "Battles" where actor involves civilian groups
- Geo-match to village using BPS boundary shapefile (spatial join in QGIS/Python)
- Used only for PODES waves 2018, 2021, 2024 where temporal overlap exists

---

## 3. Analytical Mindset (Paper 1 Specific)

1. **Identifying variation:** Quasi-random within-village MMI variation from earthquake location/magnitude
2. **Estimand:** ITT effect of strong shaking (MMI ≥ VI) on conflict probability
3. **Parallel trends:** Check pre-period event study — no pre-trend required
4. **Threats:** Spatial spillovers (SUTVA), omitted time-varying confounders, measurement error in MMI (attenuates toward zero)
5. **Mechanism:** Employment/income loss → lower opportunity cost of peace
6. **Skeptical AER referee:**
   - SUTVA violation → address with volcanic hazard placebo
   - Reverse causality → address with lag
   - Selection on observables → address with Oster (2019)
   - Measurement error → address with PGA alternative

---

## 4. Key References (Paper 1)

Becker (1968), Dube & Vargas (2013), Ray & Esteban (2017), Gignoux & Menéndez (2016),
Kirchberger (2017), Oster (2019), Kripfganz & Kiviet (2021), Callaway & Sant'Anna (2021),
Abadie et al. (2023), Wald et al. (1999), De Juan et al. (2020)

---

## 5. Skills & Commands (Paper 1)

| Command | Kapan dipakai |
|---------|---------------|
| `/run-analysis "2. paper 1"` | Jalankan do-files 00→11 berurutan, cek log |
| `/make-tables "2. paper 1"` | Pipeline esttab → LaTeX → Word |
| `/check-id "2. paper 1"` | Audit pre-trend, Oster δ, robustness checklist |
| `/commit` | Stage + commit + push |
| `/review-paper` | 6-agent referee report (gunakan sebelum submission) |
| `/review-paper-light` | Fast 2-agent check — identification + contribution |
| `/review-paper-code` | Reproducibility audit: cek kode vs klaim paper |
| `/econ-write` | Economics writing assistant (Cochrane, McCloskey, Shapiro style) |
| `/paper-editor` | 7-audit editorial protocol (gunakan sebelum kirim ke journal) |

**GIS pipeline:** Lihat `1. dofiles/gis/GIS_MMI_KRB_PIPELINE.md` untuk detail langkah-langkah.
Aturan GIS: lihat `.claude/rules/gis-pipeline.md` (path-scoped untuk file Python).

---

## 6. Current Status

| Component | Status | Notes |
|-----------|--------|-------|
| PODES cleaning | In progress | `clean_podes_0024.do` |
| MMI spatial join | Done | `mmi_annual_raster_only.csv` |
| KRB spatial join | Done | `krb_flag_b{year}.csv` |
| Panel construction | In progress | `podes_panel_harmonized.dta` |
| Main regressions | Not started | Waiting on full panel |
| Staggered DiD | Not started | After main regressions |
| Robustness checks | Not started | After staggered DiD |
| Paper draft | Not started | |

*Update this table as you progress.*
