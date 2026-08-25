"""
zz_fable2a_pga2012_units.py  (READ-ONLY diagnostic, fable2a audit)
Determine the units of the 2012 official pga_mean.flt (vmax=848 as '%g' is implausible).
Compare raster values against pga.shp contour PARAMVALUE (documented to be in g for
validated events) at the contour locations. Also scan ALL positive-valued ('linear')
PGA rasters for a max > 150 (implausible as %g) to find other suspect rasters.
Also: scan the 349 nodata=None MMI rasters for out-of-scale values.
"""
import os
import glob
import geopandas as gpd
import numpy as np
import rasterio

EV = (os.environ.get("SHAKEMAP_ROOT", "/Users/billytulungen/PhD Project/0. dataset/gis/gempa bumi/gempa bumi exposure")
      "/2010an/2012/official20120411083836720_20")

shp = gpd.read_file(EV + "/pga.shp")
print("pga.shp columns:", list(shp.columns))
vcol = [c for c in shp.columns if c.upper().startswith("PARAM") or c.upper() in ("VALUE", "PGA")]
print("value col candidates:", vcol)
if vcol:
    v = shp[vcol[0]]
    print(f"pga.shp contour values: min={v.min()} max={v.max()} unique={sorted(v.unique())[:20]}")
print("shp crs:", shp.crs)

with rasterio.open(EV + "/pga_mean.flt") as src:
    a = src.read(1)
    print(f"\nraster: bounds={src.bounds} nodata={src.nodata}")
    fin = a[np.isfinite(a)]
    print(f"raster value percentiles: p1={np.percentile(fin,1):.3f} p50={np.percentile(fin,50):.3f} "
          f"p99={np.percentile(fin,99):.3f} max={fin.max():.3f}")

# sample raster at points on the max contour
big = shp.loc[shp[vcol[0]] == shp[vcol[0]].max()]
pt = big.geometry.iloc[0].representative_point()
with rasterio.open(EV + "/pga_mean.flt") as src:
    val = list(src.sample([(pt.x, pt.y)]))[0][0]
print(f"\nmax contour PARAMVALUE={big[vcol[0]].iloc[0]}  raster value at that contour={val:.3f}")
print("ratio raster/contour =", val / big[vcol[0]].iloc[0])

# --- scan all linear (positive) pga rasters for implausible max ---
print("\n=== scan all pga_mean.flt: linear rasters with max > 150 ===")
pgas = sorted(glob.glob("/Users/billytulungen/PhD Project/0. dataset/gis/gempa bumi/"
                        "gempa bumi exposure/*/*/*/pga_mean.flt"))
n_lin = n_log = 0
suspects = []
for p in pgas:
    with rasterio.open(p) as src:
        a = src.read(1)
        nd = src.nodata if src.nodata is not None else 999.0
        v = a[np.isfinite(a)]
        v = v[v != nd]
        if not v.size:
            continue
        if v.min() < -0.5:
            n_log += 1
        else:
            n_lin += 1
            if v.max() > 150:
                suspects.append((p.split("/")[-2], p.split("/")[-3], float(v.max())))
print(f"log-scale rasters: {n_log}   linear rasters: {n_lin}")
print(f"linear rasters with max>150 (implausible %g): {len(suspects)}")
for ev, yr, m in suspects[:20]:
    print(f"  {yr} {ev}  max={m:.1f}")

# --- scan the None-nodata MMI rasters for out-of-scale values ---
print("\n=== scan nodata=None MMI rasters for values outside [0,12] ===")
mmis = sorted(glob.glob("/Users/billytulungen/PhD Project/0. dataset/gis/gempa bumi/"
                        "gempa bumi exposure/*/*/*/mmi_mean.flt"))
n_none = 0
n_bad = 0
for p in mmis:
    with rasterio.open(p) as src:
        if src.nodata is not None:
            continue
        n_none += 1
        a = src.read(1)
        v = a[np.isfinite(a)]
        v = v[v != 999.0]
        if v.size and (v.min() < 0 or v.max() > 12):
            n_bad += 1
            print(f"  OUT: {p} min={v.min():.2f} max={v.max():.2f}")
print(f"nodata=None MMI rasters: {n_none}; out-of-scale: {n_bad}")
