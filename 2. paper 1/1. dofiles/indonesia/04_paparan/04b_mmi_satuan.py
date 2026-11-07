# Asal: /Users/billytulungen/GDrive/01. Arsip/PhD Project/15. gempa konflik (gabungan)/12. paper 1 baru/1. code/04_paparan/04b_mmi_satuan.py, diubah: path saja
"""
04b_mmi_satuan.py
-----------------
Stage 4b: area-weighted mean MMI per stable unit for every preferred ComCat ShakeMap, 1990-2024.

Method. For each event the unit polygons (03a) are burned onto a supersampled copy of the event's MMI grid: each
pixel is split into K x K sub-cells, K = ceil(pixel size / SUB_DEG), so a sub-cell is at most SUB_DEG (~185 m) wide.
A unit's MMI is the mean of the parent-pixel values over the sub-cells whose centres fall inside it, i.e. the mean
weighted by overlap area at sub-cell resolution (the a3 chain used the same idea with K = 5 through rasterstats).
Units with no sub-cell centre (smaller than one sub-cell) and units located only by a kecamatan centroid (03a,
geo_src = kec_centroid) take the value at their point (representative point / centroid); method = 'point'.
mmi_std (ShakeMap uncertainty) is averaged the same way when the event has an mmi_std grid.

Input:  00. input/usgs_shakemap/manifest.csv, catalog_1990_2024.csv, raster/<year>/<id>_mmi_{mean,std}.tif,
        gridxml/<year>/<id>_grid.xml.gz (7 events without a raster); 4. cleandata/units_peta.gpkg,
        units_titik.parquet (03a)
Output: 3. temp/mmi_parts/mmi_<year>.parquet (resumable), 4. cleandata/mmi_satuan_gempa.parquet (event_id,
        unit_id, mmi_mean, mmi_std, method), 4. cleandata/mmi_gempa_ringkas.parquet (one row per event),
        quality_reports/qa/04b_mmi_satuan_qa.md

Notes:
  - Rows are kept when mmi_mean >= KEEP_MIN (MMI II); a unit without a row was below that or outside the grid.
  - Full 03a geometries are burnt (no simplification). A test on five events (27 Oct) showed simplification at
    ~33 m changes unit means by at most 0.09 MMI (p99 0.005) with no VI+ flips, but saves little time.
  - Grid values outside [1, 12] (999, 0 fill, NaN) are treated as no data.
"""
import gzip
import logging
import math
import re
import sys
import time
from datetime import date
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
import shapely
from affine import Affine
from rasterio.features import rasterize

PROJECT_ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
SM = PROJECT_ROOT / "00. input" / "usgs_shakemap"
CD = PROJECT_ROOT / "4. cleandata"
PARTS = PROJECT_ROOT / "3. temp" / "mmi_parts"
PARTS.mkdir(parents=True, exist_ok=True)
QA = PROJECT_ROOT / "quality_reports" / "qa" / "04b_mmi_satuan_qa.md"
logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(PROJECT_ROOT / "2. log" / "04b_mmi_satuan.log", mode="a"),
                              logging.StreamHandler(sys.stdout)])
log = logging.getLogger(__name__)
SUB_DEG = 1 / 600                 # max sub-cell width, degrees (~185 m)
MAX_CELLS = 80_000_000            # cap on supersampled cells per event
KEEP_MIN = 2.0
MMI_LO, MMI_HI = 1.0, 12.0
YEARS = range(1990, 2025)


def valid(a: np.ndarray) -> np.ndarray:
    """True where a grid value is a real MMI."""
    return np.isfinite(a) & (a >= MMI_LO) & (a <= MMI_HI)


def read_grid(row) -> tuple[np.ndarray, np.ndarray | None, Affine]:
    """MMI mean (and std if present) array and transform for one event."""
    y = int(row.year)
    tif = SM / "raster" / str(y) / f"{row.event_id}_mmi_mean.tif"
    if tif.exists():
        with rasterio.open(tif) as s:
            a, tr = s.read(1).astype("float32"), s.transform
            assert s.crs is not None and s.crs.to_epsg() == 4326, f"{tif}: CRS {s.crs}"
        sd = None
        tstd = tif.with_name(f"{row.event_id}_mmi_std.tif")
        if tstd.exists():
            with rasterio.open(tstd) as s:
                if s.shape == a.shape and s.transform == tr:
                    sd = s.read(1).astype("float32")
        return a, sd, tr
    gx = SM / "gridxml" / str(y) / f"{row.event_id}_grid.xml.gz"
    txt = gzip.open(gx, "rt").read()
    spec = dict(re.findall(r'(\w+)="([^"]*)"', re.search(r"<grid_specification[^>]*>", txt).group(0)))
    fields = {n: int(i) - 1 for i, n in re.findall(r'<grid_field index="(\d+)" name="(\w+)"', txt)}
    body = re.search(r"<grid_data>(.*)</grid_data>", txt, re.S).group(1)
    d = np.array(body.split(), dtype="float64").reshape(-1, len(fields))
    nlon, nlat = int(spec["nlon"]), int(spec["nlat"])
    assert len(d) == nlon * nlat, f"{gx}: {len(d)} points, expected {nlon}x{nlat}"
    lon0, lat1 = float(spec["lon_min"]), float(spec["lat_max"])
    dx = (float(spec["lon_max"]) - lon0) / (nlon - 1)
    dy = (lat1 - float(spec["lat_min"])) / (nlat - 1)
    # grid.xml points are pixel centres, rows from north to south, lon fastest
    assert np.allclose(d[:nlon, fields["LAT"]], lat1) and np.allclose(d[1, fields["LON"]] - d[0, fields["LON"]], dx,
                                                                     atol=1e-4)
    a = d[:, fields["MMI"]].reshape(nlat, nlon).astype("float32")
    tr = Affine(dx, 0, lon0 - dx / 2, 0, -dy, lat1 + dy / 2)
    return a, None, tr


def burn_event(a: np.ndarray, sd: np.ndarray | None, tr: Affine, G: gpd.GeoDataFrame, pts: pd.DataFrame
               ) -> tuple[pd.DataFrame, dict]:
    """Area-weighted mean MMI per unit for one grid; point sampling for units without a sub-cell."""
    h, w = a.shape
    left, top = tr.c, tr.f
    right, bottom = left + tr.a * w, top + tr.e * h
    ok = valid(a)
    k = max(1, math.ceil(abs(tr.a) / SUB_DEG))
    while k > 1 and h * w * k * k > MAX_CELLS:
        k -= 1
    sub = G[(G.maxx >= left) & (G.minx <= right) & (G.maxy >= bottom) & (G.miny <= top)]
    info = {"k": k, "n_poly_bbox": len(sub), "grid_max": float(a[ok].max()) if ok.any() else np.nan}
    res = []
    if len(sub):
        trk = Affine(tr.a / k, 0, left, 0, tr.e / k, top)
        lab = rasterize(zip(sub.geometry.values, sub.lab.values), out_shape=(h * k, w * k), transform=trk, fill=0,
                        dtype="int32", all_touched=False)
        idx = np.flatnonzero(lab)                         # labelled sub-cells only
        L = lab.ravel()[idx]
        del lab
        par = (idx // (w * k) // k) * w + (idx % (w * k)) // k    # parent pixel of each labelled sub-cell
        m = ok.ravel()[par]
        L, par = L[m], par[m]
        n = np.bincount(L, minlength=G.lab.max() + 1)
        s = np.bincount(L, weights=a.ravel()[par].astype("float64"), minlength=len(n))
        hit = np.nonzero(n)[0]
        out = pd.DataFrame({"lab": hit, "mmi_mean": s[hit] / n[hit], "n_sub": n[hit]})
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
    else:
        burnt = set()
    # point sampling: polygons without a sub-cell, and point-only units
    pp = pts[(pts.lon >= left) & (pts.lon <= right) & (pts.lat >= bottom) & (pts.lat <= top)
             & ~pts.lab.isin(burnt) & (pts.poly_lab.isin(sub.lab) | ~pts.has_poly)]
    if len(pp):
        col = np.floor((pp.lon.values - left) / tr.a).astype(int)
        row = np.floor((pp.lat.values - top) / tr.e).astype(int)
        inb = (col >= 0) & (col < w) & (row >= 0) & (row < h)
        v = np.full(len(pp), np.nan, dtype="float32")
        v[inb] = a[row[inb], col[inb]]
        vs = np.full(len(pp), np.nan, dtype="float32")
        if sd is not None:
            vs[inb] = sd[row[inb], col[inb]]
        good = valid(v)
        res.append(pd.DataFrame({"lab": pp.lab.values[good], "mmi_mean": v[good].astype("float64"), "n_sub": 0,
                                 "mmi_std": vs[good].astype("float64"), "method": "point"}))
        info["n_point"] = int(good.sum())
        info["n_point_poly"] = int((good & pp.has_poly.values).sum())
    out = pd.concat(res, ignore_index=True) if res else pd.DataFrame(
        columns=["lab", "mmi_mean", "n_sub", "mmi_std", "method"])
    info["unit_max"] = float(out.mmi_mean.max()) if len(out) else np.nan
    return out, info


def main() -> None:
    log.info(f"Python {sys.version.split()[0]}, geopandas {gpd.__version__}, rasterio {rasterio.__version__}, "
             f"shapely {shapely.__version__}")
    M = pd.read_csv(SM / "manifest.csv")
    Cat = pd.read_csv(SM / "catalog_1990_2024.csv", usecols=["event_id", "time_utc", "lat", "lon", "mag",
                                                              "depth_km"])
    M = M.merge(Cat, on="event_id", how="left", validate="1:1")
    assert M.time_utc.notna().all()
    has_tif = [(SM / "raster" / str(int(r.year)) / f"{r.event_id}_mmi_mean.tif").exists() for r in M.itertuples()]
    has_xml = [(SM / "gridxml" / str(int(r.year)) / f"{r.event_id}_grid.xml.gz").exists() for r in M.itertuples()]
    M["src_grid"] = np.where(has_tif, "tif", np.where(has_xml, "gridxml", "none"))
    log.info(f"events: {len(M):,}; grid source {M.src_grid.value_counts().to_dict()}")
    assert (M.src_grid != "none").all(), "events without any grid"

    T = pd.read_parquet(CD / "units_titik.parquet")
    G = gpd.read_file(CD / "units_peta.gpkg")
    assert G.crs.to_epsg() == 4326 and G.unit_id.is_unique
    G = G[~G.geometry.is_empty].reset_index(drop=True)
    lab_of = {u: i + 1 for i, u in enumerate(T.unit_id)}            # 1..N over all units, 0 = none
    G["lab"] = G.unit_id.map(lab_of).astype("int32")
    G[["minx", "miny", "maxx", "maxy"]] = G.geometry.bounds.values
    T["lab"] = T.unit_id.map(lab_of)
    T["has_poly"] = T.unit_id.isin(G.unit_id)
    T["poly_lab"] = np.where(T.has_poly, T.lab, -1)
    pts = T[T.lon.notna()][["lab", "lon", "lat", "has_poly", "poly_lab"]].reset_index(drop=True)
    log.info(f"units {len(T):,}; polygons {len(G):,}; with a point {len(pts):,}")

    summ = []
    for y in YEARS:
        part = PARTS / f"mmi_{y}.parquet"
        sp = PARTS / f"ringkas_{y}.parquet"
        ev = M[M.year == y]
        if part.exists() and sp.exists():
            summ.append(pd.read_parquet(sp))
            continue
        t0, rows, inf = time.time(), [], []
        for r in ev.itertuples():
            a, sd, tr = read_grid(r)
            out, info = burn_event(a, sd, tr, G, pts)
            out = out[out.mmi_mean >= KEEP_MIN]
            assert not (out.mmi_mean > info["grid_max"] + 1e-4).any(), f"{r.event_id}: unit mean above grid max"
            out.insert(0, "event_id", r.event_id)
            rows.append(out)
            inf.append({"event_id": r.event_id, **info, "n_rows": len(out),
                        "n_vi": int((out.mmi_mean >= 6).sum()), "has_std": sd is not None})
        P_ = pd.concat(rows, ignore_index=True) if rows else pd.DataFrame()
        S_ = pd.DataFrame(inf)
        P_.to_parquet(part, index=False)
        S_.to_parquet(sp, index=False)
        summ.append(S_)
        log.info(f"{y}: events {len(ev):,}, rows {len(P_):,}, VI+ rows {int(S_.n_vi.sum()) if len(S_) else 0:,}, "
                 f"{time.time() - t0:,.0f} s")

    inv = {i + 1: u for i, u in enumerate(T.unit_id)}
    A = pd.concat([pd.read_parquet(PARTS / f"mmi_{y}.parquet") for y in YEARS
                   if (PARTS / f"mmi_{y}.parquet").stat().st_size > 0], ignore_index=True)
    A["unit_id"] = A.lab.map(inv)
    assert A.unit_id.notna().all() and not A.duplicated(["event_id", "unit_id"]).any()
    A = A[["event_id", "unit_id", "mmi_mean", "mmi_std", "n_sub", "method"]]
    A["mmi_mean"], A["mmi_std"] = A.mmi_mean.astype("float32"), A.mmi_std.astype("float32")
    A.to_parquet(CD / "mmi_satuan_gempa.parquet", index=False)
    S = pd.concat(summ, ignore_index=True).merge(M[["event_id", "year", "time_utc", "lat", "lon", "mag", "depth_km",
                                                    "source", "version", "map_status", "maxmmi", "src_grid"]],
                                                 on="event_id", how="left", validate="1:1")
    S.to_parquet(CD / "mmi_gempa_ringkas.parquet", index=False)
    log.info(f"Output: {CD / 'mmi_satuan_gempa.parquet'} ({len(A):,} rows); events {len(S):,}")

    # ── QA ───────────────────────────────────────────────────────────────────
    vi = A[A.mmi_mean >= 6]
    per_dec = S.assign(dec=(S.year // 10 * 10).astype(int)).groupby("dec").agg(
        events=("event_id", "size"), events_vi=("n_vi", lambda s: int((s > 0).sum())), rows_vi=("n_vi", "sum"))
    top = S.sort_values("n_vi", ascending=False).head(15)[["event_id", "time_utc", "mag", "source", "version",
                                                           "maxmmi", "grid_max", "unit_max", "n_vi"]]
    md = lambda d: "\n".join(["| " + " | ".join(map(str, d.columns)) + " |", "|" + "---|" * d.shape[1]] +
                             ["| " + " | ".join(map(str, r)) + " |" for r in d.itertuples(index=False)])
    q = [f"# QA 04b: MMI per satuan per gempa ({date.today()})", "",
         f"- Gempa: {len(S):,} (raster {int((S.src_grid == 'tif').sum()):,}, grid.xml "
         f"{int((S.src_grid == 'gridxml').sum()):,}). Baris satuan×gempa dengan MMI >= {KEEP_MIN}: {len(A):,}.",
         f"- Cara: luas {int((A.method == 'area').sum()):,}, titik {int((A.method == 'point').sum()):,} (poligon "
         f"terlalu kecil atau satuan bertitik pusat kecamatan).",
         f"- Faktor supersampling K: {S.k.value_counts().sort_index().to_dict()}.",
         f"- Rata-rata satuan tidak pernah melebihi maksimum grid gempanya (assert per gempa).",
         f"- Selisih maksimum grid dan `maxmmi` ComCat: median {(S.grid_max - S.maxmmi).median():.3f}, "
         f"|selisih| > 0,1 pada {int(((S.grid_max - S.maxmmi).abs() > 0.1).sum()):,} gempa.",
         f"- Satuan×gempa VI+: {len(vi):,}; satuan yang pernah VI+ 1990–2024: {vi.unit_id.nunique():,}; "
         f"2005–2024: {vi[vi.event_id.isin(S[S.year >= 2005].event_id)].unit_id.nunique():,}.", "",
         "## Per dekade", "", md(per_dec.reset_index()), "",
         "## 15 gempa dengan satuan VI+ terbanyak", "", md(top.round(3)), ""]
    QA.write_text("\n".join(q))
    log.info(f"QA: {QA}")


if __name__ == "__main__":
    main()
