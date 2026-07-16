#!/usr/bin/env python3
"""
08_build_firstexp_loeo_lowint.py
--------------------------------
Builds two auxiliary first-exposure files for Q1 robustness:

(1) LEAVE-ONE-EVENT-OUT (LOEO): tags each ever-treated (MMI>=VI) village with
    the major-event group that caused its FIRST exposure, so Stata can drop
    villages identified by one major earthquake at a time.
(2) LOW-INTENSITY PLACEBO: pseudo first-exposure cohorts from events with
    mmi_mean_event in [3,5), restricted to villages that NEVER experience
    any event >= 5 (clean placebo group).

Input:  4. cleandata/mmi_event_raw.csv (id_parent_2003, mmi_mean_event, event_date)
Output: 3. temp/firstexp_loeo_nb2005.csv   (id_parent_2003, g_wave6, event_group)
        3. temp/firstexp_lowint_nb2005.csv (id_parent_2003, g_wave_low)

Notes:
  - Same windowing rule as 08_build_thresholds.py: cohort = first PODES wave
    whose May-1 enumeration is on/after the first qualifying event date.
  - Major-event windows are date-based (village can be hit by several events;
    attribution = the event window containing its FIRST >=VI event date).
"""
import os
import sys
import logging

import numpy as np
import pandas as pd

logging.basicConfig(level=logging.INFO,
                    format="%(asctime)s  %(levelname)-8s  %(message)s",
                    datefmt="%H:%M:%S")
log = logging.getLogger(__name__)

BASE = os.environ.get("PROJECT_ROOT", "/Users/billytulungen/PhD Project/2. paper 1")

# Native 2005-boundary event file (drop-in): key id_parent_2005 holds the
# native-2005 codes carried under the legacy name id_parent_2003 downstream.
ev = pd.read_csv(f"{BASE}/3. temp/mmi_event_native_b2005.csv",
                 usecols=["id_parent_2005", "mmi_mean_event", "event_date"],
                 dtype={"id_parent_2005": str})
ev = ev.rename(columns={"id_parent_2005": "id_parent_2003"})
ev["event_date"] = pd.to_datetime(ev["event_date"], errors="coerce")
ev = ev.dropna(subset=["event_date", "mmi_mean_event"])
assert len(ev) > 0, "native event file empty"
log.info(f"[load] events={len(ev):,}")

ENUM = {2005: 2, 2008: 3, 2011: 4, 2014: 5, 2018: 6, 2021: 7, 2024: 8}
CUT = [(pd.Timestamp(f"{y}-05-01"), g) for y, g in ENUM.items()]

def first_expo_gwave(dates: pd.Series) -> np.ndarray:
    """First survey wave whose May-1 enumeration is on/after the event date."""
    out = np.full(len(dates), np.nan)
    for i, d in enumerate(dates):
        for ts, g in CUT:
            if d <= ts:
                out[i] = g
                break
    return out

# ── (1) LOEO: first >=VI event date + major-event attribution ────────────────
EVENT_WINDOWS = [
    ("yogya2006",   "2006-05-20", "2006-06-10"),
    ("padang2009",  "2009-09-25", "2009-10-15"),
    ("lombok2018",  "2018-07-25", "2018-08-31"),
    ("palu2018",    "2018-09-25", "2018-10-15"),
    ("cianjur2022", "2022-11-15", "2022-12-05"),
]

sub6 = ev[ev["mmi_mean_event"] >= 6]
fe6 = sub6.groupby("id_parent_2003")["event_date"].min().rename("first_ev_date")
loeo = fe6.reset_index()
loeo["g_wave6"] = first_expo_gwave(loeo["first_ev_date"])

loeo["event_group"] = "other"
for name, lo, hi in EVENT_WINDOWS:
    m = (loeo["first_ev_date"] >= pd.Timestamp(lo)) & \
        (loeo["first_ev_date"] <= pd.Timestamp(hi))
    loeo.loc[m, "event_group"] = name
    log.info(f"[loeo] {name:<12} first-exposure villages = {m.sum():,}")

log.info(f"[loeo] 'other' first-exposure villages = {(loeo['event_group']=='other').sum():,}")
out1 = f"{BASE}/3. temp/firstexp_loeo_nb2005.csv"
loeo[["id_parent_2003", "g_wave6", "event_group"]].to_csv(out1, index=False)
log.info(f"[save] {out1}  rows={len(loeo):,}")

# ── (2) LOW-INTENSITY PLACEBO: [3,5) events, never >=5 villages only ─────────
ever5 = set(ev.loc[ev["mmi_mean_event"] >= 5, "id_parent_2003"])
low = ev[(ev["mmi_mean_event"] >= 3) & (ev["mmi_mean_event"] < 5)]
low = low[~low["id_parent_2003"].isin(ever5)]
fel = low.groupby("id_parent_2003")["event_date"].min()
lowint = pd.DataFrame({"id_parent_2003": fel.index,
                       "g_wave_low": first_expo_gwave(fel.values)})
lowint = lowint.dropna(subset=["g_wave_low"])
assert len(lowint) > 0, "no low-intensity placebo villages found"
log.info(f"[lowint] pseudo-treated villages (3<=MMI<5, never >=5) = {len(lowint):,}")
log.info(f"[lowint] pseudo-cohort distribution:\n{lowint['g_wave_low'].value_counts().sort_index()}")
out2 = f"{BASE}/3. temp/firstexp_lowint_nb2005.csv"
lowint.to_csv(out2, index=False)
log.info(f"[save] {out2}  rows={len(lowint):,}")

# sanity vs existing VI build
try:
    import pyreadstat
    old, _ = pyreadstat.read_dta(f"{BASE}/3. temp/firstexp_windowed_nb2005.dta")
    m = loeo.merge(old[["id_parent_2003", "g_wave"]], on="id_parent_2003", how="inner")
    agree = (m["g_wave6"] == m["g_wave"]).mean()
    log.info(f"[sanity] g_wave6 vs existing VI build: {agree*100:.2f}% agree (n={len(m):,})")
except Exception as e:
    log.warning(f"[sanity] skipped ({e})")
