"""Zonal statistics Vs30 per desa, dari grid provinsial GMT/NetCDF 2022.

KENAPA INI PERLU. Uji kondisi tapak yang ada (83_onset_site_conditions) bersandar
pada residu MMI dikurangi MMI-dari-PGA di dalam produk ShakeMap. Itu BUKAN
amplifikasi tapak: grid PGA ShakeMap sendiri sudah dikoreksi Vs30 oleh USGS,
sehingga residunya adalah residu konversi GMICE plus laporan DYFI. Grid provinsial
ini sumber Vs30 yang INDEPENDEN dari ShakeMap, jadi untuk pertama kalinya kondisi
tapak bisa diuji, bukan sekadar konsistensi internal produk USGS.

Sumber : 0. dataset/VS30_PROVINCIAL_GRD_2022/*.grd  (NetCDF, EPSG:4326, ~247 m)
Keluar : 4. cleandata/vs30_village.csv  (id_parent_2005, vs30_mean, vs30_min,
         vs30_max, vs30_n_pixel, vs30_source_grid)
"""
import sys, logging, warnings
from pathlib import Path
import geopandas as gpd
import pandas as pd
import numpy as np
import rasterio
from rasterstats import zonal_stats

warnings.filterwarnings("ignore", category=RuntimeWarning)
logging.basicConfig(level=logging.INFO, format="%(message)s")
log = logging.getLogger()

ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
VS30 = Path("/Users/billytulungen/PhD Project/0. dataset/VS30_PROVINCIAL_GRD_2022")
PETA = ROOT / "3. temp/peta_desa_2005.gpkg"
OUT = ROOT / "4. cleandata/vs30_village.csv"

if not VS30.is_dir():
    sys.exit(f"ERROR: grid Vs30 tidak terbaca: {VS30}\n"
             "  Drive eksternal BILLY kemungkinan tidak ter-mount.")

grids = sorted(VS30.glob("*.grd"))
log.info(f"grid Vs30 : {len(grids)} berkas")
desa = gpd.read_file(PETA, layer="peta_desa_2005")
log.info(f"poligon   : {len(desa):,} desa, crs {desa.crs}")
desa = desa[["id_parent_2005", "geometry"]].copy()
desa["_bx"] = desa.geometry.bounds.minx
desa["_by"] = desa.geometry.bounds.miny
desa["_BX"] = desa.geometry.bounds.maxx
desa["_BY"] = desa.geometry.bounds.maxy

best = {}          # id -> (n_pixel, mean, min, max, grid)
# Batas kewajaran Vs30. Sebagian grid (Riau, Kepulauan Riau, Bangka-Belitung)
# memakai sentinel float raksasa, terukur sekitar 2,24e36, bukan NaN, sehingga
# lolos dari nodata=nan dan menghasilkan rata-rata tak hingga untuk 1.145 desa
# pada percobaan pertama. Rentang di bawah menutup sentinel apa pun tanpa perlu
# menebak nilainya: Vs30 fisik tidak pernah di luar sini.
VS_LO, VS_HI = 50.0, 3000.0
n_masked = 0
for gi, g in enumerate(grids, 1):
    with rasterio.open(g) as src:
        b = src.bounds
        arr = src.read(1).astype("float64")
        aff = src.transform
    bad = ~np.isfinite(arr) | (arr < VS_LO) | (arr > VS_HI)
    n_masked += int(bad.sum())
    arr[bad] = np.nan
    # hanya desa yang bbox-nya beririsan dengan grid ini
    sel = desa[(desa._BX >= b.left) & (desa._bx <= b.right) &
               (desa._BY >= b.bottom) & (desa._by <= b.top)]
    if sel.empty:
        continue
    stats = zonal_stats(sel.geometry, arr, affine=aff,
                        stats=["mean", "min", "max", "count"],
                        all_touched=True, nodata=np.nan)
    hit = 0
    for rid, st in zip(sel.id_parent_2005.values, stats):
        n = st.get("count") or 0
        if n == 0 or st.get("mean") is None:
            continue
        hit += 1
        # kalau satu desa kena beberapa grid, ambil yang piksel validnya terbanyak
        if rid not in best or n > best[rid][0]:
            best[rid] = (n, st["mean"], st["min"], st["max"], g.name)
    log.info(f"  [{gi:2d}/{len(grids)}] {g.name:<48} kandidat {len(sel):>6,}  terisi {hit:>6,}")

df = pd.DataFrame(
    [(k, v[1], v[2], v[3], v[0], v[4]) for k, v in best.items()],
    columns=["id_parent_2005", "vs30_mean", "vs30_min", "vs30_max",
             "vs30_n_pixel", "vs30_source_grid"])
df = df.sort_values("id_parent_2005")
OUT.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(OUT, index=False)

log.info("")
log.info(f"desa dengan Vs30      : {len(df):,} dari {len(desa):,} "
         f"({100*len(df)/len(desa):.1f} persen)")
log.info(f"Vs30 mean  p10/p50/p90: {df.vs30_mean.quantile(.1):.0f} / "
         f"{df.vs30_mean.quantile(.5):.0f} / {df.vs30_mean.quantile(.9):.0f} m/s")
log.info(f"rentang               : {df.vs30_mean.min():.0f} sampai {df.vs30_mean.max():.0f} m/s")
log.info(f"piksel ditutup sentinel: {n_masked:,}")
if not np.isfinite(df.vs30_mean).all():
    sys.exit("ERROR: masih ada vs30_mean tidak finit, sentinel belum tertutup semua")
log.info(f"ditulis               : {OUT}")
