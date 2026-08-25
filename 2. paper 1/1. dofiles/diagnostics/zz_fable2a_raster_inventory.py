"""
zz_fable2a_raster_inventory.py  (READ-ONLY diagnostic, fable2a audit)
Inspect a stratified sample of mmi_mean.flt and pga_mean.flt rasters:
nodata declared vs used, CRS, pixel size, value range, units plausibility.
"""
import os
import glob
import numpy as np
import rasterio

BASE = os.environ.get("SHAKEMAP_ROOT", "/Users/billytulungen/PhD Project/0. dataset/gis/gempa bumi/gempa bumi exposure")

hdrs = sorted(glob.glob(BASE + "/*/*/*/mmi_mean.flt"))
print(f"total mmi_mean.flt rasters: {len(hdrs)}")

# stratify: pick first raster per year
by_year = {}
for p in hdrs:
    yr = p.split("/")[-3]
    by_year.setdefault(yr, p)

print("\n=== MMI rasters, one per year ===")
print(f"{'year':<6}{'event':<14}{'nodata_hdr':>12}{'crs':>10}{'px_deg':>10}"
      f"{'vmin':>9}{'vmax':>9}{'n_nodataval':>12}{'frac999':>9}")
none_nodata = []
for yr in sorted(by_year):
    p = by_year[yr]
    ev = p.split("/")[-2]
    with rasterio.open(p) as src:
        a = src.read(1)
        nd = src.nodata
        crs = str(src.crs) if src.crs else "None"
        px = abs(src.transform.a)
        finite = a[np.isfinite(a)]
        n999 = int((finite == 999.0).sum())
        valid = finite[(finite != 999.0)]
        if nd is not None:
            valid = valid[valid != nd]
        vmin = valid.min() if valid.size else np.nan
        vmax = valid.max() if valid.size else np.nan
        if nd is None:
            none_nodata.append(p)
    print(f"{yr:<6}{ev:<14}{str(nd):>12}{crs:>10}{px:>10.5f}"
          f"{vmin:>9.3f}{vmax:>9.3f}{n999:>12}{n999/max(finite.size,1):>9.3f}")

print(f"\nrasters in sample with src.nodata=None: {len(none_nodata)}")

# full scan: any raster whose declared nodata differs from 999?
print("\n=== full scan of declared nodata across ALL mmi rasters ===")
from collections import Counter
cnt = Counter()
bad = []
for p in hdrs:
    with rasterio.open(p) as src:
        cnt[str(src.nodata)] += 1
        if src.nodata is None:
            bad.append(p)
print(cnt)
if bad:
    print("first 5 rasters with nodata=None:", bad[:5])

# check for negative / out-of-scale MMI values in a random sample of 40 rasters
print("\n=== value-range scan, 40 random mmi rasters ===")
rng = np.random.default_rng(42)
sample = list(rng.choice(hdrs, size=min(40, len(hdrs)), replace=False))
n_out = 0
for p in sample:
    with rasterio.open(p) as src:
        a = src.read(1)
        nd = src.nodata if src.nodata is not None else 999.0
        v = a[np.isfinite(a)]
        v = v[v != nd]
        if v.size and (v.min() < 0 or v.max() > 12):
            n_out += 1
            print(f"  OUT OF MMI SCALE: {p}  min={v.min():.2f} max={v.max():.2f}")
print(f"rasters with values outside [0,12]: {n_out}/{len(sample)}")

# PGA rasters: declared nodata + scale detection stats one per year
pgas = sorted(glob.glob(BASE + "/*/*/*/pga_mean.flt"))
print(f"\ntotal pga_mean.flt rasters: {len(pgas)}")
by_year_p = {}
for p in pgas:
    yr = p.split("/")[-3]
    by_year_p.setdefault(yr, p)
print("\n=== PGA rasters, one per year ===")
print(f"{'year':<6}{'event':<14}{'nodata':>10}{'vmin':>10}{'vmax':>10}{'scale_guess':>12}")
for yr in sorted(by_year_p):
    p = by_year_p[yr]
    ev = p.split("/")[-2]
    with rasterio.open(p) as src:
        a = src.read(1)
        nd = src.nodata if src.nodata is not None else 999.0
        v = a[np.isfinite(a)]
        v = v[v != nd]
        guess = "ln(g)" if v.size and v.min() < -0.5 else "%g"
    print(f"{yr:<6}{ev:<14}{str(src.nodata):>10}{v.min():>10.3f}{v.max():>10.3f}{guess:>12}")
