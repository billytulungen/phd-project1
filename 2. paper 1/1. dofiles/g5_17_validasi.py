"""
g5_17_validasi.py
-----------------
EKSPLORATIF E61 (log_deviasi.md, 9 Nov 2026 12:15): apakah laporan perkelahian massal PODES (conf_any) bergerak
bersama konflik yang tercatat sumber berbasis koran? Asosiasi, bukan efek kausal; tanpa paparan gempa.
  E61a  SNPK (Bank Dunia, NVMS) 2007-2014, kecamatan berkode 2011 x gelombang 2008/2011/2014, jendela ingatan PODES
  E61b  ACLED 2015-2025, satuan desa x gelombang 2018/2021/2024, jendela ingatan PODES
Regresi berbobot dengan efek tetap yang diserap (proyeksi bergantian), SE klaster kabupaten (CR1).

Input : 00. input/snpk (zip Stata per tahun), 00. input/acled, 4. cleandata/{crosswalk_unit_induk2005, podes_satuan_gelombang,
        units_peta.gpkg, units_titik}.parquet/gpkg, jadwal_pencacahan.csv
Output: 5. output/tables/g5_17_validasi.csv; log 2. log/g5_17_validasi.log
"""
import io
import logging
import sys
import zipfile
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
from scipy import stats as sst

PR = Path("/Users/billytulungen/PhD Project/2. paper 1")
CD = PR / "4. cleandata"
SNPK = PR / "00. input" / "snpk"
ACLED = PR / "00. input" / "acled" / "acled_indonesia_2015-01-01_2025-10-07_downloaded_2026-10-07.csv"
CONFLICT_TYPES = {88880, 88881, 88882, 88883, 88884, 88885, 88889}   # meta type = conflict (jenis_kek 1); excl. crime 88887, domestic 88888, policing 88886
VIOL = {"Riots", "Violence against civilians", "Battles", "Explosions/Remote violence"}
logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(PR / "2. log" / "g5_17_validasi.log", mode="w"),
                              logging.StreamHandler(sys.stdout)], force=True)
log = logging.getLogger("g5_17")


def demean(v: np.ndarray, fes: list, w: np.ndarray, tol: float = 1e-11, maxit: int = 5000) -> np.ndarray:
    """weighted within-transformation for several absorbed factors (alternating projections)."""
    r = v.astype(float).copy()
    for _ in range(maxit):
        old = r.copy()
        for g in fes:
            sw = np.bincount(g, weights=w)
            r -= (np.bincount(g, weights=w * r) / np.where(sw > 0, sw, 1))[g]
        if np.max(np.abs(r - old)) < tol:
            break
    return r


def fe_reg(y, x, fes, w, cl) -> dict:
    """slope of y on x with absorbed FEs, weights w, CR1 standard errors clustered on cl."""
    yt, xt = demean(y, fes, w), demean(x, fes, w)
    sxx = np.sum(w * xt * xt)
    b = np.sum(w * xt * yt) / sxx
    e = yt - b * xt
    g = pd.factorize(cl)[0]
    sc = np.bincount(g, weights=w * xt * e)
    G = len(sc)
    se = float(np.sqrt(G / (G - 1) * np.sum(sc ** 2)) / sxx)
    return dict(b=float(b), se=se, p=float(2 * sst.t.sf(abs(b / se), G - 1)), N=len(y), ncl=G)


def windows() -> dict:
    J = pd.read_csv(CD / "jadwal_pencacahan.csv", parse_dates=["enum_start", "win_start"]).set_index("wave")
    return {w: (J.loc[w, "win_start"], J.loc[w, "enum_start"]) for w in J.index}


def load_snpk(years) -> pd.DataFrame:
    out = []
    for y in years:
        z = next((SNPK / f"IDN_{y}_SNPK_v01-ID_M" / "data").glob("*.zip"))
        with zipfile.ZipFile(z) as zf:
            name = next(n for n in zf.namelist() if n.lower().endswith(".dta"))
            d = pd.read_stata(io.BytesIO(zf.read(name)), convert_categoricals=False,
                              columns=["tanggal_kejadian", "tahun", "bulan", "area", "kodebpskab", "kodebpskec1",
                                       "meta_tp_kek1_new"])
        d["file_year"] = y
        out.append(d)
    D = pd.concat(out, ignore_index=True)
    D["date"] = pd.to_datetime(D.tanggal_kejadian, format="%d/%m/%Y", errors="coerce")
    log.info(f"SNPK rows {len(D):,} ({min(years)}-{max(years)}); unparsed dates {int(D.date.isna().sum()):,}")
    return D


def main() -> None:
    W = windows()
    rows = []
    # ── E61a SNPK ───────────────────────────────────────────────────────────────
    waves_a = {2008: (2007, 2008), 2011: (2010, 2011), 2014: (2013, 2014)}
    D = load_snpk(sorted({y for p in waves_a.values() for y in p}))
    D["kab"] = D.kodebpskab.astype("Int64").astype(str)
    D["kec"] = D.kodebpskec1.fillna(0).astype("int64").astype(str)
    area_kab = D.groupby("area").kab.agg(lambda s: set(s.dropna()))
    areas_year = D.groupby("file_year").area.agg(set)
    C = pd.read_parquet(CD / "crosswalk_unit_induk2005.parquet", columns=["wave", "code", "unit_id"])
    k11 = C[C.wave == 2011].dropna().assign(kec=lambda x: x.code.astype(str).str[:7])
    ukec = k11.groupby("unit_id").kec.agg(lambda s: s.mode().iat[0])
    P = pd.read_parquet(CD / "podes_satuan_gelombang.parquet", columns=["unit_id", "wave", "conf_any"])
    P = P[P.wave.isin(list(waves_a)) & P.conf_any.notna()].copy()
    P["kec"] = P.unit_id.map(ukec)
    log.info(f"E61a: unit-waves with an answer {len(P):,}; without a 2011 kecamatan {int(P.kec.isna().sum()):,}")
    P = P.dropna(subset=["kec"])
    K = P.groupby(["kec", "wave"]).agg(y=("conf_any", "mean"), n=("conf_any", "size")).reset_index()
    K["kab"] = K.kec.str[:4]
    ev = D[D.meta_tp_kek1_new.isin(CONFLICT_TYPES) & (D.kec != "0") & D.date.notna()]
    keep = []
    for w, (y0, y1) in waves_a.items():
        a0, a1 = W[w]
        cov_areas = areas_year.get(y0, set()) & areas_year.get(y1, set())
        cov_kab = set().union(*[area_kab[a] for a in cov_areas]) if cov_areas else set()
        e = ev[(ev.date >= a0) & (ev.date < a1)]
        cnt = e.groupby("kec").size()
        Kw = K[(K.wave == w) & K.kab.isin(cov_kab)].copy()
        Kw["cnt"] = Kw.kec.map(cnt).fillna(0)
        log.info(f"E61a wave {w}: window {a0:%Y-%m-%d}..{a1:%Y-%m-%d}; covered areas {len(cov_areas)}, kabupaten "
                 f"{len(cov_kab)}; kecamatan {len(Kw):,}; SNPK conflict incidents in window with kecamatan code "
                 f"{len(e):,}, of which in covered kecamatan {int(Kw.cnt.sum()):,}")
        keep.append(Kw)
    K = pd.concat(keep, ignore_index=True)
    K["x_any"] = (K.cnt > 0).astype(float)
    K["x_log"] = np.log1p(K.cnt)
    prov = K.kec.str[:2].to_numpy()
    pw = pd.factorize(pd.Series(prov) + "_" + K.wave.astype(str))[0]
    kc = pd.factorize(K.kec)[0]
    for xn in ("x_any", "x_log"):
        for fen, fes in (("prov_x_wave", [pw]), ("kec_plus_prov_x_wave", [kc, pw])):
            r = fe_reg(K.y.to_numpy(), K[xn].to_numpy(), fes, K.n.to_numpy(float), K.kab.to_numpy())
            m = lambda s: float(np.average(K.y[s], weights=K.n[s])) if s.any() else np.nan
            rows.append(dict(sumber="SNPK", unit="kecamatan_gelombang", x=xn, fe=fen, **r,
                             mean_y=m(np.ones(len(K), bool)), mean_y_x1=m(K.x_any == 1), mean_y_x0=m(K.x_any == 0),
                             share_x1=float(K.x_any.mean())))
    # ── E61b ACLED ──────────────────────────────────────────────────────────────
    A = pd.read_csv(ACLED, low_memory=False, encoding="utf-8-sig")
    n0 = len(A)
    A = A[A.geo_precision.isin([1, 2])].copy()
    A["date"] = pd.to_datetime(A.event_date)
    G = gpd.read_file(CD / "units_peta.gpkg")[["unit_id", "area_km2", "geometry"]]
    Pt = gpd.GeoDataFrame(A[["event_id_cnty", "event_type", "date"]],
                          geometry=gpd.points_from_xy(A.longitude, A.latitude), crs="EPSG:4326")
    Jn = gpd.sjoin(Pt, G, how="left", predicate="within").sort_values("area_km2").drop_duplicates("event_id_cnty")
    log.info(f"E61b: ACLED rows {n0:,}; precision 1-2 {len(A):,}; in a unit {Jn.unit_id.notna().mean():.1%}")
    Jn = Jn[Jn.unit_id.notna()]
    U = pd.read_parquet(CD / "units_titik.parquet", columns=["unit_id", "adm1"]).set_index("unit_id")
    k05 = C[C.wave == 2005].dropna().assign(k=lambda x: x.code.astype(str).str[:4])
    ukab = k05.groupby("unit_id").k.agg(lambda s: s.mode().iat[0])
    P = pd.read_parquet(CD / "podes_satuan_gelombang.parquet", columns=["unit_id", "wave", "conf_any"])
    P = P[P.wave.isin([2018, 2021, 2024]) & P.conf_any.notna()].copy()
    for name, sub in (("x_any", Jn), ("x_viol", Jn[Jn.event_type.isin(VIOL)])):
        vals = np.zeros(len(P))
        for w in (2018, 2021, 2024):
            a0, a1 = W[w]
            s = sub[(sub.date >= a0) & (sub.date < a1)]
            hit = set(s.unit_id)
            mw = (P.wave == w).to_numpy()
            vals[mw] = P.unit_id[mw].isin(hit).to_numpy(float)
            log.info(f"E61b {name} wave {w}: window {a0:%Y-%m-%d}..{a1:%Y-%m-%d}; events {len(s):,}; "
                     f"units with >= 1 {len(hit):,}")
        P[name] = vals
    P["adm1"] = P.unit_id.map(U.adm1).fillna("NA")
    P["kab"] = P.unit_id.map(ukab).fillna("NA")
    pw = pd.factorize(P.adm1 + "_" + P.wave.astype(str))[0]
    uc = pd.factorize(P.unit_id)[0]
    w1 = np.ones(len(P))
    for xn in ("x_any", "x_viol"):
        for fen, fes in (("prov_x_wave", [pw]), ("unit_plus_prov_x_wave", [uc, pw])):
            r = fe_reg(P.conf_any.to_numpy(float), P[xn].to_numpy(), fes, w1, P.kab.to_numpy())
            x1 = P[xn] == 1
            rows.append(dict(sumber="ACLED", unit="satuan_gelombang", x=xn, fe=fen, **r,
                             mean_y=float(P.conf_any.mean()), mean_y_x1=float(P.conf_any[x1].mean()),
                             mean_y_x0=float(P.conf_any[~x1].mean()), share_x1=float(x1.mean())))
    O = pd.DataFrame(rows)
    O.to_csv(PR / "5. output" / "tables" / "g5_17_validasi.csv", index=False)
    pd.set_option("display.width", 250)
    log.info("\n" + O.round(4).to_string(index=False))


if __name__ == "__main__":
    main()
