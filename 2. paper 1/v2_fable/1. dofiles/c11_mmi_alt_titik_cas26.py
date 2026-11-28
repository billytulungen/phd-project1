"""
c11_mmi_alt_titik_cas26.py  (v2_fable, exploratory CAS26 robustness; COPY of the frozen c01b_mmi_alt_titik.py;
changed: config module, CAS26 unit points/polygons and episode file, output name)
-------------------------------------------
Two alternative exposure measures for PAP v2 robustness R5, computed only for the events of candidate episodes
(episodes with >= 1 unit at MMI >= VI whose main shock falls between the 2005 and 2024 enumerations):
  mmi_point : MMI at the unit's representative point on the PREFERRED ShakeMap grid (instead of the area mean of 04b);
  mmi_alt   : area-weighted mean MMI on the rank-1 ALTERNATIVE ShakeMap (00. input/usgs_shakemap/alt), same
              supersampling method as 04b (burn_event copied verbatim from 04b; 04b is not imported because it
              creates folders outside v2_fable at import time).
Exposure only; no outcome data are read.

Input:  4. cleandata/episode.parquet, mmi_gempa_ringkas.parquet, units_peta.gpkg, units_titik.parquet;
        00. input/usgs_shakemap/{manifest.csv, raster, gridxml, alt/manifest_alt.csv, alt/raster}
Output: v2_fable/4. cleandata/c01b_mmi_alt_titik.parquet (event_id, unit_id, mmi_point, mmi_alt, alt_code)
"""
import gzip
import math
import re
import sys
import time

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
from affine import Affine
from rasterio.features import rasterize

sys.path.insert(0, "/Users/billytulungen/PhD Project/2. paper 1/v2_fable/1. dofiles")
import c11_konfig_cas26 as K  # noqa: E402

log = K.get_log("c11_mmi_alt_titik_cas26")
SUB_DEG, MAX_CELLS, KEEP_MIN, MMI_LO, MMI_HI = 1 / 600, 80_000_000, 2.0, 1.0, 12.0


def valid(a):
    return np.isfinite(a) & (a >= MMI_LO) & (a <= MMI_HI)


def read_tif(path):
    with rasterio.open(path) as s:
        a, tr = s.read(1).astype("float32"), s.transform
        assert s.crs is not None and s.crs.to_epsg() == 4326, f"{path}: CRS {s.crs}"
    return a, tr


def read_gridxml(gx):
    txt = gzip.open(gx, "rt").read()
    spec = dict(re.findall(r'(\w+)="([^"]*)"', re.search(r"<grid_specification[^>]*>", txt).group(0)))
    fields = {n: int(i) - 1 for i, n in re.findall(r'<grid_field index="(\d+)" name="(\w+)"', txt)}
    body = re.search(r"<grid_data>(.*)</grid_data>", txt, re.S).group(1)
    d = np.array(body.split(), dtype="float64").reshape(-1, len(fields))
    nlon, nlat = int(spec["nlon"]), int(spec["nlat"])
    lon0, lat1 = float(spec["lon_min"]), float(spec["lat_max"])
    dx = (float(spec["lon_max"]) - lon0) / (nlon - 1)
    dy = (lat1 - float(spec["lat_min"])) / (nlat - 1)
    a = d[:, fields["MMI"]].reshape(nlat, nlon).astype("float32")
    return a, Affine(dx, 0, lon0 - dx / 2, 0, -dy, lat1 + dy / 2)


def read_preferred(event_id, year):
    tif = K.SM / "raster" / str(year) / f"{event_id}_mmi_mean.tif"
    if tif.exists():
        return read_tif(tif)
    return read_gridxml(K.SM / "gridxml" / str(year) / f"{event_id}_grid.xml.gz")


def point_sample(a, tr, pts):
    """Grid value at each point (NaN outside the grid or no data)."""
    h, w = a.shape
    col = np.floor((pts.lon.values - tr.c) / tr.a).astype(int)
    row = np.floor((pts.lat.values - tr.f) / tr.e).astype(int)
    inb = (col >= 0) & (col < w) & (row >= 0) & (row < h)
    v = np.full(len(pts), np.nan, "float32")
    v[inb] = a[row[inb], col[inb]]
    v[~valid(v)] = np.nan
    return v


def burn_event(a, tr, G):
    """Area-weighted mean MMI per unit (copied from 04b, std part dropped)."""
    h, w = a.shape
    left, top = tr.c, tr.f
    right, bottom = left + tr.a * w, top + tr.e * h
    ok = valid(a)
    k = max(1, math.ceil(abs(tr.a) / SUB_DEG))
    while k > 1 and h * w * k * k > MAX_CELLS:
        k -= 1
    sub = G[(G.maxx >= left) & (G.minx <= right) & (G.maxy >= bottom) & (G.miny <= top)]
    if not len(sub):
        return pd.DataFrame(columns=["lab", "mmi"])
    trk = Affine(tr.a / k, 0, left, 0, tr.e / k, top)
    lab = rasterize(zip(sub.geometry.values, sub.lab.values), out_shape=(h * k, w * k), transform=trk, fill=0,
                    dtype="int32", all_touched=False)
    idx = np.flatnonzero(lab)
    L = lab.ravel()[idx]
    del lab
    par = (idx // (w * k) // k) * w + (idx % (w * k)) // k
    m = ok.ravel()[par]
    L, par = L[m], par[m]
    n = np.bincount(L, minlength=G.lab.max() + 1)
    s = np.bincount(L, weights=a.ravel()[par].astype("float64"), minlength=len(n))
    hit = np.nonzero(n)[0]
    return pd.DataFrame({"lab": hit, "mmi": s[hit] / n[hit]})


def main():
    t0 = time.time()
    E = pd.read_parquet(K.EPISODE)
    S = pd.read_parquet(K.CLEAN_OLD / "mmi_gempa_ringkas.parquet", columns=["event_id", "year", "time_utc"])
    S["t"] = pd.to_datetime(S.time_utc, format="ISO8601").dt.tz_localize(None)
    main_t = S.set_index("event_id").t
    E["main_date"] = E.main_event.map(main_t).dt.normalize()
    cand = E[(E.main_date > K.ENUM_START[2005]) & (E.main_date < K.ENUM_START[2024]) & (E.n_vi >= 1)]
    events = sorted({x for s in cand.events for x in s.split(";")})
    log.info(f"candidate episodes {len(cand)}, events {len(events)}")
    yr = S.set_index("event_id").year.astype(int)
    MA = pd.read_csv(K.SM / "alt/manifest_alt.csv")
    MA = MA[(MA.status == "ok") & (MA["rank"] == 1) & MA.event_id.isin(events)]
    alt_path = {}
    for r in MA.itertuples():
        p = K.SM / "alt/raster" / str(yr[r.event_id]) / f"{r.event_id}__r1_mmi_mean.tif"
        if p.exists():
            alt_path[r.event_id] = (p, r.code)
    log.info(f"events with a rank-1 alternative ShakeMap: {len(alt_path)}")

    T = pd.read_parquet(K.UNITS_TITIK, columns=["unit_id", "lon", "lat", "geo_src"])
    pts = T[T.lon.notna()].reset_index(drop=True)
    G = gpd.read_file(K.UNITS_PETA, columns=["unit_id"])
    assert G.crs.to_epsg() == 4326 and G.unit_id.is_unique
    G = G[~G.geometry.is_empty].reset_index(drop=True)
    lab_of = {u: i + 1 for i, u in enumerate(T.unit_id)}
    inv = {i + 1: u for i, u in enumerate(T.unit_id)}
    G["lab"] = G.unit_id.map(lab_of).astype("int32")
    G[["minx", "miny", "maxx", "maxy"]] = G.geometry.bounds.values
    log.info(f"units {len(T):,}, points {len(pts):,}, polygons {len(G):,}  ({time.time() - t0:.0f} s)")

    rows = []
    for i, ev in enumerate(events):
        a, tr = read_preferred(ev, yr[ev])
        v = point_sample(a, tr, pts)
        d = pd.DataFrame({"unit_id": pts.unit_id.values, "mmi_point": v}).dropna()
        d = d[d.mmi_point >= KEEP_MIN]
        if ev in alt_path:
            p, code = alt_path[ev]
            aa, tra = read_tif(p)
            b = burn_event(aa, tra, G)
            b["unit_id"] = b.lab.map(inv)
            # point-only units (no polygon) take the alternative grid value at their point, as 04b does
            vb = point_sample(aa, tra, pts)
            pb = pd.DataFrame({"unit_id": pts.unit_id.values, "mmi": vb}).dropna()
            pb = pb[~pb.unit_id.isin(b.unit_id)]
            b = pd.concat([b[["unit_id", "mmi"]], pb], ignore_index=True)
            b = b[b.mmi >= KEEP_MIN].rename(columns={"mmi": "mmi_alt"})
            d = d.merge(b, on="unit_id", how="outer")
            d["alt_code"] = code
        else:
            d["mmi_alt"], d["alt_code"] = np.nan, None
        d.insert(0, "event_id", ev)
        rows.append(d)
        if i % 25 == 0:
            log.info(f"  {i}/{len(events)} events ({time.time() - t0:.0f} s)")
    out = pd.concat(rows, ignore_index=True)
    out["mmi_point"] = out.mmi_point.astype("float32")
    out["mmi_alt"] = out.mmi_alt.astype("float32")
    assert not out.duplicated(["event_id", "unit_id"]).any()
    out.to_parquet(K.CLEAN / f"c01b_mmi_alt_titik{K.SUFX}.parquet", index=False)
    log.info(f"saved c01b_mmi_alt_titik{K.SUFX}.parquet: {len(out):,} rows; events with alt {out.alt_code.notna().groupby(out.event_id).any().sum()}; "
             f"{time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
