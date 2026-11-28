"""
q11_cek_krb_r2.py  (v2_fable; deviation D127; DESCRIPTIVE, no conflict outcome used)
-----------------
Checks behind the design note on KRB and Borusyak-Hull:
 (1) R^2 of actual stock G on expected stock mu (index 3 and 5): pooled, after unit + wave FE, after unit +
     province x wave FE, and between units (unit means); share of pooled variance of G left after FE.
 (2) PVMBG KRB classes in the vector file: LCODE, class name, intensity definition.
 (3) Raster INDONESIA.tif vs vector: area-majority raster class of 3,000 random polygons (seed 2) by LCODE.
 (4) Province shapefile metadata: creation / modification dates and ArcGIS lineage dates.
 (5) Balanced-panel selection: balanced and unbalanced units among KRB-high units (q06 rule).
Input : 4. cleandata/{q06_indeks_2011.parquet, q01_satuan_2011.parquet, q01_crosswalk_2011.parquet,
        q03_atribut_desa_2011.parquet}; 0. dataset/gis/gempa bumi/kawasan rawan gempa/{vector, raster}
Output: 5. output/tables/q11_{1_r2,2_krb_kelas,3_krb_raster,4_krb_metadata,5_panel}.csv
"""
import glob
import re
import sys
from pathlib import Path

import rasterio  # noqa: I001  (imported and used before pyogrio/fiona: GDAL conflict otherwise segfaults)
import geopandas as gpd
import numpy as np
import pandas as pd
import pyogrio
from rasterstats import zonal_stats

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import d00_konfig_v3 as K  # noqa: E402

V2 = HERE.parent
CLEAN, TAB = V2 / "4. cleandata", V2 / "5. output/tables"
KRB = V2.parent.parent / "0. dataset" / "gis" / "gempa bumi" / "kawasan rawan gempa"
log = K.get_log("q11_cek_krb_r2")
with rasterio.open(KRB / "raster" / "INDONESIA.tif") as _r:          # read into memory first (see import note)
    RAS, RAS_T = _r.read(1), _r.transform
SEED = 2
LMAP = {"0205": 1, "0204": 2, "0203": 3, "0202": 4}


def save(nm, df):
    df.to_csv(TAB / f"q11_{nm}.csv", index=False)
    log.info(f"written q11_{nm}.csv ({len(df)} rows)\n{df.to_string(index=False)}")


# (1) R^2 of G on mu
Q = pd.read_parquet(CLEAN / "q06_indeks_2011.parquet").merge(
    pd.read_parquet(CLEAN / "q01_satuan_2011.parquet", columns=["unit11_id", "prov"]), on="unit11_id", how="left", validate="m:1")
Q = Q.sort_values(["unit11_id", "wave"])
N, W = Q.unit11_id.nunique(), 5
assert len(Q) == N * W
pidx = np.unique(Q.prov.to_numpy()[::W], return_inverse=True)[1]


def fe(A, sp):
    if sp == 0:
        return A - A.mean()
    r = A - A.mean(1, keepdims=True)
    if sp == 1:
        return r - r.mean(0, keepdims=True)
    npv = np.bincount(pidx)
    pm = np.vstack([np.bincount(pidx, r[:, j]) / npv for j in range(A.shape[1])]).T
    return r - pm[pidx]


rows = []
for k, nm in (("PGA_R", "indeks 3"), ("PGA_RT", "indeks 5")):
    G = Q[f"G_{k}"].to_numpy().reshape(N, W)
    M = Q[f"mu_G_{k}"].to_numpy().reshape(N, W)
    v0 = (fe(G, 0) ** 2).sum()
    for sp, lab in ((0, "pooled"), (1, "FE satuan + gelombang"), (2, "FE satuan + provinsi x gelombang")):
        g, m = fe(G, sp).ravel(), fe(M, sp).ravel()
        b = (m @ g) / (m @ m)
        rows.append(dict(kode=k, indeks=nm, bentuk=lab, sisa_var_G=(g @ g) / v0, r2=1 - ((g - b * m) @ (g - b * m)) / (g @ g), kemiringan=b))
    rows.append(dict(kode=k, indeks=nm, bentuk="antar-satuan (rata-rata satuan)", sisa_var_G=np.nan,
                     r2=np.corrcoef(G.mean(1), M.mean(1))[0, 1] ** 2, kemiringan=np.nan))
save("1_r2", pd.DataFrame(rows))

# (2) KRB classes in the vector file
VEC = KRB / "vector" / "00. INDONESIA.gpkg"
A = pyogrio.read_dataframe(VEC, read_geometry=False, columns=["KELAS", "NAMOBJ", "LCODE"])
kl = (A.groupby("LCODE").agg(n_poligon=("KELAS", "size"), kelas=("KELAS", lambda s: "; ".join(s.unique())),
                             definisi=("NAMOBJ", lambda s: "; ".join(s.unique()))).reset_index())
kl["kode_raster"] = kl.LCODE.map(LMAP)
assert kl.groupby("LCODE").kelas.apply(lambda s: s.str.count(";").max()).eq(0).all(), "one class name per LCODE"
save("2_krb_kelas", kl)

# (3) raster vs vector
g = gpd.read_file(VEC, columns=["LCODE"], engine="pyogrio")
g = g[g.geometry.notna() & ~g.geometry.is_empty].copy()
g["km2"] = g.to_crs(6933).area / 1e6
s = g.sample(3000, random_state=SEED)
zs = zonal_stats(s.geometry, RAS, affine=RAS_T, categorical=True, nodata=-999)
maj = []
for z in zs:
    z = {kk: vv for kk, vv in z.items() if kk != 0}
    maj.append(max(z, key=z.get) if z else np.nan)
s["maj"] = maj
s = s.dropna(subset=["maj"])
s["setuju"] = s.LCODE.map(LMAP) == s.maj
rr = (s.groupby("LCODE").apply(lambda d: pd.Series({"n_poligon_berkelas": len(d), "setuju_poligon": d.setuju.mean(),
                                                    "setuju_luas": (d.setuju * d.km2).sum() / d.km2.sum(), "median_km2": d.km2.median()}))
      .reset_index())
rr.loc[len(rr)] = dict(LCODE="semua", n_poligon_berkelas=len(s), setuju_poligon=s.setuju.mean(),
                       setuju_luas=(s.setuju * s.km2).sum() / s.km2.sum(), median_km2=s.km2.median())
rr["sampel_poligon"] = 3000
save("3_krb_raster", rr)

# (4) province shapefile metadata
md = []
for f in sorted(glob.glob(str(KRB / "vector" / "*" / "*.shp.xml"))):
    t = Path(f).read_text(errors="replace")
    dates = re.findall(r'Process [^>]*Date="(\d{8})"', t)
    upd = sorted(set(re.findall(r"update_[A-Za-z0-9_]+", t)))
    md.append(dict(provinsi=Path(f).parent.name, CreaDate=(re.findall(r"<CreaDate>(\d{8})", t) or [""])[0],
                   ModDate=(re.findall(r"<ModDate>(\d{8})", t) or [""])[0], lineage_awal=min(dates) if dates else "",
                   lineage_akhir=max(dates) if dates else "", jejak_update="; ".join(upd)))
MD = pd.DataFrame(md)
save("4_krb_metadata", MD)

# (5) balanced-panel selection among KRB-high units (q06 rule)
SAT = pd.read_parquet(CLEAN / "q01_satuan_2011.parquet")
XW = pd.read_parquet(CLEAN / "q01_crosswalk_2011.parquet")
AT = pd.read_parquet(CLEAN / "q03_atribut_desa_2011.parquet")
mem = XW[(XW.wave == 2011) & XW.has_podes.astype(bool)][["code", "unit11_id"]].rename(columns={"code": "code2011"})
mem = mem.merge(AT[["code2011", "krb_maj"]].assign(krb_maj=lambda d: d.krb_maj.astype("Float64").astype(float)), on="code2011",
                how="left").dropna(subset=["krb_maj"])                   # as q06: missing class stays missing
kr = mem.groupby("unit11_id").agg(n_kelas=("krb_maj", "size"), n4=("krb_maj", lambda x: (x == 4).sum()))
SAT = SAT.merge(kr, on="unit11_id", how="left")
SAT[["n_kelas", "n4"]] = SAT[["n_kelas", "n4"]].astype(float)
SAT["krb_tinggi"] = np.where(SAT.n_kelas > 0, (SAT.n4 >= SAT.n_kelas / 2).astype(float), np.nan)
P = (SAT.assign(seimbang=SAT.balanced.astype(bool), kelas=SAT.krb_tinggi.map({1.0: "KRB Tinggi", 0.0: "KRB lain"}).fillna("KRB kosong"))
     .groupby(["kelas", "seimbang"]).size().rename("satuan").reset_index())
assert int(P[(P.kelas == "KRB Tinggi") & P.seimbang].satuan.iloc[0]) == 18819, "q06 population"
save("5_panel", P)
log.info("# done (D127)")
