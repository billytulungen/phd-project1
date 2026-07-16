# Replication Guide — Paper 1

**"Motive Without Mobilization: Earthquakes, Economic Stress, and Communal Conflict in Indonesia"**

This document describes how to reproduce every number, table, and figure in
`6. paper/main.tex` from data. The pipeline has two tiers:

- **Tier A (raw → clean panel):** GIS spatial joins (USGS ShakeMap, KRB seismic
  zones), PODES cleaning/harmonization, and village crosswalk construction.
  Requires licensed BPS microdata, large USGS rasters, and a Python GIS
  environment. **Documented here but not re-run on demand** (data are heavy and
  partly confidential). Produces the analysis panel.
- **Tier B (analysis → tables/figures):** everything from the clean panel
  onward. **Fully reproducible now** via a single master do-file.

Primary spec: absorbing, survey-window-aligned first exposure, LPM (`reghdfe`),
`absorb(village_code wave_num) vce(cluster village_code)`.
Headline: `D_treat` on `conflict_any` = **−0.0194*** (SE 0.0033), N = 225,325**.
CS(2021) overall ATT = **−0.0117** (SE 0.0055), N = 220,575** (1.2 pp, ≈ one
quarter of the 4.8% pre-treatment rate among ever-treated villages).

**Canonical analysis panel:** `4. cleandata/podes_mmi_p2005_b2005.dta`, harmonized
to constant 2005 parent boundaries (`id_parent_2005`), built by the
`1. dofiles/12_reanchor2005/` pipeline. It is unit-equivalent to the legacy
`podes_mmi_native_b2005.dta` (identical 61,828 villages / `village_code` universe,
`in_sample` = 296,093) and reproduces every core number to the digit (verified
2026-07-16 via `12e_battery_p2005` / `12f_csdid_p2005`: CS −0.0117, TWFE −0.0194,
drop-G6 −0.0202, `warga` −0.0085). Estimation uses PODES waves 2005--2024 only;
no earlier wave enters the analysis.

---

## Quick start (Tier B)

```stata
* 1. edit code/config.do ($root, and $GIS_PYTHON/$GISENV for Tier A)
* 2. cd into the code/ folder, then:
do "setup.do"          // install + verify pinned Stata packages
do "00_master.do"      // launch-dir robust; leave run_tierA = 0 for Tier B
```

- Input: `4. cleandata/podes_mmi_native_b2005.dta` (+ `3. temp/*windowed*`,
  `3. temp/firstexp_*` — all Tier-A outputs, already present).
- Output: `5. output/tables/tab_*.tex`, `5. output/figures/fig_*.pdf`,
  `2. log/*.log`.
- Runtime: a few hours. Several steps use `csdid` (Callaway–Sant'Anna) and take
  5–20 min each. Set the `run_*` flags at the top of the master to run subsets.
- HonestDiD publication figures are finalized in R:
  `Rscript "1. dofiles/08_honestdid_r_dcdh_nb2005.R"`.

### Software

Stata 19 with: `reghdfe`, `ftools`, `estout`/`esttab`, `csdid`, `drdid`,
`eventstudyinteract`, `did_multiplegt`/`did_multiplegt_dyn`, `boottest`,
`acreg` (Conley), `honestdid`, `coefplot`, `grstyle`, `palettes`, `colrspace`.
R (for HonestDiD figures): `HonestDiD`, `did`, `ggplot2`.
Python (Tier A only): `geopandas`, `rasterio`, `rasterstats`, `shapely`,
`pandas` in the `gis-env` virtualenv.

---

## IMPORTANT: paper tables are hand-polished

The 14 `\input` tables in `6. paper/tables/` are **not** byte-identical to the
`5. output/tables/` files the do-files emit. After generation the author
hand-edits labels, math notation (`\\(`→`\(`), outcome header rows, and table
notes; and **seven tables are hand-assembled from log scalars** (their do-files
only `di`/log the numbers). Each polished `.tex` begins with a `%` provenance
comment naming its source log.

Therefore replication verifies **numbers**, and the master does **not** overwrite
`6. paper/tables/`. To update a paper table after a re-run: copy the new
`5. output/tables/*.tex` values into the polished paper table, preserving labels
and notes; or transcribe the verified log scalars for the hand-built tables.

---

## Table → producer map (14 tables)

| Paper table (`6. paper/tables/`) | Producer do-file(s) | Type |
|---|---|---|
| tab_main_windowed_nb2005 | 06_analysis_main_windowed_nb2005 | esttab (polished) |
| tab_staggered_windowed_nb2005 | 11_export_staggered_windowed_nb2005 | esttab (math hand-fixed) |
| tab_dcdh_nb2005 | 11_export_dcdh_table_nb2005 | esttab |
| tab_mechanism_het_nb2005 | 09_mechanism_het_nb2005 | esttab |
| tab_mechanism_crime_nb2005 | 11_export_mechanism_windowed + 09_mech_fresh_firststage + 09_mech_crime_split | esttab |
| tab_estimator_comparison | HAND: 08_doseresponse (TWFE), 08_bacon (TWFE balanced), 08_analysis_csdid (CS), 08_analysis_sunab (SA), 08_dcdh_absorbing, 08_robustness_dcdh_dinterval | hand from logs |
| tab_robust_alt_outcome_nb2005 | HAND: 08_robust_extra_absorbing_nb2005 | hand from log |
| tab_robust_cluster_nb2005 | HAND: 08_robust_extra_absorbing_nb2005 | hand from log |
| tab_robust_extra_summary | HAND: 08_robust_extra_absorbing_nb2005 | hand from log |
| tab_robust_mmi_nb2005 | HAND: 08_doseresponse_nb2005 | hand from log |
| tab_robust_acled_nb2005 | HAND: 08_acled_mobviolence_nb2005 | hand from log |
| tab_loco_nb2005 | HAND: 08_loco_loeo_nb2005 + diag_g6_nocontrols_nb2005 | hand from log |
| tab_balance_nb2005 | HAND: 08_balance_boottest_nb2005 | hand from log |
| tab_snpk_nb2005 | HAND: 08_snpk_analysis | hand from log |

**Deprecated (NOT paper producers — excluded from master):**
`08_robustness_alt_outcome_nb2005`, `08_acled_windowed_nb2005`, and the earlier
`00_master.do` / `00_master_nb2005.do` (mixed b2003 + stale specs).

## Figure → producer map (12 figures)

| Paper figure | Producer |
|---|---|
| fig_eventstudy_csdid_nb2005 | 08_analysis_csdid_nb2005 / 10_eventstudy_estcomp_figs_nb2005 |
| fig_estimator_comparison_nb2005 | 10_eventstudy_estcomp_figs_nb2005 |
| fig_eventstudy_dcdh_nb2005 | 08_dcdh_absorbing / 08_robustness_dcdh_dinterval |
| fig_bacon_nb2005 | 08_bacon_absorbing_nb2005 |
| fig_honestdid_rm/sd_dcdh_nb2005 | 08_honestdid_dcdh_nb2005 + 08_honestdid_r_dcdh_nb2005.R |
| fig_honestdid_rm/sd_cs_nb2005 | 08_honestdid_sa_nb2005 (+ R) |
| fig_map_sample_nb2005, fig_map_treated_nb2005 | Tier-A GIS (QGIS/Python); not regenerated |
| fig_timeline_cohorts_nb2005 | Tier-A build; not regenerated |

---

## Tier A (raw → clean panel) — documented, not re-run

Reference the legacy orchestrator `1. dofiles/00_master_nb2005.do` (steps [0]–[7b])
and `1. dofiles/gis/GIS_MMI_KRB_PIPELINE.md`. Outputs feed Tier B.

| Step | Script | Output | Notes |
|---|---|---|---|
| [0] | `00. rawdata/Earthquake/fetch_usgs_catalog.py` | `usgs_earthquakes_indonesia.csv` | USGS API earthquake catalog |
| [1] | `00. rawdata/Earthquake/download_shakemap.py` | `mmi_mean.flt`, `pga_mean.flt` per event | USGS ShakeMap rasters (hours) |
| [2] | `02_build_crosswalk_nb2005.do` | `chain_crosswalk_nb2005.csv` | pemekaran/parent-2005 crosswalk |
| [3] | `03_clean_podes_nb2005.do` (`clean_raw/clean_podes_0024.do`) | `podes_panel_b2005_harmonized.dta` | PODES 2005–2024 harmonization (~45 min) |
| [4] | `04_build_peta_b2003.do`, `04b_build_peta_nb2005.do` | `peta_desa_*.gpkg` | village boundary polygons |
| [5] | `gis/*mmi/pga spatial join*` + `05c_mmi_join_nb2005.do` | `mmi_annual_raster_native_b2005.csv`, `mmi_event_raw.csv` | raster → village MEAN-then-MAX MMI |
| [6] | `gis/*krb join*` + `06c_krb_join_nb2005.do` | `krb_flag_native_b2005.csv` | KRB Medium/High sample flag |
| [7] | `07b_merge_nb2005.do` | **`podes_mmi_native_b2005.dta`** | analysis panel (Tier B input) |
| [W] | `gis/06_build_exposure_windowed.py` | `3. temp/exposure_windowed_nb2005.csv`, `firstexp_*` | May-to-May windowed exposure keys |

### Data sources & licensing
- **PODES** (BPS): licensed village-census microdata. Not redistributable; keep local.
- **Susenas** (BPS): licensed; mechanisms only.
- **USGS ShakeMap** (public): MMI/PGA rasters per event.
- **KRB seismic-hazard map** (PVMBG/ESDM): sample restriction.
- **ACLED** (public, registration): robustness outcome, 2015–2024.
- **Peta Desa / BPS boundaries**: village polygons (2011 base, harmonized).

Confidential raw BPS microdata and BPS village-ID files must stay local and out
of any shared output, per project data-governance rules.

---

## Verified headline numbers (current anchors, 2026-07-16 audit)

These are the current, mutually consistent anchors (they supersede an earlier
2026-07-10 ledger whose absorbing spec/sample were later revised). They match
`README.md`, `code/00_master.do`, and `code-check.csv`.

| Quantity | Value | Source do-file |
|---|---|---|
| Headline TWFE absorbing D_treat, conflict_any | −0.0194*** (0.0033), N=225,325 | 12_reanchor2005/12e_battery_p2005 |
| CS(2021) overall ATT, conflict_any | −0.0117** (0.0055), N=220,575 | 08_analysis_csdid |
| Absorbing D_treat, conflict_warga | −0.0085** | 12_reanchor2005/12e_battery_p2005 |
| Main windowed d6_w1 (dummy) | −0.0085*** (0.0031), N=246,899 | 06_analysis_main_windowed |
| Pooled baseline conflict_any rate | 0.0255 (2.6%) | 06_analysis_main_windowed |
| Event-level block-bootstrap ATT | −0.0179 (0.0094), p=0.054 | 20_event_bootstrap |
| Oster (2019) delta | −3.6 / −0.35 | 08_oster_absorbing |
| Goodman–Bacon clean weight | 96.2% | 08_bacon_absorbing |
| xPolice mechanism interaction | −0.0062** | 09_mechanism_het |

**Note on Conley SEs:** use the scalable FWL + Python KD-tree path
(`08_conley_fwl_export_nb2005.do` → `gis/08_conley_kdtree.py`). The `acreg`-based
alternative is correct but O(n²) and prohibitively slow on the ~225k-obs sample;
the master uses the KD-tree path (significant at 1% at 50/100/150 km).
