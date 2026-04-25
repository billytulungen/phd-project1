---
paths:
  - "**/*.py"
  - "**/gis/**"
  - "**/1. dofiles/gis/**"
---

# Python Code Conventions

Standards for all Python scripts in this dissertation.
Python is used exclusively for GIS data preparation and fuzzy matching.
Stata remains primary for all econometric analysis.

---

## 1. Environment (ALWAYS verify before running)

```bash
# Required environment — NEVER use system Python (3.14) for GIS scripts
Path:    /Users/billytulungen/gis-env/
Python:  3.11.x (uv-managed)
Activate: source /Users/billytulungen/gis-env/bin/activate

# Key packages (pre-installed)
geopandas==1.0.1
rasterio==1.4.3
rasterstats==0.20.0
pandas
numpy
thefuzz     # fuzzy string matching
```

**Calling Python from Stata do-files** — always activate gis-env first:
```stata
shell bash -c "source '/Users/billytulungen/gis-env/bin/activate' && python3 '1. dofiles/gis/script.py'"
```

---

## 2. Required Script Header

Every Python script must start with:
```python
"""
script_name.py
--------------
One-line description of what this script does.

Input:  path/to/input (source)
Output: path/to/output (what is created)

Notes:
  - Any critical design decision or known limitation
"""

import sys
import logging
from pathlib import Path

# ── Logging ────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger(__name__)

# ── Paths ──────────────────────────────────────────────────────────────────
PROJECT_ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
```

---

## 3. Path Rules

- **ALWAYS** use `pathlib.Path` — never raw string concatenation for paths
- **ALWAYS** define `PROJECT_ROOT` at top of script
- **NEVER** hardcode absolute paths outside of `PROJECT_ROOT`
- Use `PROJECT_ROOT / "subfolder" / "file.csv"` pattern throughout

```python
# Good
output_path = PROJECT_ROOT / "4. cleandata" / "mmi_panel_raw.csv"

# Bad
output_path = "/Users/billytulungen/PhD Project/2. paper 1/4. cleandata/mmi_panel_raw.csv"
```

---

## 4. Data Integrity — Assertions Required

Add assertions at every critical step. Fail loudly, never silently.

```python
# After loading spatial data
assert not gdf.empty, "GeoDataFrame is empty — check input file path"
assert gdf.crs is not None, "CRS not set — cannot do spatial operations"
assert gdf.crs.to_epsg() == 4326, f"Expected EPSG:4326, got {gdf.crs.to_epsg()}"

# After spatial join / merge
assert len(result) > 0, "Spatial join returned 0 rows — check geometry validity"
n_unmatched = result["id_parent_2003"].isna().sum()
assert n_unmatched / len(result) < 0.05, (
    f"Too many unmatched villages: {n_unmatched} ({n_unmatched/len(result):.1%})"
)

# After output
assert output_path.exists(), f"Output not created: {output_path}"
log.info(f"Output: {output_path} ({output_path.stat().st_size / 1e6:.1f} MB)")
```

---

## 5. Logging — Replace print() with log

```python
# Bad
print(f"Processing {year}...")
print(f"Done. N={len(df)}")

# Good
log.info(f"Processing year {year}")
log.info(f"Complete. N={len(df):,} rows")
log.warning(f"N={n_missing:,} villages missing MMI — likely no events that year")
log.error(f"File not found: {path}")
```

Progress for long loops:
```python
for i, (eq_id, group) in enumerate(df.groupby("eq_id")):
    if i % 50 == 0:
        log.info(f"  {i}/{total} earthquakes processed")
```

---

## 6. Error Handling

**GIS scripts:** fail loudly — no silent fallbacks that corrupt the pipeline.

```python
# Good: explicit error with context
try:
    gdf = gpd.read_file(shapefile_path)
except Exception as e:
    log.error(f"Cannot load shapefile: {shapefile_path}")
    raise RuntimeError(f"GIS pipeline cannot proceed without village boundaries") from e

# Bad: silent fallback
try:
    gdf = gpd.read_file(shapefile_path)
except:
    gdf = gpd.GeoDataFrame()  # silently continues with empty data — NEVER do this
```

**Fuzzy matching:** always wrap thefuzz in try-except per match (not per loop):
```python
from thefuzz import fuzz

def safe_ratio(s1: str, s2: str) -> int:
    try:
        return fuzz.token_sort_ratio(s1, s2)
    except Exception:
        return 0
```

---

## 7. CRS (Coordinate Reference System) Rules

- All spatial data must be in **EPSG:4326 (WGS 84)** before any join or raster operation
- Always verify CRS on load:
```python
gdf = gpd.read_file(path)
if gdf.crs.to_epsg() != 4326:
    log.info(f"Reprojecting from {gdf.crs} to EPSG:4326")
    gdf = gdf.to_crs(epsg=4326)
```
- ShakeMap rasters are already WGS 84 — no reprojection needed, but verify anyway

---

## 8. Output Standards

### CSV outputs (for Stata import)
```python
df.to_csv(output_path, index=False, encoding="utf-8")
log.info(f"Saved: {output_path} ({len(df):,} rows × {len(df.columns)} cols)")
```

Required columns in MMI panel output:
- `id_parent_2003` (str, 10-char): village identifier
- `field_year` (int): actual enumeration year
- `mmi_mean` (float): mean MMI across pixels per earthquake
- `mmi_max_annual` is NOT used — `mmi_mean` is the base variable for mean-then-max

### GeoPackage outputs
```python
gdf.to_file(output_path, driver="GPKG", layer="layer_name")
```

### Never overwrite raw data
```python
assert not str(output_path).startswith(str(PROJECT_ROOT / "00. rawdata")), \
    "NEVER write to rawdata directory — use cleandata or temp"
```

---

## 9. Reproducibility Requirements

```python
# Set random seed if any randomness involved
import random
import numpy as np
random.seed(42)
np.random.seed(42)

# Log key environment info at start of script
log.info(f"Python: {sys.version}")
log.info(f"geopandas: {gpd.__version__}")
log.info(f"rasterio: {rasterio.__version__}")
```

---

## 10. Code Quality Standards

- **Functions over scripts:** extract any logic used more than once into a function
- **Type hints:** use for all function arguments and return values
- **Docstrings:** one-line minimum for every function
- **No magic numbers:** define constants at the top
  ```python
  CRS_TARGET = 4326
  MIN_MATCH_SCORE = 85      # thefuzz minimum for fuzzy match acceptance
  MAX_UNMATCHED_SHARE = 0.05  # alert threshold for unmatched spatial joins
  ```
- **Line length:** max 100 characters
- **Import order:** stdlib → third-party → local (one blank line between groups)

---

## 11. AEA Replication Package Standards for Python

- [ ] Script runs end-to-end from `00_master.do` shell call with no manual steps
- [ ] All inputs from `00. rawdata/` or `4. cleandata/` — no manual data downloads inside script
- [ ] All outputs go to `4. cleandata/` or `3. temp/` — never to `00. rawdata/`
- [ ] Script logs N at every key step (load, filter, join, output)
- [ ] `requirements.txt` or `pyproject.toml` specifies exact package versions
- [ ] No hardcoded credentials, API keys, or user-specific paths outside `PROJECT_ROOT`

---

## 12. What NOT to Do

- Never use `print()` — use `logging` (survives in log files)
- Never use bare `except:` — always catch specific exception types or re-raise
- Never use `pd.DataFrame.append()` in loops — build list then `pd.concat()`
- Never silence a CRS mismatch — always reproject explicitly
- Never write to `00. rawdata/` — it is read-only
- Never assume a spatial join matched everything — always check unmatched rate
- Never use relative paths without anchoring to `PROJECT_ROOT`
- Never skip the integrity assertions — they catch silent data corruption
