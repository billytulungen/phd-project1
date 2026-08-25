#!/usr/bin/env python3
"""zonal_mmi_2025.py  (2026-08-24, revisi 2)

Zonal statistics MMI untuk event 2025 SAJA, atas poligon desa batas 2003.
Implementasi menyalin sample_raster_zonal_stats() dari
replication_package/code/gis/04a_mmi_spatial_join_native.py agar hasilnya
sebanding dengan MMI historis paper. Dua hal yang WAJIB sama:
  - nodata dibaca dari raster (ShakeMap memakai 999.0, bukan -9999)
  - poligon disaring ke bbox raster dulu; ShakeMap hanya mencakup area lokal

Skrip terpisah, bukan mengubah 04a: skrip itu menghasilkan MMI historis yang
mendasari seluruh angka Paper 1, dan katalog USGS direvisi seiring waktu.
Output: 3. temp/mmi_annual_2025_only.csv
"""
import os
import warnings
from pathlib import Path
import pandas as pd, geopandas as gpd, numpy as np, rasterio
warnings.filterwarnings("ignore")
from rasterstats import zonal_stats

ROOT = Path(os.environ.get("PROJECT_ROOT", "/Users/billytulungen/PhD Project/2. paper 1"))
GIS  = Path(os.environ.get("SHAKEMAP_ROOT", "/Users/billytulungen/PhD Project/0. dataset/gis/gempa bumi/gempa bumi exposure"))
OUT  = ROOT / "3. temp/mmi_annual_2025_only.csv"
YEAR = 2025

cat = pd.read_csv(ROOT / "00. rawdata/Earthquake/usgs_earthquakes_indonesia_EXT.csv")
cat["yr"] = pd.to_datetime(cat.time, errors="coerce", format="mixed", utc=True).dt.year
folders = {p.name: p for p in (GIS / "2020an" / str(YEAR)).iterdir() if p.is_dir()}
ev = cat[(cat.yr == YEAR) & cat.id.isin(folders)]
print(f"event {YEAR} dgn raster: {len(ev)}", flush=True)

peta = gpd.read_file(ROOT / "3. temp/peta_desa_2003.gpkg")
pb = peta.geometry.bounds
print(f"poligon desa: {len(peta):,}", flush=True)

acc = {}
for i, eid in enumerate(ev.id, 1):
    flt = folders[eid] / "mmi_mean.flt"
    if not flt.exists():
        continue
    with rasterio.open(str(flt)) as src:
        nd = float(src.nodata) if src.nodata is not None else 999.0
        b = src.bounds
    m = ((pb.maxx >= b.left) & (pb.minx <= b.right) &
         (pb.maxy >= b.bottom) & (pb.miny <= b.top))
    loc = peta[m]
    if len(loc) == 0:
        continue
    st = zonal_stats(loc, str(flt), stats=["mean", "count"], nodata=nd)
    hit = 0
    for vid, s in zip(loc.id_parent_2003.astype(str), st):
        mu, ct = s.get("mean"), s.get("count")
        if mu is None or ct is None or int(ct) == 0:
            continue
        prev = acc.get(vid, (float("-inf"), 0))
        acc[vid] = (max(prev[0], float(mu)), prev[1] + 1); hit += 1
    print(f"  {i}/{len(ev)} {eid}: {len(loc):,} poligon dlm bbox, {hit:,} terkena "
          f"(kumulatif {len(acc):,})", flush=True)

d = pd.DataFrame([(k, m, n) for k, (m, n) in acc.items()],
                 columns=["id_parent_2003", "mmi_mean", "n_events_with_mmi"])
d["year"] = YEAR
for t in (5, 6, 7):
    d[f"D_mmi{t}"] = (d.mmi_mean >= t).astype(int)
d.to_csv(OUT, index=False)
print(f"\ndesa terkena {len(d):,} | MMI>=V {int(d.D_mmi5.sum())} | "
      f">=VI {int(d.D_mmi6.sum())} | >=VII {int(d.D_mmi7.sum())}")
print(f"tersimpan: {OUT}")
