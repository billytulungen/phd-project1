"""
p03_paparan_ide3.py  (v2_fable; deviation D44, data only; Billy 16 Nov 2026: "ide exposure 3")
---------------------------------------------------------------------------------------------
Earthquake exposure in the promotor's market-access form (slide "ide exposure 3.pptx"), with the time index
corrected as in the ide_exposure deck (Masalah 1: with a fixed m and Richter_kt the literal formula collapses to
(m+1) times the current year's term, so there is no accumulation and no decay):

    Gempa_it = sum_{k : 0 < a_k(t) <= M_YEARS}  exp(-theta * a_k(t)) * Mag_k / max(d_ik, D_MIN)^2

a_k(t): age in years of quake k at the START of the PODES t enumeration (quakes during or after it are excluded);
theta = ln2 / half-life; Mag_k: USGS ComCat preferred magnitude; d_ik: great-circle distance (km) from the unit
point to the epicentre. No outcome is read.

Fixed before the run (log_deviasi_v3 D44): half-life 6 years (pre-specification 27 Sep), window 15 years,
distance floor 10 km, catalogue M >= 5.0, type earthquake, box -12..7 N, 94..142 E (usgs_comcat_m45).
Variants: half-life 3 and 10, no discount, hypocentral distance sqrt(d^2 + depth^2) (no floor needed but kept),
and the split of the main index into NEW (quakes since the previous enumeration start; 2005: since 1 Apr 2002)
and OLD (older quakes in the window), each with the same discount as the main index.
Units: every 2005-anchored CAS26-R unit with a point (c11_units_titik_CAS26); flag `seimbang` marks the
69,257 units of the balanced 2005-2024 panel (p01).

Input (read only): ../00. input/usgs_comcat_m45/{1990..2025}.csv (+ manifest sha256),
                   4. cleandata/c11_units_titik_CAS26.parquet, p01_panel_seimbang_2005_2024.parquet
Output: 4. cleandata/p03_paparan_ide3.{parquet,dta} (unit x wave), 5. output/tables/p03_ringkas_ide3.csv,
        2. log/p03_paparan_ide3.log
"""
import glob
import hashlib
import logging
import sys
from pathlib import Path

import numpy as np
import pandas as pd

V2 = Path("/Users/billytulungen/PhD Project/2. paper 1/v2_fable")
CAT = V2.parent / "00. input/usgs_comcat_m45"
CLEAN = V2 / "4. cleandata"
WAVES = [2005, 2008, 2011, 2014, 2018, 2021, 2024]
ENUM = pd.to_datetime(pd.Series(["2005-04-01", "2008-04-24", "2011-04-01", "2014-04-01", "2018-05-01",
                                 "2021-06-01", "2024-05-02"], index=WAVES))   # = d00_konfig_v3.ENUM_START
PREV_2005 = pd.Timestamp("2002-04-01")      # 2005 has no earlier wave in the panel: NEW = last 3 years
M_MIN = 5.0
M_YEARS = 15.0
D_MIN = 10.0
HALF = {"h6": 6.0, "h3": 3.0, "h10": 10.0, "nod": np.inf}
R_EARTH = 6371.0088
CHUNK = 2000

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(V2 / "2. log/p03_paparan_ide3.log", mode="w"),
                              logging.StreamHandler(sys.stdout)])
log = logging.getLogger("p03")
log.info(f"# p03 started; python {sys.version.split()[0]} pandas {pd.__version__} numpy {np.__version__}")

# ── catalogue, hash-checked against the manifest ────────────────────────────────────────────────────────────
man = pd.read_csv(CAT / "manifest.csv")
for _, r in man.iterrows():
    h = hashlib.sha256((CAT / r.file).read_bytes()).hexdigest()
    assert h == r.sha256, f"catalogue file {r.file} hash differs from manifest"
E = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(str(CAT / "[12]*.csv")))], ignore_index=True)
log.info(f"catalogue rows {len(E):,} ({len(man)} files, hashes OK)")
assert not E.id.duplicated().any()
E["time"] = pd.to_datetime(E.time, utc=True).dt.tz_localize(None)
E = E[(E.type == "earthquake") & (E.mag >= M_MIN)].reset_index(drop=True)
assert E[["latitude", "longitude", "depth", "mag"]].notna().all().all()
log.info(f"quakes M >= {M_MIN}: {len(E):,}, {E.time.min():%Y-%m-%d} to {E.time.max():%Y-%m-%d}; "
         f"M >= 6: {int((E.mag >= 6).sum()):,}; M >= 7: {int((E.mag >= 7).sum()):,}")

# ── units ───────────────────────────────────────────────────────────────────────────────────────────────────
U = pd.read_parquet(CLEAN / "c11_units_titik_CAS26.parquet", columns=["unit_id", "has_podes05", "adm1",
                                                                      "geo_src", "lon", "lat"])
n0 = len(U)
U = U[U.lon.notna() & U.lat.notna()].reset_index(drop=True)
log.info(f"units {n0:,}; dropped without a point (geo_src none) {n0 - len(U):,}; kept {len(U):,}")
bal = set(pd.read_parquet(CLEAN / "p01_panel_seimbang_2005_2024.parquet", columns=["unit_id"]).unit_id)
U["seimbang"] = U.unit_id.isin(bal)
log.info(f"balanced-panel units with a point: {int(U.seimbang.sum()):,} of {len(bal):,}")
assert U.seimbang.sum() >= len(bal) - 50

ulat, ulon = np.radians(U.lat.to_numpy()), np.radians(U.lon.to_numpy())


def jarak(elat: np.ndarray, elon: np.ndarray, i0: int, i1: int) -> np.ndarray:
    """Great-circle distance (km), units i0:i1 x quakes."""
    la, lo = ulat[i0:i1, None], ulon[i0:i1, None]
    a = (np.sin((elat[None, :] - la) / 2) ** 2
         + np.cos(la) * np.cos(elat[None, :]) * np.sin((elon[None, :] - lo) / 2) ** 2)
    return 2 * R_EARTH * np.arcsin(np.sqrt(np.clip(a, 0, 1)))


rows = []
prev = {w: (ENUM[WAVES[i - 1]] if i else PREV_2005) for i, w in enumerate(WAVES)}
for w in WAVES:
    t = ENUM[w]
    age = (t - E.time).dt.total_seconds().to_numpy() / (365.25 * 86400)
    sel = (age > 0) & (age <= M_YEARS)
    Ew = E[sel]
    a = age[sel]
    new = (Ew.time >= prev[w]).to_numpy()
    elat, elon = np.radians(Ew.latitude.to_numpy()), np.radians(Ew.longitude.to_numpy())
    dep = Ew.depth.to_numpy()
    mag = Ew.mag.to_numpy()
    wts = {k: (np.ones_like(a) if np.isinf(h) else np.exp(-np.log(2) / h * a)) for k, h in HALF.items()}
    out = {k: np.zeros(len(U)) for k in ["g_h6", "g_h3", "g_h10", "g_nod", "g_h6_hypo", "g_h6_baru",
                                         "g_h6_lama", "n_gempa", "dmin_km"]}
    for i0 in range(0, len(U), CHUNK):
        i1 = min(i0 + CHUNK, len(U))
        d = jarak(elat, elon, i0, i1)
        inv = mag[None, :] / np.maximum(d, D_MIN) ** 2
        for k in HALF:
            out[f"g_{k}"][i0:i1] = inv @ wts[k]
        out["g_h6_hypo"][i0:i1] = (mag[None, :] / np.maximum(np.sqrt(d ** 2 + dep[None, :] ** 2), D_MIN) ** 2) @ wts["h6"]
        out["g_h6_baru"][i0:i1] = inv[:, new] @ wts["h6"][new]
        out["g_h6_lama"][i0:i1] = inv[:, ~new] @ wts["h6"][~new]
        out["dmin_km"][i0:i1] = d.min(axis=1) if d.shape[1] else np.nan
    out["n_gempa"][:] = len(Ew)
    df = pd.DataFrame(out)
    df.insert(0, "wave", w)
    df.insert(0, "unit_id", U.unit_id.to_numpy())
    assert np.allclose(df.g_h6, df.g_h6_baru + df.g_h6_lama, rtol=1e-9, atol=1e-12)
    rows.append(df)
    log.info(f"wave {w}: enumeration start {t:%Y-%m-%d}; quakes in window {len(Ew):,} (new since "
             f"{prev[w]:%Y-%m-%d}: {int(new.sum()):,}); g_h6 mean {df.g_h6.mean():.5f} median "
             f"{df.g_h6.median():.5f} p99 {df.g_h6.quantile(.99):.4f} max {df.g_h6.max():.4f}")

P = pd.concat(rows, ignore_index=True)
P = P.merge(U[["unit_id", "seimbang", "adm1", "geo_src"]], on="unit_id", how="left", validate="m:1")
P["n_gempa"] = P.n_gempa.astype(int)
assert not P.duplicated(["unit_id", "wave"]).any()
assert (P[[c for c in P if c.startswith("g_")]] >= 0).all().all()
log.info(f"panel: {len(P):,} unit-waves, {P.unit_id.nunique():,} units; balanced {int(P.seimbang.sum()):,} rows")

# share of the index carried by M >= 6 quakes and by the 10 km floor (diagnostics of the functional form)
w = 2011
t = ENUM[w]
age = (t - E.time).dt.total_seconds().to_numpy() / (365.25 * 86400)
sel = (age > 0) & (age <= M_YEARS)
Ew, a = E[sel], age[sel]
wt = np.exp(-np.log(2) / 6 * a) * Ew.mag.to_numpy()
idx = np.flatnonzero(U.seimbang.to_numpy())
d = jarak(np.radians(Ew.latitude.to_numpy()), np.radians(Ew.longitude.to_numpy()), 0, len(U))[idx]
contrib = (wt[None, :] / np.maximum(d, D_MIN) ** 2).sum(axis=0)
big = (Ew.mag >= 6).to_numpy()
log.info(f"diagnostic {w}, balanced units: share of total index from M >= 6 quakes {contrib[big].sum() / contrib.sum():.3f} "
         f"({int(big.sum())} of {len(Ew)} quakes); unit-quake pairs at the {D_MIN:.0f} km floor "
         f"{int((d < D_MIN).sum()):,}; units whose index is > 50% from one quake "
         f"{int(((wt[None, :] / np.maximum(d, D_MIN) ** 2).max(axis=1) / (wt[None, :] / np.maximum(d, D_MIN) ** 2).sum(axis=1) > .5).sum()):,}")

# summary table (balanced units), no unit ids
S = P[P.seimbang].groupby("wave").agg(
    n=("unit_id", "size"), gempa_jendela=("n_gempa", "first"),
    g_h6_rerata=("g_h6", "mean"), g_h6_median=("g_h6", "median"),
    g_h6_p90=("g_h6", lambda s: s.quantile(.9)), g_h6_p99=("g_h6", lambda s: s.quantile(.99)),
    g_h6_maks=("g_h6", "max"), baru_rerata=("g_h6_baru", "mean"), lama_rerata=("g_h6_lama", "mean"))
corr = P[P.seimbang][["g_h6", "g_h3", "g_h10", "g_nod", "g_h6_hypo"]].corr(method="spearman").round(3)
log.info("summary, balanced units:\n" + S.round(5).to_string())
log.info("Spearman correlation, balanced units, all waves:\n" + corr.to_string())
S.to_csv(V2 / "5. output/tables/p03_ringkas_ide3.csv")

for ext in ("parquet", "dta"):
    p = CLEAN / f"p03_paparan_ide3.{ext}"
    if ext == "parquet":
        P.to_parquet(p, index=False)
    else:
        P.to_stata(p, write_index=False, version=118, variable_labels={
            "g_h6": "Gempa_it: sum exp(-ln2/6 age) M/max(d,10)^2, 15y window",
            "g_h3": "as g_h6, half-life 3y", "g_h10": "as g_h6, half-life 10y", "g_nod": "as g_h6, no discount",
            "g_h6_hypo": "as g_h6, hypocentral distance", "g_h6_baru": "g_h6 part: quakes since previous enum",
            "g_h6_lama": "g_h6 part: older quakes in window", "n_gempa": "M>=5 quakes in 15y window",
            "dmin_km": "distance to nearest quake in window (km)", "seimbang": "unit in balanced 2005-2024 panel"})
    log.info(f"written {p.name} sha256 {hashlib.sha256(p.read_bytes()).hexdigest()}")
log.info("# done")
