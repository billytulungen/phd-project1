"""
zz_diag_era_stability.py
------------------------
Step 3 of the MMI comparability plan: do the atlas and contemporaneous ShakeMap
regimes measure the same thing?

The physics of attenuation did not change in 2012. So if MMI is estimated the
same way in both regimes, the relationship between village-level MMI and
(magnitude, hypocentral distance, depth) must be the same in both. If the fitted
attenuation differs, the instrument changed, and the size of the difference maps
directly into how much the MMI>=VI classification shifts between eras, which is
the only thing the paper's binary treatment depends on.

Two outputs:
  A. A product manifest for every event the pipeline actually used: preferred
     source (atlas / us / ...), preferred weight, and whether the product we hold
     on disk is the USGS-preferred one. This also tells us which events must be
     re-downloaded after the selection-rule fix.
  B. The era-stability test itself: refit the same attenuation form separately on
     atlas and non-atlas events, compare coefficients, and translate the gap into
     a shift in the share of village-events crossing MMI VI.

Read-only on all pipeline data. Writes only its own outputs.
Out: 5. output/tables/shakemap_product_manifest.csv
     5. output/tables/era_stability_test.csv
"""
import os
import json
import logging
import sys
import time
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import curve_fit

ROOT = Path(os.environ.get("PROJECT_ROOT", "/Users/billytulungen/PhD Project/2. paper 1"))
GIS = Path(os.environ.get("SHAKEMAP_ROOT", "/Users/billytulungen/PhD Project/0. dataset/gis/gempa bumi/gempa bumi exposure"))
LOG = ROOT / "2. log/zz_diag_era_stability.log"
RATE = 0.45
R_EARTH = 6371.0088

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%H:%M:%S",
    handlers=[logging.FileHandler(LOG, mode="w", encoding="utf-8"),
              logging.StreamHandler(sys.stdout)])
log = logging.getLogger()


def haversine(lat1, lon1, lat2, lon2):
    p1, p2 = np.radians(lat1), np.radians(lat2)
    a = (np.sin((p2 - p1) / 2) ** 2
         + np.cos(p1) * np.cos(p2) * np.sin(np.radians(lon2 - lon1) / 2) ** 2)
    return 2 * R_EARTH * np.arcsin(np.sqrt(np.clip(a, 0, 1)))


def api(eid, tries=5):
    url = (f"https://earthquake.usgs.gov/fdsnws/event/1/query?eventid={eid}"
           "&format=geojson")
    for _ in range(tries):
        try:
            return json.load(urllib.request.urlopen(url, timeout=40))
        except Exception:
            time.sleep(4.0)
    return None


# ── A. product manifest for the events actually used ─────────────────────────
ev = pd.read_csv(ROOT / "3. temp/mmi_event_native_b2005.csv",
                 dtype={"id_parent_2005": str}, usecols=["event_id"])
used = sorted(ev.event_id.unique())
log.info(f"events used by the pipeline: {len(used):,}")

man_path = ROOT / "5. output/tables/shakemap_product_manifest.csv"
if man_path.exists():
    man = pd.read_csv(man_path, dtype={"event_id": str})
    log.info(f"manifest already present ({len(man):,} rows) — reusing, delete to refresh")
else:
    rows = []
    for i, eid in enumerate(used):
        d = api(eid)
        time.sleep(RATE)
        if not d:
            rows.append({"event_id": eid, "pref_source": "QUERY_FAILED",
                         "pref_weight": np.nan, "n_products": np.nan,
                         "pref_has_raster": np.nan})
            continue
        sms = d["properties"]["products"].get("shakemap", [])

        def w(p):
            try:
                return float(p.get("preferredWeight") or 0)
            except (TypeError, ValueError):
                return 0.0

        if sms:
            best = max(sms, key=lambda p: (w(p), len(p.get("contents", {}))))
            rows.append({"event_id": eid, "pref_source": best.get("source", "?"),
                         "pref_weight": w(best), "n_products": len(sms),
                         "pref_has_raster": int("download/raster.zip"
                                                in best.get("contents", {}))})
        else:
            rows.append({"event_id": eid, "pref_source": "NONE",
                         "pref_weight": np.nan, "n_products": 0,
                         "pref_has_raster": 0})
        if (i + 1) % 200 == 0:
            log.info(f"  {i+1}/{len(used)}")
            pd.DataFrame(rows).to_csv(man_path, index=False)
    man = pd.DataFrame(rows)
    man.to_csv(man_path, index=False)

log.info("")
log.info("preferred product source among the events the pipeline uses:")
for k, v in man.pref_source.value_counts().items():
    log.info(f"  {str(k):14s} {v:5d}  ({100*v/len(man):5.1f}%)")

# ── B. era-stability test ────────────────────────────────────────────────────
log.info("")
log.info("=" * 74)
log.info("ERA STABILITY: same attenuation in atlas and non-atlas regimes?")
log.info("=" * 74)

import geopandas as gpd
peta = gpd.read_file(ROOT / "3. temp/peta_desa_2005.gpkg", layer="peta_desa_2005")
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

full = pd.read_csv(ROOT / "3. temp/mmi_event_native_b2005.csv",
                   dtype={"id_parent_2005": str})
full["id_parent_2005"] = full["id_parent_2005"].str.zfill(10)
cat = pd.read_csv(ROOT / "00. rawdata/Earthquake/usgs_earthquakes_indonesia.csv",
                  dtype={"id": str},
                  usecols=["id", "latitude", "longitude", "depth", "mag", "time"])
cat = cat.rename(columns={"id": "event_id", "latitude": "e_lat", "longitude": "e_lon",
                          "depth": "e_dep", "mag": "e_mag"})
cat["year"] = cat["time"].str[:4].astype(int)
cat = cat.drop(columns=["time"])
cat["e_dep"] = cat["e_dep"].clip(lower=0)

df = full.merge(cat, on="event_id").merge(vil, on="id_parent_2005")
df = df.merge(man[["event_id", "pref_source"]], on="event_id", how="left")
df = df[df.e_mag.notna() & df.e_dep.notna() & df.mmi_mean_event.notna()].copy()
df["R"] = np.sqrt(haversine(df.v_lat.to_numpy(), df.v_lon.to_numpy(),
                            df.e_lat.to_numpy(), df.e_lon.to_numpy()) ** 2
                  + df.e_dep.to_numpy() ** 2)
df["atlas"] = (df.pref_source == "atlas").astype(int)
log.info(f"village-event rows: {len(df):,}   atlas {df.atlas.sum():,}  "
         f"non-atlas {(1-df.atlas).sum():,}")


def ipe(X, c0, c1, c2, c3, c4):
    M, R = X
    return c0 + c1 * M + c2 * np.log(np.sqrt(R ** 2 + (1 + c3 * np.exp(M - 5)) ** 2)) + c4 * R


res = {}
for lab, sub in [("atlas", df[df.atlas == 1]), ("non-atlas", df[df.atlas == 0])]:
    if len(sub) < 5000:
        log.info(f"  {lab}: only {len(sub):,} rows — too few, skipped")
        continue
    s = sub.sample(min(300_000, len(sub)), random_state=42)
    try:
        p, _ = curve_fit(ipe, (s.e_mag.to_numpy(), s.R.to_numpy()),
                         s.mmi_mean_event.to_numpy(),
                         p0=[3.0, 1.0, -1.5, 0.8, -0.002], maxfev=60000)
    except Exception as e:                                   # noqa: BLE001
        log.info(f"  {lab}: fit failed ({e})")
        continue
    res[lab] = p
    log.info(f"  {lab:10s} n={len(sub):8,}  "
             + "  ".join(f"c{i}={v:+.4f}" for i, v in enumerate(p)))

if len(res) == 2:
    log.info("")
    log.info("  Predicted MMI at reference points (M, R), atlas vs non-atlas:")
    log.info(f"  {'M':>4s} {'R km':>6s} {'atlas':>8s} {'non-atlas':>10s} {'diff':>7s}")
    gaps = []
    for M in (5.5, 6.5, 7.5, 8.5):
        for R in (25, 50, 100, 200):
            a = float(ipe((np.array([M]), np.array([R])), *res["atlas"])[0])
            b = float(ipe((np.array([M]), np.array([R])), *res["non-atlas"])[0])
            gaps.append(a - b)
            log.info(f"  {M:4.1f} {R:6.0f} {a:8.2f} {b:10.2f} {a-b:+7.2f}")
    g = np.array(gaps)
    log.info("")
    log.info(f"  mean gap {g.mean():+.3f} MMI   median {np.median(g):+.3f}   "
             f"max |gap| {np.abs(g).max():.3f}")
    log.info("  READING: a gap well under ~0.3 MMI means the two regimes place the")
    log.info("  MMI VI threshold in effectively the same place, so the binary")
    log.info("  treatment is comparable across eras even though levels are not")
    log.info("  guaranteed to be. A gap approaching 1.0 would be disqualifying.")
    pd.DataFrame({"coef": [f"c{i}" for i in range(5)],
                  "atlas": res["atlas"], "non_atlas": res["non-atlas"]}
                 ).to_csv(ROOT / "5. output/tables/era_stability_test.csv", index=False)

log.info("")
log.info("DONE")
