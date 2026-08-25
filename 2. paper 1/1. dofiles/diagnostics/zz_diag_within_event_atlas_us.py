"""
zz_diag_within_event_atlas_us.py
--------------------------------
The decisive test of MMI comparability across ShakeMap regimes.

The earlier between-regime test (zz_diag_era_stability.py) found large gaps in
the near field of large earthquakes, atlas reading up to 2.29 MMI higher than
non-atlas at M8.5 / 25 km. But that test compared DIFFERENT events: the Atlas
selects historically significant, damaging, well-studied earthquakes and carries
finite-fault models for most large ones, while the distance used was point-source
hypocentral. With a finite fault the true rupture distance is far shorter than
the hypocentral distance in the near field, so an FFM-based map SHOULD read
higher at a given hypocentral distance. The gap pattern, rising in magnitude and
falling in distance, is precisely the finite-fault signature. That test therefore
cannot separate "different instrument" from "different events and geometry".

This one can. It downloads BOTH the atlas and the us ShakeMap for the SAME
earthquakes and overlays both on the same village polygons with the same
supersampled area-weighted method. Event, magnitude, depth, rupture and villages
are held fixed by construction; only the processing regime varies.

What matters is not the mean difference but the disagreement in the binary the
paper actually uses: does a village cross MMI >= VI under one regime and not the
other?

Read-only on pipeline data. Rasters go to a scratch directory, never to the live
exposure tree.
Out: 5. output/tables/within_event_atlas_vs_us.csv
Log: 2. log/zz_diag_within_event_atlas_us.log
"""
import os
import io
import json
import logging
import sys
import time
import urllib.request
import zipfile
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
from affine import Affine
from rasterstats import zonal_stats

ROOT = Path(os.environ.get("PROJECT_ROOT", "/Users/billytulungen/PhD Project/2. paper 1"))
SCRATCH = Path("/private/tmp/claude-501/-Users-billytulungen-PhD-Project/"
               "16f31ab8-81c8-42d8-be26-5e7136dfd5f9/scratchpad/atlas_us_cmp")
SCRATCH.mkdir(parents=True, exist_ok=True)
LOG = ROOT / "2. log/zz_diag_within_event_atlas_us.log"
K = 5
N_TARGET = 40

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%H:%M:%S",
    handlers=[logging.FileHandler(LOG, mode="w", encoding="utf-8"),
              logging.StreamHandler(sys.stdout)])
log = logging.getLogger()


def api(eid, tries=5):
    u = f"https://earthquake.usgs.gov/fdsnws/event/1/query?eventid={eid}&format=geojson"
    for _ in range(tries):
        try:
            return json.load(urllib.request.urlopen(u, timeout=40))
        except Exception:
            time.sleep(4)
    return None


def fetch_raster(url, dest: Path):
    """Download a ShakeMap raster.zip and return the path to the MMI grid."""
    dest.mkdir(parents=True, exist_ok=True)
    hit = list(dest.glob("*.flt")) + list(dest.glob("*.fit"))
    if hit:
        return _pick_mmi(dest)
    for _ in range(4):
        try:
            with urllib.request.urlopen(url, timeout=180) as r:
                z = zipfile.ZipFile(io.BytesIO(r.read()))
            z.extractall(dest)
            return _pick_mmi(dest)
        except Exception:
            time.sleep(5)
    return None


def _pick_mmi(dest: Path):
    for pat in ("mmi_mean.flt", "mi.fit", "mi.flt"):
        p = dest / pat
        if p.exists():
            return p
    for p in list(dest.glob("*.flt")) + list(dest.glob("*.fit")):
        if "mi" in p.name.lower() and "std" not in p.name.lower():
            return p
    return None


def village_mmi(raster: Path, peta: gpd.GeoDataFrame) -> pd.Series | None:
    """Supersampled area-weighted village MMI, same method as the live pipeline."""
    try:
        with rasterio.open(str(raster)) as src:
            nod = float(src.nodata) if src.nodata is not None else 999.0
            arr = src.read(1)
            aff = src.transform
            b = src.bounds
    except Exception:
        return None
    pb = peta.geometry.bounds
    loc = peta[(pb.maxx >= b.left) & (pb.minx <= b.right)
               & (pb.maxy >= b.bottom) & (pb.miny <= b.top)]
    if len(loc) == 0:
        return None
    k = K
    while k > 1 and arr.size * k * k > 60_000_000:
        k -= 1
    au = np.repeat(np.repeat(arr, k, axis=0), k, axis=1) if k > 1 else arr
    afu = (Affine(aff.a / k, aff.b, aff.c, aff.d, aff.e / k, aff.f) if k > 1 else aff)
    st = zonal_stats(loc, au, affine=afu, stats=["mean", "count"], nodata=nod)
    v = {}
    for vid, s in zip(loc["id_parent_2005"].to_numpy(), st):
        if s["mean"] is not None and s["count"]:
            v[vid] = float(s["mean"])
    return pd.Series(v, dtype=float) if v else None


# ── villages ─────────────────────────────────────────────────────────────────
peta = gpd.read_file(ROOT / "3. temp/peta_desa_2005.gpkg", layer="peta_desa_2005")
peta = peta[peta.geometry.notna() & ~peta.geometry.is_empty & peta.geometry.is_valid]
if peta.crs is None:
    peta = peta.set_crs("EPSG:4326")
elif peta.crs.to_epsg() != 4326:
    peta = peta.to_crs("EPSG:4326")
peta["id_parent_2005"] = peta["id_parent_2005"].astype(str).str.zfill(10)
log.info(f"villages: {len(peta):,}")

# ── candidate events: multi-product, stratified by magnitude ─────────────────
man = pd.read_csv(ROOT / "5. output/tables/shakemap_product_manifest.csv",
                  dtype={"event_id": str})
cat = pd.read_csv(ROOT / "00. rawdata/Earthquake/usgs_earthquakes_indonesia.csv",
                  dtype={"id": str}, usecols=["id", "mag", "time"])
cat = cat.rename(columns={"id": "event_id"})
cand = man[man.n_products >= 2].merge(cat, on="event_id")
cand["mb"] = pd.cut(cand.mag, [0, 6.0, 6.5, 7.0, 7.5, 10],
                    labels=["<6", "6-6.5", "6.5-7", "7-7.5", "7.5+"])
pick = (cand.sort_values("mag", ascending=False)
        .groupby("mb", observed=True).head(max(4, N_TARGET // 5)))
log.info(f"candidate multi-product events: {len(cand):,}; sampled: {len(pick)}")

rows = []
for i, r in enumerate(pick.itertuples(), 1):
    d = api(r.event_id)
    time.sleep(0.5)
    if not d:
        continue
    sms = d["properties"]["products"].get("shakemap", [])
    by = {}
    for p in sms:
        s = p.get("source")
        c = p.get("contents", {})
        if "download/raster.zip" not in c:
            continue
        try:
            w = float(p.get("preferredWeight") or 0)
        except (TypeError, ValueError):
            w = 0.0
        if s not in by or w > by[s][0]:
            by[s] = (w, c["download/raster.zip"]["url"])
    if "atlas" not in by or "us" not in by:
        continue
    ra = fetch_raster(by["atlas"][1], SCRATCH / r.event_id / "atlas")
    ru = fetch_raster(by["us"][1], SCRATCH / r.event_id / "us")
    if ra is None or ru is None:
        log.info(f"  {r.event_id}: raster missing, skipped")
        continue
    va, vu = village_mmi(ra, peta), village_mmi(ru, peta)
    if va is None or vu is None:
        continue
    common = va.index.intersection(vu.index)
    if len(common) < 50:
        continue
    a, u = va[common].to_numpy(), vu[common].to_numpy()
    ta, tu = (a >= 6), (u >= 6)
    rows.append({"event_id": r.event_id, "mag": r.mag, "n_villages": len(common),
                 "mean_atlas": a.mean(), "mean_us": u.mean(),
                 "mean_diff": (a - u).mean(), "max_abs_diff": np.abs(a - u).max(),
                 "treated_atlas": int(ta.sum()), "treated_us": int(tu.sum()),
                 "agree": int((ta == tu).sum()),
                 "only_atlas": int((ta & ~tu).sum()), "only_us": int((~ta & tu).sum())})
    log.info(f"  [{i}] {r.event_id} M{r.mag:.1f}  n={len(common):6,}  "
             f"meanΔ={(a-u).mean():+.3f}  treated atlas={int(ta.sum()):5d} "
             f"us={int(tu.sum()):5d}  only-atlas={int((ta&~tu).sum()):5d} "
             f"only-us={int((~ta&tu).sum()):5d}")

if not rows:
    log.warning("no comparable event pairs obtained")
    sys.exit(0)

df = pd.DataFrame(rows)
df.to_csv(ROOT / "5. output/tables/within_event_atlas_vs_us.csv", index=False)

log.info("")
log.info("=" * 78)
log.info(f"WITHIN-EVENT COMPARISON  ({len(df)} events, same quake under both regimes)")
log.info("=" * 78)
w = df.n_villages
log.info(f"  village-event pairs compared      : {int(w.sum()):,}")
log.info(f"  mean MMI difference (atlas - us)  : "
         f"{np.average(df.mean_diff, weights=w):+.3f}")
log.info(f"  largest single-village |difference|: {df.max_abs_diff.max():.2f}")
ta, tu = df.treated_atlas.sum(), df.treated_us.sum()
oa, ou = df.only_atlas.sum(), df.only_us.sum()
log.info("")
log.info(f"  MMI>=VI under atlas : {ta:,}")
log.info(f"  MMI>=VI under us    : {tu:,}")
log.info(f"  agree on both sides : {int(df.agree.sum()):,} "
         f"({100*df.agree.sum()/w.sum():.2f}% of pairs)")
log.info(f"  treated ONLY in atlas: {oa:,}")
log.info(f"  treated ONLY in us   : {ou:,}")
if ta + tu:
    log.info(f"  disagreement as a share of any-regime treated: "
             f"{100*(oa+ou)/max(1, ta+tu-min(ta,tu)):.1f}%")
log.info("")
log.info("  READING: the between-regime test suggested a gap up to 2.29 MMI. If")
log.info("  the within-event gap is far smaller, that gap was event composition")
log.info("  and rupture geometry, not the instrument, and the regimes are")
log.info("  comparable for a binary MMI>=VI treatment.")
log.info("")
log.info("DONE")
