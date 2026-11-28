"""
q04a_shakemap_2011.py  (v2_fable; D119 step 5, observed ShakeMap part; implementation D119b in log_deviasi_v3.md)
---------------------
Area-weighted mean observed ShakeMap MMI and PGA per PODES 2011 village polygon (q02) for every event in
00. input/usgs_shakemap_full with origin time in [2000-01-01, 2024-05-02) UTC. Data only: no conflict outcome.

Method: read_grid / burn_event follow c11_mmi_cas26.py (copy of 04b): each grid pixel is split into k x k sub-cells
(k = ceil(pixel / SUB_DEG), capped by MAX_CELLS), village polygons are burnt at sub-cell resolution, and a village
value is the mean of parent-pixel values over the sub-cells whose centres fall inside it. Villages without a
sub-cell, and villages located only by a kecamatan centroid (q02 geo_src = kec_centroid_2011), take the value at
their point (method = 'point'). Extension: PGA is averaged over the same sub-cells (arithmetic mean in %g).

Grid formats in usgs_shakemap_full:
  sm4     raster.zip with mmi_mean.flt, mmi_std.flt, pga_mean.flt (ShakeMap 4). pga_mean is ln(g) (checked against
          info.json output PGA max_grid, units "g"); converted to %g = 100 * exp(value);
  sm3     raster.zip with mi.fit, mi_std.fit, pga.fit (ShakeMap 3.5); PGA in %g ("pctg" in grid_header.xml);
  gridxml grid.xml.zip (MMI, PGA in %g); no std.
Grid geometry for every format comes from grid_header.xml: the first value sits at the pixel centre
(lon_min, lat_max), dx = (lon_max - lon_min)/(nlon - 1) (as in the c11 grid.xml branch). The ShakeMap 3.5 .hdr
writes XLLCORNER = lon_min (a node), so GDAL reads those grids half a pixel to the north-east; this script does not.

Output: 4. cleandata/q04a_shakemap_desa_2011.parquet (event_id, time_utc, code2011, mmi_mean, pga_mean, mmi_std,
        n_sub, method), 4. cleandata/q04a_shakemap_gempa_2011.parquet (one row per event),
        5. output/tables/q04a_*.csv (aggregates, no village codes); parts in 3. temp/q04a_parts (resumable,
        deleted after the final file is verified); log 2. log/q04a_shakemap_2011.log
"""
import io
import json
import hashlib
import logging
import math
import re
import shutil
import sys
import time
import zipfile
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
import shapely
from affine import Affine
from rasterio.features import rasterize

PROJECT_ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
SMF = PROJECT_ROOT / "00. input" / "usgs_shakemap_full"
V2 = PROJECT_ROOT / "v2_fable"
CDV = V2 / "4. cleandata"
TAB = V2 / "5. output" / "tables"
PARTS = V2 / "3. temp" / "q04a_parts"
PARTS.mkdir(parents=True, exist_ok=True)
logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(V2 / "2. log" / "q04a_shakemap_2011.log", mode="a"),
                              logging.StreamHandler(sys.stdout)])
log = logging.getLogger(__name__)
SUB_DEG = 1 / 600                 # max sub-cell width, degrees (~185 m)   (04b/c11)
MAX_CELLS = 80_000_000            # cap on supersampled cells per event    (04b/c11)
KEEP_MIN = 2.0                    # 04b line 57
MMI_LO, MMI_HI = 1.0, 12.0
PGA_MAX = 1000.0                  # %g; values at or above are fill
T0, T1 = pd.Timestamp("2000-01-01", tz="UTC"), pd.Timestamp("2024-05-02", tz="UTC")
CRS_AREA = 6933
IOU_MIN = 0.9


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def valid(a: np.ndarray) -> np.ndarray:
    """True where a grid value is a real MMI."""
    return np.isfinite(a) & (a >= MMI_LO) & (a <= MMI_HI)


def valid_pga(a: np.ndarray) -> np.ndarray:
    """True where a grid value is a real PGA in %g."""
    return np.isfinite(a) & (a > 0) & (a < PGA_MAX)


def attrs(tag: str, txt: str) -> dict:
    return dict(re.findall(r'(\w+)="([^"]*)"', re.search(rf"<{tag}[^>]*>", txt).group(0)))


def events() -> pd.DataFrame:
    """One row per event folder: format, origin time, grid specification."""
    rows = []
    for d in sorted(p for p in SMF.iterdir() if p.is_dir()):
        h = (d / "grid_header.xml").read_text()
        ev, sp = attrs("event", h), attrs("grid_specification", h)
        units = dict(re.findall(r'<grid_field index="\d+" name="(\w+)" units="([^"]*)"', h))
        if (d / "raster.zip").exists():
            nl = zipfile.ZipFile(d / "raster.zip").namelist()
            fmt = "sm4" if "mmi_mean.flt" in nl else ("sm3" if "mi.fit" in nl else "unknown")
        elif (d / "grid.xml.zip").exists():
            fmt = "gridxml"
        else:
            fmt = "none"
        rows.append({"event_id": d.name, "fmt": fmt, "code_version": attrs("shakemap_grid", h).get("code_version"),
                     "time_utc": pd.Timestamp(ev["event_timestamp"].replace("UTC", "")).tz_localize("UTC")
                     if pd.Timestamp(ev["event_timestamp"].replace("UTC", "")).tzinfo is None
                     else pd.Timestamp(ev["event_timestamp"].replace("UTC", "")),
                     "mag": float(ev["magnitude"]), "depth_km": float(ev["depth"]), "lat": float(ev["lat"]),
                     "lon": float(ev["lon"]), "place": ev.get("event_description", ""),
                     "lon_min": float(sp["lon_min"]), "lon_max": float(sp["lon_max"]), "lat_min": float(sp["lat_min"]),
                     "lat_max": float(sp["lat_max"]), "nlon": int(sp["nlon"]), "nlat": int(sp["nlat"]),
                     "pga_unit_header": units.get("PGA", "")})
    return pd.DataFrame(rows)


def hdr(txt: str) -> dict:
    return {k.upper(): v for k, v in (ln.split()[:2] for ln in txt.splitlines() if len(ln.split()) >= 2)}


def read_grid(r) -> tuple[np.ndarray, np.ndarray | None, np.ndarray, Affine, dict]:
    """MMI mean, MMI std (or None), PGA in %g, transform (pixel-centre convention from grid_header), info."""
    nlat, nlon = r.nlat, r.nlon
    dx = (r.lon_max - r.lon_min) / (nlon - 1)
    dy = (r.lat_max - r.lat_min) / (nlat - 1)
    tr = Affine(dx, 0, r.lon_min - dx / 2, 0, -dy, r.lat_max + dy / 2)
    info = {}
    d = SMF / r.event_id
    if r.fmt in ("sm4", "sm3"):
        z = zipfile.ZipFile(d / "raster.zip")
        nm = {"sm4": ("mmi_mean", "mmi_std", "pga_mean", ".flt"), "sm3": ("mi", "mi_std", "pga", ".fit")}[r.fmt]

        def arr(base: str) -> np.ndarray | None:
            if base + nm[3] not in z.namelist():
                return None
            h = hdr(z.read(base + ".hdr").decode())
            assert h.get("BYTEORDER", "LSBFIRST") in ("LSBFIRST", "I"), f"{r.event_id}: byte order {h.get('BYTEORDER')}"
            assert int(h["NROWS"]) == nlat and int(h["NCOLS"]) == nlon, f"{r.event_id} {base}: shape vs header"
            if r.fmt == "sm4":
                assert abs(float(h["ULXMAP"]) - r.lon_min) < 1e-3 and abs(float(h["ULYMAP"]) - r.lat_max) < 1e-3, \
                    f"{r.event_id}: ULXMAP/ULYMAP vs grid_header"
                assert abs(float(h["XDIM"]) - dx) < 1e-4 and abs(float(h["YDIM"]) - dy) < 1e-4
            else:
                assert abs(float(h["XLLCORNER"]) - r.lon_min) < 1e-3 and abs(float(h["YLLCORNER"]) - r.lat_min) < 1e-3, \
                    f"{r.event_id}: XLLCORNER/YLLCORNER vs grid_header"
            return np.frombuffer(z.read(base + nm[3]), dtype="<f4").reshape(nlat, nlon).astype("float32")

        a, sd, pg = arr(nm[0]), arr(nm[1]), arr(nm[2])
        assert a is not None and pg is not None, f"{r.event_id}: MMI or PGA grid missing"
        if r.fmt == "sm4":
            ok = np.isfinite(pg) & (pg < 50)
            info["pga_ln_max"] = float(pg[ok].max()) if ok.any() else np.nan
            pg = np.where(ok, 100.0 * np.exp(pg.astype("float64")), np.nan).astype("float32")
            info["pga_unit_raw"] = "ln(g)"
        else:
            info["pga_unit_raw"] = "%g"
        return a, sd, pg, tr, info
    # grid.xml.zip
    z = zipfile.ZipFile(d / "grid.xml.zip")
    txt = z.read(z.namelist()[0]).decode()
    fields = {n: int(i) - 1 for i, n in re.findall(r'<grid_field index="(\d+)" name="(\w+)"', txt)}
    body = re.search(r"<grid_data>(.*)</grid_data>", txt, re.S).group(1)
    v = np.array(body.split(), dtype="float64").reshape(-1, len(fields))
    assert len(v) == nlon * nlat, f"{r.event_id}: {len(v)} points, expected {nlon}x{nlat}"
    assert np.allclose(v[:nlon, fields["LAT"]], r.lat_max, atol=1e-4) and \
        np.allclose(v[0, fields["LON"]], r.lon_min, atol=1e-4)
    a = v[:, fields["MMI"]].reshape(nlat, nlon).astype("float32")
    pg = v[:, fields["PGA"]].reshape(nlat, nlon).astype("float32")
    info["pga_unit_raw"] = r.pga_unit_header
    return a, None, pg, tr, info


def burn_event(a, sd, pg, tr, G, pts) -> tuple[pd.DataFrame, dict]:
    """Area-weighted mean MMI and PGA per village for one grid; point values for villages without a sub-cell."""
    h, w = a.shape
    left, top = tr.c, tr.f
    right, bottom = left + tr.a * w, top + tr.e * h
    ok = valid(a)
    okp = valid_pga(pg)
    k = max(1, math.ceil(abs(tr.a) / SUB_DEG))
    while k > 1 and h * w * k * k > MAX_CELLS:
        k -= 1
    sub = G[(G.maxx >= left) & (G.minx <= right) & (G.maxy >= bottom) & (G.miny <= top)]
    info = {"k": k, "n_poly_bbox": len(sub), "grid_max": float(a[ok].max()) if ok.any() else np.nan,
            "grid_pga_max": float(pg[okp].max()) if okp.any() else np.nan}
    res = []
    burnt = set()
    if len(sub):
        trk = Affine(tr.a / k, 0, left, 0, tr.e / k, top)
        lab = rasterize(zip(sub.geometry.values, sub.lab.values), out_shape=(h * k, w * k), transform=trk, fill=0,
                        dtype="int32", all_touched=False)
        idx = np.flatnonzero(lab)
        L0 = lab.ravel()[idx]
        del lab
        par0 = (idx // (w * k) // k) * w + (idx % (w * k)) // k
        m = ok.ravel()[par0]
        L, par = L0[m], par0[m]
        n = np.bincount(L, minlength=G.lab.max() + 1)
        s = np.bincount(L, weights=a.ravel()[par].astype("float64"), minlength=len(n))
        hit = np.nonzero(n)[0]
        out = pd.DataFrame({"lab": hit, "mmi_mean": s[hit] / n[hit], "n_sub": n[hit]})
        mp = okp.ravel()[par0]
        Lp, pp_ = L0[mp], par0[mp]
        npg = np.bincount(Lp, minlength=len(n))
        spg = np.bincount(Lp, weights=pg.ravel()[pp_].astype("float64"), minlength=len(n))
        with np.errstate(invalid="ignore", divide="ignore"):
            out["pga_mean"] = np.where(npg[hit] > 0, spg[hit] / npg[hit], np.nan)
        if sd is not None:
            sv = sd.ravel()[par].astype("float64")
            okd = np.isfinite(sv) & (sv > 0) & (sv < 10)
            nd = np.bincount(L[okd], minlength=len(n))
            ssd = np.bincount(L[okd], weights=sv[okd], minlength=len(n))
            with np.errstate(invalid="ignore", divide="ignore"):
                out["mmi_std"] = np.where(nd[hit] > 0, ssd[hit] / nd[hit], np.nan)
        else:
            out["mmi_std"] = np.nan
        out["method"] = "area"
        res.append(out)
        burnt = set(hit)
    pp = pts[(pts.lon >= left) & (pts.lon <= right) & (pts.lat >= bottom) & (pts.lat <= top)
             & ~pts.lab.isin(burnt) & (pts.poly_lab.isin(sub.lab) | ~pts.has_poly)]
    if len(pp):
        col = np.floor((pp.lon.values - left) / tr.a).astype(int)
        row = np.floor((pp.lat.values - top) / tr.e).astype(int)
        inb = (col >= 0) & (col < w) & (row >= 0) & (row < h)
        v = np.full(len(pp), np.nan, dtype="float32")
        v[inb] = a[row[inb], col[inb]]
        vp = np.full(len(pp), np.nan, dtype="float32")
        vp[inb] = pg[row[inb], col[inb]]
        vp = np.where(valid_pga(vp), vp, np.nan)
        vs = np.full(len(pp), np.nan, dtype="float32")
        if sd is not None:
            vs[inb] = sd[row[inb], col[inb]]
        good = valid(v)
        res.append(pd.DataFrame({"lab": pp.lab.values[good], "mmi_mean": v[good].astype("float64"), "n_sub": 0,
                                 "pga_mean": vp[good].astype("float64"),
                                 "mmi_std": vs[good].astype("float64"), "method": "point"}))
        info["n_point"] = int(good.sum())
    out = pd.concat(res, ignore_index=True) if res else pd.DataFrame(
        columns=["lab", "mmi_mean", "n_sub", "pga_mean", "mmi_std", "method"])
    info["unit_max"] = float(out.mmi_mean.max()) if len(out) else np.nan
    return out, info


def compare_c11(A: pd.DataFrame, E: pd.DataFrame, T: pd.DataFrame, G: gpd.GeoDataFrame) -> None:
    """MMI vs c11 for 2011 villages whose polygon closely equals a one-polygon CAS26 unit with the same HDX code."""
    Hd = pd.read_parquet(CDV / "c11_hdx_desa_satuan_CAS26.parquet", columns=["code", "unit_id"]).dropna()
    Ut = pd.read_parquet(CDV / "c11_units_titik_CAS26.parquet", columns=["unit_id", "n_poly", "geo_src"])
    one = Ut[(Ut.n_poly == 1) & (Ut.geo_src == "hdx")].unit_id
    Hd = Hd[Hd.unit_id.isin(one)]
    Hd = Hd[Hd.code.isin(G.code2011)].drop_duplicates("unit_id")
    Hd = Hd[~Hd.code.duplicated(keep=False)]
    U = gpd.read_file(CDV / "c11_units_peta_CAS26.gpkg", columns=["unit_id"])
    U = U[U.unit_id.isin(Hd.unit_id)].merge(Hd, on="unit_id")
    g11 = G.set_index("code2011").geometry.reindex(U.code).to_crs(epsg=CRS_AREA).values
    gu = U.to_crs(epsg=CRS_AREA).geometry.values
    inter = shapely.area(shapely.intersection(gu, g11))
    iou = inter / (shapely.area(gu) + shapely.area(g11) - inter)
    U = U.assign(iou=iou)
    pairs = U[U.iou >= IOU_MIN][["unit_id", "code"]]
    log.info(f"c11 check: one-polygon HDX units with the same code as a 2011 village {len(U):,}; IoU >= {IOU_MIN}: "
             f"{len(pairs):,} (IoU median {np.median(iou):.3f})")
    C = pd.read_parquet(CDV / "c11_mmi_satuan_gempa_CAS26.parquet", columns=["event_id", "unit_id", "mmi_mean"])
    C = C[C.unit_id.isin(pairs.unit_id)].merge(pairs, on="unit_id")
    B = A[A.code2011.isin(pairs.code)][["event_id", "code2011", "mmi_mean", "method"]]
    M = C.merge(B, left_on=["event_id", "code"], right_on=["event_id", "code2011"], suffixes=("_c11", "_q04a"))
    M = M.merge(E[["event_id", "fmt"]], on="event_id")
    old = pd.read_csv(PROJECT_ROOT / "00. input" / "usgs_shakemap" / "manifest.csv", usecols=["event_id", "source", "version"])
    sel = pd.read_csv(SMF / "events_selected.csv", usecols=["event_id", "source", "version"])
    same = old.merge(sel, on="event_id", suffixes=("_old", "_full"))
    same["same_product"] = (same.source_old == same.source_full) & (same.version_old.astype(float) == same.version_full.astype(float))
    M = M.merge(same[["event_id", "same_product"]], on="event_id", how="left")
    M["absdiff"] = (M.mmi_mean_c11 - M.mmi_mean_q04a).abs()
    rows = []
    for nm, s in [("semua", M)] + [(f"format {f}", M[M.fmt == f]) for f in sorted(M.fmt.unique())] + \
            [("produk ShakeMap sama (sumber+versi)", M[M.same_product == True]),          # noqa: E712
             ("produk ShakeMap beda", M[M.same_product != True]),                          # noqa: E712
             ("sm4 & produk sama", M[(M.fmt == "sm4") & (M.same_product == True)])]:     # noqa: E712
        if len(s):
            rows.append({"himpunan": nm, "pasangan_desa_gempa": len(s), "desa": s.code.nunique(),
                         "gempa": s.event_id.nunique(), "median_abs": round(float(s.absdiff.median()), 4),
                         "p99_abs": round(float(s.absdiff.quantile(0.99)), 4), "maks_abs": round(float(s.absdiff.max()), 4),
                         "beda_tanda_VI": int(((s.mmi_mean_c11 >= 6) != (s.mmi_mean_q04a >= 6)).sum())})
    R = pd.DataFrame(rows)
    R.to_csv(TAB / "q04a_banding_c11.csv", index=False)
    log.info("c11 comparison (|MMI c11 - MMI q04a| on shared events):\n" + R.to_string(index=False))


def main() -> None:
    t_start = time.time()
    log.info(f"=== run start; Python {sys.version.split()[0]}, geopandas {gpd.__version__}, rasterio {rasterio.__version__}, "
             f"shapely {shapely.__version__}")
    E = events()
    log.info(f"event folders {len(E):,}; formats {E.fmt.value_counts().to_dict()}; time {E.time_utc.min()} .. {E.time_utc.max()}")
    assert (E.fmt.isin(["sm4", "sm3", "gridxml"])).all(), "event without a usable grid"
    on_last = ((E.time_utc >= T1) & (E.time_utc < T1 + pd.Timedelta(days=1))).sum()
    E = E[(E.time_utc >= T0) & (E.time_utc < T1)].copy()
    E["year"] = E.time_utc.dt.year
    log.info(f"events in [{T0.date()}, {T1.date()}): {len(E):,} ({E.fmt.value_counts().to_dict()}); events on "
             f"{T1.date()} itself (excluded): {on_last}; PGA unit in grid_header {E.pga_unit_header.value_counts().to_dict()}")

    T = pd.read_parquet(CDV / "q02_titik_desa_2011.parquet")
    G = gpd.read_file(CDV / "q02_peta_desa_2011.gpkg")
    assert G.crs.to_epsg() == 4326 and G.code2011.is_unique and T.code2011.is_unique
    G = G[~G.geometry.is_empty].reset_index(drop=True)
    lab_of = {c: i + 1 for i, c in enumerate(T.code2011)}
    G["lab"] = G.code2011.map(lab_of).astype("int32")
    G[["minx", "miny", "maxx", "maxy"]] = G.geometry.bounds.values
    T["lab"] = T.code2011.map(lab_of)
    T["has_poly"] = T.code2011.isin(G.code2011)
    T["poly_lab"] = np.where(T.has_poly, T.lab, -1)
    pts = T[T.lon.notna()][["lab", "lon", "lat", "has_poly", "poly_lab"]].reset_index(drop=True)
    log.info(f"villages {len(T):,}; polygons {len(G):,}; with a point {len(pts):,}")

    summ = []
    for y in sorted(E.year.unique()):
        part, sp = PARTS / f"q04a_{y}.parquet", PARTS / f"ringkas_{y}.parquet"
        ev = E[E.year == y]
        if part.exists() and sp.exists():
            S_ = pd.read_parquet(sp)
            if set(S_.event_id) == set(ev.event_id):
                summ.append(S_)
                log.info(f"{y}: part exists, skipped")
                continue
        t0, rows, inf = time.time(), [], []
        for r in ev.itertuples():
            a, sd, pg, tr, ginfo = read_grid(r)
            out, info = burn_event(a, sd, pg, tr, G, pts)
            out = out[out.mmi_mean >= KEEP_MIN]
            assert not (out.mmi_mean > info["grid_max"] + 1e-4).any(), f"{r.event_id}: village mean above grid max"
            assert not (out.pga_mean > info["grid_pga_max"] * (1 + 1e-5)).any(), f"{r.event_id}: PGA above grid max"
            out.insert(0, "event_id", r.event_id)
            rows.append(out)
            inf.append({"event_id": r.event_id, **info, **ginfo, "n_rows": len(out),
                        "n_vi": int((out.mmi_mean >= 6).sum()), "n_pga_na": int(out.pga_mean.isna().sum()),
                        "has_std": sd is not None})
        P_ = pd.concat(rows, ignore_index=True) if rows else pd.DataFrame()
        S_ = pd.DataFrame(inf)
        P_.to_parquet(part, index=False)
        S_.to_parquet(sp, index=False)
        summ.append(S_)
        log.info(f"{y}: events {len(ev):,}, rows {len(P_):,}, VI+ rows {int(S_.n_vi.sum()):,}, {time.time() - t0:,.0f} s")

    # ── assemble ──
    inv = {i + 1: c for i, c in enumerate(T.code2011)}
    A = pd.concat([pd.read_parquet(PARTS / f"q04a_{y}.parquet") for y in sorted(E.year.unique())], ignore_index=True)
    A["code2011"] = A.lab.map(inv)
    assert A.code2011.notna().all() and not A.duplicated(["event_id", "code2011"]).any()
    assert (A.mmi_mean >= KEEP_MIN).all()
    A = A.merge(E[["event_id", "time_utc"]], on="event_id", how="left", validate="m:1")
    A = A[["event_id", "time_utc", "code2011", "mmi_mean", "pga_mean", "mmi_std", "n_sub", "method"]]
    for c in ("mmi_mean", "pga_mean", "mmi_std"):
        A[c] = A[c].astype("float32")
    S = pd.concat(summ, ignore_index=True).merge(
        E.drop(columns=["lon_min", "lon_max", "lat_min", "lat_max"]), on="event_id", how="left", validate="1:1")
    assert len(S) == len(E)

    # ── checks ──
    # SM4: grid PGA max (ln g) vs info.json output PGA max_grid (g)
    chk = []
    for r in S[S.fmt == "sm4"].itertuples():
        f = SMF / r.event_id / "info.json"
        if not f.exists():
            continue
        try:
            gm = json.loads(f.read_text())["output"]["ground_motions"]
            pg = gm.get("PGA") or gm.get("pga")
            mg, un = float(pg["max_grid"]), pg.get("units")
        except (KeyError, TypeError, ValueError):
            continue
        chk.append({"event_id": r.event_id, "info_max_g": mg, "units": un, "grid_max_g": math.exp(r.pga_ln_max)})
    C = pd.DataFrame(chk)
    lnu = C.units == "ln(g)"                       # a few info.json files report max_grid in ln(g)
    C.loc[lnu, "info_max_g"] = np.exp(C.info_max_g[lnu])
    C["rel"] = (C.grid_max_g - C.info_max_g).abs() / C.info_max_g
    bad = C[(C.grid_max_g - C.info_max_g).abs() > 0.0006 + 0.002 * C.info_max_g]
    log.info(f"check SM4 PGA unit: events with info.json max_grid {len(C):,}; units {C.units.value_counts().to_dict()}; "
             f"max relative diff exp(max ln) vs max_grid {C.rel.max():.2e}; outside rounding {len(bad)}")
    assert len(bad) == 0, bad.head().to_string()
    pd.DataFrame([{"butir": "gempa SM4 dengan info.json max_grid", "nilai": len(C)},
                  {"butir": "satuan info.json PGA", "nilai": ";".join(f"{k}:{v}" for k, v in C.units.value_counts().items())},
                  {"butir": "maks selisih relatif exp(maks ln grid) vs max_grid", "nilai": f"{C.rel.max():.2e}"},
                  {"butir": "di luar pembulatan", "nilai": len(bad)}]).to_csv(TAB / "q04a_cek_satuan_pga.csv", index=False)

    A.to_parquet(CDV / "q04a_shakemap_desa_2011.parquet", index=False)
    S.to_parquet(CDV / "q04a_shakemap_gempa_2011.parquet", index=False)
    A2 = pd.read_parquet(CDV / "q04a_shakemap_desa_2011.parquet")
    assert len(A2) == len(A) and A2.event_id.nunique() <= len(E)
    log.info(f"Output q04a_shakemap_desa_2011.parquet: {len(A):,} rows; events with >= 1 row {A.event_id.nunique():,} "
             f"of {len(E):,}; villages ever with a row {A.code2011.nunique():,}; sha256 {sha(CDV / 'q04a_shakemap_desa_2011.parquet')}")
    log.info(f"Output q04a_shakemap_gempa_2011.parquet: {len(S):,} events; sha256 {sha(CDV / 'q04a_shakemap_gempa_2011.parquet')}")
    log.info(f"method {A.method.value_counts().to_dict()}; k {S.k.value_counts().sort_index().to_dict()}; "
             f"PGA missing in kept rows {int(A.pga_mean.isna().sum()):,}; mmi_std missing {int(A.mmi_std.isna().sum()):,}")

    # ── aggregate QA tables ──
    S["n_villages_vi"] = S.n_vi
    yr = S.groupby("year").agg(gempa=("event_id", "size"), baris=("n_rows", "sum"), baris_VI=("n_vi", "sum"))
    yr.to_csv(TAB / "q04a_per_tahun.csv")
    fm = S.groupby("fmt").agg(gempa=("event_id", "size"), baris=("n_rows", "sum"), baris_VI=("n_vi", "sum"),
                              satuan_pga_mentah=("pga_unit_raw", lambda s: ";".join(sorted(set(s)))))
    fm.to_csv(TAB / "q04a_format.csv")
    vi = A[A.mmi_mean >= 6]
    bands = pd.cut(A.mmi_mean, [2, 4, 5, 6, 7, 8, 12], right=False)
    ds = A.groupby(bands, observed=True).agg(baris=("mmi_mean", "size"), pga_median=("pga_mean", "median"),
                                             pga_p10=("pga_mean", lambda s: s.quantile(.1)),
                                             pga_p90=("pga_mean", lambda s: s.quantile(.9)))
    ds.index = ds.index.astype(str)
    ds.round(3).to_csv(TAB / "q04a_pga_per_pita_mmi.csv")
    log.info(f"village x event VI+ {len(vi):,}; villages ever VI+ {vi.code2011.nunique():,}\nPGA (%g) by MMI band:\n"
             + ds.round(3).to_string())

    compare_c11(A, E, T, G)

    # ── delete parts once the final file is verified ──
    n_parts = sum(len(pd.read_parquet(PARTS / f"q04a_{y}.parquet")) for y in sorted(E.year.unique()))
    assert n_parts == len(A2)
    shutil.rmtree(PARTS)
    log.info(f"parts removed ({n_parts:,} rows = final file)")
    for f in sorted(TAB.glob("q04a_*.csv")):
        log.info(f"Output {f.name}: sha256 {sha(f)}")
    log.info(f"done in {time.time() - t_start:,.0f} s")


if __name__ == "__main__":
    main()
