"""
zz_ipe_validation2_p2005.py
---------------------------
Round 2 of the IPE validation. Round 1 fitted one unweighted IPE over all
1.78m village-event rows and reproduced only 1.9% of MMI>=VI village-years. That
number is not trustworthy on its own: 88% of the rows sit below MMI 4, so an
unweighted least-squares fit optimises the far field and ignores the near field
where treatment is decided. The fitted saturation coefficient even came out
negative, which is physically wrong.

This script asks the question properly, in three steps:

  A. Refit the same functional form with the near field given its due:
     (i) restricted to R <= 250 km, (ii) weighted by exp(MMI), (iii) fitted on
     rows with ShakeMap MMI >= 4, with the saturation term constrained >= 0.
  B. Establish the UPPER BOUND on what ANY point-source predictor can do, by
     replacing the parametric model with a non-parametric lookup: the empirical
     P(MMI >= VI | magnitude bin, distance bin) estimated on training events and
     applied to held-out events. If even this cannot classify treatment, the
     limit is information, not functional form.
  C. Decompose the error into a per-event offset versus within-event scatter.
     A predictor that knows only M, depth and distance cannot recover the
     event-specific part (rupture geometry, directivity, site response), so this
     says how much of the gap is irreducible.

All metrics are out-of-sample on held-out EVENTS (seed 42, same split as round 1).

Log: 2. log/zz_ipe_validation2_p2005.log
Out: 5. output/tables/ipe_round2_summary.csv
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
LOG_FILE = PROJECT_ROOT / "2. log/zz_ipe_validation2_p2005.log"
SEED = 42
TRAIN_SHARE = 0.70
FIT_SAMPLE = 400_000
R_EARTH_KM = 6371.0088

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%H:%M:%S",
    handlers=[logging.FileHandler(LOG_FILE, mode="w", encoding="utf-8"),
              logging.StreamHandler(sys.stdout)],
)
log = logging.getLogger()


def haversine_km(lat1, lon1, lat2, lon2):
    p1, p2 = np.radians(lat1), np.radians(lat2)
    a = (np.sin((p2 - p1) / 2) ** 2
         + np.cos(p1) * np.cos(p2) * np.sin(np.radians(lon2 - lon1) / 2) ** 2)
    return 2 * R_EARTH_KM * np.arcsin(np.sqrt(np.clip(a, 0, 1)))


def ipe(X, c0, c1, c2, c3, c4):
    M, R = X
    Reff = np.sqrt(R ** 2 + (1.0 + c3 * np.exp(M - 5.0)) ** 2)
    return c0 + c1 * M + c2 * np.log(Reff) + c4 * R


# ── data (same construction as round 1) ───────────────────────────────────────
log.info("Loading ...")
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
                    "v_lat": cen.y.to_numpy(),
                    "v_lon": cen.x.to_numpy()}).drop_duplicates("id_parent_2005")

ev = pd.read_csv(PROJECT_ROOT / "3. temp/mmi_event_native_b2005.csv",
                 dtype={"id_parent_2005": str})
ev["id_parent_2005"] = ev["id_parent_2005"].str.zfill(10)
cat = pd.read_csv(PROJECT_ROOT / "00. rawdata/Earthquake/usgs_earthquakes_indonesia.csv",
                  dtype={"id": str},
                  usecols=["id", "latitude", "longitude", "depth", "mag", "time"])
cat = cat.rename(columns={"id": "event_id", "latitude": "e_lat", "longitude": "e_lon",
                          "depth": "e_dep", "mag": "e_mag"})
cat["year"] = cat["time"].str[:4].astype(int)
cat = cat.drop(columns=["time"])

df = ev.merge(cat, on="event_id").merge(vil, on="id_parent_2005")
df = df[df.e_mag.notna() & df.e_dep.notna() & df.mmi_mean_event.notna()].copy()
df["e_dep"] = df["e_dep"].clip(lower=0)
df["Repi"] = haversine_km(df.v_lat.to_numpy(), df.v_lon.to_numpy(),
                          df.e_lat.to_numpy(), df.e_lon.to_numpy())
df["Rhyp"] = np.sqrt(df.Repi ** 2 + df.e_dep ** 2)

events = np.sort(df.event_id.unique())
rng = np.random.default_rng(SEED)
pick = rng.permutation(len(events))
train_ev = set(events[pick[:int(round(TRAIN_SHARE * len(events)))]])
df["train"] = df.event_id.isin(train_ev)
tr_all, te = df[df.train], df[~df.train].copy()
log.info(f"  rows train={len(tr_all):,} holdout={len(te):,}  "
         f"events {len(train_ev):,}/{len(events)-len(train_ev):,}")
log.info(f"  holdout village-events with ShakeMap MMI>=6: "
         f"{(te.mmi_mean_event >= 6).sum():,}")

summary = []


def evaluate(pred: np.ndarray, label: str) -> None:
    """Village-year treatment reproduction on held-out events."""
    d = te.assign(mmi_ipe=pred)
    err = d.mmi_ipe - d.mmi_mean_event
    hi = d[d.mmi_mean_event >= 6]
    agg = d.groupby(["id_parent_2005", "year"]).agg(
        sm=("mmi_mean_event", "max"), ip=("mmi_ipe", "max")).reset_index()
    a = (agg.sm >= 6).to_numpy()
    b = (agg.ip >= 6).to_numpy()
    tp, fn = int((a & b).sum()), int((a & ~b).sum())
    fp = int((~a & b).sum())
    sens = tp / (tp + fn) if tp + fn else np.nan
    prec = tp / (tp + fp) if tp + fp else np.nan
    log.info(f"    {label:38s} MAE={np.abs(err).mean():.3f}  "
             f"bias@MMI>=6={err[d.mmi_mean_event >= 6].mean():+.2f}  "
             f"D_mmi6 sens={100*sens:5.1f}%  prec={100*prec if tp+fp else float('nan'):5.1f}%")
    summary.append({"model": label, "MAE": np.abs(err).mean(),
                    "bias_hi": err[d.mmi_mean_event >= 6].mean(),
                    "n_hi": len(hi), "tp": tp, "fn": fn, "fp": fp,
                    "sensitivity": sens, "precision": prec})


log.info("")
log.info("=" * 78)
log.info("A. REFIT WITH THE NEAR FIELD GIVEN ITS DUE")
log.info("=" * 78)

specs = [
    ("A1 all rows, unweighted (round 1)", tr_all, None, None),
    ("A2 R<=250km", tr_all[tr_all.Rhyp <= 250], None, None),
    ("A3 weighted exp(MMI)", tr_all, "exp", None),
    ("A4 ShakeMap MMI>=4 only", tr_all[tr_all.mmi_mean_event >= 4], None, None),
    ("A5 MMI>=4 & c3>=0 bounded", tr_all[tr_all.mmi_mean_event >= 4], None, "bound"),
]
for label, sub, wmode, bnd in specs:
    s = sub.sample(min(FIT_SAMPLE, len(sub)), random_state=SEED)
    X = (s.e_mag.to_numpy(), s.Rhyp.to_numpy())
    y = s.mmi_mean_event.to_numpy()
    sigma = 1.0 / np.exp(y / 2.0) if wmode == "exp" else None
    bounds = ([-np.inf, -np.inf, -np.inf, 0.0, -np.inf],
              [np.inf, np.inf, 0.0, np.inf, 0.0]) if bnd else (-np.inf, np.inf)
    try:
        popt, _ = curve_fit(ipe, X, y, p0=[3.0, 1.0, -1.5, 0.8, -0.002],
                            sigma=sigma, bounds=bounds, maxfev=60000)
    except Exception as e:                                  # noqa: BLE001
        log.info(f"    {label}: fit failed ({e})")
        continue
    evaluate(ipe((te.e_mag.to_numpy(), te.Rhyp.to_numpy()), *popt), label)

log.info("")
log.info("=" * 78)
log.info("B. UPPER BOUND: non-parametric P(MMI>=VI | M bin, R bin)")
log.info("=" * 78)
mb = np.array([4.0, 5.0, 5.5, 6.0, 6.5, 7.0, 7.5, 8.0, 10.0])
rb = np.array([0, 10, 20, 30, 50, 75, 100, 150, 200, 300, 500, 1e5])
tr_all = tr_all.copy()
tr_all["mi"] = np.digitize(tr_all.e_mag, mb)
tr_all["ri"] = np.digitize(tr_all.Rhyp, rb)
te["mi"] = np.digitize(te.e_mag, mb)
te["ri"] = np.digitize(te.Rhyp, rb)
lut = (tr_all.assign(hi=(tr_all.mmi_mean_event >= 6).astype(float))
       .groupby(["mi", "ri"]).agg(p=("hi", "mean"), n=("hi", "size")).reset_index())
lut.loc[lut.n < 30, "p"] = np.nan
te2 = te.merge(lut[["mi", "ri", "p"]], on=["mi", "ri"], how="left")
te2["p"] = te2["p"].fillna(0.0)

log.info(f"  cells with >=30 training obs: {(lut.n >= 30).sum()} of {len(lut)}")
log.info(f"  max P(MMI>=VI) in any cell: {lut.p.max():.3f}")
log.info("  best cells:")
for _, r in lut.sort_values("p", ascending=False).head(6).iterrows():
    lo_m = mb[int(r.mi) - 1] if 0 < int(r.mi) <= len(mb) else -np.inf
    lo_r = rb[int(r.ri) - 1] if 0 < int(r.ri) <= len(rb) else -np.inf
    log.info(f"    M>={lo_m}  R>={lo_r:.0f}km : P={r.p:.3f}  n={int(r.n):,}")

agg = te2.groupby(["id_parent_2005", "year"]).agg(
    sm=("mmi_mean_event", "max"), pmax=("p", "max")).reset_index()
a = (agg.sm >= 6).to_numpy()
log.info("")
log.info("  village-year classification at several probability cut-offs:")
for cut in [0.1, 0.2, 0.3, 0.5]:
    b = (agg.pmax >= cut).to_numpy()
    tp, fn, fp = int((a & b).sum()), int((a & ~b).sum()), int((~a & b).sum())
    sens = tp / (tp + fn) if tp + fn else np.nan
    prec = tp / (tp + fp) if tp + fp else np.nan
    log.info(f"    cut={cut:.1f}  flagged={tp+fp:7,}  sens={100*sens:5.1f}%  "
             f"prec={100*prec:5.1f}%")
    summary.append({"model": f"B nonparametric cut={cut}", "MAE": np.nan,
                    "bias_hi": np.nan, "n_hi": int(a.sum()), "tp": tp, "fn": fn,
                    "fp": fp, "sensitivity": sens, "precision": prec})

log.info("")
log.info("=" * 78)
log.info("C. HOW MUCH OF THE GAP IS IRREDUCIBLE?")
log.info("=" * 78)
s = tr_all.sample(min(FIT_SAMPLE, len(tr_all)), random_state=SEED)
popt, _ = curve_fit(ipe, (s.e_mag.to_numpy(), s.Rhyp.to_numpy()),
                    s.mmi_mean_event.to_numpy(),
                    p0=[3.0, 1.0, -1.5, 0.8, -0.002], maxfev=60000)
te["pred"] = ipe((te.e_mag.to_numpy(), te.Rhyp.to_numpy()), *popt)
te["res"] = te.mmi_mean_event - te.pred
ev_off = te.groupby("event_id")["res"].mean()
te["res_dm"] = te.res - te.event_id.map(ev_off)
v_tot = te.res.var()
v_within = te.res_dm.var()
log.info(f"  total residual variance          : {v_tot:.4f}")
log.info(f"  within-event (after removing the per-event offset): {v_within:.4f}")
log.info(f"  share of residual variance that is a PER-EVENT offset: "
         f"{100*(1 - v_within/v_tot):.1f}%")
log.info("  per-event offset spread: sd={:.3f}  p05={:+.2f}  p95={:+.2f} MMI"
         .format(ev_off.std(), ev_off.quantile(.05), ev_off.quantile(.95)))

log.info("")
log.info("  if the per-event offset were known (an oracle a real IPE cannot have):")
te["pred_oracle"] = te.pred + te.event_id.map(ev_off)
evaluate(te.pred_oracle.to_numpy(), "ORACLE event offset (upper bound)")

pd.DataFrame(summary).to_csv(
    PROJECT_ROOT / "5. output/tables/ipe_round2_summary.csv", index=False)
log.info("")
log.info("DONE")
