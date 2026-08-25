"""
zz_fable2b_ipe_reverify.py
--------------------------
Adversarial re-verification of the IPE validation (claims 5-6).
Independent implementation: own logistic classifier, own binning, own
decomposition, own gap recomputation with PER-CELL calibration correction.
READ-ONLY on all data.

Attacks:
  1. Split honesty: reproduce the seed-42 event split, verify zero overlap and
     the claimed counts (996/427 events, 2,521 treated village-years holdout).
  2. Ceiling: can a FAIRER functional form (logistic with depth + interactions,
     finer non-parametric bins, depth-stratified bins) beat 64.0% sensitivity
     at 37.1% precision on village-year D_mmi6? Full cutoff sweep.
  3. Residual decomposition: recompute the per-event-offset share, plus an
     UNBIASED split-half version (their estimate computes the offset on the
     same rows it then explains, which inflates the share for small events).
  4. Gap bound: recompute expected extra treated village-years with a
     per-magnitude-bin calibration correction instead of one global scalar.

Log: 2. log/zz_fable2b_ipe_reverify.log
"""

import os
import logging
import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
from scipy.optimize import curve_fit, minimize

ROOT = Path(os.environ.get("PROJECT_ROOT", "/Users/billytulungen/PhD Project/2. paper 1"))
LOG = ROOT / "2. log/zz_fable2b_ipe_reverify.log"
SEED = 42
RE = 6371.0088

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(message)s",
                    datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(LOG, mode="w", encoding="utf-8"),
                              logging.StreamHandler(sys.stdout)])
log = logging.getLogger()


def hav(lat1, lon1, lat2, lon2):
    p1, p2 = np.radians(lat1), np.radians(lat2)
    a = (np.sin((p2 - p1) / 2) ** 2
         + np.cos(p1) * np.cos(p2) * np.sin(np.radians(lon2 - lon1) / 2) ** 2)
    return 2 * RE * np.arcsin(np.sqrt(np.clip(a, 0, 1)))


# ── data ─────────────────────────────────────────────────────────────────────
log.info("loading ...")
peta = gpd.read_file(ROOT / "3. temp/peta_desa_2005.gpkg", layer="peta_desa_2005")
peta = peta[peta.geometry.notna() & ~peta.geometry.is_empty & peta.geometry.is_valid]
if peta.crs is None:
    peta = peta.set_crs("EPSG:4326")
elif peta.crs.to_epsg() != 4326:
    peta = peta.to_crs("EPSG:4326")
peta["id_parent_2005"] = peta["id_parent_2005"].astype(str).str.zfill(10)
rp = peta.geometry.representative_point()
vil = pd.DataFrame({"id_parent_2005": peta["id_parent_2005"].to_numpy(),
                    "v_lat": rp.y.to_numpy(), "v_lon": rp.x.to_numpy()}
                   ).drop_duplicates("id_parent_2005")
log.info(f"  villages: {len(vil):,}")

cat = pd.read_csv(ROOT / "00. rawdata/Earthquake/usgs_earthquakes_indonesia.csv",
                  dtype={"id": str},
                  usecols=["id", "latitude", "longitude", "depth", "mag", "time"])
cat = cat.rename(columns={"id": "event_id", "latitude": "e_lat",
                          "longitude": "e_lon", "depth": "e_dep", "mag": "e_mag"})
cat["year"] = cat["time"].str[:4].astype(int)
cat["e_dep"] = cat["e_dep"].clip(lower=0)
cat = cat.drop(columns=["time"])

ev = pd.read_csv(ROOT / "3. temp/mmi_event_native_b2005.csv",
                 dtype={"id_parent_2005": str})
ev["id_parent_2005"] = ev["id_parent_2005"].str.zfill(10)
df = ev.merge(cat, on="event_id").merge(vil, on="id_parent_2005")
df = df[df.e_mag.notna() & df.e_dep.notna() & df.mmi_mean_event.notna()].copy()
df["R"] = np.sqrt(hav(df.v_lat.to_numpy(), df.v_lon.to_numpy(),
                      df.e_lat.to_numpy(), df.e_lon.to_numpy()) ** 2
                  + df.e_dep.to_numpy() ** 2)
df["hi"] = (df.mmi_mean_event >= 6.0)

# ── 1. split honesty ─────────────────────────────────────────────────────────
events = np.sort(df.event_id.unique())
rng = np.random.default_rng(SEED)
pick = rng.permutation(len(events))
n_tr = int(round(0.70 * len(events)))
train_ev = set(events[pick[:n_tr]])
test_ev = set(events[pick[n_tr:]])
df["train"] = df.event_id.isin(train_ev)
log.info("")
log.info("1. SPLIT CHECK")
log.info(f"  events total {len(events):,} train {len(train_ev):,} holdout {len(test_ev):,}  (claim: 1,423 / 996 / 427)")
log.info(f"  train-holdout overlap: {len(train_ev & test_ev)}")
tr, te = df[df.train], df[~df.train].copy()
log.info(f"  rows train {len(tr):,} holdout {len(te):,}  (claim: 1,311,733 / 471,919)")
log.info(f"  holdout village-events MMI>=6: {int(te.hi.sum()):,}  (claim: 2,533)")
vy = te.groupby(["id_parent_2005", "year"])["mmi_mean_event"].max()
log.info(f"  holdout village-years: {len(vy):,}   treated (>=6): {int((vy>=6).sum()):,}  (claim: 2,521)")
# duplicate-event check: same event under two ids would leak across the split
dup_t = cat[cat.event_id.isin(events)].round({"e_lat": 2, "e_lon": 2, "e_mag": 1})
dup_t = dup_t.assign(k=dup_t.e_lat.astype(str) + "_" + dup_t.e_lon.astype(str)
                     + "_" + dup_t.e_mag.astype(str) + "_" + dup_t.year.astype(str))
kdup = dup_t.groupby("k")["event_id"].nunique()
sus_k = set(kdup[kdup > 1].index)
cross = 0
for k in sus_k:
    ids = set(dup_t[dup_t.k == k].event_id)
    if ids & train_ev and ids & test_ev:
        cross += 1
log.info(f"  near-duplicate (lat,lon,mag,year) keys straddling the split: {cross}"
         f"  (possible soft leakage; small = fine)")

# ── 2. ceiling attack: fairer functional forms ───────────────────────────────
log.info("")
log.info("2. CEILING ATTACK (village-year D_mmi6 on holdout)")

vyd = te.groupby(["id_parent_2005", "year"])
a_true = (vyd["mmi_mean_event"].max() >= 6).to_numpy()
n_true = int(a_true.sum())


def vy_pr(p_rowlevel, label, cuts):
    d = te.assign(p=p_rowlevel)
    pmax = d.groupby(["id_parent_2005", "year"])["p"].max().to_numpy()
    log.info(f"  {label}")
    best = []
    for c in cuts:
        b = pmax >= c
        tp = int((a_true & b).sum())
        fp = int((~a_true & b).sum())
        sens = tp / n_true
        prec = tp / (tp + fp) if tp + fp else np.nan
        best.append((c, sens, prec, tp + fp))
        log.info(f"    cut={c:5.3f}  flagged={tp+fp:7,}  sens={100*sens:5.1f}%  prec={100*prec:5.1f}%")
    return best


# 2a. logistic with depth, interactions, quadratic magnitude
def design(M, R, D):
    lR = np.log(np.clip(R, 1.0, None))
    return np.column_stack([np.ones_like(M), M, M ** 2, lR, M * lR,
                            D / 100.0, np.clip(D, 0, 300) / 100.0 * lR,
                            lR ** 2])


def fit_logit(X, y):
    def nll(b):
        z = np.clip(X @ b, -35, 35)
        return float(np.sum(np.logaddexp(0, z) - y * z))

    def grad(b):
        z = np.clip(X @ b, -35, 35)
        return X.T @ (1.0 / (1.0 + np.exp(-z)) - y)

    return minimize(nll, np.zeros(X.shape[1]), jac=grad, method="L-BFGS-B",
                    options={"maxiter": 1000}).x


bset = fit_logit(design(tr.e_mag.to_numpy(), tr.R.to_numpy(), tr.e_dep.to_numpy()),
                 tr.hi.to_numpy().astype(float))
z = np.clip(design(te.e_mag.to_numpy(), te.R.to_numpy(), te.e_dep.to_numpy()) @ bset, -35, 35)
p_log = 1.0 / (1.0 + np.exp(-z))
vy_pr(p_log, "2a logistic M,M^2,lnR,M*lnR,depth,depth*lnR,lnR^2",
      [0.02, 0.05, 0.10, 0.15, 0.20, 0.30, 0.50])

# 2b. fine non-parametric bins (M x logR), min n = 15
MB = np.arange(4.0, 9.51, 0.25)
RB = np.concatenate([[0], np.geomspace(5, 1200, 31)])
tr_mi = np.digitize(tr.e_mag, MB)
tr_ri = np.digitize(tr.R, RB)
lut = (pd.DataFrame({"mi": tr_mi, "ri": tr_ri, "hi": tr.hi.to_numpy().astype(float)})
       .groupby(["mi", "ri"]).agg(p=("hi", "mean"), n=("hi", "size")).reset_index())
lut.loc[lut.n < 15, "p"] = np.nan
q = pd.DataFrame({"mi": np.digitize(te.e_mag, MB), "ri": np.digitize(te.R, RB)}
                 ).merge(lut[["mi", "ri", "p"]], on=["mi", "ri"], how="left")
p_bins_fine = q["p"].fillna(0.0).to_numpy()
vy_pr(p_bins_fine, "2b fine bins (0.25 M x 31 logR, n>=15)",
      [0.05, 0.10, 0.15, 0.20, 0.30, 0.50])

# 2c. depth-stratified bins (shallow <=40km vs deep)
tr_di = (tr.e_dep > 40).astype(int)
lut3 = (pd.DataFrame({"mi": tr_mi, "ri": tr_ri, "di": tr_di,
                      "hi": tr.hi.to_numpy().astype(float)})
        .groupby(["mi", "ri", "di"]).agg(p=("hi", "mean"), n=("hi", "size")).reset_index())
lut3.loc[lut3.n < 15, "p"] = np.nan
q3 = pd.DataFrame({"mi": np.digitize(te.e_mag, MB), "ri": np.digitize(te.R, RB),
                   "di": (te.e_dep > 40).astype(int)}
                  ).merge(lut3[["mi", "ri", "di", "p"]], on=["mi", "ri", "di"], how="left")
p_bins_d = q3["p"].fillna(0.0).to_numpy()
vy_pr(p_bins_d, "2c depth-stratified bins", [0.05, 0.10, 0.15, 0.20, 0.30, 0.50])

# ── 3. residual decomposition ────────────────────────────────────────────────
log.info("")
log.info("3. RESIDUAL DECOMPOSITION")


def ipe(X, c0, c1, c2, c3, c4):
    M, R = X
    Reff = np.sqrt(R ** 2 + (1.0 + c3 * np.exp(M - 5.0)) ** 2)
    return c0 + c1 * M + c2 * np.log(Reff) + c4 * R


s = tr.sample(min(400_000, len(tr)), random_state=SEED)
popt, _ = curve_fit(ipe, (s.e_mag.to_numpy(), s.R.to_numpy()),
                    s.mmi_mean_event.to_numpy(),
                    p0=[3.0, 1.0, -1.5, 0.8, -0.002], maxfev=60000)
te["res"] = te.mmi_mean_event - ipe((te.e_mag.to_numpy(), te.R.to_numpy()), *popt)
off = te.groupby("event_id")["res"].transform("mean")
v_tot = te.res.var()
v_within = (te.res - off).var()
share = 100 * (1 - v_within / v_tot)
log.info(f"  naive per-event-offset share of residual variance: {share:.1f}%  (claim: 64.3%)")

# unbiased split-half: offset from half A, variance reduction measured on half B
rng2 = np.random.default_rng(7)
half = rng2.random(len(te)) < 0.5
offA = te[half].groupby("event_id")["res"].mean()
teB = te[~half].copy()
teB["offA"] = teB.event_id.map(offA)
teB = teB[teB.offA.notna()]
vB_tot = teB.res.var()
vB_within = (teB.res - teB.offA).var()
log.info(f"  split-half (offset from independent rows): {100*(1-vB_within/vB_tot):.1f}%"
         f"  on {len(teB):,} rows")

# ── 4. gap recomputation with per-cell calibration ───────────────────────────
log.info("")
log.info("4. GAP RECOMPUTATION (pre-2013, per-M-bin calibration)")

# their simpler logistic (same features as the original gap script)
def design0(M, R, D):
    lR = np.log(np.clip(R, 1.0, None))
    return np.column_stack([np.ones_like(M), M, lR, D / 100.0, M * lR,
                            np.clip(D, 0, 300) / 100.0 * lR])


b0 = fit_logit(design0(tr.e_mag.to_numpy(), tr.R.to_numpy(), tr.e_dep.to_numpy()),
               tr.hi.to_numpy().astype(float))
z0 = np.clip(design0(te.e_mag.to_numpy(), te.R.to_numpy(), te.e_dep.to_numpy()) @ b0, -35, 35)
p0_te = 1.0 / (1.0 + np.exp(-z0))
actual = int(te.hi.sum())
log.info(f"  holdout actual {actual:,}  expected(logistic) {p0_te.sum():,.0f}"
         f"  global ratio {p0_te.sum()/actual:.2f}  (claim: 0.70)")

# bins estimator like theirs (0.25 M x 26 geomspace R, n>=25)
RB0 = np.concatenate([[0], np.geomspace(5, 1200, 26)])
tr_ri0 = np.digitize(tr.R, RB0)
lut0 = (pd.DataFrame({"mi": tr_mi, "ri": tr_ri0, "hi": tr.hi.to_numpy().astype(float)})
        .groupby(["mi", "ri"]).agg(p=("hi", "mean"), n=("hi", "size")).reset_index())
lut0.loc[lut0.n < 25, "p"] = np.nan
qb = pd.DataFrame({"mi": np.digitize(te.e_mag, MB), "ri": np.digitize(te.R, RB0)}
                  ).merge(lut0[["mi", "ri", "p"]], on=["mi", "ri"], how="left")
pb_te = qb["p"].fillna(0.0).to_numpy()
log.info(f"  bins: expected {pb_te.sum():,.0f}  global ratio {pb_te.sum()/actual:.2f}  (claim: 0.48)")

# per-magnitude-bin calibration of the logistic on holdout
mag_edges = [4.0, 5.0, 5.5, 6.0, 6.5, 7.0, 10.0]
te_mb = np.digitize(te.e_mag, mag_edges)
ratios = {}
log.info("  per-magnitude-bin calibration ratio (expected/actual), logistic:")
for k in range(1, len(mag_edges)):
    m = te_mb == k
    act = te.hi.to_numpy()[m].sum()
    exp_ = p0_te[m].sum()
    r = exp_ / act if act > 0 else np.nan
    ratios[k] = r
    log.info(f"    M[{mag_edges[k-1]:.1f},{mag_edges[k]:.1f}): actual={int(act):5,}  "
             f"expected={exp_:8.1f}  ratio={r if act>0 else float('nan'):.2f}")

# events with no ShakeMap, pre-2013
no_sm = pd.read_csv(ROOT / "00. rawdata/Earthquake/download_logs/no_shakemap.csv",
                    dtype={"id": str})
hi_obs = df[df.hi]
M_MIN = float(hi_obs.e_mag.min())
R_MAX = float(hi_obs.R.max())
SCREEN_M = max(4.5, M_MIN - 0.3)
SCREEN_R = min(float(df.R.max()), R_MAX * 1.5)
log.info(f"  screen: M>={SCREEN_M:.1f}  R<={SCREEN_R:.0f} km  "
         f"(empirical M_MIN={M_MIN:.1f}, R_MAX={R_MAX:.0f})")
miss = cat[cat.event_id.isin(set(no_sm["id"])) & (cat.year <= 2012)
           & (cat.e_mag >= SCREEN_M)].copy()
log.info(f"  missing pre-2013 events above screen: {len(miss):,}  (claim: 10,234)")

# distribution shift: are the missing events where the model under-predicts most?
mm = np.digitize(miss.e_mag, mag_edges)
log.info(f"  missing events by M bin: { {f'{mag_edges[k-1]}-{mag_edges[k]}': int((mm==k).sum()) for k in range(1,len(mag_edges))} }")

vlat, vlon = vil.v_lat.to_numpy(), vil.v_lon.to_numpy()
vid = vil.id_parent_2005.to_numpy()
years = sorted(miss.year.unique())
yidx = {y: i for i, y in enumerate(years)}
NL_raw = np.zeros((len(years), len(vid)))   # sum log(1-p), logistic raw
NL_glo = np.zeros_like(NL_raw)              # global-corrected
NL_cell = np.zeros_like(NL_raw)             # per-M-bin corrected
NL_bins = np.zeros_like(NL_raw)             # bins raw
g_ratio = p0_te.sum() / actual
b_ratio = pb_te.sum() / actual

for n_i, (_, e) in enumerate(miss.iterrows()):
    R = np.sqrt(hav(vlat, vlon, e.e_lat, e.e_lon) ** 2 + e.e_dep ** 2)
    keep = R <= SCREEN_R
    if not keep.any():
        continue
    Rk = R[keep]
    Mk = np.full(Rk.shape, e.e_mag)
    Dk = np.full(Rk.shape, e.e_dep)
    zz = np.clip(design0(Mk, Rk, Dk) @ b0, -35, 35)
    p = 1.0 / (1.0 + np.exp(-zz))
    p[p < 1e-6] = 0.0
    kbin = int(np.digitize([e.e_mag], mag_edges)[0])
    r_cell = ratios.get(kbin, g_ratio)
    if not np.isfinite(r_cell) or r_cell <= 0:
        r_cell = g_ratio
    i = yidx[int(e.year)]
    NL_raw[i, keep] += np.log1p(-np.clip(p, 0, 0.999999))
    NL_glo[i, keep] += np.log1p(-np.clip(p / g_ratio, 0, 0.999999))
    NL_cell[i, keep] += np.log1p(-np.clip(p / r_cell, 0, 0.999999))
    # bins
    qq = pd.DataFrame({"mi": np.digitize(Mk, MB), "ri": np.digitize(Rk, RB0)}
                      ).merge(lut0[["mi", "ri", "p"]], on=["mi", "ri"], how="left")
    pbm = qq["p"].fillna(0.0).to_numpy()
    NL_bins[i, keep] += np.log1p(-np.clip(pbm, 0, 0.999999))
    if n_i % 2000 == 0:
        log.info(f"    ... event {n_i:,}/{len(miss):,}")

krb = pd.read_csv(ROOT / "4. cleandata/krb_flag_native_b2005.csv",
                  dtype={"id_parent_2005": str})
krb["id_parent_2005"] = krb["id_parent_2005"].str.zfill(10)
ins_ids = set(krb.loc[krb.in_sample == 1, "id_parent_2005"])
ins_mask = np.isin(vid, list(ins_ids))
L1 = [2004, 2007, 2010]
l1_mask = np.array([y in L1 for y in years])

for lab, NL in [("logistic raw", NL_raw), ("logistic global-corrected", NL_glo),
                ("logistic PER-BIN corrected", NL_cell), ("bins raw", NL_bins)]:
    P = 1.0 - np.exp(NL)
    tot = P.sum()
    tot_ins = P[:, ins_mask].sum()
    l1_ins = P[l1_mask][:, ins_mask].sum()
    log.info(f"  [{lab:28s}] all 2000-2012: {tot:7.0f}   in_sample: {tot_ins:7.0f}   L1-years in_sample: {l1_ins:6.1f}")
log.info(f"  bins global-corrected L1 in_sample = bins raw / {b_ratio:.2f}")
log.info("  (claims: bins raw L1 9 -> corrected 18; logistic raw L1 61 -> corrected 87)")

log.info("")
log.info("DONE")
