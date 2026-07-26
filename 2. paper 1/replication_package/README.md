# Data and Code for: "Motive Without Mobilization? Earthquakes and Communal Conflict in Indonesia"

Billy Tulungen (Universitas Indonesia)

**Package version:** 2026-07-26 &nbsp;|&nbsp; matches manuscript title page "This version: 26 July 2026". Code (`code/`) re-synced to the live analysis do-files on 2026-07-25; headline numbers below reflect the current paper (post 2026-07-17 data-layer fix).

This README follows the [Social Science Data Editors template](https://social-science-data-editors.github.io/template_README/) and documents how to reproduce the tables, figures, and in-text numbers in the manuscript. The analysis is a staggered difference-in-differences study (Callaway and Sant'Anna 2021 primary; TWFE benchmark) of the effect of strong earthquake shaking on communal conflict in Indonesian villages, 2005--2024.

## Overview

The code in this replication package constructs the analysis panel from PODES village-census microdata, USGS ShakeMap intensity rasters, and seismic-hazard-zone layers, and then produces every table and figure using Stata, R, and Python. The single master file `code/00_master.do` runs the full pipeline (Tier A cleaning → Tier B analysis) in dependency order. Replicators without access to the confidential PODES microdata can inspect all code and reproduce the analysis stage (Tier B) if provided the derived panel under the access conditions below.

**Headline result:** absorbing TWFE `D_treat` on `conflict_any` = −0.0203\*\*\* (SE 0.0034, N = 222,335); CS(2021) overall ATT = −0.0108 (SE 0.0055, N = 217,506).

## Data Availability and Provenance Statements

### Statement of rights

- [x] I certify that the author of the manuscript has legitimate access to and permission to use the data used in this manuscript, under the licensing/access terms of Badan Pusat Statistik (BPS) and the other providers below.
- [ ] I certify that the author of the manuscript has permission to **redistribute/publish** the data. **The PODES microdata and the analysis panel derived from it CANNOT be redistributed** and are therefore **not** included in this package (see "Summary of Availability").

### License

The **code** in this package is licensed under a Modified BSD (3-clause) license (see `LICENSE.txt`). The **data** are governed by the terms of their respective providers (BPS, USGS, PVMBG/ESDM, ACLED) and are not re-licensed here.

### Summary of Availability

- [ ] All data are publicly available.
- [x] **Some data cannot be made publicly available.** The primary input (PODES village census, BPS) is confidential/licensed and cannot be redistributed; the analysis panel (`4. cleandata/podes_mmi_p2005_b2005.dta`) is derived from it and is therefore also withheld. All **code** is provided, along with publicly obtainable inputs where licensing permits.
- [ ] No data can be made publicly available.

### Details on each data source

The primary sources are summarized below. **`DATA_AVAILABILITY.md` is the canonical
classification** and covers all sources (including PGA rasters, IPUMS religious
composition, Bazzi ethnic polarization, the BPS master village-ID file, and the
confidential derived panels).

| # | Source | Provider | In package? | Access |
|---|--------|----------|-------------|--------|
| 1 | **PODES** (Village Potential Statistics), waves 2005--2024 — outcome + covariates | BPS-Statistics Indonesia | **No (confidential)** | Purchase/apply via [silastik.bps.go.id](https://silastik.bps.go.id/); licensed microdata |
| 2 | **USGS ShakeMap** (Modified Mercalli Intensity rasters), per earthquake | U.S. Geological Survey | Inputs re-downloadable | Public; [earthquake.usgs.gov](https://earthquake.usgs.gov/) |
| 3 | **KRB** seismic-hazard zones (raster/vector) — sample restriction | PVMBG / Geological Agency, ESDM | Public layer | Public; PVMBG |
| 4 | **ACLED** (robustness outcome), 2015--2024 | ACLED | **No (licensed)** | Free academic registration; [acleddata.com](https://acleddata.com/) |
| 5 | **SNPK / NVMS** (National Violence Monitoring System), 2005--2014 — external comparison | World Bank / Coordinating Ministry (Indonesia) | Public | Public archive |
| 6 | **Village boundary polygons** (Peta Desa 2011) — GIS spatial base | BPS | **No (with PODES)** | With BPS microdata |
| 7 | **PODES village crosswalk** (2005-parent harmonization) | Cassidy (2025) companion | Public | [traviss-cassidy.com/code.html](https://traviss-cassidy.com/code.html) |

**PODES preservation:** the confidential PODES microdata are preserved by BPS-Statistics Indonesia under its standard archival policy. The author commits to preserving the derived analysis code and to providing reasonable assistance for replication for **at least five years** following publication.

**Data citations** for all seven sources appear in the manuscript reference list and in the "References" section below.

## Dataset list

| Data file (derived) | Source | Provided | Notes |
|---|---|---|---|
| `4. cleandata/podes_mmi_p2005_b2005.dta` | 1,2,3,7 | **No (confidential-derived)** | Canonical analysis panel, `id_parent_2005` (2005 parent boundaries); unit-equivalent to `podes_mmi_native_b2005.dta` |
| `3. temp/firstexp_windowed_*.dta` | 2 | No | Windowed first-exposure keys |
| `4. cleandata/mmi_annual_raster_only.csv` | 2 | Re-derivable | Village-year MMI (mean-then-max) |
| `4. cleandata/krb_flag_*.csv` | 3 | Re-derivable | KRB Medium/High `in_sample` flag |

## Computational requirements

### Software Requirements

- **Stata/MP 19** (primary). SSC/user packages (install before running): `reghdfe`, `ftools`, `estout`, `csdid`, `drdid`, `acreg`, `coefplot`, `wyoung`, `boottest`, `eventstudyinteract`, `did_multiplegt_dyn`, `honestdid`, `grstyle`, `palettes`, `colrspace`.
- **R 4.x** — HonestDiD publication figures (`code/08_honestdid_r_dcdh_nb2005.R`); packages `HonestDiD`, `ggplot2`.
- **Python 3** (GIS environment) — spatial joins, scalable Conley SEs (KD-tree), randomization inference; packages `geopandas`, `rasterio`, `numpy`, `pandas`, `scipy`, `scikit-learn`.

#### Exact package versions used (verified 2026-07-16)

Stata command `which` on the machine that produced the results:

| Package | Version | Package | Version |
| --- | --- | --- | --- |
| `reghdfe` | 6.13.1 (10Jan2026) | `boottest` | 4.5.0 (18Jun2025) |
| `ftools` | 2.50.0 (09Jan2026) | `eventstudyinteract` | 0.1 (24Jan2022) |
| `csdid` | 1.72 | `did_multiplegt_dyn` | (installed) |
| `drdid` | 1.71 | `honestdid` | 1.3.4 (27Feb2025) |
| `acreg` | 1.1.0 (Dec2020) | `estout` | 3.33 (23Mar2026) |
| `coefplot` | 1.8.8 (22Aug2025) | `grstyle` | 1.1.1 (15Sep2020) |
| `wyoung` | 2.0 (03Dec2024) | | |

### Controlled Randomness

- Random-seed is set to **42** throughout. Stata `csdid` uses `rseed(42)` with `reps(500)`; the event-level block bootstrap uses `reps(9999)`; the wild-cluster bootstrap uses Webb weights with 9,999 replications; the permutation/randomization-inference routines use `set seed 42` (2,000 draws). Each do-file sets its own seed, so results are deterministic.

### Memory, Runtime, and Storage Requirements

- **Tier A (raw → panel):** requires licensed PODES microdata, USGS rasters (several GB), the Python GIS environment, and QGIS-class spatial operations. Runtime on the order of hours. **Off by default** (`run_tierA = 0`).
- **Tier B (analysis → tables/figures):** runs from the derived panel. Several `csdid` steps take 5--20 minutes each; a full Tier-B run is on the order of a few hours on a modern laptop (approx. 16 GB RAM).
- Reproduced on: macOS (Apple Silicon), StataNow/MP 19.5 (revision 18 Feb 2026).

## Description of programs/code

- `code/00_master.do` — **master file.** Runs the full pipeline in order; section run-flags allow running subsets. Sections: `[A]` Tier-A cleaning; `[B0]` first-exposure + `id_parent_2005` core check; `[B1]` main; `[B2]` staggered + estimator comparison; `[B2b]` event-level inference; `[B3]` robustness; `[B4]` identification/falsification; `[B5]` mechanisms; `[B6]` figures.
- `code/clean_raw/`, `02–07*`, `12_reanchor2005/`, `gis/*.py` — Tier-A cleaning, crosswalk, spatial joins, and panel construction.
- `code/08_*`, `09_*`, `11_*`, `13–33*` — Tier-B analysis, robustness, mechanisms, and table/figure exports.
- Paper exhibits in `6. paper/tables/*.tex` are **hand-polished** copies (labels, notes, math). Re-running reproduces the **numbers** (to the log / `5. output/tables/`), not the polish.

## Instructions to Replicators

1. Edit **`code/config.do`** (the only file you edit): set `$root` to the project
   root that contains `code/` and the data folders, and, for Tier A only,
   `$GIS_PYTHON` / `$GISENV` and the GIS environment variables noted there.
2. Install the Stata packages: change into the `code/` folder and run
   `do setup.do` (installs the packages under Software Requirements and prints
   each installed version next to the pinned version for comparison). Also
   `pip install -r code/gis/requirements.txt` for the Tier-A Python environment.
3. **Obtain the confidential PODES microdata** from BPS (see Data Availability) and
   the other raw inputs (`DATA_AVAILABILITY.md`); set `run_tierA = 1` in
   `code/00_master.do` to build the panel and all `3. temp/` intermediates. If you
   already have the derived panel and intermediates, leave `run_tierA = 0`; the
   guard clause confirms the required inputs exist.
4. Run the master (launch-directory robust: works from `code/` or the project root):
   ```stata
   do "code/00_master.do"
   ```
5. Finalize the HonestDiD publication figures in R (their input CSVs are produced
   by step [B6.3]): `Rscript "code/08_honestdid_r_dcdh_nb2005.R"`.
6. Numbers are written to `2. log/*.log` and `5. output/tables/`; reconcile into
   `6. paper/tables/*.tex` per `code-check.csv`.

## List of tables and programs

The master file maps each exhibit to its producing program (section tags in brackets).

| Exhibit | Program (section) |
|---|---|
| Table 1 (Descriptive) | `06_analysis_main_windowed_nb2005.do` [B1] |
| Main TWFE | `06_analysis_main_windowed_nb2005.do` [B1] |
| Staggered CS(2021) | `08_analysis_csdid_nb2005.do` → `11_export_staggered_windowed_nb2005.do` [B2] |
| Estimator comparison | `08_analysis_{csdid,sunab,dcdh}`, `08_bacon_absorbing`, `08_doseresponse` [B2/B3] |
| dCdH | `08_dcdh_absorbing`, `08_robustness_dcdh_dinterval` → `11_export_dcdh_table` [B2] |
| Event-level inference | `13_stacked_event`, `20_event_bootstrap`, `22_local_matched`, `23_disjoint_controls` [B2b] |
| Local same-quake | `16_local_stacked` [B2b] |
| Intensity gradient (MMI V/VI/VII) | `12_reanchor2005/M2b_intensity_gradient_p2005` [B3] |
| Robustness (cluster/alt-outcome/summary) | `08_robust_extra_absorbing` [B3] |
| PGA-derived MMI | `33_pga_windowed_robust` [B3] |
| ACLED | `08_acled_mobviolence` [B3] |
| LOCO/LOEO | `08_loco_loeo`, `diag_g6_nocontrols` [B3] |
| SNPK | `08_snpk_analysis` [B3] |
| Oster / Conley / RI / SUTVA | `08_oster_absorbing`, `08_conley_fwl_export`+`gis/08_conley_kdtree.py`, `08_permutation_export`+`gis/08_permutation.py`, `08_sutva_estimate`, `14_spatial_randomization` [B4] |
| Displacement rings | `09_displacement_rings` [B4] |
| Timing / Region check | `28_timing_clean`, `30_region_trends_clean` [B4] |
| Balance + wild bootstrap | `08_balance_boottest` [B4] |
| Mechanisms (crime split, het, composition) | `09_mech_*`, `11_export_mechanism_windowed`, `15_common_sample_mechanism`, `25_composition_shocklevel` [B5] |
| Figures (event study, estimator, Bacon, HonestDiD) | `10_eventstudy_estcomp_figs`, `08_bacon_absorbing`, `08_honestdid_sa` (+ R) [B6] |

## References

- Callaway, Brantly, and Pedro H. C. Sant'Anna. 2021. "Difference-in-Differences with Multiple Time Periods." *Journal of Econometrics* 225 (2): 200--230.
- Cassidy, Traviss. 2025. "Revenue Persistence and Public Service Delivery." *Economic Journal* 135 (670): 2017--2053. [Companion PODES crosswalk: traviss-cassidy.com/code.html]
- Badan Pusat Statistik (BPS). 2005--2024. "Pendataan Potensi Desa (PODES)." Jakarta: BPS-Statistics Indonesia. (Confidential microdata; accessed via silastik.bps.go.id.)
- U.S. Geological Survey. "ShakeMap Atlas / event ShakeMaps." USGS Earthquake Hazards Program. https://earthquake.usgs.gov/ (accessed [DATE]).
- Pusat Vulkanologi dan Mitigasi Bencana Geologi (PVMBG). "Kawasan Rawan Bencana Gempa Bumi (KRB)." ESDM, Indonesia.
- Armed Conflict Location & Event Data Project (ACLED). "ACLED Indonesia, 2015--2024." https://acleddata.com/ (accessed [DATE]).
- World Bank / Government of Indonesia. "National Violence Monitoring System (SNPK/NVMS), 2005--2014."

---
*README prepared for AEA/openICPSR deposit. Update `[DATE]` access dates and add the deposit DOI before submission. Verify no confidential PODES microdata or BPS village-ID files are included in the deposit; run `PII_stata_scan.do` on the deposited data first.*
