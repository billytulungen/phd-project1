"""
zz_fable2b_gap_bybin.py
-----------------------
Decompose the expected pre-2013 gap count by magnitude bin (L1 years, in_sample),
raw / global-corrected / per-bin-corrected, to see how much of the per-bin
inflation rides on the noisy M4-5 calibration cell. Sum-of-p approximation
(no village-year dedup; p are small so this is a tight upper approximation).
READ-ONLY. Log: 2. log/zz_fable2b_gap_bybin.log
"""

import os
import logging
import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
from scipy.optimize import minimize

ROOT = Path(os.environ.get("PROJECT_ROOT", "/Users/billytulungen/PhD Project/2. paper 1"))
logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(message)s",
                    datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(ROOT / "2. log/zz_fable2b_gap_bybin.log",
                                                  mode="w", encoding="utf-8"),
                              logging.StreamHandler(sys.stdout)])
log = logging.getLogger()
RE = 6371.0088
SEED = 42


def hav(lat1, lon1, lat2, lon2):
    p1, p2 = np.radians(lat1), np.radians(lat2)
    a = (np.sin((p2 - p1) / 2) ** 2
         + np.cos(p1) * np.cos(p2) * np.sin(np.radians(lon2 - lon1) / 2) ** 2)
    return 2 * RE * np.arcsin(np.sqrt(np.clip(a, 0, 1)))


def design0(M, R, D):
    lR = np.log(np.clip(R, 1.0, None))
    return np.column_stack([np.ones_like(M), M, lR, D / 100.0, M * lR,
                            np.clip(D, 0, 300) / 100.0 * lR])


def fit_logit(X, y):
    def nll(b):
        z = np.clip(X @ b, -35, 35)
        return float(np.sum(np.logaddexp(0, z) - y * z))

    def grad(b):
        z = np.clip(X @ b, -35, 35)
        return X.T @ (1.0 / (1.0 + np.exp(-z)) - y)

    return minimize(nll, np.zeros(X.shape[1]), jac=grad, method="L-BFGS-B",
                    options={"maxiter": 1000}).x


peta = gpd.read_file(ROOT / "3. temp/peta_desa_2005.gpkg", layer="peta_desa_2005")
peta = peta[peta.geometry.notna() & ~peta.geometry.is_empty & peta.geometry.is_valid]
if peta.crs is None:
    peta = peta.set_crs("EPSG:4326")
elif peta.crs.to_epsg() != 4326:
    peta = peta.to_crs("EPSG:4326")
peta["id_parent_2005"] = peta["id_parent_2005"].astype(str).str.zfill(10)
rp = peta.geometry.representative_point()
vil = pd.DataFrame({"id": peta["id_parent_2005"].to_numpy(),
                    "la": rp.y.to_numpy(), "lo": rp.x.to_numpy()}).drop_duplicates("id")

cat = pd.read_csv(ROOT / "00. rawdata/Earthquake/usgs_earthquakes_indonesia.csv",
                  dtype={"id": str},
                  usecols=["id", "latitude", "longitude", "depth", "mag", "time"])
cat = cat.rename(columns={"id": "event_id", "latitude": "e_lat", "longitude": "e_lon",
                          "depth": "e_dep", "mag": "e_mag"})
cat["year"] = cat["time"].str[:4].astype(int)
cat["e_dep"] = cat["e_dep"].clip(lower=0)

ev = pd.read_csv(ROOT / "3. temp/mmi_event_native_b2005.csv", dtype={"id_parent_2005": str})
ev["id_parent_2005"] = ev["id_parent_2005"].str.zfill(10)
df = ev.merge(cat, on="event_id").merge(vil.rename(columns={"id": "id_parent_2005"}),
                                        on="id_parent_2005")
df = df[df.e_mag.notna() & df.e_dep.notna() & df.mmi_mean_event.notna()].copy()
df["R"] = np.sqrt(hav(df.la.to_numpy(), df.lo.to_numpy(),
                      df.e_lat.to_numpy(), df.e_lon.to_numpy()) ** 2
                  + df.e_dep.to_numpy() ** 2)
df["hi"] = (df.mmi_mean_event >= 6.0).astype(float)

events = np.sort(df.event_id.unique())
rng = np.random.default_rng(SEED)
pick = rng.permutation(len(events))
train_ev = set(events[pick[:int(round(0.70 * len(events)))]])
tr = df[df.event_id.isin(train_ev)]
te = df[~df.event_id.isin(train_ev)]

b0 = fit_logit(design0(tr.e_mag.to_numpy(), tr.R.to_numpy(), tr.e_dep.to_numpy()),
               tr.hi.to_numpy())
z0 = np.clip(design0(te.e_mag.to_numpy(), te.R.to_numpy(), te.e_dep.to_numpy()) @ b0, -35, 35)
p0_te = 1.0 / (1.0 + np.exp(-z0))
actual = te.hi.sum()
g_ratio = p0_te.sum() / actual

mag_edges = [4.0, 5.0, 5.5, 6.0, 6.5, 7.0, 10.0]
te_mb = np.digitize(te.e_mag, mag_edges)
ratios, nact = {}, {}
for k in range(1, len(mag_edges)):
    m = te_mb == k
    act = te.hi.to_numpy()[m].sum()
    r = p0_te[m].sum() / act if act > 0 else np.nan
    ratios[k], nact[k] = r, int(act)

no_sm = pd.read_csv(ROOT / "00. rawdata/Earthquake/download_logs/no_shakemap.csv",
                    dtype={"id": str})
hi_obs = df[df.hi == 1]
SCREEN_M = max(4.5, float(hi_obs.e_mag.min()) - 0.3)
SCREEN_R = min(float(df.R.max()), float(hi_obs.R.max()) * 1.5)
miss = cat[cat.event_id.isin(set(no_sm["id"])) & (cat.year <= 2012)
           & (cat.e_mag >= SCREEN_M) & cat.year.isin([2004, 2007, 2010])].copy()
log.info(f"missing events in L1 years (2004/07/10) above screen: {len(miss):,}")

krb = pd.read_csv(ROOT / "4. cleandata/krb_flag_native_b2005.csv",
                  dtype={"id_parent_2005": str})
krb["id_parent_2005"] = krb["id_parent_2005"].str.zfill(10)
ins_ids = set(krb.loc[krb.in_sample == 1, "id_parent_2005"])
ins_mask = np.isin(vil.id.to_numpy(), list(ins_ids))
vla, vlo = vil.la.to_numpy(), vil.lo.to_numpy()

acc = {k: [0.0, 0.0, 0.0] for k in range(1, len(mag_edges))}  # raw, global, perbin
for _, e in miss.iterrows():
    R = np.sqrt(hav(vla, vlo, e.e_lat, e.e_lon) ** 2 + e.e_dep ** 2)
    keep = (R <= SCREEN_R) & ins_mask
    if not keep.any():
        continue
    Rk = R[keep]
    Mk = np.full(Rk.shape, e.e_mag)
    Dk = np.full(Rk.shape, e.e_dep)
    z = np.clip(design0(Mk, Rk, Dk) @ b0, -35, 35)
    p = 1.0 / (1.0 + np.exp(-z))
    p[p < 1e-6] = 0.0
    k = int(np.digitize([e.e_mag], mag_edges)[0])
    r = ratios.get(k, g_ratio)
    if not np.isfinite(r) or r <= 0:
        r = g_ratio
    acc[k][0] += p.sum()
    acc[k][1] += p.sum() / g_ratio
    acc[k][2] += p.sum() / r

log.info(f"global ratio {g_ratio:.2f}")
log.info(f"{'M bin':12s} {'n_act(holdout)':>14s} {'ratio':>6s} {'raw':>8s} {'global':>8s} {'perbin':>8s}")
tot = [0.0, 0.0, 0.0]
for k in range(1, len(mag_edges)):
    r = ratios.get(k)
    log.info(f"M[{mag_edges[k-1]:.1f},{mag_edges[k]:.1f}) {nact[k]:>14,} "
             f"{r if r==r else float('nan'):>6.2f} {acc[k][0]:>8.1f} {acc[k][1]:>8.1f} {acc[k][2]:>8.1f}")
    for j in range(3):
        tot[j] += acc[k][j]
log.info(f"{'TOTAL L1 in_sample (sum-of-p approx)':40s} raw={tot[0]:.1f} global={tot[1]:.1f} perbin={tot[2]:.1f}")
log.info("DONE")
