#!/usr/bin/env python3
"""
********************************************************************************
WARNING -- RETIRED b2003 PATH. DO NOT RUN AGAINST THE LIVE PIPELINE.
(flagged 2026-08-15)

This script writes 3. temp/exposure_windowed_nb2005.csv, but it builds that file
import os
from 4. cleandata/mmi_event_raw.csv -- the b2003-vintage event file (66,734
villages, May vintage). The file currently on disk under that name holds 71,755
native-2005 villages and therefore did NOT come from here: it is written by
M1_dropin_2005_inputs.do (master B0.0), which renames the key on
3. temp/exposure_windowed_p2005.csv.

Running this script would OVERWRITE the current native-2005 file with a smaller
b2003-vintage one, silently degrading every downstream exposure variable.

The LIVE producer is:
    12_reanchor2005/06_build_exposure_windowed_p2005.py   (master A.9b)
        -> 3. temp/exposure_windowed_p2005.csv
which reads 3. temp/mmi_event_native_b2005.csv (post decade-folder fix) and is
what 12b_merge_mmi_p2005.do now consumes.

Kept for the b2003 reproduction record only.
********************************************************************************

06_build_exposure_windowed.py
-----------------------------
Survey-window-aligned MMI exposure for the main TWFE (nb2005). PODES conflict
at wave t covers the 12 months before May enumeration: (May[t-1yr], May[t]].
Exposure windows are May-aligned 12-month blocks counted back from enumeration:

  w0(t) = (May[t-1], May[t]]   contemporaneous (overlaps conflict window)
  w1(t) = (May[t-2], May[t-1]] primary lag  — fully pre-outcome
  w2(t) = (May[t-3], May[t-2]]
  w3(t) = (May[t-4], May[t-3]]

Per village-parent x wave x window: max of mmi_mean_event over events in the
window; dummies >=V/VI/VII on that max.

Input:  4. cleandata/mmi_event_raw.csv (event-level ShakeMap, id_parent_2003)
Output: 3. temp/exposure_windowed_nb2005.csv
"""
import logging
from pathlib import Path

import numpy as np
import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s",
                    datefmt="%H:%M:%S")
log = logging.getLogger(__name__)

PROJECT_ROOT = Path(os.environ.get("PROJECT_ROOT", "/Users/billytulungen/PhD Project/2. paper 1"))
WAVES = [2005, 2008, 2011, 2014, 2018, 2021, 2024]
LAGS = [0, 1, 2, 3]

ev = pd.read_csv(PROJECT_ROOT / "4. cleandata" / "mmi_event_raw.csv",
                 usecols=["id_parent_2003", "mmi_mean_event", "event_date"],
                 dtype={"id_parent_2003": str})
ev["event_date"] = pd.to_datetime(ev["event_date"], errors="coerce")
ev = ev.dropna(subset=["event_date", "mmi_mean_event"])
log.info(f"events loaded: {len(ev):,}")

wave_frames = []
for t in WAVES:
    lag_series = []
    for k in LAGS:
        lo = pd.Timestamp(f"{t - k - 1}-05-01")
        hi = pd.Timestamp(f"{t - k}-05-01")
        sub = ev[(ev.event_date > lo) & (ev.event_date <= hi)]
        lag_series.append(sub.groupby("id_parent_2003")["mmi_mean_event"]
                          .max().rename(f"mmi_w{k}"))
    w = pd.concat(lag_series, axis=1).reset_index()
    w["year_podes"] = t
    wave_frames.append(w)
    log.info(f"wave {t} done  villages={len(w):,}")

out = pd.concat(wave_frames, ignore_index=True)
for k in LAGS:
    c = f"mmi_w{k}"
    out[c] = out[c].fillna(0)
    out[f"D6_w{k}"] = (out[c] >= 6).astype(int)
out["D5_w1"] = (out["mmi_w1"] >= 5).astype(int)
out["D7_w1"] = (out["mmi_w1"] >= 7).astype(int)

assert len(out) > 0, "empty exposure output"
dest = PROJECT_ROOT / "3. temp" / "exposure_windowed_nb2005.csv"
out.to_csv(dest, index=False)
log.info(f"saved {dest} rows={len(out):,}")
log.info("\n" + out.groupby("year_podes")[["D6_w0", "D6_w1", "D6_w2", "D6_w3"]]
         .sum().to_string())
