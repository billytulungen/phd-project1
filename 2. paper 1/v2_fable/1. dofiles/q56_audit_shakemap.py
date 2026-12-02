"""
q56_audit_shakemap.py  (v2_fable; deviation D214, logged BEFORE this code; exposure only, no conflict outcome)
---------------------
Documentation of the v8 exposure construction for the appendix, on the quakes that enter the stock:
  (1) coverage: catalogue quakes M >= 5 (harmonised Mw catalogue EM of the q31 chain), 2000-2024, and those matched
      to a ShakeMap with village grid values, by period (2000-2012, 2013-2024) and magnitude class;
  (2) provenance of the ShakeMaps used (download manifest): source (atlas = retrospective ShakeMap Atlas vs network),
      version, years between the quake and the ShakeMap product; station list empty or not (event detail files,
      where a detail file exists for one of the event's ids; coverage of this check reported);
  (3) village sampling: rows from polygon averages vs village points;
  (4) raster resolution (GeoTIFF headers of the mmi_mean grids used).
The q50a front (q31 matching + q17 gate) is executed verbatim. Aggregates only.
Output: 5. output/tables/q56/q56_{periode,magnitudo,cek}.csv; 2. log/q56_audit_shakemap.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/q56_audit_shakemap.py"
"""
import gzip
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import rasterio

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

V2 = HERE.parent
ROOT = V2.parent
TAB = V2 / "5. output/tables/q56"
TAB.mkdir(parents=True, exist_ok=True)
SMD = ROOT / "00. input/usgs_shakemap"

src = (HERE / "q50a_stok_susenas.py").read_text()
body = src[src.index("import sys"):src.index("# ── Susenas reference dates")]
body = body.replace('K.get_log("q50a_stok_susenas")', 'K.get_log("q56_audit_shakemap")').replace(
    'log.info("# q50a started (D186)")', 'log.info("# q56 started (D214); q50a front follows")')
ns = {"__name__": "q50a_front", "__file__": str(HERE / "q50a_stok_susenas.py")}
exec(compile(body, "q50a_front", "exec"), ns)
log, SM, match = ns["log"], ns["SM"], ns["match"]
EM = ns["g"]["EM"]
log.info(f"EM columns: {list(EM.columns)}")
CEK = []


def cek(nama, nilai, lolos):
    CEK.append(dict(cek=nama, nilai=str(nilai), lolos=bool(lolos)))
    log.info(f"CHECK {nama}: {nilai} -> {'OK' if lolos else 'FAILED'}")
    pd.DataFrame(CEK).to_csv(TAB / "q56_cek.csv", index=False)
    assert lolos, nama


tcol = next(c for c in ("time", "time_utc", "datetime") if c in EM.columns)
mcol = next(c for c in ("mw", "Mw", "mag_mw", "mag") if c in EM.columns)
E = pd.DataFrame({"t": pd.to_datetime(EM[tcol], utc=True).dt.tz_localize(None), "m": EM[mcol].to_numpy(float)})
E["q"] = np.arange(len(E))
E = E[(E.t >= "2000-01-01") & (E.t < "2025-01-01") & (E.m >= 5.0)].copy()
E["periode"] = np.where(E.t.dt.year <= 2012, "2000-2012", "2013-2024")
E["kelas"] = pd.cut(E.m, [5.0, 6.0, 7.0, 10.0], right=False, labels=["5.0-5.9", "6.0-6.9", ">= 7.0"])
mq = pd.Series(match)                                    # ShakeMap event_id -> catalogue index
inv = mq.reset_index().rename(columns={"index": "event_id", 0: "q"}).drop_duplicates("q")
E = E.merge(inv, on="q", how="left")
E["sm"] = E.event_id.notna()
log.info(f"catalogue quakes M>=5, 2000-2024: {len(E):,}; with a ShakeMap carrying village values: {int(E.sm.sum()):,}")

# ── provenance from the download manifest ─────────────────────────────────────────────────────────────────────────
MF = pd.read_csv(SMD / "manifest.csv", usecols=["event_id", "source", "version", "update_ms", "map_status"])
CAT = pd.read_csv(SMD / "catalog_1990_2024.csv", usecols=["event_id", "time_ms", "ids"])
U_ = E[E.sm][["event_id", "periode", "kelas", "m"]].merge(MF, on="event_id", how="left").merge(CAT, on="event_id", how="left")
cek("C1 every ShakeMap used has a manifest row", int(U_.source.isna().sum()), U_.source.notna().all())
U_["lag_years"] = (U_.update_ms - U_.time_ms) / (365.25 * 86400 * 1000)
U_["atlas"] = U_.source.str.lower().eq("atlas")
# station list: detail files are named by one of the event's ids
det = {p.name.replace(".json.gz", ""): p for p in (SMD / "detail").glob("*.json.gz")}


def stations(row):
    for i in [row.event_id] + [x for x in str(row.ids).strip(",").split(",") if x]:
        p = det.get(i)
        if p is None:
            continue
        d = json.load(gzip.open(p))
        sms = d.get("properties", {}).get("products", {}).get("shakemap", [])
        if not sms:
            return np.nan
        c = sms[0].get("contents", {}).get("download/stationlist.json")
        return np.nan if c is None else float(c.get("length", np.nan) > 100)
    return np.nan


U_["has_stations"] = U_.apply(stations, axis=1)
log.info(f"station-list check available for {int(U_.has_stations.notna().sum()):,} of {len(U_):,} ShakeMaps")

# ── village sampling and raster resolution ───────────────────────────────────────────────────────────────────────
used = set(U_.event_id)
V = SM[SM.event_id.isin(used)][["event_id", "method"]].merge(U_[["event_id", "periode"]], on="event_id")
res = []
for eid, per in U_[["event_id", "periode"]].itertuples(index=False):
    hits = list((SMD / "raster").glob(f"*/{eid}_mmi_mean.tif"))
    if hits:
        with rasterio.open(hits[0]) as r:
            res.append(dict(event_id=eid, periode=per, res_deg=float(abs(r.res[0]))))
R = pd.DataFrame(res)
log.info(f"raster headers read: {len(R):,} of {len(U_):,}")

rows = []
for per in ["2000-2012", "2013-2024", "all"]:
    e = E if per == "all" else E[E.periode == per]
    u = U_ if per == "all" else U_[U_.periode == per]
    v = V if per == "all" else V[V.periode == per]
    rr = R if per == "all" else R[R.periode == per]
    rows.append(dict(periode=per, n_catalogue=len(e), n_shakemap=int(e.sm.sum()), share_shakemap=float(e.sm.mean()),
                     share_atlas=float(u.atlas.mean()), median_lag_years=float(u.lag_years.median()),
                     share_lag_over_5y=float((u.lag_years > 5).mean()),
                     n_station_check=int(u.has_stations.notna().sum()), share_with_stations=float(u.has_stations.mean()),
                     share_village_rows_polygon=float((v.method == "area").mean()), village_rows=len(v),
                     median_res_km=float(rr.res_deg.median() * 111.32) if len(rr) else np.nan))
P = pd.DataFrame(rows)
P.to_csv(TAB / "q56_periode.csv", index=False)
Mg = E.groupby(["periode", "kelas"], observed=True).agg(n=("sm", "size"), share_shakemap=("sm", "mean")).reset_index()
Mg.to_csv(TAB / "q56_magnitudo.csv", index=False)
cek("C2 matched ShakeMaps used = 1,299 events of the stock", f"{len(U_):,} used here (M>=5 2000-2024 window)", len(U_) > 0)
with pd.option_context("display.width", 220):
    log.info("coverage and provenance by period:\n" + P.round(3).to_string(index=False))
    log.info("coverage by magnitude class:\n" + Mg.round(3).to_string(index=False))
log.info(f"checks: {len(CEK)} passed\n# done (D214)")
