"""24_acled_unit_month_a3.py  (2026-10-07)
ACLED x ShakeMap unit-month panel: does an earthquake (MMI >= VI) change ACLED-recorded violence in the months
AFTER the shaking? The ordering is enforced by construction: a unit's treatment date is the day of its first
MMI >= VI episode on or after 2015-01-01, and only ACLED events dated strictly AFTER that day count as post.

Steps
(1) ACLED Indonesia (00. input/acled/acled_indonesia_2015-01-01_2025-10-07_downloaded_2026-10-07.csv): keep
    geo_precision 1-2 (3 = province level, dropped), place each event in the a3 2005-unit polygon that contains its
    point (polygons do not overlap, so no double counting; same rule as 23_conflict_validation_a3.py).
(2) Exposure (4. cleandata/mmi_event_native_a3.csv, polygon-mean MMI per ShakeMap event): per unit, VI+ events are
    grouped into episodes (gap <= 60 days). treat_date = start of the first episode >= 2015-01-01; mmi_first = max
    MMI in that episode; pre2015_shaken = any VI+ 1990-2014; shaken_2013_14 = VI+ in 2013-2014 (its post period
    overlaps the ACLED pre period: drop in robustness); n_ep_post = number of post-2015 episodes.
(3) Unit x calendar-month panel 2015m1-2025m10 for all 41,485 panel units. Counts per cell: n_all, n_protest,
    n_riot (Riots), n_mob (Riots/Mob violence), n_vac (Violence against civilians), n_battle, n_viol (Riots + Battles
    + Violence against civilians); any_* = count > 0. In the treatment month itself, events dated on or before
    treat_date are dropped from the cell (they precede the quake), so that cell is a clean k = 0 (post).
    k = months since treat month (missing for never-treated).
Output: 4. cleandata/acled_unit_month_a3.dta  (+ acled_unit_month_a3_treat.csv with the unit-level treatment table)
"""
import logging
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S")
log = logging.getLogger(__name__)

ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
CD = ROOT / "4. cleandata"
ACLED = ROOT / "00. input/acled/acled_indonesia_2015-01-01_2025-10-07_downloaded_2026-10-07.csv"
START, END = pd.Timestamp("2015-01-01"), pd.Timestamp("2025-10-31")
MONTHS = pd.period_range("2015-01", "2025-10", freq="M")

ISLAND = {**{p: 1 for p in ["11", "12", "13", "14", "15", "16", "17", "18", "19", "21"]},   # Sumatra
          **{p: 2 for p in ["31", "32", "33", "34", "35", "36"]},                           # Jawa
          **{p: 3 for p in ["51", "52", "53"]},                                             # Bali-NT
          **{p: 4 for p in ["61", "62", "63", "64", "65"]},                                 # Kalimantan
          **{p: 5 for p in ["71", "72", "73", "74", "75", "76"]},                           # Sulawesi
          **{p: 6 for p in ["81", "82"]},                                                   # Maluku
          **{p: 7 for p in ["91", "92", "93", "94", "95", "96"]}}                           # Papua

# ── units ────────────────────────────────────────────────────────────────────
pan = pd.read_stata(CD / "panel_poly2005_a3.dta", columns=["id_parent_2005", "prov2", "kab4"], convert_categoricals=False)
pan["unit_id2005"] = pan.id_parent_2005.astype(str).str.zfill(10)
units = pan.drop_duplicates("unit_id2005")[["unit_id2005", "prov2", "kab4"]].reset_index(drop=True)
units["prov2"] = units.prov2.astype(str).str.zfill(2)
units["island"] = units.prov2.map(ISLAND)
assert units.island.notna().all(), "province without island code"
log.info(f"panel units: {len(units):,}")

# ── (1) ACLED -> unit ────────────────────────────────────────────────────────
a = pd.read_csv(ACLED, low_memory=False)
a["event_date"] = pd.to_datetime(a.event_date)
log.info(f"ACLED events: {len(a):,}  {a.event_date.min().date()}..{a.event_date.max().date()}")
a = a[a.geo_precision.isin([1, 2])].copy()
log.info(f"geo_precision 1-2: {len(a):,}")
U = gpd.read_file(CD / "peta_satuan_a3.gpkg")
U = U[U.unit_id2005.isin(units.unit_id2005)][["unit_id2005", "geometry"]]
assert U.crs.to_epsg() == 4326
pts = gpd.GeoDataFrame(a, geometry=gpd.points_from_xy(a.longitude, a.latitude), crs=4326)
j = gpd.sjoin(pts, U, how="inner", predicate="within")
assert not j.index.duplicated().any(), "an event fell into two units"
log.info(f"events inside panel units: {len(j):,} of {len(a):,}")
j["protest"] = (j.event_type == "Protests").astype(int)
j["riot"] = (j.event_type == "Riots").astype(int)
j["mob"] = ((j.event_type == "Riots") & (j.sub_event_type == "Mob violence")).astype(int)
j["vac"] = (j.event_type == "Violence against civilians").astype(int)
j["battle"] = (j.event_type == "Battles").astype(int)
j["viol"] = j.event_type.isin(["Riots", "Battles", "Violence against civilians"]).astype(int)
j["all"] = 1
j["month"] = j.event_date.dt.to_period("M")
log.info("events by type inside units: " + str(j[["protest", "riot", "mob", "vac", "battle", "viol"]].sum().to_dict()))

# ── (2) exposure: first VI+ episode on/after 2015 ────────────────────────────
m = pd.read_csv(CD / "mmi_event_native_a3.csv", dtype={"unit_id2005": str})
m["event_date"] = pd.to_datetime(m.event_date)
m = m[m.unit_id2005.isin(units.unit_id2005) & (m.mmi_mean_event >= 6)].sort_values(["unit_id2005", "event_date"])
m["gap"] = m.groupby("unit_id2005").event_date.diff().dt.days
m["ep"] = ((m.gap.isna()) | (m.gap > 60)).groupby(m.unit_id2005).cumsum()
ep = m.groupby(["unit_id2005", "ep"]).agg(start=("event_date", "min"), end=("event_date", "max"),
                                          mmi=("mmi_mean_event", "max")).reset_index()
pre = ep[ep.start < START]
post = ep[(ep.start >= START) & (ep.start <= END)].sort_values(["unit_id2005", "start"])
first = post.groupby("unit_id2005").first().reset_index()[["unit_id2005", "start", "mmi"]]
first = first.rename(columns={"start": "treat_date", "mmi": "mmi_first"})
first["n_ep_post"] = post.groupby("unit_id2005").size().reindex(first.unit_id2005).values
tr = units.merge(first, on="unit_id2005", how="left")
tr["pre2015_shaken"] = tr.unit_id2005.isin(pre.unit_id2005).astype(int)
tr["shaken_2013_14"] = tr.unit_id2005.isin(pre[pre.start >= "2013-01-01"].unit_id2005).astype(int)
tr["treated"] = tr.treat_date.notna().astype(int)
tr["treat_month"] = tr.treat_date.dt.to_period("M")
tr["mmi_bin"] = pd.cut(tr.mmi_first, [0, 7, 8, 99], labels=[6, 7, 8], right=False).astype("float")
log.info(f"treated units (first VI+ episode 2015-2025): {tr.treated.sum():,}; "
         f"pre-2015 shaken: {tr.pre2015_shaken.sum():,}; shaken 2013-14: {tr.shaken_2013_14.sum():,}")
log.info("treated by month of first episode:\n" + tr[tr.treated == 1].groupby("treat_month").size().to_string())
tr.drop(columns=["treat_month"]).to_csv(CD / "acled_unit_month_a3_treat.csv", index=False)

# ── (3) unit x month panel ───────────────────────────────────────────────────
# drop same-month events that happened on or before the quake day (they precede the quake)
j = j.merge(tr[["unit_id2005", "treat_date"]], on="unit_id2005", how="left")
same = j.treat_date.notna() & (j.month == j.treat_date.dt.to_period("M"))
before = same & (j.event_date <= j.treat_date)
log.info(f"events in the treatment month: {int(same.sum())}; dropped as on/before the quake day: {int(before.sum())}")
j = j[~before]
cnt = (j.groupby(["unit_id2005", "month"])[["all", "protest", "riot", "mob", "vac", "battle", "viol"]].sum()
       .rename(columns=lambda c: "n_" + c))
idx = pd.MultiIndex.from_product([units.unit_id2005, MONTHS], names=["unit_id2005", "month"])
P = cnt.reindex(idx, fill_value=0).reset_index()
P = P.merge(tr[["unit_id2005", "prov2", "kab4", "island", "treated", "treat_date", "mmi_first", "mmi_bin",
                "pre2015_shaken", "shaken_2013_14", "n_ep_post"]], on="unit_id2005", how="left")
P["mnum"] = (P.month.dt.year - 2015) * 12 + P.month.dt.month          # 1..130
tm = P.treat_date.dt.to_period("M")
P["k"] = np.where(P.treated == 1, (P.month - tm).apply(lambda x: x.n if pd.notna(x) else np.nan), np.nan)
P["post"] = ((P.treated == 1) & (P.k >= 0)).astype(int)
for c in ["all", "protest", "riot", "mob", "vac", "battle", "viol"]:
    P["any_" + c] = (P["n_" + c] > 0).astype("int8")
    P["n_" + c] = P["n_" + c].astype("int16")
P["year"] = P.month.dt.year.astype("int16")
P["month_num"] = P.month.dt.month.astype("int8")
P["unit_num"] = pd.factorize(P.unit_id2005)[0].astype("int32") + 1
P["kab4"] = P.kab4.astype(str).str.zfill(4)
P["treat_date"] = P.treat_date.dt.strftime("%Y-%m-%d")
out = P.drop(columns=["month"])
for c in ["treated", "pre2015_shaken", "shaken_2013_14", "post", "island"]:
    out[c] = out[c].fillna(0).astype("int8")
out["mnum"] = out.mnum.astype("int16")
log.info(f"panel: {len(out):,} unit-months; mean any_viol {out.any_viol.mean():.5f}, any_all {out.any_all.mean():.5f}")
log.info("post cells: %d ; treated units: %d" % (out.post.sum(), out[out.treated == 1].unit_id2005.nunique()))
out.to_stata(CD / "acled_unit_month_a3.dta", write_index=False, version=118,
             variable_labels={"k": "months since first MMI>=VI episode (2015+); missing = never treated",
                              "post": "1 if treated and k>=0 (events after quake day only)",
                              "mnum": "calendar month index, 1 = 2015m1",
                              "mmi_first": "max polygon-mean MMI in the first post-2015 episode"})
log.info("written: acled_unit_month_a3.dta")
