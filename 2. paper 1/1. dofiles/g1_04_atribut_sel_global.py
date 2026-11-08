"""
g1_04_atribut_sel_global.py
---------------------------
Atribut tetap setiap sel PRIO-GRID 0,5 derajat: penduduk GHS-POP 2005, jumlah piksel daratan 2,5', negara
(Natural Earth 50m; negara dengan penduduk terbanyak di sel, lalu piksel terbanyak, aturan yang sama dengan g1_02),
dan koordinat titik tengah. Tidak ada data gempa atau luaran yang dibaca. Dipakai untuk tabel keseimbangan dan untuk
sel cincin luar (tetangga jejak yang tidak terguncang >= IV; uji P5).

Input : 00. input/usgs_comcat_global_m55_1989_2024/aux_ghspop/ghspop2005_sum_2p5min.tif,
        aux_naturalearth/ne50_negara_2p5min.tif, aux_naturalearth/ne_50m_admin_0_countries.zip
Output: 4. cleandata/global_atribut_sel.parquet (sel daratan saja); log 2. log/g1_04_atribut_sel_global.log
"""
import logging
import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio

PROJECT_ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
D = PROJECT_ROOT / "00. input" / "usgs_comcat_global_m55_1989_2024"
POP = D / "aux_ghspop" / "ghspop2005_sum_2p5min.tif"
CTRY = D / "aux_naturalearth" / "ne50_negara_2p5min.tif"
NE_ZIP = D / "aux_naturalearth" / "ne_50m_admin_0_countries.zip"
OUT = PROJECT_ROOT / "4. cleandata" / "global_atribut_sel.parquet"
logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(PROJECT_ROOT / "2. log" / "g1_04_atribut_sel_global.log", mode="w"),
                              logging.StreamHandler(sys.stdout)])
log = logging.getLogger("g1_04")


def main() -> None:
    with rasterio.open(POP) as r:
        pop = r.read(1).astype("float64")
        gt = r.transform.to_gdal()
    pop[pop < 0] = 0
    with rasterio.open(CTRY) as r:
        cty = r.read(1).astype("int64")
    NY, NX = pop.shape
    RES = gt[1]
    k = int(round(0.5 / RES))
    assert abs(gt[0] + 180) < 1e-6 and abs(gt[3] - 90) < 1e-6 and NX == 720 * k and NY == 360 * k, (gt, pop.shape)
    rows = np.arange(NY)
    cols = np.arange(NX)
    lat = 90 - (rows + 0.5) * RES
    lon = -180 + (cols + 0.5) * RES
    G = (np.floor((lat[:, None] + 90) / 0.5).astype(int) * 720 + np.floor((lon[None, :] + 180) / 0.5).astype(int) + 1)
    land = cty > 0
    df = pd.DataFrame(dict(gid=G[land], p=pop[land], c=cty[land]))
    A = df.groupby("gid").agg(pop=("p", "sum"), px_land=("p", "size"))
    cp = df.groupby(["gid", "c"]).agg(p=("p", "sum"), n=("p", "size")).reset_index()
    cp = cp.sort_values(["gid", "p", "n"], ascending=[True, False, False]).drop_duplicates("gid")
    ne = gpd.read_file(f"zip://{NE_ZIP}")[["NE_ID", "ADM0_A3"]]
    id2iso = dict(zip(ne.NE_ID.astype("int64"), ne.ADM0_A3))
    A = A.join(cp.set_index("gid").c.map(id2iso).rename("iso3")).reset_index()
    A["row"] = (A.gid - 1) // 720
    A["col"] = (A.gid - 1) % 720
    A["lat"] = -90 + (A.row + 0.5) * 0.5
    A["lon"] = -180 + (A.col + 0.5) * 0.5
    A["land_share"] = A.px_land / (k * k)
    assert A.gid.is_unique and A.iso3.notna().mean() > 0.99
    A.to_parquet(OUT, index=False)
    log.info(f"Output {OUT.name}: {len(A):,} land cells; population {A['pop'].sum() / 1e9:.2f} bn; "
             f"cells without iso3 {int(A.iso3.isna().sum())}")


if __name__ == "__main__":
    main()
