# Codebook — Analysis Panel

**Paper:** "Motive Without Mobilization? Earthquakes and Communal Conflict in Indonesia"
**File described:** `4. cleandata/podes_mmi_p2005_b2005.dta` (canonical panel, `id_parent_2005`; unit-equivalent to `podes_mmi_native_b2005.dta`).
**Unit of observation:** village × PODES wave. **N = 432,796** village-waves (61,828 villages × 7 waves 2005--2024); estimation sample `in_sample == 1` (KRB Medium/High seismic zones) = 296,093.
**Panel contains 76 variables.** Generated from metadata by `1. dofiles/gen_codebook_nb2005.do` (no confidential row-level values reproduced here). This codebook lets a replicator who obtains PODES from BPS verify they have a substantially similar dataset.

> **Confidentiality:** the underlying PODES microdata are confidential (BPS); this panel is derived from them and is **not** included in the deposit. See `README.md`, Data Availability.

## Identifiers and keys

| Variable | Type | Description | Source |
|---|---|---|---|
| `village_code` | float | Sequential village ID (2005-baseline boundary); panel fixed effect | Derived (BPS village codes) |
| `id_parent_2005` | str10 | 10-digit village ID at PODES 2005 parent boundaries (crosswalk key) | BPS / Cassidy (2025) crosswalk |
| `year_podes` | int | PODES wave (field year): 2005, 2008, 2011, 2014, 2018, 2021, 2024 | BPS PODES |
| `wave_num` | byte | Ordinal wave index (regular grid for the estimator) | Derived |
| `g_wave` | (int) | First-exposure cohort (windowed first MMI≥VI wave); 0 = never treated | Derived (ShakeMap × PODES timing) |
| `in_sample` | byte | =1 if village in KRB Medium/High seismic hazard zone | PVMBG/ESDM (KRB 2010) |

## Outcome variables (PODES, village-head reported)

| Variable | Type | Description | Range | N |
|---|---|---|---|---|
| `conflict_any` | byte | =1 if any communal conflict / mass brawl in past 12 months (union of subtypes) | {0,1} | 432,796 |
| `conflict_warga` | byte | =1 civilian-vs-civilian conflict (single consistent item, all waves) | {0,1} | 432,796 |
| `conflict_intergroup` | byte | =1 inter-group conflict (composite; used as `conflict_any`) | {0,1} | 432,796 |
| `conflict_desa` | byte | =1 inter-village conflict (subtype; from 2008) | {0,1} | 370,968 |
| `conflict_suku` | byte | =1 inter-ethnic conflict (subtype) | {0,1} | 432,796 |

## Treatment variables (USGS ShakeMap MMI, spatially joined)

| Variable | Type | Description | Range | N |
|---|---|---|---|---|
| `L_mmi_mean` / `L1_mmi_mean` | double/float | Lagged village MMI: max over earthquakes of the mean-across-pixels MMI in the 12-month window before enumeration (primary continuous treatment) | [0, 7.93] | 432,796 |
| `L_D_mmi6` | byte | =1 if lagged MMI ≥ VI ("strong shaking"; primary dummy treatment) | {0,1} | 432,796 |

## Lagged control variables (PODES; entered one wave lagged, `L_`)

| Variable | Type | Description | Range | N |
|---|---|---|---|---|
| `pop` | long | Village population | [0, 265,869] | 432,796 |
| `n_hh` | long | Number of households | [0, 59,246] | 432,796 |
| `any_hh_elec` | byte | =1 any household electricity | {0,1} | 370,968 |
| `rd_asph` | byte | =1 paved-road access | {0,1} | 363,721 |
| `internet` | byte | =1 internet available | {0,1} | 432,793 |
| `police` | byte | =1 police post present | {0,1} | 432,796 |
| `n_puskesmas` | byte | Number of health centers (puskesmas) | [0, 10] | 432,796 |
| `n_schl_prm` | byte | Number of primary schools | [0, 69] | 432,796 |
| `dist_district_cap` | float | Distance to district capital (km) | [0, …] | 426,027 |

> **Known coverage note (see `README.md` / paper):** `pop`, `n_hh`, `n_puskesmas`, and `n_schl_prm` are not disseminated by BPS in some later PODES waves and are coded zero there; they enter only as lagged controls and the headline estimate is insensitive to them.

## Mechanism variables (PODES crime module; in `3. temp/mech_fresh_p2005.csv`)

| Variable | Type | Description |
|---|---|---|
| `crime_theft` | byte | =1 theft reported in village (past year) |
| `crime_robbery` | byte | =1 robbery / theft-with-violence reported |
| `crime_assault` | byte | =1 assault (penganiayaan) reported |

## Full inventory

The complete 76-variable inventory (name + label + type) is reproduced by
`describe` in `2. log/gen_codebook_nb2005.log`. Additional variables include
distributed-lag MMI (`L2_*`, `L3_*`), lagged control aliases (`L_*`), crosswalk
provenance (`match_method`, `n_raw_villages`, `had_pemekaran`), and mechanism/
polarization moderators used only in appendix tables.
