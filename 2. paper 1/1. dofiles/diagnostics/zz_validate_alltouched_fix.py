"""
zz_validate_alltouched_fix.py
-----------------------------
Gate the 47-minute rebuild: on a handful of decisive events, compare the OLD
overlay (zonal_stats default, pixel centres, drop-if-count-0) against three
candidates, before committing to a full re-run.

  old            : zonal_stats default            <- the defect
  all_touched    : zonal_stats all_touched=True   <- the naive fix, biased UP
  supersample K5 : the implemented fix            <- area-weighted, no dropout
  point          : representative-point sample    <- reference for tiny villages

What matters is not the mean MMI but how many villages cross MMI>=VI, because
that is the treatment. Run read-only; writes nothing the pipeline consumes.
"""
import os
import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
from affine import Affine
from rasterstats import zonal_stats

ROOT = Path(os.environ.get("PROJECT_ROOT", "/Users/billytulungen/PhD Project/2. paper 1"))
GIS = Path(os.environ.get("SHAKEMAP_ROOT", "/Users/billytulungen/PhD Project/0. dataset/gis/gempa bumi/gempa bumi exposure"))
K = 5

EVENTS = [
    ("2000an/2004/official20041226005853450_30", "Aceh 2004 M9.1"),
    ("2000an/2005/official20050328160936530_30", "Nias 2005 M8.6"),
    ("2000an/2009/usp000h237",                   "Padang 2009 M7.6"),
    ("2010an/2016/us10004u1y",                   "SW Sumatra 2016 M7.8"),
]

peta = gpd.read_file(ROOT / "3. temp/peta_desa_2005.gpkg", layer="peta_desa_2005")
peta = peta[peta.geometry.notna() & ~peta.geometry.is_empty & peta.geometry.is_valid]
if peta.crs is None:
    peta = peta.set_crs("EPSG:4326")
elif peta.crs.to_epsg() != 4326:
    peta = peta.to_crs("EPSG:4326")
peta["id_parent_2005"] = peta["id_parent_2005"].astype(str).str.zfill(10)
print(f"villages: {len(peta):,}\n")


def find_raster(frag: str):
    p = GIS / frag / "mmi_mean.flt"
    if p.exists():
        return p
    parent = (GIS / frag).parent
    if parent.exists():
        for d in parent.iterdir():
            if d.is_dir() and (d / "mmi_mean.flt").exists() and frag.split("/")[-1] in d.name:
                return d / "mmi_mean.flt"
    return None


print(f"{'event':24s} {'method':16s} {'n_villages':>10s} {'MMI>=VI':>9s} {'MMI>=V':>8s}")
print("-" * 74)
for frag, label in EVENTS:
    rp = find_raster(frag)
    if rp is None:
        print(f"{label:24s}  raster not found ({frag})")
        continue
    with rasterio.open(str(rp)) as src:
        nod = float(src.nodata) if src.nodata is not None else 999.0
        arr = src.read(1)
        aff = src.transform
        b = src.bounds
    pb = peta.geometry.bounds
    loc = peta[(pb.maxx >= b.left) & (pb.minx <= b.right)
               & (pb.maxy >= b.bottom) & (pb.miny <= b.top)]
    if len(loc) == 0:
        print(f"{label:24s}  no village in raster bbox")
        continue

    res = {}
    st = zonal_stats(loc, arr, affine=aff, stats=["mean", "count"], nodata=nod)
    res["old"] = np.array([s["mean"] if s["mean"] is not None and s["count"]
                           else np.nan for s in st], dtype=float)
    st = zonal_stats(loc, arr, affine=aff, stats=["mean", "count"], nodata=nod,
                     all_touched=True)
    res["all_touched"] = np.array([s["mean"] if s["mean"] is not None and s["count"]
                                   else np.nan for s in st], dtype=float)
    k = K
    while k > 1 and arr.size * k * k > 60_000_000:
        k -= 1
    au = np.repeat(np.repeat(arr, k, axis=0), k, axis=1)
    afu = Affine(aff.a / k, aff.b, aff.c, aff.d, aff.e / k, aff.f)
    st = zonal_stats(loc, au, affine=afu, stats=["mean", "count"], nodata=nod)
    res[f"supersample K{k}"] = np.array([s["mean"] if s["mean"] is not None and s["count"]
                                         else np.nan for s in st], dtype=float)
    pts = loc.geometry.representative_point()
    with rasterio.open(str(rp)) as src:
        pv = np.array([v[0] for v in src.sample([(p.x, p.y) for p in pts])], dtype=float)
    pv[pv == nod] = np.nan
    res["point"] = pv

    for m, v in res.items():
        ok = ~np.isnan(v)
        print(f"{label:24s} {m:16s} {ok.sum():10,} "
              f"{int(np.nansum(v >= 6)):9,} {int(np.nansum(v >= 5)):8,}")
    print("-" * 74)

print("\nREADING: 'old' vs 'supersample' on MMI>=VI is the treatment that the")
print("defect was discarding. 'all_touched' should sit ABOVE supersample; if it")
print("does, the naive fix would have over-corrected and supersampling is right.")
