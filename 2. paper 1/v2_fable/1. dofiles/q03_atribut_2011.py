"""
q03_atribut_2011.py  (v2_fable; D119 step 4, implementation D119b in quality_reports/log_deviasi_v3.md)
-------------------
Spatial attributes per PODES 2011 village on the 2011 village polygons of q02. Data only: no conflict outcome.

KRB (PVMBG earthquake hazard class, 1 low .. 4 high; 0 = no data -> missing, not zero) from the national raster
raster/INDONESIA.tif (0.01 deg). Coverage check against every province raster (cells with a class in the
province raster that also have a class in the national raster, and the share with the same class) is written to
q03_krb_cakupan.csv. Zonal statistics on sub-cells: every raster cell is split into k x k sub-cells
(k = ceil(cell / SUB_DEG), SUB_DEG = 1/600 deg as in 04b/q04a), polygons are burnt by sub-cell centre, window by
window; per village: majority class (largest area among classes 1-4; ties -> higher class), maximum class, area
share of classes >= 3 and = 4 among valid sub-cells, number of valid cells (valid sub-cells / k^2, a fractional
cell count) and of valid sub-cells, and the share of the polygon with a class. Polygons without any sub-cell take the
class at their representative point (method 'point'). Villages without a polygon (kecamatan centroid or no
location): KRB missing.
Vs30 (USGS, 00. input/usgs_vs30/vs30_usgs_global_idn_window.tif, the VS30_TIF of p82) at the village point
(representative point, or kecamatan centroid flagged by geo_src); <= 0 or non-finite -> missing.
Province and kabupaten from the 2011 code (D109 Papua correction not applied here).

Checks: KRB majority vs krb_majority of `KRB - desa.dta` (GADM-based, cc_4) for villages with the same code
(q03_krb_silang.csv); village points of q02 vs HDX 2020 village polygons (same code or similar name; check of the
D119d/D119e relink; q03_cek_peta_hdx.csv).

Output: 4. cleandata/q03_atribut_desa_2011.parquet; 5. output/tables/q03_*.csv (aggregates, no village codes);
        log 2. log/q03_atribut_2011.log
"""
import ast
import difflib
import hashlib
import logging
import math
import re
import sys
import time
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
import shapely
from affine import Affine
from rasterio.features import rasterize
from rasterio.windows import Window

PROJECT_ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
V2 = PROJECT_ROOT / "v2_fable"
CDV = V2 / "4. cleandata"
TAB = V2 / "5. output" / "tables"
KRB_DIR = PROJECT_ROOT.parent / "0. dataset" / "gis" / "gempa bumi" / "kawasan rawan gempa"
KRB_TIF = KRB_DIR / "raster" / "INDONESIA.tif"
KRB_DTA = KRB_DIR / "KRB - desa.dta"
VS30_TIF = PROJECT_ROOT / "00. input" / "usgs_vs30" / "vs30_usgs_global_idn_window.tif"
HDX = PROJECT_ROOT / "00. input" / "hdx_cod_ab"
C01 = PROJECT_ROOT / "1. dofiles" / "indonesia" / "01_crosswalk" / "01c_satuan_stabil.py"
SUB_DEG = 1 / 600
WIN = 200                          # raster cells per window side
CLASSES = (1, 2, 3, 4)

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(V2 / "2. log" / "q03_atribut_2011.log", mode="w"),
                              logging.StreamHandler(sys.stdout)])
log = logging.getLogger(__name__)


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def load_01c_helpers() -> dict:
    """norm, core, similar from 01c (as c11_peta_cas26)."""
    tree = ast.parse(C01.read_text())
    keep = [n for n in tree.body
            if (isinstance(n, ast.FunctionDef) and n.name in {"norm", "core", "similar"})
            or (isinstance(n, ast.Assign) and any(getattr(t, "id", "") in {"PREFIX", "NAME_MIN"} for t in n.targets))]
    assert len(keep) == 5
    ns = {"difflib": difflib, "re": re, "pd": pd, "np": np}
    exec(compile(ast.Module(body=keep, type_ignores=[]), str(C01), "exec"), ns)
    return ns


def krb_coverage(I: np.ndarray, IT: Affine) -> pd.DataFrame:
    """Province rasters vs the national raster: cells with a class present nationally and with the same class."""
    rows = []
    for f in sorted((KRB_DIR / "raster").glob("*.tif")):
        if f.name == "INDONESIA.tif" or "(1)" in f.name:
            continue
        with rasterio.open(f) as s:
            a, tr = s.read(1), s.transform
        v = np.isfinite(a) & (a > 0)
        r, c = np.nonzero(v)
        xs, ys = rasterio.transform.xy(tr, r, c)
        rr, cc = rasterio.transform.rowcol(IT, xs, ys)
        rr, cc = np.asarray(rr), np.asarray(cc)
        ok = (rr >= 0) & (rr < I.shape[0]) & (cc >= 0) & (cc < I.shape[1])
        b = np.full(len(rr), np.nan)
        b[ok] = I[rr[ok], cc[ok]]
        rows.append({"raster_provinsi": f.stem, "sel_berkelas": int(v.sum()),
                     "pangsa_berkelas_di_nasional": round(float(np.mean(np.isfinite(b) & (b > 0))), 4),
                     "pangsa_kelas_sama": round(float(np.mean(b == a[v])), 4)})
    return pd.DataFrame(rows)


def main() -> None:
    t0 = time.time()
    log.info(f"Python {sys.version.split()[0]}, geopandas {gpd.__version__}, rasterio {rasterio.__version__}")
    T = pd.read_parquet(CDV / "q02_titik_desa_2011.parquet")
    D = gpd.read_file(CDV / "q02_peta_desa_2011.gpkg")
    assert D.crs.to_epsg() == 4326 and D.code2011.is_unique and T.code2011.is_unique
    log.info(f"villages {len(T):,}; polygons {len(D):,}; q02 sha256 gpkg {sha(CDV / 'q02_peta_desa_2011.gpkg')[:12]}…, "
             f"titik {sha(CDV / 'q02_titik_desa_2011.parquet')[:12]}…")
    lab_of = {c: i + 1 for i, c in enumerate(T.code2011)}
    D["lab"] = D.code2011.map(lab_of).astype("int64")
    N = len(T) + 1

    # ── KRB ──
    with rasterio.open(KRB_TIF) as s:
        I, IT = s.read(1), s.transform
        assert s.crs.to_epsg() in (4326, 4979), s.crs          # 4979 = WGS 84 3D; same horizontal datum
        log.info(f"KRB national raster {KRB_TIF.name}: {s.shape}, res {s.res}, nodata {s.nodata}, "
                 f"sha256 {sha(KRB_TIF)[:12]}…")
    u, c = np.unique(I[np.isfinite(I)], return_counts=True)
    log.info(f"KRB values {dict(zip(u.tolist(), c.tolist()))}; NaN {int(np.isnan(I).sum())}")
    assert set(u.tolist()) <= {0.0, 1.0, 2.0, 3.0, 4.0}
    C = krb_coverage(I, IT)
    C.to_csv(TAB / "q03_krb_cakupan.csv", index=False)
    log.info("coverage of province rasters by the national raster:\n" + C.to_string(index=False))
    assert (C.pangsa_berkelas_di_nasional >= 0.97).all(), "national raster misses province cells"
    Icls = np.where(np.isfinite(I), I, 0).astype("int8")
    k = max(1, math.ceil(abs(IT.a) / SUB_DEG))
    h, w = Icls.shape
    cnt = np.zeros((N, 5), dtype="int64")
    tree = shapely.STRtree(D.geometry.values)
    nwin = 0
    for r0 in range(0, h, WIN):
        for c0 in range(0, w, WIN):
            hh, ww = min(WIN, h - r0), min(WIN, w - c0)
            wt = rasterio.windows.transform(Window(c0, r0, ww, hh), IT)
            box = shapely.box(wt.c, wt.f + wt.e * hh, wt.c + wt.a * ww, wt.f)
            idx = tree.query(box, predicate="intersects")
            if not len(idx):
                continue
            nwin += 1
            trk = Affine(wt.a / k, 0, wt.c, 0, wt.e / k, wt.f)
            lab = rasterize(zip(D.geometry.values[idx], D.lab.values[idx]), out_shape=(hh * k, ww * k),
                            transform=trk, fill=0, dtype="int32", all_touched=False)
            ii = np.flatnonzero(lab)
            L = lab.ravel()[ii]
            par = (ii // (ww * k) // k) * ww + (ii % (ww * k)) // k
            cl = Icls[r0:r0 + hh, c0:c0 + ww].ravel()[par]
            np.add.at(cnt, (L, cl), 1)
    log.info(f"KRB zonal: k = {k} (sub-cell {abs(IT.a) / k:.5f} deg), windows with polygons {nwin}, {time.time() - t0:,.0f} s")
    K = pd.DataFrame(cnt[1:], columns=["c0", "c1", "c2", "c3", "c4"])
    K["code2011"] = T.code2011.values
    K["n_sub"] = K[["c0", "c1", "c2", "c3", "c4"]].sum(axis=1)
    K["n_sub_valid"] = K[["c1", "c2", "c3", "c4"]].sum(axis=1)
    has_poly = K.code2011.isin(D.code2011)
    # majority (ties -> higher class) and maximum among classes 1..4
    v = K[["c1", "c2", "c3", "c4"]].to_numpy()
    maj = 4 - np.argmax(v[:, ::-1], axis=1)
    mx = np.where(v[:, 3] > 0, 4, np.where(v[:, 2] > 0, 3, np.where(v[:, 1] > 0, 2, 1)))
    okv = K.n_sub_valid > 0
    K["krb_maj"] = np.where(okv, maj, np.nan)
    K["krb_max"] = np.where(okv, mx, np.nan)
    with np.errstate(invalid="ignore", divide="ignore"):
        K["krb_share_ge3"] = np.where(okv, (K.c3 + K.c4) / K.n_sub_valid, np.nan)
        K["krb_share_4"] = np.where(okv, K.c4 / K.n_sub_valid, np.nan)
        K["krb_cov"] = np.where(K.n_sub > 0, K.n_sub_valid / K.n_sub, np.nan)
    K["krb_n_cells"] = np.where(K.n_sub > 0, K.n_sub_valid / k ** 2, np.nan)
    K["krb_method"] = np.where(K.n_sub > 0, "area", None)
    # polygons without a sub-cell: value at the representative point
    tp = T.set_index("code2011")
    pt = has_poly & (K.n_sub == 0)
    if pt.any():
        xs, ys = tp.lon.reindex(K.code2011[pt]).to_numpy(), tp.lat.reindex(K.code2011[pt]).to_numpy()
        rr, cc = rasterio.transform.rowcol(IT, xs, ys)
        rr, cc = np.asarray(rr), np.asarray(cc)
        inb = (rr >= 0) & (rr < h) & (cc >= 0) & (cc < w)
        val = np.zeros(len(rr), dtype="int8")
        val[inb] = Icls[rr[inb], cc[inb]]
        val = np.where(val > 0, val, np.nan)
        K.loc[pt, "krb_maj"] = val
        K.loc[pt, "krb_max"] = val
        K.loc[pt, "krb_share_ge3"] = np.where(np.isnan(val), np.nan, (val >= 3).astype(float))
        K.loc[pt, "krb_share_4"] = np.where(np.isnan(val), np.nan, (val == 4).astype(float))
        K.loc[pt, "krb_method"] = "point"
    K.loc[~has_poly, ["krb_maj", "krb_max", "krb_share_ge3", "krb_share_4", "krb_cov", "krb_n_cells"]] = np.nan
    K.loc[~has_poly, "krb_method"] = "tanpa_poligon"
    log.info(f"KRB: villages with a polygon {int(has_poly.sum()):,}; area method {int((K.krb_method == 'area').sum()):,}; "
             f"point method {int(pt.sum()):,}; KRB missing among polygon villages {int((has_poly & K.krb_maj.isna()).sum()):,}; "
             f"majority classes {K.krb_maj.value_counts(dropna=False).sort_index().to_dict()}")

    # ── Vs30 at the village point ──
    with rasterio.open(VS30_TIF) as rr_:
        log.info(f"Vs30 raster {VS30_TIF.name}: sha256 {sha(VS30_TIF)[:12]}…, nodata {rr_.nodata}")
        okp = T.lon.notna()
        vv = np.full(len(T), np.nan)
        vv[okp.to_numpy()] = np.array([x[0] for x in rr_.sample(zip(T.lon[okp], T.lat[okp]))], float)
    vs30 = np.where(np.isfinite(vv) & (vv > 0), vv, np.nan)

    # ── assemble ──
    A = T[["code2011", "geo_src", "lon", "lat", "area_km2"]].copy()
    A["prov2011"], A["kab2011"] = A.code2011.str[:2], A.code2011.str[:4]
    A = A.merge(K[["code2011", "krb_maj", "krb_max", "krb_share_ge3", "krb_share_4", "krb_n_cells", "n_sub_valid",
                   "krb_cov", "krb_method"]].rename(columns={"n_sub_valid": "krb_n_sub"}), on="code2011",
                how="left", validate="1:1")
    A["krb_n_sub"] = A.krb_n_sub.where(A.krb_method == "area")
    A["vs30"] = vs30
    A["vs30_titik"] = np.where(A.geo_src == "bps2011", "representative_point",
                               np.where(A.geo_src == "kec_centroid_2011", "kec_centroid", "none"))
    for c in ("krb_maj", "krb_max"):
        A[c] = A[c].astype("Int8")
    assert len(A) == len(T) and A.code2011.is_unique
    A.to_parquet(CDV / "q03_atribut_desa_2011.parquet", index=False)

    vt = A.groupby("geo_src").vs30.agg(n="size", ada=lambda s: int(s.notna().sum()), median="median").round(1)
    log.info("Vs30 coverage by location source:\n" + vt.to_string())
    vt.to_csv(TAB / "q03_vs30_cakupan.csv")
    kt = A.groupby(["krb_method"], dropna=False).agg(n=("code2011", "size"), krb_ada=("krb_maj", lambda s: int(s.notna().sum())))
    kt.to_csv(TAB / "q03_krb_metode.csv")
    pk = pd.crosstab(A.prov2011, A.krb_maj.astype("float").fillna(-1).astype(int).map(
        {-1: "kosong", 1: "1", 2: "2", 3: "3", 4: "4"}))
    pk.to_csv(TAB / "q03_krb_provinsi.csv")
    log.info("KRB majority by method:\n" + kt.to_string())

    # ── CHECK 1: vs KRB - desa.dta (GADM cc_4) ──
    old = pd.read_stata(KRB_DTA, convert_categoricals=False, columns=["cc_4", "krb_majority"])
    old = old[old.cc_4.str.len() == 10]
    dup = old.cc_4.duplicated(keep=False)
    old = old[~dup]
    old["lama"] = old.krb_majority.where(old.krb_majority > 0)
    M = A.merge(old[["cc_4", "lama"]], left_on="code2011", right_on="cc_4", how="inner")
    M = M[M.geo_src == "bps2011"]
    X = pd.crosstab(M.krb_maj.astype("float").fillna(-1).astype(int).map(lambda x: "kosong" if x < 0 else str(x)).rename("baru"),
                    M.lama.fillna(-1).astype(int).map(lambda x: "kosong" if x < 0 else str(x)).rename("lama_GADM"))
    X.to_csv(TAB / "q03_krb_silang.csv")
    both = M.krb_maj.notna() & M.lama.notna()
    agree = float((M.krb_maj[both].astype(float) == M.lama[both]).mean())
    agree34 = float(((M.krb_maj[both].astype(float) >= 3) == (M.lama[both] >= 3)).mean())
    agree4 = float(((M.krb_maj[both].astype(float) == 4) == (M.lama[both] == 4)).mean())
    pd.DataFrame([{"butir": "desa berpoligon 2011 dengan kode sama di KRB - desa.dta", "nilai": len(M)},
                  {"butir": "kode cc_4 ganda dibuang", "nilai": int(dup.sum())},
                  {"butir": "keduanya berkelas", "nilai": int(both.sum())},
                  {"butir": "setuju kelas mayoritas", "nilai": round(agree, 4)},
                  {"butir": "setuju kelas >= 3", "nilai": round(agree34, 4)},
                  {"butir": "setuju kelas = 4", "nilai": round(agree4, 4)}]).to_csv(TAB / "q03_krb_setuju.csv", index=False)
    log.info(f"KRB check vs KRB - desa.dta: same-code villages {len(M):,} (duplicated cc_4 dropped {int(dup.sum())}); "
             f"both with a class {int(both.sum()):,}; agreement majority {agree:.4f}, >=3 {agree34:.4f}, =4 {agree4:.4f}\n"
             + X.to_string())

    # ── CHECK 2: village points vs HDX 2020 polygons ──
    H_ = load_01c_helpers()
    gdb = next((HDX / "gdb").rglob("*.gdb"))
    Hx = gpd.read_file(gdb, layer="idn_admin4", columns=["adm4_pcode", "adm4_name"])
    Hx = Hx.to_crs(epsg=4326) if Hx.crs.to_epsg() != 4326 else Hx
    bad = ~Hx.is_valid
    Hx.loc[bad, "geometry"] = shapely.make_valid(Hx.geometry[bad].values)
    Hx["hcode"], Hx["hnm"] = Hx.adm4_pcode.str[2:], H_["norm"](Hx.adm4_name)
    nm11 = pd.read_parquet(PROJECT_ROOT / "4. cleandata" / "crosswalk_unit_induk2005.parquet", columns=["wave", "code", "name"])
    nm11 = nm11[nm11.wave == 2011].set_index("code").name
    Pp = A[A.geo_src == "bps2011"][["code2011", "lon", "lat"]].merge(T[["code2011", "relink"]], on="code2011")
    g = gpd.GeoDataFrame(Pp, geometry=gpd.points_from_xy(Pp.lon, Pp.lat), crs=4326)
    j = gpd.sjoin(g, Hx[["hcode", "hnm", "geometry"]], how="left", predicate="within").drop_duplicates("code2011")
    j["nm"] = H_["norm"](j.code2011.map(nm11).fillna(""))
    j["kode_sama"] = j.hcode == j.code2011
    j["kab_sama"] = j.hcode.str[:4] == j.code2011.str[:4]
    j["nama_mirip"] = [bool(isinstance(b, str) and H_["similar"](a, b)) for a, b in zip(j.nm, j.hnm)]
    j["jalur"] = j.relink.str.split("+").str[0]
    R = j.groupby("jalur").agg(desa=("code2011", "size"), di_poligon_hdx=("hcode", lambda s: round(s.notna().mean(), 4)),
                               kode_sama=("kode_sama", "mean"), kabupaten_sama=("kab_sama", "mean"),
                               nama_mirip=("nama_mirip", "mean")).round(4)
    tot = pd.DataFrame({"desa": [len(j)], "di_poligon_hdx": [round(j.hcode.notna().mean(), 4)],
                        "kode_sama": [round(j.kode_sama.mean(), 4)], "kabupaten_sama": [round(j.kab_sama.mean(), 4)],
                        "nama_mirip": [round(j.nama_mirip.mean(), 4)]}, index=["SEMUA"])
    R = pd.concat([R, tot])
    R["kode_sama_atau_nama_mirip"] = j.groupby("jalur").apply(lambda d: round((d.kode_sama | d.nama_mirip).mean(), 4)) \
        .reindex(R.index)
    R.loc["SEMUA", "kode_sama_atau_nama_mirip"] = round(float((j.kode_sama | j.nama_mirip).mean()), 4)
    R.rename_axis("jalur_tautan").to_csv(TAB / "q03_cek_peta_hdx.csv")
    log.info("CHECK village point (2011 map) in HDX 2020 polygon:\n" + R.to_string())

    log.info(f"Output q03_atribut_desa_2011.parquet: {len(A):,} rows, sha256 {sha(CDV / 'q03_atribut_desa_2011.parquet')}")
    for f in sorted(TAB.glob("q03_*.csv")):
        log.info(f"Output {f.name}: sha256 {sha(f)}")
    log.info(f"done in {time.time() - t0:,.0f} s")


if __name__ == "__main__":
    main()
