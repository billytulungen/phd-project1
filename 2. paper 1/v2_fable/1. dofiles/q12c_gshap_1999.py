"""
q12c_gshap_1999.py  (v2_fable; deviation D140; DATA ONLY, no conflict outcome)
------------------
GSHAP 1999 PGA (10% in 50 years, firm soil, m/s^2; 0.1-degree global grid) at the 2011 villages and units, as the
comparator predetermined hazard map of q21. Grid points are cell centres. Villages with a polygon (q02): exact-area
mean by adaptive supersampling (as q12b); villages located only by a district centroid: value at the point; no
location: missing. Units: village-area-weighted mean over member villages with a value (q01 crosswalk, wave 2011).
Input : 0. dataset/gis/gempa bumi/peta_hazard_gshap_1999/sumber/gshpub.zip; 4. cleandata/{q02_peta_desa_2011.gpkg,
        q02_titik_desa_2011.parquet, q01_crosswalk_2011.parquet, q01_satuan_2011.parquet, q12b_hazard_pu2010_satuan.parquet}
Output: 0. dataset/gis/gempa bumi/peta_hazard_gshap_1999/gshap_pga_indonesia.tif;
        4. cleandata/q12c_gshap_{desa,satuan}.parquet; 5. output/tables/q12c/q12c_*.csv; 2. log/q12c_gshap_1999.log
"""
import hashlib
import io
import sys
import zipfile
from pathlib import Path

import rasterio  # noqa: I001
from rasterio.features import rasterize
from rasterio.transform import Affine
import geopandas as gpd
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import d00_konfig_v3 as K  # noqa: E402

V2 = HERE.parent
CLEAN, TAB = V2 / "4. cleandata", V2 / "5. output/tables/q12c"
TAB.mkdir(parents=True, exist_ok=True)
GS = V2.parent.parent / "0. dataset" / "gis" / "gempa bumi" / "peta_hazard_gshap_1999"
log = K.get_log("q12c_gshap_1999")
BOX = (93.0, 143.0, -13.0, 8.0)
RES = 0.1
TARGET_SUB, FMAX, MAXCELLS = 1000, 128, 20_000_000
CEK = []


def cek(nama, nilai, lolos, ket=""):
    CEK.append(dict(cek=nama, nilai=str(nilai), lolos=bool(lolos), keterangan=ket))
    log.info(f"CHECK {nama}: {nilai} -> {'OK' if lolos else 'FAILED'} {ket}")
    pd.DataFrame(CEK).to_csv(TAB / "q12c_cek.csv", index=False)
    assert lolos, nama


zp = GS / "sumber" / "gshpub.zip"
log.info(f"gshpub.zip sha256 {hashlib.sha256(zp.read_bytes()).hexdigest()}")
with zipfile.ZipFile(zp) as z:
    raw = z.read("GSHPUB.DAT")
d = pd.read_csv(io.BytesIO(raw), sep=r"\s+", header=None, names=["lon", "lat", "v"])
d = d[d.lon.between(BOX[0], BOX[1]) & d.lat.between(BOX[2], BOX[3])]
cek("grid 0,1 derajat", f"{np.diff(np.sort(d.lon.unique()))[:3]}", np.allclose(np.diff(np.sort(d.lon.unique())), RES))
lons, lats = np.round(np.sort(d.lon.unique()), 1), np.round(np.sort(d.lat.unique())[::-1], 1)
A = d.assign(c=np.round((d.lon - lons[0]) / RES).astype(int), r=np.round((lats[0] - d.lat) / RES).astype(int))
GRID = np.full((len(lats), len(lons)), np.nan, np.float32)
GRID[A.r, A.c] = A.v / 9.80665                                     # m/s^2 -> g
TR = Affine(RES, 0, lons[0] - RES / 2, 0, -RES, lats[0] + RES / 2)
with rasterio.open(GS / "gshap_pga_indonesia.tif", "w", driver="GTiff", width=GRID.shape[1], height=GRID.shape[0], count=1,
                   dtype="float32", crs="EPSG:4326", transform=TR, nodata=np.nan, compress="deflate") as dst:
    dst.write(GRID, 1)
    dst.set_band_description(1, "GSHAP 1999 PGA (g), 10% dalam 50 tahun, tanah keras")
log.info(f"grid {GRID.shape}, PGA g: min {np.nanmin(GRID):.3f}, median {np.nanmedian(GRID):.3f}, max {np.nanmax(GRID):.3f}")

D = gpd.read_file(CLEAN / "q02_peta_desa_2011.gpkg").reset_index(drop=True)
T = pd.read_parquet(CLEAN / "q02_titik_desa_2011.parquet")
H, W = GRID.shape
inv = ~TR
px_area = RES * RES
val = np.full(len(D), np.nan)
nsub = np.zeros(len(D), int)
for i, gm in enumerate(D.geometry.values):
    x0, y0, x1, y1 = gm.bounds
    c0, r0 = inv * (x0, y1)
    c1, r1 = inv * (x1, y0)
    c0, r0 = max(int(np.floor(c0)), 0), max(int(np.floor(r0)), 0)
    c1, r1 = min(int(np.ceil(c1)), W), min(int(np.ceil(r1)), H)
    f = int(min(FMAX, max(1, np.ceil(np.sqrt(TARGET_SUB / max(gm.area / px_area, 1e-6))))))
    f = max(1, min(f, int(np.sqrt(MAXCELLS / ((r1 - r0) * (c1 - c0))))))
    wt = TR * Affine.translation(c0, r0) * Affine.scale(1 / f)
    sub = rasterize([(gm, 1)], out_shape=((r1 - r0) * f, (c1 - c0) * f), transform=wt, fill=0, dtype="uint8")
    if sub.sum() == 0:
        sub = rasterize([(gm, 1)], out_shape=((r1 - r0) * f, (c1 - c0) * f), transform=wt, fill=0, dtype="uint8", all_touched=True)
    w = sub.reshape(r1 - r0, f, c1 - c0, f).sum((1, 3)).astype(float)
    g = GRID[r0:r1, c0:c1]
    ok = ~np.isnan(g) & (w > 0)
    if ok.any():
        val[i] = (g[ok] * w[ok]).sum() / w[ok].sum()
        nsub[i] = int(w.sum())
V = pd.DataFrame({"code2011": D.code2011.values, "gshap_pga": val, "gshap_subsel": nsub, "gshap_metode": np.where(~np.isnan(val), "luas", None)})
V = T[["code2011", "lon", "lat", "geo_src"]].merge(V, on="code2011", how="left")
need = V.gshap_pga.isna() & V.lon.notna()
cc, rr = inv * (V.loc[need, "lon"].to_numpy(), V.loc[need, "lat"].to_numpy())
cc, rr = np.floor(cc).astype(int), np.floor(rr).astype(int)
okp = (cc >= 0) & (cc < W) & (rr >= 0) & (rr < H)
idx = V.index[need][okp]
V.loc[idx, "gshap_pga"] = GRID[rr[okp], cc[okp]]
V.loc[idx[~np.isnan(GRID[rr[okp], cc[okp]])], "gshap_metode"] = "titik"
log.info("method\n" + V.groupby(["geo_src", "gshap_metode"], dropna=False).size().to_string())
loc_ = V.lon.notna()
cek("desa berlokasi tanpa nilai < 1%", f"{V.loc[loc_, 'gshap_pga'].isna().mean():.4%}", V.loc[loc_, "gshap_pga"].isna().mean() < 0.01)
V.drop(columns=["lon", "lat"]).to_parquet(CLEAN / "q12c_gshap_desa.parquet", index=False)

XW = pd.read_parquet(CLEAN / "q01_crosswalk_2011.parquet")
SAT = pd.read_parquet(CLEAN / "q01_satuan_2011.parquet")
mem = XW[(XW.wave == 2011) & XW.has_podes.astype(bool)][["code", "unit11_id"]].rename(columns={"code": "code2011"})
mem = mem.merge(V[["code2011", "gshap_pga"]], on="code2011", how="left").merge(
    D[["code2011"]].assign(luas=D.to_crs(6933).area.values / 1e6), on="code2011", how="left")
mem = mem.dropna(subset=["gshap_pga"])
mem["w"] = mem.luas.fillna(mem.luas.median())
US = mem.groupby("unit11_id").apply(lambda g: pd.Series(dict(gshap_pga_satuan=np.average(g.gshap_pga, weights=g.w),
                                                             gshap_n_desa=len(g))), include_groups=False).reset_index()
US = SAT[["unit11_id", "balanced"]].merge(US, on="unit11_id", how="left")
US.to_parquet(CLEAN / "q12c_gshap_satuan.parquet", index=False)
B = US[US.balanced == 1]
log.info(f"balanced units with a GSHAP value {int(B.gshap_pga_satuan.notna().sum()):,} of {len(B):,}; unit PGA g quantiles "
         + str(B.gshap_pga_satuan.quantile([.5, .9, .95, .99]).round(3).to_dict()))
HZ = pd.read_parquet(CLEAN / "q12b_hazard_pu2010_satuan.parquet")[["unit11_id", "hz2_pga_satuan", "hz2_ge040"]]
M = B.merge(HZ, on="unit11_id", how="left").dropna(subset=["gshap_pga_satuan", "hz2_pga_satuan"])
rho = M[["gshap_pga_satuan", "hz2_pga_satuan"]].corr(method="spearman").iloc[0, 1]
log.info(f"Spearman unit GSHAP vs PU 2010 v2 continuous PGA: {rho:.3f} (n {len(M):,})")
pd.DataFrame([dict(satuan_seimbang_bernilai=int(B.gshap_pga_satuan.notna().sum()), spearman_pu2010_v2=rho)]).to_csv(TAB / "q12c_ringkas.csv", index=False)
log.info("# done (D140)")
