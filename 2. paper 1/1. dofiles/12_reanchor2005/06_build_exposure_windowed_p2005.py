#!/usr/bin/env python3
"""
06_build_exposure_windowed_p2005.py
-----------------------------------
Survey-window-aligned MMI exposure at NATIVE 2005 boundaries (id_parent_2005),
mirroring gis/06_build_exposure_windowed.py (which builds it at id_parent_2003).
PODES conflict at wave t covers the 12 months before May enumeration.

  w0(t) = (May[t-1], May[t]]   contemporaneous
  w1(t) = (May[t-2], May[t-1]] primary lag — fully pre-outcome
  w2(t) = (May[t-3], May[t-2]]
  w3(t) = (May[t-4], May[t-3]]

Per village-parent x wave x window: max mmi_mean_event over events in the window;
dummies >=V/VI/VII on that max.

Input:  3. temp/mmi_event_native_b2005.csv  (id_parent_2005, event_id, event_date, mmi_mean_event)
Output: 3. temp/exposure_windowed_p2005.csv
"""
import os
import logging
from pathlib import Path

import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s",
                    datefmt="%H:%M:%S")
log = logging.getLogger(__name__)

PROJECT_ROOT = Path(os.environ.get("PROJECT_ROOT", "/Users/billytulungen/PhD Project/2. paper 1"))
WAVES = [2005, 2008, 2011, 2014, 2018, 2021, 2024]
LAGS = [0, 1, 2, 3]
KEY = "id_parent_2005"

src = PROJECT_ROOT / "3. temp" / "mmi_event_native_b2005.csv"
assert src.exists(), f"missing native event file: {src} (run GIS event dump first)"
ev = pd.read_csv(src, usecols=[KEY, "mmi_mean_event", "event_date"],
                 dtype={KEY: str})
# zero-pad key to 10 digits (match panel)
ev[KEY] = ev[KEY].str.zfill(10)
ev["event_date"] = pd.to_datetime(ev["event_date"], errors="coerce")
ev = ev.dropna(subset=["event_date", "mmi_mean_event"])
log.info(f"native events loaded: {len(ev):,}  villages={ev[KEY].nunique():,}")

wave_frames = []
for t in WAVES:
    lag_series = []
    for k in LAGS:
        lo = pd.Timestamp(f"{t - k - 1}-05-01")
        hi = pd.Timestamp(f"{t - k}-05-01")
        sub = ev[(ev.event_date > lo) & (ev.event_date <= hi)]
        lag_series.append(sub.groupby(KEY)["mmi_mean_event"].max().rename(f"mmi_w{k}"))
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

# lowercase to match the nb2005 do-file expectations (mmi_w1, d6_w1, ...)
out = out.rename(columns={f"D6_w{k}": f"d6_w{k}" for k in LAGS})
out = out.rename(columns={"D5_w1": "d5_w1", "D7_w1": "d7_w1"})

assert len(out) > 0, "empty exposure output"
dest = PROJECT_ROOT / "3. temp" / "exposure_windowed_p2005.csv"
out.to_csv(dest, index=False)
log.info(f"saved {dest} rows={len(out):,}")
log.info("\n" + out.groupby("year_podes")[["d6_w0", "d6_w1", "d6_w2", "d6_w3"]]
         .sum().to_string())
