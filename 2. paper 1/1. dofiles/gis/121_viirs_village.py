"""
121_viirs_village.py
--------------------
Rata-rata radiansi VIIRS tahunan (NOAA/EOG VNL; V21 2013-2021, V22 2022-2025;
satu sensor) per desa sampel per tahun, untuk memeriksa ulang hasil cahaya
malam harmonisasi Li (118/119) tanpa melintasi pergantian sensor DMSP-VIIRS.

Input:  /Volumes/BILLY/PhD-Archive/0. dataset/satelit/gee/viirs_tahunan/viirs_tahunan_{tahun}.tif
        (band 1 average, 2 average_masked, 3 median, 4 median_masked, 5 cf_cvg; nW/cm2/sr)
        3. temp/peta_desa_2005.gpkg (symlink ke drive BILLY)
        4. cleandata/podes_mmi_p2005_b2005.dta (in_sample, id_parent_2005)
Output: 3. temp/viirs_village_year.csv (id_parent_2005, year, rad_avg, rad_masked, npix)

Notes:
  - Rata-rata atas piksel yang pusatnya di dalam poligon; piksel nodata (-9999)
    dikeluarkan. Desa lebih kecil dari satu piksel memakai titik representatif.
  - average_masked adalah versi NOAA yang latar redup dan cahaya sesaat sudah
    di-nol-kan; itu ukuran utama. average (tanpa masker) sebagai pembanding.
"""
import glob
import logging
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
from rasterio import features

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s",
                    datefmt="%H:%M:%S")
log = logging.getLogger(__name__)

PROJECT_ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
V_DIR = Path("/Volumes/BILLY/PhD-Archive/0. dataset/satelit/gee/viirs_tahunan")
assert V_DIR.exists(), "drive BILLY tidak terpasang"
NODATA = -9999.0

panel = pd.read_stata(PROJECT_ROOT / "4. cleandata" / "podes_mmi_p2005_b2005.dta",
                      columns=["id_parent_2005", "in_sample"])
ids = set(panel.loc[panel.in_sample == 1, "id_parent_2005"].astype(str).str.zfill(10))
vil = gpd.read_file(PROJECT_ROOT / "3. temp" / "peta_desa_2005.gpkg")[["id_parent_2005", "geometry"]]
vil["id_parent_2005"] = vil["id_parent_2005"].astype(str).str.zfill(10)
vil = vil[vil.id_parent_2005.isin(ids)].reset_index(drop=True)
if vil.crs is None:
    vil = vil.set_crs(epsg=4326)
elif vil.crs.to_epsg() != 4326:
    vil = vil.to_crs(epsg=4326)
log.info(f"desa sampel dengan poligon: {len(vil):,} dari {len(ids):,}")
assert len(vil) / len(ids) > 0.95

files = {int(Path(f).stem.split("_")[-1]): f for f in glob.glob(str(V_DIR / "viirs_tahunan_*.tif"))}
years = sorted(files)
log.info(f"tahun VIIRS: {years[0]}-{years[-1]} ({len(years)})")

code = np.arange(1, len(vil) + 1, dtype=np.int32)
pts = vil.geometry.representative_point()
with rasterio.open(files[years[0]]) as r0:
    transform, shape = r0.transform, r0.shape
grid = features.rasterize(zip(vil.geometry, code), out_shape=shape, transform=transform,
                          fill=0, dtype="int32", all_touched=False).ravel()
rows, cols = rasterio.transform.rowcol(transform, pts.x.values, pts.y.values)
rows = np.clip(rows, 0, shape[0] - 1)
cols = np.clip(cols, 0, shape[1] - 1)
log.info(f"desa tanpa pusat piksel (pakai titik): {(np.bincount(grid, minlength=len(vil)+1)[1:] == 0).sum():,}")


def village_mean(a: np.ndarray) -> tuple:
    """Rata-rata per desa atas piksel valid; desa tanpa piksel valid memakai titik."""
    flat = a.ravel()
    ok = flat != NODATA
    n = np.bincount(grid[ok], minlength=len(vil) + 1)[1:]
    s = np.bincount(grid[ok], weights=flat[ok], minlength=len(vil) + 1)[1:]
    pt = a[rows, cols]
    pt = np.where(pt == NODATA, np.nan, pt)
    return np.where(n > 0, s / np.maximum(n, 1), pt), n


out = []
for y in years:
    with rasterio.open(files[y]) as r:
        assert r.shape == shape and r.transform == transform, f"grid berbeda {y}"
        avg = r.read(1).astype(np.float64)
        msk = r.read(2).astype(np.float64)
    m_avg, n = village_mean(avg)
    m_msk, _ = village_mean(msk)
    out.append(pd.DataFrame({"id_parent_2005": vil.id_parent_2005, "year": y,
                             "rad_avg": m_avg, "rad_masked": m_msk, "npix": n}))
    log.info(f"{y}: rerata masked {np.nanmean(m_msk):.3f}, desa >0: {(m_msk > 0).mean():.1%}, "
             f"hilang: {np.isnan(m_msk).mean():.2%}")
res = pd.concat(out, ignore_index=True)
op = PROJECT_ROOT / "3. temp" / "viirs_village_year.csv"
res.to_csv(op, index=False)
log.info(f"Saved: {op} ({len(res):,} baris)")
