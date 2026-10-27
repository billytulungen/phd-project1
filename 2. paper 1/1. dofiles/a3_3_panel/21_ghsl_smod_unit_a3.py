"""21_ghsl_smod_unit_a3.py  (2026-10-06)
GHS Settlement Model (GHS-SMOD R2023A, 1 km, Mollweide ESRI:54009) per a3 unit for the epochs 1990, 2000, 2010
and 2020, for the satellite mechanism test 72_poly_a3_sat_cs.do (urbanisation / settlement growth after a quake).

SMOD classes (GHSL Data Package 2023): 30 urban centre, 23 dense urban cluster, 22 semi-dense urban cluster,
21 suburban or peri-urban, 13 rural cluster, 12 low-density rural, 11 very-low-density rural, 10 water.
Per unit and epoch:
  sh_urban   share of land pixels with class >= 21 (urban cluster or centre)
  sh_settled share of land pixels with class >= 13 (rural cluster or more)
  smod_mean  mean class over land pixels (10 = water excluded)
Pixels are assigned to a unit by their centre (rasterised unit polygons on the SMOD grid). Units smaller than a
pixel get the pixel under their representative point (n_px = 0 flags them).
GHS-BUILT-S is not used: its 2010 epoch on disk lacks tiles R10_C29-C31 (Java, Bali, Nusa Tenggara and the south
of Sumatra, Kalimantan and Sulawesi), so no pre-quake epoch exists for most units.
Input : BILLY drive ghs-smod/E{1990,2000,2010,2020}/*.tif, 4. cleandata/peta_satuan_a3.gpkg, panel_poly2005_a3.dta
Output: 4. cleandata/smod_unit_epoch_a3.csv (unit_id2005, epoch, sh_urban, sh_settled, smod_mean, n_px)
"""
import logging
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
from rasterio import features, windows

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S")
log = logging.getLogger(__name__)

PROJECT_ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
SMOD = Path("/Volumes/BILLY/PhD-Archive/0. dataset/gis/ghs-smod")
OUT = PROJECT_ROOT / "4. cleandata" / "smod_unit_epoch_a3.csv"
EPOCHS = (1990, 2000, 2010, 2020)
NODATA = -200

assert SMOD.exists(), "BILLY drive not mounted: GHS-SMOD rasters missing"
panel = pd.read_stata(PROJECT_ROOT / "4. cleandata" / "panel_poly2005_a3.dta", columns=["id_parent_2005"])
units = set(panel.id_parent_2005)
U = gpd.read_file(PROJECT_ROOT / "4. cleandata" / "peta_satuan_a3.gpkg")
U = U[U.unit_id2005.isin(units)].reset_index(drop=True)
assert U.unit_id2005.is_unique and len(U) == len(units), (len(U), len(units))
log.info(f"units: {len(U):,}")
U["code"] = np.arange(1, len(U) + 1, dtype="int32")

out = []
for ep in EPOCHS:
    tif = SMOD / f"E{ep}" / f"GHS_SMOD_E{ep}_GLOBE_R2023A_54009_1000_V2_0.tif"
    with rasterio.open(tif) as r:
        Um = U.to_crs(r.crs)
        win = windows.from_bounds(*Um.total_bounds, transform=r.transform).round_offsets().round_lengths()
        win = win.intersection(windows.Window(0, 0, r.width, r.height))
        a = r.read(1, window=win)
        tr = r.window_transform(win)
    lab = features.rasterize(zip(Um.geometry, Um.code), out_shape=a.shape, transform=tr, fill=0, dtype="int32")
    m = (lab > 0) & (a != NODATA) & (a != 10)
    df = pd.DataFrame({"code": lab[m], "c": a[m]})
    g = df.groupby("code").c
    S = pd.DataFrame({"sh_urban": g.apply(lambda x: (x >= 21).mean()), "sh_settled": g.apply(lambda x: (x >= 13).mean()),
                      "smod_mean": g.mean(), "n_px": g.size()})
    # units with no pixel centre inside: pixel under the representative point
    miss = Um[~Um.code.isin(S.index)]
    pt = miss.representative_point()
    rows, cols = rasterio.transform.rowcol(tr, pt.x.values, pt.y.values)
    rows, cols = np.clip(rows, 0, a.shape[0] - 1), np.clip(cols, 0, a.shape[1] - 1)
    v = a[rows, cols].astype(float)
    v[(v == NODATA) | (v == 10)] = np.nan
    S2 = pd.DataFrame({"sh_urban": np.where(np.isnan(v), np.nan, (v >= 21).astype(float)),
                       "sh_settled": np.where(np.isnan(v), np.nan, (v >= 13).astype(float)),
                       "smod_mean": v, "n_px": 0}, index=miss.code.values)
    S = pd.concat([S, S2])
    S = U[["code", "unit_id2005"]].merge(S, left_on="code", right_index=True, how="left").drop(columns="code")
    S["epoch"] = ep
    log.info(f"{ep}: units with pixel centres {int((S.n_px > 0).sum()):,}, point fallback {len(miss):,}, "
             f"missing {int(S.sh_urban.isna().sum()):,} | mean urban share {S.sh_urban.mean():.4f}, "
             f"settled share {S.sh_settled.mean():.4f}")
    out.append(S)

R = pd.concat(out, ignore_index=True)
assert len(R) == len(U) * len(EPOCHS)
R.to_csv(OUT, index=False, encoding="utf-8")
assert OUT.exists()
log.info(f"saved {OUT} ({len(R):,} rows)")
log.info("mean shares by epoch:\n" + R.groupby("epoch")[["sh_urban", "sh_settled", "smod_mean"]].mean().round(4).to_string())
