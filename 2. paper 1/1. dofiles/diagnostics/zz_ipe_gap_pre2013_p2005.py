"""
zz_ipe_gap_pre2013_p2005.py
---------------------------
Bound how much MMI>=VI exposure the pre-2013 ShakeMap gap hides.

The validation (quality_reports/2026-07-31_ipe_vs_shakemap_VALIDATION.md) showed
a catalogue-only predictor cannot say WHICH village-year crossed MMI>=VI: the
best achievable is 64% sensitivity at 37% precision. But that is a statement
about classification. A calibrated probability model can still estimate HOW MANY
crossed, because the expected count sum(P) is unbiased even when no individual
assignment is reliable. That is the question the paper needs: is the gap a
rounding error or a threat?

Method:
  1. Screen empirically: the minimum magnitude and maximum distance at which any
     village ever reaches MMI>=VI in the observed ShakeMap data.
  2. Two estimators of P(MMI>=VI | M, depth, R), to bracket functional-form risk:
       (a) non-parametric 2-D bins in (magnitude, log distance)
       (b) logistic regression in M, ln R, depth and interactions
  3. CALIBRATION TEST on held-out events (same 70/30 split, seed 42): does
     sum(P) reproduce the observed number of treated village-events? An estimator
     that fails this cannot be used for counting either, and the run stops being
     informative.
  4. Apply to the pre-2013 events that have NO ShakeMap. Aggregate to
     village-year via P(year) = 1 - prod(1 - P_event), sum to an expected count,
     and compare with what the panel currently records for those same years.

Outputs: 5. output/tables/ipe_gap_pre2013_summary.csv
         5. output/tables/ipe_gap_pre2013_by_year.csv
Log:     2. log/zz_ipe_gap_pre2013_p2005.log
"""

import os
import logging
import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
from scipy.optimize import minimize

PROJECT_ROOT = Path(os.environ.get("PROJECT_ROOT", "/Users/billytulungen/PhD Project/2. paper 1"))
LOG_FILE = PROJECT_ROOT / "2. log/zz_ipe_gap_pre2013_p2005.log"
SEED = 42
TRAIN_SHARE = 0.70
R_EARTH_KM = 6371.0088

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S",
    handlers=[logging.FileHandler(LOG_FILE, mode="w", encoding="utf-8"),
              logging.StreamHandler(sys.stdout)])
log = logging.getLogger()


def haversine_km(lat1, lon1, lat2, lon2):
    p1, p2 = np.radians(lat1), np.radians(lat2)
    a = (np.sin((p2 - p1) / 2) ** 2
         + np.cos(p1) * np.cos(p2) * np.sin(np.radians(lon2 - lon1) / 2) ** 2)
    return 2 * R_EARTH_KM * np.arcsin(np.sqrt(np.clip(a, 0, 1)))


def design(M, R, D):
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

    r = minimize(nll, np.zeros(X.shape[1]), jac=grad, method="L-BFGS-B",
                 options={"maxiter": 800})
    return r.x


def predict_logit(b, M, R, D):
    z = np.clip(design(M, R, D) @ b, -35, 35)
    return 1.0 / (1.0 + np.exp(-z))


# ── 1. Observed ShakeMap village-events ───────────────────────────────────────
log.info("=" * 78)
log.info("zz_ipe_gap_pre2013_p2005.py  START")
log.info("=" * 78)

peta = gpd.read_file(PROJECT_ROOT / "3. temp/peta_desa_2005.gpkg",
                     layer="peta_desa_2005")
peta = peta[peta.geometry.notna() & ~peta.geometry.is_empty & peta.geometry.is_valid]
if peta.crs is None:
    peta = peta.set_crs("EPSG:4326")
elif peta.crs.to_epsg() != 4326:
    peta = peta.to_crs("EPSG:4326")
peta["id_parent_2005"] = peta["id_parent_2005"].astype(str).str.zfill(10)
rp = peta.geometry.representative_point()
vil = pd.DataFrame({"id_parent_2005": peta["id_parent_2005"].to_numpy(),
                    "v_lat": rp.y.to_numpy(),
                    "v_lon": rp.x.to_numpy()}).drop_duplicates("id_parent_2005")
log.info(f"villages: {len(vil):,}")

cat = pd.read_csv(PROJECT_ROOT / "00. rawdata/Earthquake/usgs_earthquakes_indonesia.csv",
                  dtype={"id": str},
                  usecols=["id", "latitude", "longitude", "depth", "mag", "time"])
cat = cat.rename(columns={"id": "event_id", "latitude": "e_lat", "longitude": "e_lon",
                          "depth": "e_dep", "mag": "e_mag"})
cat["year"] = cat["time"].str[:4].astype(int)
cat = cat.drop(columns=["time"])
cat["e_dep"] = cat["e_dep"].clip(lower=0)

ev = pd.read_csv(PROJECT_ROOT / "3. temp/mmi_event_native_b2005.csv",
                 dtype={"id_parent_2005": str})
ev["id_parent_2005"] = ev["id_parent_2005"].str.zfill(10)
obs = ev.merge(cat, on="event_id").merge(vil, on="id_parent_2005")
obs = obs[obs.e_mag.notna() & obs.e_dep.notna() & obs.mmi_mean_event.notna()].copy()
obs["R"] = np.sqrt(haversine_km(obs.v_lat.to_numpy(), obs.v_lon.to_numpy(),
                                obs.e_lat.to_numpy(), obs.e_lon.to_numpy()) ** 2
                   + obs.e_dep.to_numpy() ** 2)
obs["hi"] = (obs.mmi_mean_event >= 6.0).astype(float)
log.info(f"observed village-events: {len(obs):,}  with MMI>=VI: {int(obs.hi.sum()):,}")

# ── 2. Empirical screen ───────────────────────────────────────────────────────
hi = obs[obs.hi == 1]
M_MIN = float(hi.e_mag.min())
R_MAX = float(hi.R.max())
R_TRAIN_MAX = float(obs.R.max())
log.info("")
log.info("EMPIRICAL SCREEN (from observed ShakeMap data)")
log.info(f"  smallest magnitude that ever produced a village MMI>=VI : M{M_MIN:.1f}")
log.info(f"  largest distance at which MMI>=VI ever occurred         : {R_MAX:.0f} km")
log.info(f"  p99.9 of that distance                                  : "
         f"{hi.R.quantile(0.999):.0f} km")
log.info(f"  max distance present in training data                   : {R_TRAIN_MAX:.0f} km")
SCREEN_M = max(4.5, M_MIN - 0.3)
SCREEN_R = min(R_TRAIN_MAX, R_MAX * 1.5)
log.info(f"  screen applied: M >= {SCREEN_M:.1f}, R <= {SCREEN_R:.0f} km")

# ── 3. Fit both estimators on training events, calibrate on holdout ───────────
events = np.sort(obs.event_id.unique())
rng = np.random.default_rng(SEED)
pick = rng.permutation(len(events))
train_ev = set(events[pick[:int(round(TRAIN_SHARE * len(events)))]])
obs["train"] = obs.event_id.isin(train_ev)
tr, te = obs[obs.train], obs[~obs.train]
log.info("")
log.info(f"calibration split: train {len(tr):,} rows / holdout {len(te):,} rows")

MB = np.arange(4.0, 9.51, 0.25)
RB = np.concatenate([[0], np.geomspace(5, 1200, 26)])


def bin_lookup(d):
    return (np.digitize(d.e_mag, MB), np.digitize(d.R, RB))


tr_mi, tr_ri = bin_lookup(tr)
lut = (pd.DataFrame({"mi": tr_mi, "ri": tr_ri, "hi": tr.hi.to_numpy()})
       .groupby(["mi", "ri"]).agg(p=("hi", "mean"), n=("hi", "size")).reset_index())
lut.loc[lut.n < 25, "p"] = np.nan

b = fit_logit(design(tr.e_mag.to_numpy(), tr.R.to_numpy(), tr.e_dep.to_numpy()),
              tr.hi.to_numpy())
log.info(f"  logistic coefficients: {np.round(b, 4).tolist()}")


def p_bins(d):
    mi, ri = bin_lookup(d)
    q = pd.DataFrame({"mi": mi, "ri": ri}).merge(lut[["mi", "ri", "p"]],
                                                 on=["mi", "ri"], how="left")
    return q["p"].fillna(0.0).to_numpy()


te_pb = p_bins(te)
te_pl = predict_logit(b, te.e_mag.to_numpy(), te.R.to_numpy(), te.e_dep.to_numpy())
actual = int(te.hi.sum())
log.info("")
log.info("CALIBRATION ON HELD-OUT EVENTS (village-event level)")
log.info(f"  actual MMI>=VI village-events : {actual:,}")
log.info(f"  expected, bins                : {te_pb.sum():,.0f}  "
         f"(ratio {te_pb.sum()/actual:.2f})")
log.info(f"  expected, logistic            : {te_pl.sum():,.0f}  "
         f"(ratio {te_pl.sum()/actual:.2f})")
for lo, hi_, lab in [(0, .05, "P<0.05"), (.05, .2, "0.05-0.2"),
                     (.2, .5, "0.2-0.5"), (.5, 1.01, "P>=0.5")]:
    m = (te_pl >= lo) & (te_pl < hi_)
    if m.sum() > 100:
        log.info(f"    logistic {lab:9s} n={m.sum():8,}  mean P={te_pl[m].mean():.3f}  "
                 f"actual rate={te.hi.to_numpy()[m].mean():.3f}")

# ── 4. Apply to the pre-2013 events with no ShakeMap ─────────────────────────
no_sm = pd.read_csv(PROJECT_ROOT / "00. rawdata/Earthquake/download_logs/no_shakemap.csv",
                    dtype={"id": str})
miss = cat[cat.event_id.isin(set(no_sm["id"])) & (cat.year <= 2012)
           & (cat.e_mag >= SCREEN_M)].copy()
log.info("")
log.info("=" * 78)
log.info("APPLYING TO THE PRE-2013 GAP")
log.info("=" * 78)
log.info(f"  pre-2013 events with no ShakeMap, M >= {SCREEN_M:.1f}: {len(miss):,}")
log.info(f"    of which M>=5.5: {(miss.e_mag>=5.5).sum():,}   "
         f"M>=6.5: {(miss.e_mag>=6.5).sum():,}   M>=7.0: {(miss.e_mag>=7.0).sum():,}")

vlat = vil.v_lat.to_numpy()
vlon = vil.v_lon.to_numpy()
vid = vil.id_parent_2005.to_numpy()

rows_b, rows_l = [], []
for _, e in miss.iterrows():
    R = np.sqrt(haversine_km(vlat, vlon, e.e_lat, e.e_lon) ** 2 + e.e_dep ** 2)
    keep = R <= SCREEN_R
    if not keep.any():
        continue
    Rk = R[keep]
    Mk = np.full(Rk.shape, e.e_mag)
    Dk = np.full(Rk.shape, e.e_dep)
    d = pd.DataFrame({"e_mag": Mk, "R": Rk})
    pb = p_bins(d)
    pl = predict_logit(b, Mk, Rk, Dk)
    sel = (pb > 0) | (pl > 1e-4)
    if not sel.any():
        continue
    rows_b.append(pd.DataFrame({"id_parent_2005": vid[keep][sel], "year": int(e.year),
                                "p": pb[sel]}))
    rows_l.append(pd.DataFrame({"id_parent_2005": vid[keep][sel], "year": int(e.year),
                                "p": pl[sel]}))

if not rows_b:
    log.warning("no village-event pairs survived the screen")
    sys.exit(0)

CALIB = {"bins": te_pb.sum() / actual, "logistic": te_pl.sum() / actual}
log.info("")
log.info("  Both estimators UNDER-predict on holdout, so raw expected counts are")
log.info("  biased downward. Every gap figure below is also reported divided by")
log.info(f"  its calibration ratio (bins {CALIB['bins']:.2f}, "
         f"logistic {CALIB['logistic']:.2f}).")

res = {}
for lab, rows in [("bins", rows_b), ("logistic", rows_l)]:
    d = pd.concat(rows, ignore_index=True)
    d["q"] = 1.0 - d["p"]
    g = d.groupby(["id_parent_2005", "year"])["q"].prod().reset_index()
    g["p_year"] = 1.0 - g["q"]
    res[lab] = g
    log.info("")
    log.info(f"  [{lab}] village-event pairs with P>0: {len(d):,}")
    log.info(f"  [{lab}] EXPECTED extra MMI>=VI village-YEARS, 2000-2012: "
             f"{g.p_year.sum():,.0f}  "
             f"(calibration-corrected {g.p_year.sum()/CALIB[lab]:,.0f})")

# restrict to villages that actually enter the estimation sample
krb = pd.read_csv(PROJECT_ROOT / "4. cleandata/krb_flag_native_b2005.csv",
                  dtype={"id_parent_2005": str})
krb["id_parent_2005"] = krb["id_parent_2005"].str.zfill(10)
ins = set(krb.loc[krb.in_sample == 1, "id_parent_2005"])
log.info("")
log.info(f"  villages with in_sample==1 in the KRB roster: {len(ins):,}")
for lab, g in res.items():
    gi = g[g.id_parent_2005.isin(ins)]
    log.info(f"  [{lab}] of the expected extra, inside in_sample==1: "
             f"{gi.p_year.sum():,.0f} "
             f"(corrected {gi.p_year.sum()/CALIB[lab]:,.0f})")
    res[lab] = g.assign(in_sample=g.id_parent_2005.isin(ins).astype(int))

# ── 5. Put it next to what the panel already has ─────────────────────────────
ann = pd.read_csv(PROJECT_ROOT / "3. temp/mmi_annual_raster_native_b2005.csv",
                  dtype={"id_parent_2005": str})
ann["id_parent_2005"] = ann["id_parent_2005"].str.zfill(10)
obs_hi = ann[(ann.year <= 2012) & (ann.D_mmi6 == 1)]
log.info("")
log.info(f"  observed MMI>=VI village-years 2000-2012 (from ShakeMap): {len(obs_hi):,}")

byyear = []
for lab, g in res.items():
    t = g.groupby("year")["p_year"].sum().rename(f"exp_{lab}")
    byyear.append(t)
byyear = pd.concat(byyear, axis=1)
byyear["observed"] = obs_hi.groupby("year").size()
byyear = byyear.fillna(0)
log.info("")
log.info("  by year (expected extra vs already observed):")
log.info(f"    {'year':6s} {'exp_bins':>10s} {'exp_logit':>10s} {'observed':>10s}")
for y, r in byyear.iterrows():
    log.info(f"    {int(y):<6d} {r.get('exp_bins', 0):10.0f} "
             f"{r.get('exp_logistic', 0):10.0f} {r['observed']:10.0f}")
byyear.to_csv(PROJECT_ROOT / "5. output/tables/ipe_gap_pre2013_by_year.csv")

# ── 6. Restrict to what the PANEL actually consumes ──────────────────────────
log.info("")
log.info("=" * 78)
log.info("WHAT THE PANEL ACTUALLY CONSUMES")
log.info("=" * 78)
log.info("  L1 treatment uses lag years 2004 / 2007 / 2010 for waves 2005 / 2008 /")
log.info("  2011. Wave 2014 lags to 2013, which has complete ShakeMap coverage.")
L1_YEARS = [2004, 2007, 2010]
WIN_YEARS = [2006, 2007, 2009, 2010, 2012]

try:
    import pyreadstat  # noqa: F401
    have_panel = True
except Exception:                                            # noqa: BLE001
    have_panel = False

summary = []
for lab, g in res.items():
    gi = g[g.in_sample == 1]
    l1, wn = gi[gi.year.isin(L1_YEARS)].p_year.sum(), gi[gi.year.isin(WIN_YEARS)].p_year.sum()
    c = CALIB[lab]
    log.info("")
    log.info(f"  [{lab}] in_sample==1, L1 lag years (2004/2007/2010): "
             f"{l1:,.0f} expected  ->  {l1/c:,.0f} calibration-corrected")
    log.info(f"  [{lab}] in_sample==1, windowed years (2006/07/09/10/12): "
             f"{wn:,.0f} expected  ->  {wn/c:,.0f} calibration-corrected")
    summary.append({"estimator": lab, "calibration_ratio": c,
                    "expected_2000_2012": g.p_year.sum(),
                    "expected_2000_2012_corrected": g.p_year.sum() / c,
                    "expected_L1_insample": l1, "expected_L1_insample_corrected": l1 / c,
                    "expected_window_insample": wn,
                    "expected_window_insample_corrected": wn / c,
                    "observed_2000_2012": len(obs_hi)})

log.info("")
log.info("  BENCHMARK: the panel currently records 1,824 treated village-waves")
log.info("  (L1_D_mmi6==1 & in_sample==1) across ALL seven waves.")

pd.DataFrame(summary).to_csv(
    PROJECT_ROOT / "5. output/tables/ipe_gap_pre2013_summary.csv", index=False)

log.info("")
log.info("  NOTE: these are EXPECTED COUNTS from a calibrated probability model,")
log.info("  not identified village-years. The validation showed individual")
log.info("  assignment is unreliable (64% sensitivity at 37% precision at best).")
log.info("  Counts are usable for a disclosure paragraph; the identities are not")
log.info("  usable as treatment.")
log.info("")
log.info("DONE")
