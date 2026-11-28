"""
d44_mmi_dalam_satuan_v4.py  (v2_fable; deviation D28, logged in log_deviasi_v3.md 18:40 before this code)
--------------------------
Descriptive: how much does ShakeMap intensity vary INSIDE a unit? Exposure only; the conflict outcome is not read.
For the 2001-2024 events that give MMI >= VI to at least one unit, the KRB 3-4 unit polygons are burnt on the
supersampled event grid exactly as in c11_mmi_cas26.py (read_grid copied verbatim; same SUB_DEG, MAX_CELLS,
all_touched=False). Per unit x event: area-weighted mean (asserted equal to c11), within-unit SD over sub-cells,
min, max, share of area >= VI, number of distinct ShakeMap pixels touched.
Reports (a) the within-unit SD; (b) mean>=VI vs max>=VI vs share>=50%; (c) reliability ratio
lambda = Var_between / (Var_between + Var_within), the attenuation factor of a grid-level regression on a
village-level outcome, area- and unit-weighted, demeaned by event and by event x province; (d) the switching units
of the main sample at their defining episode.
Input : 00. input/usgs_shakemap; v2_fable/4. cleandata/{c11_units_peta_CAS26.gpkg, c11_mmi_gempa_ringkas_CAS26,
        c11_mmi_satuan_gempa_CAS26, c11_episode_CAS26, d10_panel_paparan_v3_vi.dta, d21b_krb_satuan_v3.dta}
Output: 4. cleandata/d44_mmi_dalam_satuan_v4.parquet, 5. output/tables/d44_ringkas_v4.csv; log 2. log/
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/d44_mmi_dalam_satuan_v4.py"
"""
from __future__ import annotations

import gzip
import math
import re
import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
from affine import Affine
from rasterio.features import rasterize

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

log = K.get_log("d44_mmi_dalam_satuan_v4")
PROJECT_ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
SM = PROJECT_ROOT / "00. input" / "usgs_shakemap"
SUB_DEG, MAX_CELLS, MMI_LO, MMI_HI = 1 / 600, 80_000_000, 1.0, 12.0
VI, FELT = 6.0, 4.0


def valid(a: np.ndarray) -> np.ndarray:
    return np.isfinite(a) & (a >= MMI_LO) & (a <= MMI_HI)


def read_grid(row) -> tuple[np.ndarray, Affine]:
    """verbatim from c11_mmi_cas26.read_grid (std grid dropped)"""
    y = int(row.year)
    tif = SM / "raster" / str(y) / f"{row.event_id}_mmi_mean.tif"
    if tif.exists():
        with rasterio.open(tif) as s:
            a, tr = s.read(1).astype("float32"), s.transform
            assert s.crs is not None and s.crs.to_epsg() == 4326, f"{tif}: CRS {s.crs}"
        return a, tr
    gx = SM / "gridxml" / str(y) / f"{row.event_id}_grid.xml.gz"
    txt = gzip.open(gx, "rt").read()
    spec = dict(re.findall(r'(\w+)="([^"]*)"', re.search(r"<grid_specification[^>]*>", txt).group(0)))
    fields = {n: int(i) - 1 for i, n in re.findall(r'<grid_field index="(\d+)" name="(\w+)"', txt)}
    body = re.search(r"<grid_data>(.*)</grid_data>", txt, re.S).group(1)
    d = np.array(body.split(), dtype="float64").reshape(-1, len(fields))
    nlon, nlat = int(spec["nlon"]), int(spec["nlat"])
    assert len(d) == nlon * nlat
    lon0, lat1 = float(spec["lon_min"]), float(spec["lat_max"])
    dx = (float(spec["lon_max"]) - lon0) / (nlon - 1)
    dy = (lat1 - float(spec["lat_min"])) / (nlat - 1)
    a = d[:, fields["MMI"]].reshape(nlat, nlon).astype("float32")
    return a, Affine(dx, 0, lon0 - dx / 2, 0, -dy, lat1 + dy / 2)


def burn_stats(a: np.ndarray, tr: Affine, G: gpd.GeoDataFrame) -> pd.DataFrame:
    """Per-unit sub-cell statistics, same rasterisation as c11.burn_event."""
    h, w = a.shape
    left, top = tr.c, tr.f
    right, bottom = left + tr.a * w, top + tr.e * h
    ok = valid(a)
    k = max(1, math.ceil(abs(tr.a) / SUB_DEG))
    while k > 1 and h * w * k * k > MAX_CELLS:
        k -= 1
    sub = G[(G.maxx >= left) & (G.minx <= right) & (G.maxy >= bottom) & (G.miny <= top)]
    if not len(sub):
        return pd.DataFrame()
    trk = Affine(tr.a / k, 0, left, 0, tr.e / k, top)
    lab = rasterize(zip(sub.geometry.values, sub.lab.values), out_shape=(h * k, w * k), transform=trk, fill=0,
                    dtype="int32", all_touched=False)
    idx = np.flatnonzero(lab)
    L = lab.ravel()[idx]
    del lab
    par = (idx // (w * k) // k) * w + (idx % (w * k)) // k
    m = ok.ravel()[par]
    L, par = L[m], par[m]
    v = a.ravel()[par].astype("float64")
    D = pd.DataFrame({"lab": L, "v": v, "par": par})
    g = D.groupby("lab")
    out = g.v.agg(n_sub="size", mmi_mean="mean", mmi_min="min", mmi_max="max")
    out["ss_w"] = ((D.v - g.v.transform("mean")) ** 2).groupby(D.lab).sum()
    out["sh_vi"] = (D.v >= VI).groupby(D.lab).mean()
    out["n_pix"] = g.par.nunique()
    out["k"] = k
    return out.reset_index()


def main() -> None:
    KRB = pd.read_stata(K.CLEAN / "d21b_krb_satuan_v3.dta").set_index("uid").krb_sedang_tinggi
    P10 = pd.read_stata(K.CLEAN / "d10_panel_paparan_v3_vi.dta")
    U = P10[P10.t == 1][["uid", "unit_id", "prov"]].set_index("uid")
    U["krb"] = KRB.reindex(U.index).fillna(0).astype(int)
    UK = U[U.krb == 1]
    log.info(f"KRB 3-4 units: {len(UK):,}")
    G = gpd.read_file(K.CLEAN / "c11_units_peta_CAS26.gpkg")
    G = G[~G.geometry.is_empty & G.unit_id.isin(UK.unit_id)].reset_index(drop=True)
    G["lab"] = np.arange(1, len(G) + 1, dtype="int32")
    G[["minx", "miny", "maxx", "maxy"]] = G.geometry.bounds.values
    G["area_km2"] = G.to_crs(6933).area / 1e6
    log.info(f"KRB units with a polygon: {len(G):,} ({len(UK) - len(G):,} point-only, no within variation)")
    prov_of = UK.reset_index().set_index("unit_id").prov

    R = pd.read_parquet(K.CLEAN / "c11_mmi_gempa_ringkas_CAS26.parquet")
    R = R[(R.n_vi > 0) & (R.year >= 2001)].reset_index(drop=True)
    log.info(f"events 2001-2024 with a unit at MMI >= VI: {len(R)}")
    C11 = pd.read_parquet(K.CLEAN / "c11_mmi_satuan_gempa_CAS26.parquet",
                          columns=["event_id", "unit_id", "mmi_mean", "method"])
    C11 = C11[(C11.method == "area") & C11.event_id.isin(R.event_id)].set_index(["event_id", "unit_id"]).mmi_mean

    parts = []
    for i, row in enumerate(R.itertuples()):
        a, tr = read_grid(row)
        o = burn_stats(a, tr, G)
        if len(o):
            o = o.merge(G[["lab", "unit_id", "area_km2"]], on="lab").drop(columns="lab")
            o["event_id"] = row.event_id
            o = o[(o.mmi_mean >= FELT) | (o.mmi_max >= VI)]
            parts.append(o)
        if (i + 1) % 20 == 0:
            log.info(f"  {i + 1}/{len(R)} events")
    A = pd.concat(parts, ignore_index=True)
    A["prov"] = A.unit_id.map(prov_of).astype(int)
    A["sd_w"] = np.sqrt(A.ss_w / A.n_sub)
    # identity with c11 (area method)
    ref = C11.reindex(pd.MultiIndex.from_frame(A[["event_id", "unit_id"]])).to_numpy()
    okr = np.isfinite(ref)
    dmax = float(np.abs(A.mmi_mean.to_numpy()[okr] - ref[okr]).max())
    log.info(f"identity with c11: {okr.sum():,}/{len(A):,} rows matched, max |diff| {dmax:.2e}")
    assert dmax < 1e-5
    A.to_parquet(K.CLEAN / "d44_mmi_dalam_satuan_v4.parquet", index=False)
    log.info(f"unit x event rows (mean >= {FELT} or max >= {VI}): {len(A):,}; events {A.event_id.nunique()}")

    rows = []

    def add(name, val, note=""):
        rows.append(dict(ukuran=name, nilai=val, catatan=note))
        log.info(f"{name}: {val:.4f}  {note}" if isinstance(val, float) else f"{name}: {val}  {note}")

    F = A[A.mmi_mean >= FELT]
    q = F.sd_w.quantile([0.5, 0.75, 0.9, 0.99])
    add("SD dalam satuan, median (MMI >= IV)", float(q[0.5]))
    add("SD dalam satuan, p75", float(q[0.75]))
    add("SD dalam satuan, p90", float(q[0.9]))
    add("SD dalam satuan, p99", float(q[0.99]))
    add("pangsa satuan x gempa dengan 1 piksel saja", float((F.n_pix == 1).mean()))
    add("selisih maks-min, median", float((F.mmi_max - F.mmi_min).median()))
    add("luas satuan km2, median", float(F.area_km2.median()))
    F = F.assign(qa=pd.qcut(F.area_km2, 5, labels=False))
    for qa, s in F.groupby("qa"):
        add(f"kuintil luas {qa + 1}: SD median / p90",
            float(s.sd_w.median()), f"p90 {s.sd_w.quantile(.9):.3f}; luas {s.area_km2.min():.2f}-{s.area_km2.max():.1f} km2")
    N = A[(A.mmi_mean >= 5) & (A.mmi_mean < 7)]
    add("dekat ambang (5-7): SD median", float(N.sd_w.median()), f"n {len(N):,}; p90 {N.sd_w.quantile(.9):.3f}")
    # (b) classification
    m6, x6, s5 = A.mmi_mean >= VI, A.mmi_max >= VI, A.sh_vi >= 0.5
    add("rata-rata >= VI (n)", int(m6.sum()))
    add("maks >= VI (n)", int(x6.sum()))
    add("pangsa >= 50% (n)", int(s5.sum()))
    add("rata-rata >= VI tetapi pangsa < 50%", int((m6 & ~s5).sum()))
    add("pangsa >= 50% tetapi rata-rata < VI", int((s5 & ~m6).sum()))
    add("maks >= VI tetapi rata-rata < VI", int((x6 & ~m6).sum()))
    add("rata-rata >= VI: pangsa luas >= VI, median", float(A.loc[m6, "sh_vi"].median()),
        f"p10 {A.loc[m6, 'sh_vi'].quantile(.1):.3f}")

    # (c) reliability among units felt (mean >= IV)
    def lam(df: pd.DataFrame, grp: list[str]) -> tuple[float, float]:
        d = df.copy()
        gm = d.groupby(grp).apply(lambda s: np.average(s.mmi_mean, weights=s.n_sub)).rename("gm")
        d = d.join(gm, on=grp)
        between = float((d.n_sub * (d.mmi_mean - d.gm) ** 2).sum())
        within = float(d.ss_w.sum())
        lam_a = between / (between + within)
        gu = d.groupby(grp).mmi_mean.transform("mean")
        bu = float(((d.mmi_mean - gu) ** 2).mean())
        wu = float((d.ss_w / d.n_sub).mean())
        return lam_a, bu / (bu + wu)

    F = A[A.mmi_mean >= FELT]
    la, lu = lam(F, ["event_id"])
    add("lambda berbobot luas, dalam gempa", la)
    add("lambda berbobot satuan, dalam gempa", lu)
    la, lu = lam(F, ["event_id", "prov"])
    add("lambda berbobot luas, dalam gempa x provinsi", la)
    add("lambda berbobot satuan, dalam gempa x provinsi", lu)

    # (d) switching units of the main sample at their defining episode
    EP = pd.read_parquet(K.CLEAN / "c11_episode_CAS26.parquet")[["ep", "events"]]
    ev_of = {int(r.ep): list(r.events) if not isinstance(r.events, str) else re.findall(r"[\w]+", r.events)
             for r in EP.itertuples()}
    W = P10.pivot(index="uid", columns="t", values="d_fe")
    sw = W.index[(W[1] == 0) & (W.max(1) > 0)]
    S = P10[P10.uid.isin(sw) & P10.uid.isin(UK.index)].groupby("uid").agg(unit_id=("unit_id", "first"),
                                                                          ep=("ep_fe", "max"))
    log.info(f"switching units (KRB): {len(S):,}")
    Ai = A.set_index(["unit_id", "event_id"])
    rec = []
    for r in S.itertuples():
        evs = [e for e in ev_of.get(int(r.ep), []) if (r.unit_id, e) in Ai.index]
        if not evs:
            continue
        best = max(evs, key=lambda e: Ai.loc[(r.unit_id, e), "mmi_mean"])
        x = Ai.loc[(r.unit_id, best)]
        rec.append(dict(unit_id=r.unit_id, mmi_mean=x.mmi_mean, sd_w=x.sd_w, sh_vi=x.sh_vi, mmi_min=x.mmi_min,
                        area_km2=x.area_km2))
    SW = pd.DataFrame(rec)
    add("berpindah dengan poligon & gempa penentu ditemukan", len(SW), f"dari {len(S):,}")
    add("berpindah: rata-rata >= VI di gempa penentu", float((SW.mmi_mean >= VI).mean()))
    add("berpindah: SD dalam satuan, median", float(SW.sd_w.median()), f"p90 {SW.sd_w.quantile(.9):.3f}")
    add("berpindah: pangsa luas >= VI, median", float(SW.sh_vi.median()), f"p10 {SW.sh_vi.quantile(.1):.3f}")
    add("berpindah: pangsa luas >= VI < 50%", float((SW.sh_vi < 0.5).mean()))
    add("berpindah: seluruh luas >= VI (min >= VI)", float((SW.mmi_min >= VI).mean()))
    pd.DataFrame(rows).to_csv(K.TAB / "d44_ringkas_v4.csv", index=False)
    log.info("# done")


if __name__ == "__main__":
    main()
