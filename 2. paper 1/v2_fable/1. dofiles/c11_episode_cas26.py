# Salinan 1. dofiles/indonesia/04_paparan/04d_episode_waktu.py; diubah: masukan MMI/titik satuan CAS26, keluaran, penyelarasan nomor episode; blok jadwal, satuan x gelombang, dan QA dibuang
"""
c11_episode_cas26.py  (v2_fable, exploratory CAS26 robustness; log_deviasi_v2.md 13 Nov 04:36)
--------------------
COPY of the episode part of 04d (same constants and algorithm) run on CAS26 unit MMI. After the episodes are
formed, episode numbers are aligned to the CW2 numbers of 4. cleandata/episode.parquet: an episode whose member
events equal a CW2 episode takes that number; otherwise the CW2 episode with the same main event; otherwise a new
number from 1001. Differences are logged. The unit x wave timing table and the schedule of 04d are not rebuilt
(c11_sampel does not read them; the schedule check still reads the G1 jadwal_pencacahan.csv).
Output: v2_fable/4. cleandata/c11_episode_CAS26.parquet, c11_satuan_episode_CAS26.parquet

Original 04d docstring follows.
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
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
CD = PROJECT_ROOT / "4. cleandata"
CDV = PROJECT_ROOT / "v2_fable" / "4. cleandata"
logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(PROJECT_ROOT / "v2_fable" / "2. log" / "c11_episode_cas26.log", mode="w"),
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


A = pd.read_parquet(CDV / "c11_mmi_satuan_gempa_CAS26.parquet", columns=["event_id", "unit_id", "mmi_mean"])
S = pd.read_parquet(CD / "mmi_gempa_ringkas.parquet")
S["t"] = pd.to_datetime(S.time_utc, format="ISO8601").dt.tz_localize(None)
S["date"] = S.t.dt.normalize()
T = pd.read_parquet(CDV / "c11_units_titik_CAS26.parquet", columns=["unit_id", "lon", "lat", "geo_src"])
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

# ── align episode numbers to the CW2 numbering ───────────────────────────────
E0 = pd.read_parquet(CD / "episode.parquet")
by_set = {frozenset(x.split(";")): e for e, x in zip(E0.ep, E0.events)}
by_main = dict(zip(E0.main_event, E0.ep))
new, nxt, kind, used = {}, 1001, {}, set()
for r in E.itertuples():
    fs = frozenset(r.events.split(";"))
    if fs in by_set:
        new[r.ep], kind[r.ep] = by_set[fs], "same_events"
    elif r.main_event in by_main and by_main[r.main_event] not in used:
        new[r.ep], kind[r.ep] = by_main[r.main_event], "same_main_event"
    else:
        new[r.ep], kind[r.ep] = nxt, "new"
        nxt += 1
    used.add(new[r.ep])
assert len(set(new.values())) == len(new)
E["selaras"] = E.ep.map(kind)
E["ep"] = E.ep.map(new)
UE["ep"] = UE.ep.map(new)
log.info(f"alignment to CW2 episodes: {E.selaras.value_counts().to_dict()}; CW2 episodes without a CAS26 counterpart: "
         f"{sorted(set(E0.ep) - set(E.ep))}")
d = E[E.selaras != "same_events"][["ep", "start", "end", "n_events", "events", "main_event", "n_vi", "n_vii", "selaras"]]
if len(d):
    log.info("episodes not identical in member events:\n" + d.to_string(index=False))
    log.info("their CW2 counterparts:\n" + E0[E0.ep.isin(d.ep) | E0.ep.isin(set(E0.ep) - set(E.ep))][
        ["ep", "start", "end", "n_events", "events", "main_event", "n_vi", "n_vii"]].to_string(index=False))
cmp = E.merge(E0[["ep", "n_vi", "n_vii", "n_felt", "mmi_max"]], on="ep", suffixes=("", "_cw2"))
log.info("episodes 2005-2024 with >= 50 VI+ units, CAS26 vs CW2:\n" + cmp[(cmp.start >= "2005-01-01") & (cmp.n_vi_cw2 >= 50)][
    ["ep", "start", "n_events", "n_vi", "n_vi_cw2", "n_vii", "n_vii_cw2", "mmi_max", "mmi_max_cw2"]].round(3).to_string(index=False))
E = E.sort_values("ep").reset_index(drop=True)
E.drop(columns=["selaras"]).to_parquet(CDV / "c11_episode_CAS26.parquet", index=False)
UE.to_parquet(CDV / "c11_satuan_episode_CAS26.parquet", index=False)
for f in ("c11_episode_CAS26.parquet", "c11_satuan_episode_CAS26.parquet"):
    assert (CDV / f).exists()
    log.info(f"Output: {CDV / f} ({(CDV / f).stat().st_size / 1e6:.1f} MB)")
