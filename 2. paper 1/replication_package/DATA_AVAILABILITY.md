# Data Availability and Provenance Statement

Paper: *Motive Without Mobilization? Earthquakes and Communal Conflict in
Indonesia* (Billy Tulungen, Universitas Indonesia).

This statement classifies every data source, states its license, says whether it
is included in this deposit, and gives exact access instructions. It follows the
AEA / Social Science Data Editors template for projects that combine **public**,
**licensed**, and **confidential** data.

## Summary

The paper combines confidential BPS microdata (PODES) with public geophysical
data (USGS ShakeMap, PVMBG hazard maps) and licensed conflict data (ACLED). The
confidential microdata **cannot be redistributed**; the code that builds the
analysis panel from it is provided in full. This is therefore a **partial
(restricted) reproduction** package: a researcher with BPS access can rebuild the
panel from the code and reproduce every number. All numbers in the paper are
traceable through `code-check.csv` to a program and a verification log.

**Nothing containing the BPS village identifier (`village_code`, `id_parent_2005`,
`desa_id`, and related codes) is redistributed**, because those identifiers are
confidential BPS products. The derived analysis panels are therefore withheld and
must be rebuilt from source.

## Directory layout the code expects (under `$root`, set in `code/config.do`)

```
$root/
  code/            <- this deposit (do/py/R + config.do + 00_master.do)
  00. rawdata/     <- raw sources you obtain (see table); confidential ones are NOT in the deposit
  2. log/          <- created by the code
  3. temp/         <- intermediate build files
  4. cleandata/    <- analysis panels BUILT by Tier A (not redistributed)
  5. output/       <- tables/ and figures/ produced by the code
  6. paper/        <- LaTeX (tables hand-polished from 5. output)
```

## Source-by-source classification

| # | Source | Provider | Used for | License / access | In deposit? | Consumed by |
|---|--------|----------|----------|------------------|-------------|-------------|
| 1 | **PODES** (Village Potential Census) | BPS-Statistics Indonesia | Conflict outcome + village covariates + crime mechanism | **Confidential microdata.** Obtain under BPS data-access terms. Not redistributable. | ❌ No | `code/clean_raw/clean_podes_0024.do`, `03_clean_podes_nb2005.do` |
| 2 | **USGS ShakeMap** MMI rasters | U.S. Geological Survey | Treatment (ground-shaking intensity) | **Public domain.** Download per event from earthquake.usgs.gov. | ⬇ Download | `code/gis/04a_mmi_spatial_join_native.py` |
| 3 | **USGS ShakeMap** PGA rasters | U.S. Geological Survey | PGA-derived MMI robustness | **Public domain.** Same source as #2. | ⬇ Download | `code/33_pga_windowed_robust_nb2005.do` |
| 4 | **KRB seismic hazard zones** | PVMBG / ESDM (Geological Agency) | Sample restriction (Medium/High zones) + volcanic placebo | **Public government data.** Obtain from PVMBG. | ⬇ Download | `code/gis/04b_krb_spatial_join_native.py` |
| 5 | **ACLED** | ACLED Project | Robustness conflict outcome (2015–2024) | **Licensed.** Free academic account; download your own extract. Not redistributable. | ⬇ Download (own key) | `code/08_acled_mobviolence_nb2005.do` |
| 6 | **SNPK / NVMS** | Kemenko PMK / World Bank | Independent conflict source (kabupaten×year) | **Public.** Obtain from the SNPK/NVMS portal. | ⬇ Download | `code/08_snpk_analysis.do` |
| 7 | **Peta Desa** (village boundaries) | BPS | Spatial join base for MMI/KRB | **Restricted (BPS geographic product).** Obtain from BPS. Not redistributable. | ❌ No | `code/04b_build_peta_nb2005.do`, `gis/build_peta_2005_from2014.py` |
| 8 | **Ethnic polarization** | Bazzi et al. (published replication data) | Polarization heterogeneity | **Public** (author replication package). Cite and download from the article's deposit. | ⬇ Download | `code/09_mech_polarization_het_nb2005.do` |
| 9 | **IPUMS International** (religious composition) | IPUMS / Minnesota Population Center | Religious-polarization heterogeneity | **Restricted redistribution.** Register and build your own extract at international.ipums.org. | ⬇ Download (own extract) | `code/09_mech_polarization_het_nb2005.do` |
| 10 | **Village crosswalk 1993–2021** | Cassidy (2025, *Economic Journal*) | Documents PODES village-merge concordance | **Published.** Available from the article's replication deposit. | Reference | `code/02_build_crosswalk_nb2005.do` (project builds its own `chain_bps` crosswalk) |
| 11 | **Derived analysis panels + intermediates** (`podes_mmi_native_b2005.dta`, `podes_mmi_p2005_b2005.dta`, `exposure_windowed_nb2005.csv`, event/crime files, `village_centroids_*.csv`) | This project | All estimation | **Confidential-derived** (contain `village_code`/`id_parent`). Rebuilt by Tier A. `village_centroids_p2005.csv` (Conley + spatial placebo) is produced by `code/gis/07_build_village_centroids.py`; `village_centroids_2003.csv` is the id_parent_2003 analogue (same construction on the 2003-vintage boundary; feeds the legacy Conley export, anchor-invariant). | ❌ No | Built in `4. cleandata/` and `3. temp/` by Tier A |
| 12 | **BPS master village-ID file** (`master_id_desa_mmi.dta`) | BPS | Village-ID harmonization / crosswalk | **Confidential** BPS identifier product. | ❌ No | `code/auxiliary/build_chain_crosswalk.do` |
| 13 | **Tier-A harmonization intermediates** (`spine_1998_2024.dta`, `podes_full_preaggregate.dta`) + hand-curated `manual_corrections_to_2003.csv` | This project (built from BPS microdata + census) | Village-panel spine and fuzzy-match corrections | **Confidential-derived** (built from confidential PODES/census; the corrections file carries BPS village IDs). | ❌ No | Built by `code/clean_raw/run_reclink_stage1.do`, `code/build_master/*`; corrections are hand-curated and available only under BPS terms |

Legend: ❌ No = withheld (confidential/restricted); ⬇ Download = public or licensed,
obtain from the provider; Reference = cite/point, not redistributed.

## Why raw data are not bundled

1. **Confidential (PODES, Peta Desa, derived panels):** BPS microdata and BPS
   geographic identifiers may not be redistributed. The code to build the panel
   from them is included in full.
2. **Licensed (ACLED, IPUMS):** the providers' terms require each user to obtain
   their own extract; redistribution is not permitted.
3. **Public but large / provider-hosted (USGS ShakeMap, KRB, SNPK, Bazzi):** these
   are freely available from an authoritative provider and run to tens of GB in
   raster form; standard practice is to point to the provider rather than mirror
   them. Exact sources are listed above.

## How a replicator reproduces the paper

1. Obtain the confidential and licensed sources (rows 1, 5, 7, 9) and download the
   public sources (rows 2, 3, 4, 6, 8) into `00. rawdata/` following the layout
   above.
2. Edit `code/config.do` (`$root`, `$GIS_PYTHON`, `$GISENV`).
3. Run Tier A (`run_tierA = 1` in `code/00_master.do`) to build `4. cleandata/`.
4. Run Tier B (default) to reproduce all tables and figures into `5. output/`.
5. Map numbers to exhibits with `code-check.csv`.

A researcher without BPS access can still inspect every step of the construction
and estimation code, and can reproduce the geophysical treatment and the ACLED and
SNPK robustness pipelines from public/licensed data.
