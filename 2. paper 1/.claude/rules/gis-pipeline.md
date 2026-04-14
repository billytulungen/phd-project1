---
paths:
  - "**/gis/**"
  - "**/*.py"
  - "**/04a_*"
  - "**/04b_*"
  - "**/05_merge*"
---

# GIS Pipeline Rules — Paper 1

**Full documentation:** `1. dofiles/gis/GIS_MMI_KRB_PIPELINE.md`

## Project Root (ALWAYS use this)
```
/Users/billytulungen/PhD Project/2. paper 1
```
NEVER use `/Downloads/PhD Project/` — that path is outdated.

## Pipeline Order (DO NOT skip steps)
```
Step 1: python3 "1. dofiles/gis/04a_mmi_spatial_join.py"    (~10–30 min)
Step 2: python3 "1. dofiles/gis/04b_krb_spatial_join.py"    (~2–5 min)
Step 3: stata do "1. dofiles/gis/04a_mmi_overlay.do"
Step 4: stata do "1. dofiles/gis/04b_krb_overlay.do"
Step 5: stata do "1. dofiles/gis/05_merge_panel_mmi_krb.do"
```

## Critical Design Decisions (never change without explicit instruction)

### MMI Aggregation — Mean-then-Max
1. Within each earthquake event: **MEAN** MMI across pixels intersecting village polygon
2. Within each calendar year: **MAXIMUM** across all events → village-year MMI
This is the PRIMARY specification. Never use sum, median, or min.

### CRS
- All spatial files must be in **EPSG:4326 (WGS 84)** before any join
- ShakeMap rasters are delivered in WGS 84 — no reprojection needed
- `peta_desa_2003.gpkg`: confirm CRS before each run with `gdf.crs`

### Sample Restriction
- Only villages with **KRB kelas_num ≥ 3** (Medium/High seismic hazard) are in analysis sample
- `in_sample == 1` filter applied in `05_merge_panel_mmi_krb.do`
- DO NOT drop kelas_num < 3 villages from the data — just mark `in_sample = 0`

### Treatment Lags
In Stata after merge: construct L1/L2/L3 as:
```stata
tsset id_parent_2003 field_year
gen L1_mmi_mean = L.mmi_max_annual   // max MMI, t-1
gen L2_mmi_mean = L2.mmi_max_annual  // max MMI, t-2
gen L3_mmi_mean = L3.mmi_max_annual  // max MMI, t-3
```
NEVER use `mmi_mean` directly in regressions — always use lagged version.

## Key Input/Output Files

| File | Location | Created by |
|------|----------|------------|
| `peta_desa_2003.gpkg` | `3. temp/` | `build_peta_2003.py` |
| `usgs_earthquakes_indonesia.csv` | `00. rawdata/Earthquake/` | `fetch_usgs_catalog.py` |
| ShakeMap rasters | `0. dataset/gis/gempa bumi/gempa bumi exposure/` | `download_shakemap.py` |
| `00. INDONESIA_kelas.gpkg` | `0. dataset/gis/gempa bumi/kawasan rawan gempa/vector/` | Manual (PVMBG) |
| `mmi_panel_raw.csv` | `4. cleandata/` | `04a_mmi_spatial_join.py` |
| `krb_desa_raw.csv` | `4. cleandata/` | `04b_krb_spatial_join.py` |
| `mmi_panel.dta` | `4. cleandata/` | `04a_mmi_overlay.do` |
| `krb_desa.dta` | `4. cleandata/` | `04b_krb_overlay.do` |
| `analysis_panel.dta` | `4. cleandata/` | `05_merge_panel_mmi_krb.do` |

## Verification After Each Step

After `04a_mmi_spatial_join.py`:
- `mmi_panel_raw.csv` exists in `4. cleandata/`
- Row count ≈ (57,989 villages) × (number of earthquake years)
- No NaN in `mmi_mean` for villages in seismic zone

After `05_merge_panel_mmi_krb.do`:
- `analysis_panel.dta` N ≈ 57,989 × 8 waves = ~463,912 obs
- `in_sample == 1` for ~30–50% of villages (KRB Medium/High)
- L1_mmi_mean: non-missing for all post-2000 observations

## Common Errors

| Error | Cause | Fix |
|-------|-------|-----|
| `CRSError` | Mismatched projections | Reproject with `gdf.to_crs(epsg=4326)` |
| `KeyError: 'id_parent_2003'` | Wrong join key | Check column name in peta_desa_2003.gpkg |
| `FileNotFoundError: mmi_mean.flt` | Missing ShakeMap raster | Re-run `download_shakemap.py` for that event |
| Stata r(111) after merge | `mmi_panel_raw.csv` not loaded | Check working directory, re-run overlay do-file |
