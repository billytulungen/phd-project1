"""
zz_fable2a_zonal_spotcheck.py  (READ-ONLY diagnostic, fable2a audit)
Replicates the production zonal_stats call on 3 events (Yogyakarta 2006 usp000ej1c,
Padang 2009 usp000h237, Pidie Jaya 2016 us10007ghm) and quantifies:
 A. villages inside the raster bbox that yield count==0 under the production call
    (all_touched=False default) but are covered under all_touched=True  -> silent dropouts
 B. among dropouts: how many would be MMI>=6 (false untreated)
 C. within-village pixel spread (max-mean) and share with pixel-max>=6 but mean<6
 D. reproduction check: computed means vs live mmi_event_native_b2005.csv
 E. village size vs pixel size (share of polygons smaller than one pixel)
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
    "usp000ej1c": f"{BASE}/2000an/2006/usp000ej1c/mmi_mean.flt",
    "usp000h237": f"{BASE}/2000an/2009/usp000h237/mmi_mean.flt",
    "us10007ghm": f"{BASE}/2010an/2016/us10007ghm/mmi_mean.flt",
}

peta = gpd.read_file(f"{ROOT}/3. temp/peta_desa_2005.gpkg", layer="peta_desa_2005")
peta["id_parent_2005"] = peta["id_parent_2005"].astype(str).str.zfill(10)
if peta.crs is None:
    peta = peta.set_crs("EPSG:4326")
elif peta.crs.to_epsg() != 4326:
    peta = peta.to_crs("EPSG:4326")
valid = peta.geometry.notna() & ~peta.geometry.is_empty & peta.geometry.is_valid
peta = peta[valid].copy()
print(f"villages (valid geom): {len(peta):,}")

# E: village area vs pixel area (use equal-area projection)
area_km2 = peta.to_crs("EPSG:6933").area / 1e6
for px_deg in (0.00833, 0.01667, 0.03333):
    px_km2 = (px_deg * 111.32) ** 2  # near equator approx
    share = (area_km2 < px_km2).mean()
    print(f"pixel {px_deg:.5f} deg (~{px_km2:.2f} km2): villages smaller than 1 pixel = "
          f"{share:.1%} ({int((area_km2 < px_km2).sum()):,})")

ev_csv = pd.read_csv(f"{ROOT}/3. temp/mmi_event_native_b2005.csv",
                     dtype={"id_parent_2005": str})

for ev, rp in EVENTS.items():
    print(f"\n================ {ev} ================")
    with rasterio.open(rp) as src:
        nodata = float(src.nodata) if src.nodata is not None else 999.0
        b = src.bounds
        px = abs(src.transform.a)
    print(f"pixel={px:.5f} deg  nodata={nodata}")
    pb = peta.geometry.bounds
    mask = ((pb["maxx"] >= b.left) & (pb["minx"] <= b.right) &
            (pb["maxy"] >= b.bottom) & (pb["miny"] <= b.top))
    loc = peta[mask]
    print(f"villages with bbox overlapping raster: {len(loc):,}")

    zs_def = zonal_stats(loc, rp, stats=["mean", "count", "min", "max", "std"], nodata=nodata)
    zs_at  = zonal_stats(loc, rp, stats=["mean", "count"], nodata=nodata, all_touched=True)

    df = pd.DataFrame({
        "id": loc["id_parent_2005"].values,
        "mean_def": [s["mean"] for s in zs_def],
        "cnt_def":  [s["count"] for s in zs_def],
        "max_def":  [s["max"] for s in zs_def],
        "std_def":  [s["std"] for s in zs_def],
        "mean_at":  [s["mean"] for s in zs_at],
        "cnt_at":   [s["count"] for s in zs_at],
    })
    covered_def = df["cnt_def"] > 0
    covered_at  = df["cnt_at"] > 0
    dropped = (~covered_def) & covered_at
    print(f"count==0 under production call: {(~covered_def).sum():,} "
          f"of which covered under all_touched: {dropped.sum():,}")
    d6_lost = dropped & (df["mean_at"] >= 6)
    d5_lost = dropped & (df["mean_at"] >= 5)
    print(f"dropped villages with all_touched mean>=5: {d5_lost.sum():,}  >=6: {d6_lost.sum():,}")

    sub = df[covered_def].copy()
    spread = sub["max_def"] - sub["mean_def"]
    print(f"within-village spread (max-mean): p50={spread.median():.3f} "
          f"p90={spread.quantile(.9):.3f} p99={spread.quantile(.99):.3f} max={spread.max():.3f}")
    cons = (sub["max_def"] >= 6) & (sub["mean_def"] < 6)
    n_mean6 = (sub["mean_def"] >= 6).sum()
    print(f"villages mean>=6 (treated): {n_mean6:,}; pixel-max>=6 but mean<6: {cons.sum():,} "
          f"(conservatism margin = +{cons.sum()/max(n_mean6,1):.1%} villages if max rule)")

    # D: reproduce production CSV
    live = ev_csv[ev_csv["event_id"] == ev][["id_parent_2005", "mmi_mean_event"]]
    m = sub.merge(live, left_on="id", right_on="id_parent_2005", how="outer", indicator=True)
    both = m[m["_merge"] == "both"]
    diff = (both["mean_def"] - both["mmi_mean_event"]).abs()
    print(f"live CSV rows={len(live):,}  recomputed covered={covered_def.sum():,}  "
          f"matched={len(both):,}  max|diff|={diff.max():.6f}")
    print(f"in CSV only: {(m['_merge']=='right_only').sum():,}   "
          f"recomputed only: {(m['_merge']=='left_only').sum():,}")
EOF = None
