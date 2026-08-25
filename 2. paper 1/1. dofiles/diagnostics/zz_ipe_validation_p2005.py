"""
zz_ipe_validation_p2005.py
--------------------------
Validate an Intensity Prediction Equation (IPE) against ShakeMap at the level the
paper actually uses exposure: village-event MMI, and the village-year treatment
dummy built from it.

Why: USGS publishes a ShakeMap for only 53.2% of M>=5.5 Indonesian events before
2013 and 100% from 2013 on (see quality_reports/2026-07-31_match_rate_audit).
Every MMI variant in this project is a transform of the same ShakeMap raster, so
the pre-2013 gap cannot be filled from within the current data. An IPE predicts
MMI from magnitude, depth and distance, which the catalogue carries for 100% of
59,976 events. This script asks whether such a prediction is good enough to be
worth using as a robustness measure.

Design:
  * The IPE functional form is the Allen/Wald-type saturation model, but the
    coefficients are ESTIMATED ON THIS PROJECT'S OWN ShakeMap output rather than
    taken from a published table. That keeps every number traceable to a run
    here, and calibrates to Indonesian subduction geometry and to the exact
    mean-then-max village aggregation used downstream.
  * Because the model is fitted on ShakeMap, validating on the same events would
    be circular. Events are split 70/30 by EVENT (seed 42) and every reported
    metric is out-of-sample on held-out events.

Inputs : 3. temp/mmi_event_native_b2005.csv     (village x event ShakeMap MMI)
         3. temp/peta_desa_2005.gpkg            (village polygons -> centroids)
         00. rawdata/Earthquake/usgs_earthquakes_indonesia.csv
Outputs: 5. output/tables/ipe_validation_metrics.csv
         5. output/tables/ipe_coefficients.csv
         5. output/tables/ipe_villageyear_confusion.csv
Log    : 2. log/zz_ipe_validation_p2005.log
"""

import os
import logging
import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
from scipy.optimize import curve_fit

PROJECT_ROOT = Path(os.environ.get("PROJECT_ROOT", "/Users/billytulungen/PhD Project/2. paper 1"))
LOG_FILE = PROJECT_ROOT / "2. log/zz_ipe_validation_p2005.log"
SEED = 42
TRAIN_SHARE = 0.70
R_EARTH_KM = 6371.0088

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%H:%M:%S",
    handlers=[logging.FileHandler(LOG_FILE, mode="w", encoding="utf-8"),
              logging.StreamHandler(sys.stdout)],
)
log = logging.getLogger()
np.random.seed(SEED)


def haversine_km(lat1, lon1, lat2, lon2):
    p1, p2 = np.radians(lat1), np.radians(lat2)
    dp = p2 - p1
    dl = np.radians(lon2 - lon1)
    a = np.sin(dp / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(dl / 2) ** 2
    return 2 * R_EARTH_KM * np.arcsin(np.sqrt(np.clip(a, 0, 1)))


def ipe(X, c0, c1, c2, c3, c4):
    """Allen/Wald-type IPE: linear in M, log decay in an M-dependent saturated
    distance, plus a linear anelastic term."""
    M, R = X
    Reff = np.sqrt(R ** 2 + (1.0 + c3 * np.exp(M - 5.0)) ** 2)
    return c0 + c1 * M + c2 * np.log(Reff) + c4 * R


# ── 1. Village centroids ──────────────────────────────────────────────────────
log.info("=" * 72)
log.info("zz_ipe_validation_p2005.py  START")
log.info("=" * 72)
log.info("Loading village polygons ...")
peta = gpd.read_file(PROJECT_ROOT / "3. temp/peta_desa_2005.gpkg",
                     layer="peta_desa_2005")
peta = peta[peta.geometry.notna() & ~peta.geometry.is_empty & peta.geometry.is_valid]
if peta.crs is None:
    peta = peta.set_crs("EPSG:4326")
elif peta.crs.to_epsg() != 4326:
    peta = peta.to_crs("EPSG:4326")
peta["id_parent_2005"] = peta["id_parent_2005"].astype(str).str.zfill(10)
cen = peta.geometry.representative_point()
vil = pd.DataFrame({"id_parent_2005": peta["id_parent_2005"].to_numpy(),
                    "v_lat": cen.y.to_numpy(), "v_lon": cen.x.to_numpy()})
vil = vil.drop_duplicates("id_parent_2005")
assert not vil.empty, "no village centroids"
log.info(f"  village centroids: {len(vil):,}")

# ── 2. Event-level ShakeMap MMI + hypocentres ─────────────────────────────────
log.info("Loading village x event ShakeMap MMI ...")
ev = pd.read_csv(PROJECT_ROOT / "3. temp/mmi_event_native_b2005.csv",
                 dtype={"id_parent_2005": str})
ev["id_parent_2005"] = ev["id_parent_2005"].str.zfill(10)
log.info(f"  village-event rows: {len(ev):,}  events: {ev.event_id.nunique():,}")

cat = pd.read_csv(PROJECT_ROOT / "00. rawdata/Earthquake/usgs_earthquakes_indonesia.csv",
                  dtype={"id": str},
                  usecols=["id", "latitude", "longitude", "depth", "mag", "time"])
cat = cat.rename(columns={"id": "event_id", "latitude": "e_lat",
                          "longitude": "e_lon", "depth": "e_dep", "mag": "e_mag"})
cat["year"] = cat["time"].str[:4].astype(int)
cat = cat.drop(columns=["time"])

df = ev.merge(cat, on="event_id", how="inner").merge(vil, on="id_parent_2005", how="inner")
log.info(f"  joined rows: {len(df):,}  ({100*len(df)/len(ev):.2f}% of ShakeMap rows)")

df = df[df["e_mag"].notna() & df["e_dep"].notna() & df["mmi_mean_event"].notna()]
df["e_dep"] = df["e_dep"].clip(lower=0)
df["Repi"] = haversine_km(df["v_lat"].to_numpy(), df["v_lon"].to_numpy(),
                          df["e_lat"].to_numpy(), df["e_lon"].to_numpy())
df["Rhyp"] = np.sqrt(df["Repi"] ** 2 + df["e_dep"] ** 2)
log.info(f"  usable rows: {len(df):,}")
log.info(f"  ShakeMap MMI observed: min={df.mmi_mean_event.min():.2f} "
         f"max={df.mmi_mean_event.max():.2f} mean={df.mmi_mean_event.mean():.2f}")
log.info(f"  hypocentral distance : min={df.Rhyp.min():.1f} "
         f"max={df.Rhyp.max():.1f} median={df.Rhyp.median():.1f} km")
log.info("  NOTE: these rows are conditional on the village falling inside a "
         "ShakeMap footprint, so the fit is truncated from below in intensity "
         "and from above in distance. Reported below.")

# ── 3. Split by EVENT, fit on train only ──────────────────────────────────────
events = np.sort(df["event_id"].unique())
rng = np.random.default_rng(SEED)
pick = rng.permutation(len(events))
n_tr = int(round(TRAIN_SHARE * len(events)))
train_ev = set(events[pick[:n_tr]])
test_ev = set(events[pick[n_tr:]])
df["train"] = df["event_id"].isin(train_ev)
log.info("")
log.info(f"  events: train={len(train_ev):,}  holdout={len(test_ev):,}")
log.info(f"  rows  : train={df.train.sum():,}  holdout={(~df.train).sum():,}")

tr = df[df.train]
p0 = [3.0, 1.0, -1.5, 0.8, -0.002]
popt, _ = curve_fit(ipe, (tr["e_mag"].to_numpy(), tr["Rhyp"].to_numpy()),
                    tr["mmi_mean_event"].to_numpy(), p0=p0, maxfev=40000)
log.info("")
log.info("  fitted IPE  MMI = c0 + c1*M + c2*ln(sqrt(R^2+(1+c3*exp(M-5))^2)) + c4*R")
names = ["c0", "c1", "c2", "c3", "c4"]
for nm, v in zip(names, popt):
    log.info(f"    {nm} = {v: .5f}")
pd.DataFrame({"coef": names, "value": popt}).to_csv(
    PROJECT_ROOT / "5. output/tables/ipe_coefficients.csv", index=False)

df["mmi_ipe"] = ipe((df["e_mag"].to_numpy(), df["Rhyp"].to_numpy()), *popt)
df["err"] = df["mmi_ipe"] - df["mmi_mean_event"]

# ── 4. Out-of-sample accuracy ─────────────────────────────────────────────────
te = df[~df.train]


def metrics(d: pd.DataFrame) -> dict:
    e = d["err"].to_numpy()
    y = d["mmi_mean_event"].to_numpy()
    ss = 1 - np.sum(e ** 2) / np.sum((y - y.mean()) ** 2) if len(y) > 1 else np.nan
    return {"n": len(d), "bias": e.mean(), "MAE": np.abs(e).mean(),
            "RMSE": np.sqrt((e ** 2).mean()), "R2": ss,
            "within_0.5": (np.abs(e) <= 0.5).mean(),
            "within_1.0": (np.abs(e) <= 1.0).mean()}


log.info("")
log.info("=" * 72)
log.info("OUT-OF-SAMPLE ACCURACY (held-out events, village-event level)")
log.info("=" * 72)
m = metrics(te)
log.info(f"  n={m['n']:,}  bias={m['bias']:+.3f}  MAE={m['MAE']:.3f}  "
         f"RMSE={m['RMSE']:.3f}  R2={m['R2']:.3f}")
log.info(f"  |error| <= 0.5 MMI: {100*m['within_0.5']:.1f}%   "
         f"<= 1.0 MMI: {100*m['within_1.0']:.1f}%")

rows = [{"stratum": "ALL holdout", **m}]

log.info("")
log.info("  by ShakeMap MMI band:")
for lo, hi, lab in [(0, 4, "<4"), (4, 5, "4-5"), (5, 6, "5-6"),
                    (6, 7, "6-7 (treated band)"), (7, 20, ">=7")]:
    d = te[(te.mmi_mean_event >= lo) & (te.mmi_mean_event < hi)]
    if len(d) < 30:
        log.info(f"    {lab:20s} n={len(d):,} (too few)")
        continue
    mm = metrics(d)
    log.info(f"    {lab:20s} n={mm['n']:8,}  bias={mm['bias']:+.3f}  "
             f"MAE={mm['MAE']:.3f}  RMSE={mm['RMSE']:.3f}")
    rows.append({"stratum": f"MMI {lab}", **mm})

log.info("")
log.info("  by magnitude band (finite-fault geometry is ignored by a point-source IPE):")
for lo, hi, lab in [(0, 5.5, "<5.5"), (5.5, 6.5, "5.5-6.5"),
                    (6.5, 7.5, "6.5-7.5"), (7.5, 10, ">=7.5")]:
    d = te[(te.e_mag >= lo) & (te.e_mag < hi)]
    if len(d) < 30:
        log.info(f"    M {lab:12s} n={len(d):,} (too few)")
        continue
    mm = metrics(d)
    log.info(f"    M {lab:12s} n={mm['n']:8,}  bias={mm['bias']:+.3f}  "
             f"MAE={mm['MAE']:.3f}  RMSE={mm['RMSE']:.3f}")
    rows.append({"stratum": f"M {lab}", **mm})

log.info("")
log.info("  by era (does the fit hold in the pre-2013 gap period?):")
for lo, hi, lab in [(2000, 2013, "2000-2012"), (2013, 2025, "2013-2024")]:
    d = te[(te.year >= lo) & (te.year < hi)]
    if len(d) < 30:
        continue
    mm = metrics(d)
    log.info(f"    {lab:12s} n={mm['n']:8,}  bias={mm['bias']:+.3f}  "
             f"MAE={mm['MAE']:.3f}  RMSE={mm['RMSE']:.3f}")
    rows.append({"stratum": f"era {lab}", **mm})

pd.DataFrame(rows).to_csv(
    PROJECT_ROOT / "5. output/tables/ipe_validation_metrics.csv", index=False)

# ── 5. The test that matters: does it reproduce the TREATMENT? ────────────────
log.info("")
log.info("=" * 72)
log.info("TREATMENT REPRODUCTION (village-year max, held-out events only)")
log.info("=" * 72)
te = te.copy()
agg = te.groupby(["id_parent_2005", "year"]).agg(
    sm=("mmi_mean_event", "max"), ip=("mmi_ipe", "max")).reset_index()
log.info(f"  village-year cells from held-out events: {len(agg):,}")

conf_rows = []
for thr, lab in [(5.0, "D_mmi5"), (6.0, "D_mmi6 (PRIMARY)"), (7.0, "D_mmi7")]:
    a = (agg.sm >= thr).to_numpy()
    b = (agg.ip >= thr).to_numpy()
    tp = int((a & b).sum()); fn = int((a & ~b).sum())
    fp = int((~a & b).sum()); tn = int((~a & ~b).sum())
    sens = tp / (tp + fn) if tp + fn else np.nan
    spec = tn / (tn + fp) if tn + fp else np.nan
    prec = tp / (tp + fp) if tp + fp else np.nan
    log.info("")
    log.info(f"  {lab} at MMI>={thr:.0f}")
    log.info(f"    ShakeMap says treated: {tp+fn:,}   IPE says treated: {tp+fp:,}")
    log.info(f"    true pos={tp:,}  false neg={fn:,}  false pos={fp:,}  true neg={tn:,}")
    log.info(f"    sensitivity={100*sens:.1f}%  specificity={100*spec:.2f}%  "
             f"precision={100*prec:.1f}%" if tp + fp else
             f"    sensitivity={100*sens:.1f}%  specificity={100*spec:.2f}%")
    conf_rows.append({"threshold": lab, "tp": tp, "fn": fn, "fp": fp, "tn": tn,
                      "sensitivity": sens, "specificity": spec, "precision": prec})

pd.DataFrame(conf_rows).to_csv(
    PROJECT_ROOT / "5. output/tables/ipe_villageyear_confusion.csv", index=False)

# ── 6. Footprint truncation: what the IPE would add outside ShakeMap ─────────
log.info("")
log.info("=" * 72)
log.info("FOOTPRINT TRUNCATION")
log.info("=" * 72)
q = df.groupby("event_id").agg(minmmi=("mmi_mean_event", "min"),
                               maxR=("Rhyp", "max"), mag=("e_mag", "first"))
log.info(f"  per-event minimum ShakeMap MMI inside the footprint: "
         f"median={q.minmmi.median():.2f}  p90={q.minmmi.quantile(.9):.2f}")
log.info(f"  per-event maximum village distance covered: "
         f"median={q.maxR.median():.0f} km  p90={q.maxR.quantile(.9):.0f} km")
log.info("  => the fit is calibrated inside footprints; beyond them the IPE")
log.info("     extrapolates to intensities below the footprint floor, i.e. far")
log.info("     under the MMI>=VI treatment threshold.")

log.info("")
log.info("DONE")
