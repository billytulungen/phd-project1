"""
118_ntl_village.py
------------------
Rata-rata cahaya malam per desa sampel per tahun, dari harmonisasi DMSP-VIIRS
Li dkk. (DN 0-63, 1992-2024, ~1 km), untuk uji saluran ekonomi naskah WD.

Input:  /Volumes/BILLY/PhD-Archive/0. dataset/satelit/ntl_harmonisasi_li/Harmonized_DN_NTL_{tahun}_*.tif
        3. temp/peta_desa_2005.gpkg (symlink ke drive BILLY)
        4. cleandata/podes_mmi_p2005_b2005.dta (in_sample, id_parent_2005)
Output: 3. temp/ntl_village_year.csv (id_parent_2005, year, ntl, npix)

Notes:
  - Poligon dirasterisasi sekali ke grid NTL (piksel masuk bila pusatnya di
    dalam poligon); rata-rata per desa dihitung dengan bincount. Desa yang lebih
    kecil dari satu piksel memakai nilai piksel di titik representatifnya
    (npix = 0 menandai kasus ini).
  - Keluaran memuat ID desa dan tetap di 3. temp (lokal, terbatas).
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
NTL_DIR = Path("/Volumes/BILLY/PhD-Archive/0. dataset/satelit/ntl_harmonisasi_li")
assert NTL_DIR.exists(), "drive BILLY tidak terpasang"

panel = pd.read_stata(PROJECT_ROOT / "4. cleandata" / "podes_mmi_p2005_b2005.dta",
                      columns=["id_parent_2005", "in_sample"])
ids = set(panel.loc[panel.in_sample == 1, "id_parent_2005"].astype(str).str.zfill(10))
vil = gpd.read_file(PROJECT_ROOT / "3. temp" / "peta_desa_2005.gpkg")[["id_parent_2005", "geometry"]]
vil["id_parent_2005"] = vil["id_parent_2005"].astype(str).str.zfill(10)
vil = vil[vil.id_parent_2005.isin(ids)].reset_index(drop=True)
if vil.crs is None or vil.crs.to_epsg() != 4326:
    vil = vil.set_crs(epsg=4326) if vil.crs is None else vil.to_crs(epsg=4326)
log.info(f"desa sampel dengan poligon: {len(vil):,} dari {len(ids):,}")
assert len(vil) / len(ids) > 0.95

files = {int(Path(f).name.split("_")[3]): f
         for f in glob.glob(str(NTL_DIR / "Harmonized_DN_NTL_*_*.tif"))}
years = sorted(files)
log.info(f"tahun NTL: {years[0]}-{years[-1]} ({len(years)})")

code = np.arange(1, len(vil) + 1, dtype=np.int32)
pts = vil.geometry.representative_point()
_cache = {}


def zones(transform, shape):
    """Rasterisasi poligon ke satu grid (disimpan per grid, karena grid 2009+ berbeda)."""
    key = (tuple(transform), shape)
    if key not in _cache:
        grid = features.rasterize(zip(vil.geometry, code), out_shape=shape, transform=transform,
                                  fill=0, dtype="int32", all_touched=False)
        npix = np.bincount(grid.ravel(), minlength=len(vil) + 1)[1:]
        rows, cols = rasterio.transform.rowcol(transform, pts.x.values, pts.y.values)
        rows = np.clip(rows, 0, shape[0] - 1)
        cols = np.clip(cols, 0, shape[1] - 1)
        _cache[key] = (grid, npix, rows, cols)
        log.info(f"grid baru {shape}: desa tanpa pusat piksel {(npix == 0).sum():,}")
    return _cache[key]


out = []
for y in years:
    with rasterio.open(files[y]) as r:
        a = r.read(1).astype(np.float64)
        grid, npix, rows, cols = zones(r.transform, r.shape)
    s_ = np.bincount(grid.ravel(), weights=a.ravel(), minlength=len(vil) + 1)[1:]
    mean = np.where(npix > 0, s_ / np.maximum(npix, 1), a[rows, cols])
    out.append(pd.DataFrame({"id_parent_2005": vil.id_parent_2005, "year": y,
                             "ntl": mean, "npix": npix}))
    log.info(f"{y}: rerata DN {mean.mean():.2f}, desa >0: {(mean > 0).mean():.1%}")
res = pd.concat(out, ignore_index=True)
op = PROJECT_ROOT / "3. temp" / "ntl_village_year.csv"
res.to_csv(op, index=False)
log.info(f"Saved: {op} ({len(res):,} baris)")
