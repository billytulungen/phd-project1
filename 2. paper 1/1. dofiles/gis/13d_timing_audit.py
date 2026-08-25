#!/usr/bin/env python3
"""
13d_timing_audit.py
-------------------
Referee Priority 1: treatment-outcome timing alignment. The staggered onset wave is
"first PODES wave enumerated after the earthquake." PODES conflict at wave t covers
the 12 months before May[t] enumeration: window = (May[t-1], May[t]]. An earthquake
that falls INSIDE that window makes the wave-t outcome PARTIAL-exposure (mixes pre-
and post-earthquake months); only earthquakes that occur BEFORE the window opens
(event_date <= May[t-1]) give a clean, fully-post t=0 outcome.

This audit classifies each earthquake's onset wave as clean-post vs partial and
counts first-treated villages in each, and builds the referee's requested table.

Input:  3. temp/event_summary_nb2005.csv (event_id, event_date, onset_wave, n_first_treated)
        3. temp/stacked_event_xwalk.csv (the 26 usable stacked events)
        00. rawdata/Earthquake/usgs_earthquakes_indonesia.csv (place names)
Output: 3. temp/timing_audit.csv, console table
"""
import os
import logging
from pathlib import Path
import numpy as np
import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S")
log = logging.getLogger(__name__)
ROOT = Path(os.environ.get("PROJECT_ROOT", "/Users/billytulungen/PhD Project/2. paper 1"))

# PODES wave -> enumeration year (May). Wave 2 = 2005, ..., wave 8 = 2024.
WAVE_YEAR = {2: 2005, 3: 2008, 4: 2011, 5: 2014, 6: 2018, 7: 2021, 8: 2024}

es = pd.read_csv(ROOT / "3. temp" / "event_summary_nb2005.csv")
es["event_date"] = pd.to_datetime(es["event_date"], errors="coerce")
es = es.dropna(subset=["event_date", "onset_wave"])
es["onset_wave"] = es["onset_wave"].astype(int)
es = es[es["onset_wave"].between(2, 8)]
log.info(f"events with onset 2-8: {len(es)}")

def may(y):
    return pd.Timestamp(f"{y}-05-01")

def classify(row):
    Y = WAVE_YEAR[row["onset_wave"]]
    win_start = may(Y - 1)          # outcome window opens 12 months before enumeration
    enum = may(Y)                   # enumeration date
    if row["event_date"] <= win_start:
        cls = "clean_post"          # whole outcome window post-dates the quake
    elif row["event_date"] <= enum:
        cls = "partial"             # quake falls inside the 12-month outcome window
    else:
        cls = "ERROR_future"        # should not happen (onset = first wave after)
    months_to_winstart = (win_start - row["event_date"]).days / 30.44
    months_to_enum = (enum - row["event_date"]).days / 30.44
    return pd.Series({"onset_year": Y, "class": cls,
                      "months_quake_to_windowstart": round(months_to_winstart, 1),
                      "months_quake_to_enum": round(months_to_enum, 1)})

es = pd.concat([es, es.apply(classify, axis=1)], axis=1)

# usable stacked events
try:
    xw = pd.read_csv(ROOT / "3. temp" / "stacked_event_xwalk.csv", dtype={"ev_id": str})
    usable = set(xw["ev_id"])
    es["in_stack"] = es["event_id"].astype(str).isin(usable)
except Exception:
    es["in_stack"] = np.nan

# ---- overall classification ----
log.info("\n==== ALL events with >=20 first-treated (staggered universe) ====")
big = es[es["n_first_treated"] >= 20].copy()
tot = big["n_first_treated"].sum()
for c in ["clean_post", "partial"]:
    sub = big[big["class"] == c]
    log.info(f"  {c:11s}: {len(sub):2d} events, {int(sub['n_first_treated'].sum()):>6,} first-treated villages "
             f"({100*sub['n_first_treated'].sum()/tot:4.1f}%)")

log.info("\n==== the 26 stacked events ====")
stk = es[es["in_stack"] == True].copy()
if len(stk):
    tots = stk["n_first_treated"].sum()
    for c in ["clean_post", "partial"]:
        sub = stk[stk["class"] == c]
        log.info(f"  {c:11s}: {len(sub):2d} events, {int(sub['n_first_treated'].sum()):>6,} villages "
                 f"({100*sub['n_first_treated'].sum()/tots:4.1f}%)")

# ---- table for the largest events ----
log.info("\n==== Largest events: date, onset wave, months quake->outcome-window-start, class ====")
show = big.sort_values("n_first_treated", ascending=False).head(15)
for _, r in show.iterrows():
    log.info(f"  {str(r.event_id)[:20]:20s} {r.event_date.date()}  onsetPODES={r.onset_year}  "
             f"n={int(r.n_first_treated):>5}  mo_to_winstart={r.months_quake_to_windowstart:>6}  {r['class']}")

es.to_csv(ROOT / "3. temp" / "timing_audit.csv", index=False)
# partial-exposure event ids, for the clean-post estimation (28_timing_clean)
es.loc[es["class"] == "partial", ["event_id"]].to_csv(ROOT / "3. temp" / "partial_events.csv", index=False)
log.info(f"\nsaved timing_audit.csv ({len(es)} events) and partial_events.csv "
         f"({int((es['class']=='partial').sum())} partial events)")
