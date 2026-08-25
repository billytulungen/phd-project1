"""
zz_fable2a_zonal_2004aceh.py  (READ-ONLY diagnostic, fable2a audit)
Dropout check on the coarse 0.0333-deg mega-event rasters:
2004-12-26 Aceh M9.1 (official20041226005853450_30) and
2005-03-28 Nias M8.6 (official20050328160936530_30).
Same method as zz_fable2a_zonal_spotcheck.py.
"""
import os
import numpy as np
import pandas as pd
import geopandas as gpd
from rasterstats import zonal_stats
import rasterio
import warnings
warnings.filterwarnings("ignore")

ROOT = "/Users/billytulungen/PhD Project/2. paper 1"
BASE = os.environ.get("SHAKEMAP_ROOT", "/Users/billytulungen/PhD Project/0. dataset/gis/gempa bumi/gempa bumi exposure")
EVENTS = {
    "official20041226005853450_30": f"{BASE}/2000an/2004/official20041226005853450_30/mmi_mean.flt",
    "official20050328160936530_30": f"{BASE}/2000an/2005/official20050328160936530_30/mmi_mean.flt",
}

peta = gpd.read_file(f"{ROOT}/3. temp/peta_desa_2005.gpkg", layer="peta_desa_2005")
peta["id_parent_2005"] = peta["id_parent_2005"].astype(str).str.zfill(10)
if peta.crs is None:
    peta = peta.set_crs("EPSG:4326")
elif peta.crs.to_epsg() != 4326:
    peta = peta.to_crs("EPSG:4326")
valid = peta.geometry.notna() & ~peta.geometry.is_empty & peta.geometry.is_valid
peta = peta[valid].copy()

ev_csv = pd.read_csv(f"{ROOT}/3. temp/mmi_event_native_b2005.csv",
                     dtype={"id_parent_2005": str})

for ev, rp in EVENTS.items():
    print(f"\n================ {ev} ================")
    with rasterio.open(rp) as src:
        nodata = float(src.nodata) if src.nodata is not None else 999.0
        b = src.bounds
        px = abs(src.transform.a)
    print(f"pixel={px:.5f} deg  nodata={nodata}  bounds={tuple(round(x,2) for x in b)}")
    pb = peta.geometry.bounds
    mask = ((pb["maxx"] >= b.left) & (pb["minx"] <= b.right) &
            (pb["maxy"] >= b.bottom) & (pb["miny"] <= b.top))
    loc = peta[mask]
    print(f"villages with bbox overlapping raster: {len(loc):,}")

    zs_def = zonal_stats(loc, rp, stats=["mean", "count", "max"], nodata=nodata)
    zs_at  = zonal_stats(loc, rp, stats=["mean", "count"], nodata=nodata, all_touched=True)
    df = pd.DataFrame({
        "id": loc["id_parent_2005"].values,
        "mean_def": [s["mean"] for s in zs_def],
        "cnt_def":  [s["count"] for s in zs_def],
        "mean_at":  [s["mean"] for s in zs_at],
        "cnt_at":   [s["count"] for s in zs_at],
    })
    covered_def = df["cnt_def"] > 0
    dropped = (~covered_def) & (df["cnt_at"] > 0)
    print(f"count==0 under production call: {(~covered_def).sum():,}; "
          f"covered under all_touched: {dropped.sum():,}")
    print(f"dropped with all_touched mean>=5: {(dropped & (df['mean_at']>=5)).sum():,}  "
          f">=6: {(dropped & (df['mean_at']>=6)).sum():,}")
    print(f"treated (mean_def>=6) among covered: {(covered_def & (df['mean_def']>=6)).sum():,}")

    live = ev_csv[ev_csv["event_id"] == ev]
    print(f"live CSV rows for this event: {len(live):,}  (recomputed covered={covered_def.sum():,})")
