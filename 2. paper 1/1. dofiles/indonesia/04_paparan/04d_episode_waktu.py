# Asal: /Users/billytulungen/GDrive/01. Arsip/PhD Project/15. gempa konflik (gabungan)/12. paper 1 baru/1. code/04_paparan/04d_episode_waktu.py, diubah: path saja
"""
04d_episode_waktu.py
--------------------
Stage 4: VI+ episodes, unit x episode MMI, PODES enumeration schedule, and unit x wave timing of shaking. No
outcome data are read; design coding (pre/post, event time k, stacks) is left to PAP v4 (Stage 7).

Episodes (same rule as the a3 chain, 25_episode_window_a3.py, so the two can be compared): events with at least one
unit at MMI >= 6, in time order; an event joins the first open episode whose last event is <= 60 days earlier and
whose centre (running mean of event VI+ footprint centres) is <= 100 km away, or <= 400 km when <= 2 days apart
(mainshock-aftershock sequences). Event VI+ footprint centre = mean of the representative points of its VI+ units.
Unit exposure in an episode = maximum unit MMI over all events of the episode; class 0 (< IV), 1 (IV-V), 2 (VI),
3 (VII+).

Enumeration schedule (first day of fieldwork) from the documents listed in ENUM; `verified` = primary BPS document.
Recall window of a wave = the 12 months before its first enumeration day.
Missing is not zero: counts and flags are missing for units without any location (03a geo_src = 'none'); for
located units a count of 0 means no VI+ episode, and mmi_max_recall is missing when the unit had no row >= MMI II
(flagged mmi_lt2_recall = 1), which is a known low value, not an unknown one.

Input:  4. cleandata/mmi_satuan_gempa.parquet, mmi_gempa_ringkas.parquet (04b), units_titik.parquet (03a)
Output: 4. cleandata/episode.parquet, satuan_episode.parquet, jadwal_pencacahan.csv, satuan_gelombang_paparan.parquet,
        quality_reports/qa/04d_episode_waktu_qa.md
"""
import logging
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
CD = PROJECT_ROOT / "4. cleandata"
QA = PROJECT_ROOT / "quality_reports" / "qa" / "04d_episode_waktu_qa.md"
logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(PROJECT_ROOT / "2. log" / "04d_episode_waktu.log", mode="w"),
                              logging.StreamHandler(sys.stdout)])
log = logging.getLogger(__name__)
VI, VII, IV = 6.0, 7.0, 4.0
GAP_DAYS, DIST_KM, SEQ_DAYS, SEQ_KM = 60, 100, 2, 400
DAYS_PER_MONTH = 365.25 / 12
BUF = pd.Timedelta(days=30)
# first day of enumeration; sources as collected in the 21 Oct blueprint (2. paper 1/quality_reports/
# 2026-10-21_cetak_biru_gempa_konflik_dari_awal.md, line 126) and the 24 Oct audit (A_luaran_waktu.md, item 2)
ENUM = pd.DataFrame([
    (2005, "2005-04-01", None, "IHSN catalogue: April 2005 (day not given; first day assumed)", 0),
    (2008, "2008-04-24", "2008-05-24", "Buku-3 Pedoman Pencacah PODES 2008 p. 14 (planned schedule)", 1),
    (2011, "2011-04-01", None, "PODES 2011 enumerator manual and form: April 2011", 1),
    (2014, "2014-04-01", None, "PODES 2014 enumerator manual and form: April 2014", 1),
    (2018, "2018-05-01", "2018-05-30", "BPS Kab. Serdang Bedagai (official site, 4 May 2018): fieldwork 1-30 May 2018", 1),
    (2021, "2021-06-01", "2021-06-30", "BPS Kota Sukabumi (official site, 26 May 2021): 1-30 June 2021; BPS Jepara: from 2 June", 1),
    (2024, "2024-05-02", "2024-05-31", "KAK BPS Kota Magelang PODES 2024: 2-31 May 2024", 1),
], columns=["wave", "enum_start", "enum_end", "source", "verified"])
ENUM["enum_start"] = pd.to_datetime(ENUM.enum_start)
ENUM["win_start"] = ENUM.enum_start - pd.DateOffset(months=12)


def hav(lon1, lat1, lon2, lat2):
    """Great-circle distance, km."""
    p = np.pi / 180
    a = (np.sin((lat2 - lat1) * p / 2) ** 2
         + np.cos(lat1 * p) * np.cos(lat2 * p) * np.sin((lon2 - lon1) * p / 2) ** 2)
    return 2 * 6371 * np.arcsin(np.sqrt(a))


def md(d: pd.DataFrame) -> str:
    """Plain markdown table."""
    return "\n".join(["| " + " | ".join(map(str, d.columns)) + " |", "|" + "---|" * d.shape[1]] +
                     ["| " + " | ".join(map(str, r)) + " |" for r in d.itertuples(index=False)])


A = pd.read_parquet(CD / "mmi_satuan_gempa.parquet", columns=["event_id", "unit_id", "mmi_mean"])
S = pd.read_parquet(CD / "mmi_gempa_ringkas.parquet")
S["t"] = pd.to_datetime(S.time_utc, format="ISO8601").dt.tz_localize(None)
S["date"] = S.t.dt.normalize()
T = pd.read_parquet(CD / "units_titik.parquet", columns=["unit_id", "lon", "lat", "geo_src"])
A = A.merge(S[["event_id", "date"]], on="event_id", validate="m:1")
log.info(f"unit x event rows {len(A):,}; events {A.event_id.nunique():,}")

# ── episodes ─────────────────────────────────────────────────────────────────
vi = A[A.mmi_mean >= VI].merge(T[["unit_id", "lon", "lat"]], on="unit_id")
assert vi.lon.notna().all()
ev = vi.groupby("event_id").agg(date=("date", "first"), n6=("unit_id", "nunique"), lon=("lon", "mean"),
                                lat=("lat", "mean")).reset_index()
ev = ev.merge(S[["event_id", "t"]], on="event_id").sort_values(["t", "event_id"]).reset_index(drop=True)
log.info(f"events with >= 1 unit VI+: {len(ev):,}")
eps = []
for r in ev.itertuples(index=False):
    for e in eps:
        gap = (r.date - e["end"]).days
        dist = hav(r.lon, r.lat, e["lon"], e["lat"])
        if gap <= GAP_DAYS and (dist <= DIST_KM or (gap <= SEQ_DAYS and dist <= SEQ_KM)):
            e["events"].append(r.event_id)
            e["end"] = max(e["end"], r.date)
            k = len(e["events"])
            e["lon"], e["lat"] = (e["lon"] * (k - 1) + r.lon) / k, (e["lat"] * (k - 1) + r.lat) / k
            break
    else:
        eps.append({"ep": len(eps) + 1, "start": r.date, "end": r.date, "lon": r.lon, "lat": r.lat,
                    "events": [r.event_id]})
ep_of = {x: e["ep"] for e in eps for x in e["events"]}
E = pd.DataFrame([{"ep": e["ep"], "start": e["start"], "end": e["end"], "lon": round(e["lon"], 3),
                   "lat": round(e["lat"], 3), "n_events": len(e["events"]), "events": ";".join(e["events"])}
                  for e in eps])

# unit x episode: maximum over all events of the episode (including rows below VI for that unit)
A["ep"] = A.event_id.map(ep_of)
UE = A.dropna(subset=["ep"]).groupby(["unit_id", "ep"]).mmi_mean.max().rename("mmi").reset_index()
UE["ep"] = UE.ep.astype(int)
UE["cls"] = np.select([UE.mmi >= VII, UE.mmi >= VI, UE.mmi >= IV], [3, 2, 1], 0).astype("int8")
UE = UE.merge(E[["ep", "start"]], on="ep")
main = vi.assign(ep=vi.event_id.map(ep_of)).groupby(["ep", "event_id"]).size().rename("n").reset_index() \
    .sort_values(["ep", "n"], ascending=[True, False]).drop_duplicates("ep").set_index("ep").event_id
E["main_event"] = E.ep.map(main)
E = E.merge(S[["event_id", "mag", "source", "version"]].rename(columns={"event_id": "main_event"}),
            on="main_event", how="left")
E = E.join(UE.groupby("ep").agg(n_vi=("cls", lambda s: int((s >= 2).sum())), n_vii=("cls", lambda s: int((s == 3).sum())),
                                n_felt=("cls", lambda s: int((s == 1).sum())), mmi_max=("mmi", "max")), on="ep")
assert (E.n_vi >= 1).all()
log.info(f"episodes: {len(E):,} (1990-2004 {int((E.start < '2005-01-01').sum()):,}, 2005-2024 "
         f"{int((E.start >= '2005-01-01').sum()):,}); multi-event {int((E.n_events > 1).sum()):,}")

# ── unit x wave timing ───────────────────────────────────────────────────────
v = UE[UE.cls >= 2].sort_values(["unit_id", "start"])
rows = []
prev_enum = pd.Timestamp("1990-01-01")
units = T.unit_id.values
for w in ENUM.itertuples(index=False):
    d = pd.DataFrame({"unit_id": units, "wave": w.wave})
    loc = d.unit_id.map(T.set_index("unit_id").geo_src).ne("none").values   # units with a location (03a)
    before = v[v.start < w.enum_start]
    last = before.groupby("unit_id").last()
    d["last_vi_ep"] = d.unit_id.map(last.ep)
    d["last_vi_start"] = d.unit_id.map(last.start)
    d["last_vi_mmi"] = d.unit_id.map(last.mmi)
    d["months_since_vi"] = (w.enum_start - d.last_vi_start).dt.days / DAYS_PER_MONTH
    since = before[before.start >= prev_enum]
    d["n_vi_since_prev"] = d.unit_id.map(since.groupby("unit_id").ep.nunique()).fillna(0).where(loc)
    if w.wave == ENUM.wave.min():          # no earlier PODES wave: "since the previous wave" is undefined (audit)
        d["n_vi_since_prev"] = np.nan
    rw = v[(v.start >= w.win_start) & (v.start < w.enum_start)]
    d["n_vi_recall"] = d.unit_id.map(rw.groupby("unit_id").ep.nunique()).fillna(0).where(loc)
    st = v[(v.start >= w.win_start - BUF) & (v.start < w.win_start + BUF)]
    d["vi_near_window_edge"] = d.unit_id.isin(st.unit_id).astype(float).where(loc)   # VI+ <= 30 days of window start
    ra = A[(A.date >= w.win_start) & (A.date < w.enum_start)]
    d["mmi_max_recall"] = d.unit_id.map(ra.groupby("unit_id").mmi_mean.max())
    d["n_vi_hist_1990_2004"] = d.unit_id.map(v[v.start < "2005-01-01"].groupby("unit_id").ep.nunique()) \
        .fillna(0).where(loc)
    # no row in 04b = below MMI II (or outside every grid), a known low value, not missing; only units without any
    # location are missing
    d["mmi_lt2_recall"] = d.mmi_max_recall.isna().astype(float).where(loc)
    rows.append(d)
    prev_enum = w.enum_start
W = pd.concat(rows, ignore_index=True)
assert not W.duplicated(["unit_id", "wave"]).any() and len(W) == len(T) * len(ENUM)
assert (W.months_since_vi.dropna() > 0).all()

E.to_parquet(CD / "episode.parquet", index=False)
UE.to_parquet(CD / "satuan_episode.parquet", index=False)
ENUM.to_csv(CD / "jadwal_pencacahan.csv", index=False)
W.to_parquet(CD / "satuan_gelombang_paparan.parquet", index=False)
for f in ("episode.parquet", "satuan_episode.parquet", "jadwal_pencacahan.csv", "satuan_gelombang_paparan.parquet"):
    assert (CD / f).exists()
    log.info(f"Output: {CD / f} ({(CD / f).stat().st_size / 1e6:.1f} MB)")

# ── QA ───────────────────────────────────────────────────────────────────────
big = E[E.start >= "2005-01-01"].sort_values("n_vi", ascending=False).head(20)
big = big[["ep", "start", "end", "n_events", "main_event", "mag", "source", "version", "n_vi", "n_vii", "n_felt",
           "mmi_max"]].assign(start=lambda d: d.start.dt.date, end=lambda d: d.end.dt.date)
wv = W.groupby("wave").agg(units_vi_since_prev=("n_vi_since_prev", lambda s: int((s > 0).sum())),
                           units_vi_recall=("n_vi_recall", lambda s: int((s > 0).sum())),
                           units_edge=("vi_near_window_edge", "sum"),
                           median_months_since_vi=("months_since_vi", lambda s: round(s.median(), 1))).reset_index()
ue_vi = UE[UE.cls >= 2]
q = [f"# QA 04d: episode VI+ dan waktu paparan ({date.today()})", "",
     f"- Gempa dengan >= 1 satuan VI+: {len(ev):,}. Episode: {len(E):,} (1990–2004: "
     f"{int((E.start < '2005-01-01').sum()):,}; 2005–2024: {int((E.start >= '2005-01-01').sum()):,}); "
     f"episode berisi lebih dari satu gempa: {int((E.n_events > 1).sum()):,}.",
     f"- Satuan×episode VI+: {len(ue_vi):,}; satuan yang pernah VI+ 2005–2024: "
     f"{ue_vi[ue_vi.start >= '2005-01-01'].unit_id.nunique():,}; 1990–2004: "
     f"{ue_vi[ue_vi.start < '2005-01-01'].unit_id.nunique():,}.",
     f"- Episode VI+ yang dialami satuan 2005–2024: "
     f"{ue_vi[ue_vi.start >= '2005-01-01'].groupby('unit_id').size().value_counts().sort_index().to_dict()}.", "",
     "## Jadwal pencacahan", "", md(ENUM.assign(enum_start=ENUM.enum_start.dt.date, win_start=ENUM.win_start.dt.date)),
     "", "## Per gelombang", "",
     "`units_vi_since_prev`: satuan dengan episode VI+ sejak awal pencacahan gelombang sebelumnya; `units_vi_recall`: "
     "di jendela ingatan 12 bulan; `units_edge`: episode VI+ dalam 30 hari dari awal jendela.", "", md(wv), "",
     "## 20 episode 2005–2024 terbesar (satuan VI+)", "", md(big.round(2)), ""]
QA.write_text("\n".join(q))
log.info(f"QA: {QA}")
