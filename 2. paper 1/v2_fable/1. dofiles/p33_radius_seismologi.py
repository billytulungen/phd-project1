"""
p33_radius_seismologi.py  (v2_fable; deviation D70, logged before this code; no outcome used)
------------------------
Seismological basis for a radius around villages.
(1) Theoretical: epicentral distance at which the Allen, Wald & Worden (2012) intensity prediction equation
    (hypocentral version, OpenQuake class AllenEtAl2012Rhypo; c0 2.085, c1 1.428, c2 -1.402, c4 0.078, m1 -0.209,
    m2 2.042) falls to MMI VI and V, for M 5.0-8.0 and focal depth 10, 35, 70 km (median prediction).
(2) Empirical: for each USGS ShakeMap in the project (c11, 2,114 maps), the largest epicentral distance of a unit with
    area-mean MMI >= VI and >= V; summarised by magnitude class and depth class (median, p90 over quakes).
Input : 4. cleandata/{c11_mmi_satuan_gempa_CAS26.parquet, c11_mmi_gempa_ringkas_CAS26.parquet,
        c11_units_titik_CAS26.parquet}
Output: 5. output/tables/p33_radius_ipe.csv, p33_radius_shakemap.csv; 2. log/p33_radius_seismologi.log
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import brentq

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

log = K.get_log("p33_radius_seismologi")
C0, C1, C2, C4, M1, M2 = 2.085, 1.428, -1.402, 0.078, -0.209, 2.042
src = (K.V2.parent / "00. input/ipe_allen2012/allen_2012_ipe_openquake.py").read_text()
assert "mmi  2.085  1.428  -1.402  0.0  0.078  -0.209   2.042" in src


def ipe(m: float, rh: float) -> float:
    rm = M1 + M2 * np.exp(m - 5.0)
    f = C2 * np.log(np.sqrt(rh ** 2 + rm ** 2)) + (C4 * np.log(rh / 50.0) if rh > 50 else 0.0)
    return C0 + C1 * m + f


rows = []
for m in np.arange(5.0, 8.01, 0.5):
    for h in (10.0, 35.0, 70.0):
        rec = dict(magnitudo=m, kedalaman_km=h, mmi_episentrum=ipe(m, h))
        for thr in (6.0, 5.0):
            if ipe(m, h) < thr:
                rec[f"radius_mmi{int(thr)}_km"] = 0.0
            else:
                rh = brentq(lambda r: ipe(m, r) - thr, h, 5000.0)
                rec[f"radius_mmi{int(thr)}_km"] = float(np.sqrt(max(rh ** 2 - h ** 2, 0.0)))
        rows.append(rec)
I = pd.DataFrame(rows)
I.to_csv(K.TAB / "p33_radius_ipe.csv", index=False)
log.info("Allen et al. (2012) Rhypo, epicentral radius (km) where median intensity falls to VI and V:\n"
         + I.round(1).to_string(index=False))

# empirical ShakeMap radius
S = pd.read_parquet(K.CLEAN / "c11_mmi_satuan_gempa_CAS26.parquet", columns=["event_id", "unit_id", "mmi_mean"])
Q = pd.read_parquet(K.CLEAN / "c11_mmi_gempa_ringkas_CAS26.parquet", columns=["event_id", "lat", "lon", "mag", "depth_km"])
T = pd.read_parquet(K.CLEAN / "c11_units_titik_CAS26.parquet", columns=["unit_id", "lat", "lon"]).dropna()
S = S[S.mmi_mean >= 5.0].merge(Q, on="event_id").merge(T, on="unit_id", suffixes=("_q", "_u"))
la1, lo1, la2, lo2 = (np.radians(S[c].to_numpy()) for c in ("lat_q", "lon_q", "lat_u", "lon_u"))
hv = np.sin((la2 - la1) / 2) ** 2 + np.cos(la1) * np.cos(la2) * np.sin((lo2 - lo1) / 2) ** 2
S["d_km"] = 2 * 6371.0088 * np.arcsin(np.sqrt(hv))
E = Q.set_index("event_id")[["mag", "depth_km"]].copy()
E["r6"] = S[S.mmi_mean >= 6].groupby("event_id").d_km.max()
E["r5"] = S.groupby("event_id").d_km.max()
E["r6_p90unit"] = S[S.mmi_mean >= 6].groupby("event_id").d_km.quantile(0.9)
E = E[E.r5.notna()]
E["kelas_m"] = pd.cut(E.mag, [4.5, 5.5, 6.0, 6.5, 7.0, 7.5, 9.5], right=False,
                      labels=["<5,5", "5,5-6", "6-6,5", "6,5-7", "7-7,5", ">=7,5"])
E["kelas_h"] = pd.cut(E.depth_km, [-1, 35, 70, 1000], labels=["<=35 km", "35-70 km", ">70 km"])


def summ(g: pd.DataFrame) -> pd.Series:
    v6 = g.r6.dropna()
    return pd.Series(dict(n_gempa=len(g), n_dengan_vi=len(v6),
                          r6_median=v6.median() if len(v6) else np.nan, r6_p90=v6.quantile(0.9) if len(v6) else np.nan,
                          r5_median=g.r5.median(), r5_p90=g.r5.quantile(0.9)))


A = pd.concat([E.groupby("kelas_m", observed=True).apply(summ).assign(kelas_h="semua").reset_index(),
               E.groupby(["kelas_h", "kelas_m"], observed=True).apply(summ).reset_index()], ignore_index=True)
A.to_csv(K.TAB / "p33_radius_shakemap.csv", index=False)
with pd.option_context("display.width", 200):
    log.info("ShakeMap: largest epicentral distance (km) of a unit at MMI >= VI (r6) and >= V (r5), per quake:\n"
             + A.round(1).to_string(index=False))
log.info(f"all quakes with any unit at MMI >= VI: {int(E.r6.notna().sum())}; r6 median {E.r6.median():.1f} km, "
         f"p75 {E.r6.quantile(.75):.1f}, p90 {E.r6.quantile(.9):.1f}, max {E.r6.max():.1f}")
log.info("# done")
