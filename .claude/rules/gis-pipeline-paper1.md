---
paths:
  - "2. paper 1/**/*.py"
  - "2. paper 1/**/gis/**"
  - "2. paper 1/**/04a_*"
  - "2. paper 1/**/04b_*"
  - "2. paper 1/**/05_merge*"
---

# GIS Pipeline Rules — Paper 1

**Full documentation:** `2. paper 1/1. dofiles/gis/GIS_MMI_KRB_PIPELINE.md`

## Project Root (ALWAYS use this)
```
/Users/billytulungen/PhD Project/2. paper 1
```
NEVER use `/Downloads/PhD Project/` — that path is outdated.

## Python Environment (REQUIRED for GIS scripts)

All GIS Python scripts require the `gis-env` virtual environment:

```
Path:    /Users/billytulungen/gis-env/
Python:  3.11.15 (uv-managed)
Activate: source /Users/billytulungen/gis-env/bin/activate
```

**Installed packages:** `geopandas==1.0.1`, `rasterio==1.4.3`, `rasterstats==0.20.0`

**System Python (3.14) does NOT have these packages — scripts will fail silently.**

### Running Python scripts from Bash
```bash
source /Users/billytulungen/gis-env/bin/activate && python3 "path/to/script.py"
```

### Running Python from Stata do-files (KNOWN BUG)
`04a_mmi_overlay.do` and `04b_krb_overlay.do` call `shell python3 ...` without activating gis-env.
**Fix pattern** (replace the bare `shell python3` line with):
```stata
shell bash -c "source '/Users/billytulungen/gis-env/bin/activate' && python3 '1. dofiles/gis/04a_mmi_spatial_join.py'"
```

## Pipeline Order (DO NOT skip steps)
```
Step 1: python3 "1. dofiles/gis/04a_mmi_spatial_join.py"    (~10–30 min)
Step 2: python3 "1. dofiles/gis/04b_krb_spatial_join.py"    (~2–5 min)
Step 3: stata do "1. dofiles/gis/04a_mmi_overlay.do"
Step 4: stata do "1. dofiles/gis/04b_krb_overlay.do"
Step 5: stata do "1. dofiles/gis/05_merge_panel_mmi_krb.do"
```

## Critical Design Decisions (NEVER change without explicit instruction)

### MMI Aggregation — Mean-then-Max (PRIMARY specification)
1. Within each earthquake event: **MEAN** MMI across pixels intersecting village polygon
2. Within each calendar year: **MAXIMUM** across all events → village-year MMI

### CRS
- All spatial files in **EPSG:4326 (WGS 84)** before any join
- ShakeMap rasters are WGS 84 — no reprojection needed
- Always verify: `gdf.crs` before join operations

### Sample Restriction
- Only `kelas_num ≥ 3` (KRB Medium/High) → `in_sample = 1`
- DO NOT drop kelas_num < 3 villages — just mark `in_sample = 0`

### Treatment Lags (construct in Stata after merge)

PODES waves are unequally spaced. Do **not** use Stata time-series operators
such as `L.mmi_mean` after `tsset` unless the dataset has an explicitly
constructed consecutive wave index and the code documents that choice.

Preferred pattern: build a `prev_wave` mapping and merge/frame-link the previous
PODES wave's exposure.

```stata
gen prev_wave = .
replace prev_wave = 2002 if year_podes == 2005
replace prev_wave = 2005 if year_podes == 2008
replace prev_wave = 2008 if year_podes == 2011
replace prev_wave = 2011 if year_podes == 2014
replace prev_wave = 2014 if year_podes == 2018
replace prev_wave = 2018 if year_podes == 2021
replace prev_wave = 2021 if year_podes == 2024

preserve
    keep id_parent_2003 year_podes mmi_mean D_mmi6
    rename year_podes prev_wave
    rename mmi_mean L_mmi_mean
    rename D_mmi6 L_D_mmi6
    tempfile lagged_mmi
    save `lagged_mmi'
restore

merge m:1 id_parent_2003 prev_wave using `lagged_mmi', keep(master match) nogen
drop prev_wave
```
NEVER use `mmi_mean` directly in regressions — always the lagged version (`L_mmi_mean` or `L1_mmi_mean`).

**Note:** `analysis_panel.dta` already contains pre-constructed `L_mmi_mean` (= L1). The variable `mmi_max_annual` does NOT exist — the correct base variable is `mmi_mean`.

## Key Files

| File | Location | Created by |
|------|----------|------------|
| `peta_desa_2003.gpkg` | `3. temp/` | `build_peta_2003.py` |
| `usgs_earthquakes_indonesia.csv` | `00. rawdata/Earthquake/` | `fetch_usgs_catalog.py` |
| ShakeMap rasters | `../0. dataset/gis/gempa bumi/gempa bumi exposure/` | `download_shakemap.py` |
| `00. INDONESIA_kelas.gpkg` | `../0. dataset/gis/gempa bumi/kawasan rawan gempa/vector/` | Manual (PVMBG) |
| `mmi_panel_raw.csv` → `mmi_panel.dta` | `4. cleandata/` | Step 1 + 3 |
| `krb_desa_raw.csv` → `krb_desa.dta` | `4. cleandata/` | Step 2 + 4 |
| `analysis_panel.dta` | `4. cleandata/` | Step 5 (FINAL) |

## External Drive BILLY (since 2026-08-13)

Several data folders now live on the external drive **BILLY**
(`/Volumes/BILLY/PhD-Archive/`), with a **symlink** left at the old path. Code
paths are unchanged and resolve normally while the drive is mounted.

Moved and relevant to GIS:

| Path (unchanged in code) | Actually on |
|---|---|
| `../0. dataset/gis/gempa bumi/gempa bumi exposure/` (~17 GB ShakeMap) | drive BILLY |
| `../0. dataset/gis/ghs-built-s/`, `ghs-smod/` | drive BILLY |
| `../0. dataset/gis/batas wilayah/{batas desa, batas kab:kota, batas Indonesia}` | drive BILLY |
| `../0. dataset/VS30_PROVINCIAL_GRD_2022/` | drive BILLY |
| `00. rawdata/{BPS, GADMv28, IPUMS, KPU, SIKD, SNPK}` | drive BILLY |

**Still on the internal disk:** `kawasan rawan gempa` (KRB raster + vector),
`00. rawdata/{PODES, Crosswalks, Earthquake, Map Indonesia (village), Bazzi}`,
and everything under `3. temp/` and `4. cleandata/`. Tier B therefore runs with
the drive unplugged; only Tier A and the GIS builders need it.

Preflight guards abort with an explicit message if the drive is unmounted or a
symlink is broken: `00_master.do`, `00_master_paper1_nb2005.do`,
`00_master_tierA_only_20260806.do`, `gis/04a_mmi_spatial_join*.py`,
`gis/04a_pga_spatial_join.py`, `gis/09_build_polarization.py`,
`gis/08_snpk_build.py`, `00. rawdata/Earthquake/download_shakemap.py`.
They check the **local** path, not `/Volumes/BILLY`, so a deleted symlink is
caught too. `download_shakemap.py`'s guard is a WRITE guard: without it a broken
symlink would let it recreate the raster tree on the internal disk.

## Post-Step Verification

After Step 1 (Python MMI): `mmi_panel_raw.csv` exists, ~57,989 × earthquake-years rows
After Step 5 (Stata merge): `analysis_panel.dta` N ≈ 463,912, `in_sample==1` for ~30–50% villages

## Common Errors

| Error | Cause | Fix |
|-------|-------|-----|
| `CRSError` | Mismatched projections | `gdf.to_crs(epsg=4326)` |
| `KeyError: 'id_parent_2003'` | Wrong join key | Check column name in gpkg |
| `FileNotFoundError: mmi_mean.flt` | Missing ShakeMap raster | Re-run `download_shakemap.py` |
| Stata r(111) after merge | CSV not loaded | Check wd, re-run overlay do |
