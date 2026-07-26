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
Headline: `D_treat` on `conflict_any` = **−0.0203*** (SE 0.0034), N = 222,335**.
CS(2021) overall ATT = **−0.0108** (SE 0.0055), N = 217,506** (1.1 pp, ≈ one
quarter of the 4.8% pre-treatment rate among ever-treated villages).
[Fable full-pipeline audit, 2026-07-21: both re-derived fresh from a live Stata
MCP run and matched to the decimal; see
`2. paper 1/quality_reports/2026-07-21_fable_full_audit_REPORT.md`. This
supersedes the previous −0.0194/N=225,325 and −0.0117/N=220,575 ledger below,
which was stale (pre-2026-07-17 Block0 control fix).]

**Canonical analysis panel:** `4. cleandata/podes_mmi_p2005_b2005.dta`, harmonized
to constant 2005 parent boundaries (`id_parent_2005`), built by the
`code/12_reanchor2005/` pipeline. `4. cleandata/podes_mmi_native_b2005.dta` is a
drop-in copy of this same panel with legacy `id_parent_2003`-named keys, built by
`code/12_reanchor2005/M1_dropin_2005_inputs.do` (master step [B0.0], which runs
by default). It is NOT built by the older `07b_merge_nb2005.do` /
`auxiliary/04_mmi_merge_native.do` path described in the Tier-A table below; that
path is superseded (it still runs and still reproduces its own, different,
N=436,198 if invoked directly, but its output is immediately overwritten by
M1 in a normal [B0] run). Current verified N = **432,782** (61,826 villages x 7
waves; `in_sample`==1 for 296,079), reproduced fresh via Stata MCP 2026-07-21
(`2. log/M1_dropin_2005_inputs.log`). Estimation uses PODES waves 2005--2024
only; no earlier wave enters the analysis.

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
  `Rscript "code/08_honestdid_r_dcdh_nb2005.R"`.

### Software

See `README.md` (Computational requirements) for the canonical software list and
the **exact pinned package versions**. Install and verify them with
`do code/setup.do`.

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

## Table → producer map (23 tables)

[Fable full-pipeline audit, 2026-07-21: rebuilt this map from the CURRENT master
do-file's `_step` registrations, cross-checked against every `\input{tables/tab_*}`
call actually present in `6. paper/main.tex` (23 tables; the previous 14-table
list here was stale and both omitted 9 live tables and referenced tables no
longer `\input`). Master step tags in brackets refer to
`1. dofiles/00_master_paper1_nb2005.do`.]

| Paper table (`6. paper/tables/`) | Producer do-file(s) | Master step | Type |
|---|---|---|---|
| tab_main_windowed_nb2005 | 06_analysis_main_windowed_nb2005 | B1.1 | esttab (polished) |
| tab_staggered_windowed_nb2005 | 11_export_staggered_windowed_nb2005 | B2.5 | esttab (math hand-fixed) |
| tab_dcdh_nb2005 | 11_export_dcdh_table_nb2005 | B2.6 | esttab |
| tab_estimator_comparison | HAND: 08_doseresponse (TWFE), 08_bacon (TWFE balanced), 08_analysis_csdid (CS), 08_analysis_sunab (SA), 08_dcdh_absorbing, 08_robustness_dcdh_dinterval | B2.1-B2.4 | hand from logs |
| tab_event_inference_nb2005 | 20_event_bootstrap_nb2005 | B2b.5 | hand from log |
| tab_local_stacked_nb2005 | 16_local_stacked_nb2005 (needs local_control_stacks.py, B2b.1c) | B2b.2 | hand from log |
| tab_robust_cluster_nb2005 | 08_robust_extra_absorbing_nb2005 | B3.1 | hand from log |
| tab_robust_alt_outcome_nb2005 | 08_robust_extra_absorbing_nb2005 | B3.1 | hand from log |
| tab_robust_extra_summary | 08_robust_extra_absorbing_nb2005 | B3.1 | hand from log |
| tab_robust_mmi_nb2005 | M2b_intensity_gradient_p2005 (12_reanchor2005) | B3.2 | hand from log |
| tab_robust_acled_nb2005 | 08_acled_mobviolence_nb2005 (needs acled_event_join.py, B3.4c) | B3.5 | hand from log |
| tab_loco_nb2005 | 08_loco_loeo_nb2005 (Panel A) + diag_g6_nocontrols_nb2005 (Panel B) | B3.6-B3.7 | hand from log |
| tab_pga_robust_nb2005 | 33_pga_windowed_robust_nb2005 | B3.8 | hand from log |
| tab_snpk_nb2005 | 08_snpk_analysis | B3.9 | hand from log |
| tab_balance_nb2005 | 08_balance_boottest_nb2005 | B4.10 | hand from log |
| tab_region_check_nb2005 | 30_region_trends_clean_nb2005 | B4.9 | hand from log |
| tab_timing_clean_nb2005 | 28_timing_clean_nb2005 (needs timing_audit.py, B4.7c) | B4.8 | hand from log |
| tab_displacement_nb2005 | 09_displacement_rings_nb2005 (needs displacement_rings.py, B4.5c) | B4.6 | hand from log |
| tab_event_audit_nb2005 | diag_event_audit_insample_nb2005 | B4.13 | hand from log (note figures 439/852 etc.) |
| tab_mechanism_crime_nb2005 | 12g2_mech_crime_all_p2005 (12_reanchor2005) + 11_export_mechanism_windowed_nb2005 | B5.2b, B5.3 | esttab |
| tab_mechanism_het_nb2005 | 09_mechanism_het_nb2005 | B5.4 | esttab |
| tab_composition_common_nb2005 | 15_common_sample_mechanism_nb2005 | B5.5 | hand from log |
| tab_composition_shocklevel_nb2005 | 25_composition_shocklevel_nb2005 | B5.6 | hand from log |
| tab_het_warga_nb2005 (app) | 09_het_warga_and_pvsf_nb2005 | B5.10 | esttab |
| tab_het_pvsf_nb2005 (app) | 09_het_warga_and_pvsf_nb2005 | B5.10 | esttab |

**Not currently `\input` by `6. paper/main.tex`** (present in `5. output/tables/`
but not live paper tables as of 2026-07-21; do not assume they need updating for
a paper-numbers check): `tab_csdid_sensitivity_nb2005`, `tab_descriptive_nb2005`,
`tab_main_cig/expdef/logit/robust_nb2005`, `tab_oster_conley_nb2005`,
`tab_robust_balanced/dropat/fwdplacebo/provfe/summary_nb2005`,
`tab_twfe_dl_*_nb2005` — several of these feed in-text numbers (not `\input`
tables) via hand-transcription; verify against source logs individually before
citing.

**Deprecated (NOT paper producers — excluded from master):**
`08_robustness_alt_outcome_nb2005`, `08_acled_windowed_nb2005`, the earlier
`00_master.do` / `00_master_nb2005.do` (mixed b2003 + stale specs), and
`auxiliary/04_mmi_merge_native.do` / `07b_merge_nb2005.do` for the primary
panel (superseded by `M1_dropin_2005_inputs.do`, see above).

## Figure → producer map (12 figures)

| Paper figure | Producer |
|---|---|
| fig_eventstudy_csdid_nb2005 | 08_analysis_csdid_nb2005 / 10_eventstudy_estcomp_figs_nb2005 |
| fig_estimator_comparison_nb2005 | 10_eventstudy_estcomp_figs_nb2005 |
| fig_eventstudy_dcdh_nb2005 | 08_dcdh_absorbing / 08_robustness_dcdh_dinterval |
| fig_bacon_nb2005 | 08_bacon_absorbing_nb2005 |
| fig_honestdid_rm/sd_dcdh_nb2005 | 08_export_dcdh_for_r_nb2005 (betahat/sigma CSVs) → 08_honestdid_r_dcdh_nb2005.R |
| fig_honestdid_rm/sd_cs_nb2005 | 08_honestdid_sa_nb2005 (+ R) |
| fig_map_sample_nb2005, fig_map_treated_nb2005 | Tier-A GIS (QGIS/Python); not regenerated |
| fig_timeline_cohorts_nb2005 | Tier-A build; not regenerated |

---

## Tier A (raw → clean panel) — documented, not re-run

Tier A is section `[A]` of `code/00_master.do` (`run_tierA = 1`), which runs the
cleaning/crosswalk/GIS-join steps and the `[A.INT]` intermediate builders. Outputs
feed Tier B.

| Step | Script | Output | Notes |
|---|---|---|---|
| [0] | `00. rawdata/Earthquake/fetch_usgs_catalog.py` | `usgs_earthquakes_indonesia.csv` | USGS API earthquake catalog |
| [1] | `00. rawdata/Earthquake/download_shakemap.py` | `mmi_mean.flt`, `pga_mean.flt` per event | USGS ShakeMap rasters (hours) |
| [2] | `02_build_crosswalk_nb2005.do` | `chain_crosswalk_nb2005.csv` | pemekaran/parent-2005 crosswalk |
| [3] | `03_clean_podes_nb2005.do` (`clean_raw/clean_podes_0024.do`) | `podes_panel_b2005_harmonized.dta` | PODES 2005–2024 harmonization (~45 min) |
| [4] | `04_build_peta_b2003.do`, `04b_build_peta_nb2005.do` | `peta_desa_*.gpkg` | village boundary polygons |
| [5] | `gis/*mmi/pga spatial join*` + `05c_mmi_join_nb2005.do` | `mmi_annual_raster_native_b2005.csv`, `mmi_event_raw.csv` | raster → village MEAN-then-MAX MMI |
| [6] | `gis/*krb join*` + `06c_krb_join_nb2005.do` | `krb_flag_native_b2005.csv` | KRB Medium/High sample flag |
| [7] | `07b_merge_nb2005.do` (superseded for this output — see note above) | **`podes_mmi_native_b2005.dta`** | analysis panel (Tier B input); actually (re)built by `12_reanchor2005/M1_dropin_2005_inputs.do` in normal [B0] runs |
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

## Verified headline numbers (current anchors, 2026-07-21 Fable full-pipeline audit)

These supersede the 2026-07-16 ledger below (stale after the Block0 control fix
and the 2005-reanchor migration). Re-derived fresh via live Stata MCP runs
2026-07-21; see `2. paper 1/quality_reports/2026-07-21_fable_full_audit_REPORT.md`
for full evidence and log paths.

| Quantity | Value | Source do-file |
|---|---|---|
| Headline TWFE absorbing D_treat, conflict_any | −0.0203*** (0.0034), N=222,335 | 08_robust_extra_absorbing_nb2005 (confirmed by 12_reanchor2005/12e_battery_p2005: −0.0201/N=243,440 on the non-always-treated-dropped sample) |
| CS(2021) overall ATT, conflict_any | −0.0108** (0.0055), N=217,506 | 12_reanchor2005/12f_csdid_p2005 |
| CS(2021) drop-cohort-G6 sensitivity | −0.0189 (0.0072) | 12_reanchor2005/12f_csdid_p2005 |
| Absorbing D_treat, conflict_warga | −0.0089*** (0.0026) | 12_reanchor2005/12e_battery_p2005 |
| Oster (2019) delta, conflict_any | −3.867 (Rmax=1.3R) / −0.373 (Rmax=1) | 08_oster_absorbing_nb2005 |
| Goodman–Bacon clean weight | 96.19% | 08_bacon_absorbing_nb2005 |
| Spatial randomization placebo | one-sided p=0.00200 (k=0/500) | 14_spatial_randomization_nb2005 |

### Superseded 2026-07-16 ledger (kept for audit trail only — do not cite)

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
