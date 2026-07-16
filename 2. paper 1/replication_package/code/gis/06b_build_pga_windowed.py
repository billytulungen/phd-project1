#!/usr/bin/env python3
"""
06b_build_pga_windowed.py
-------------------------
PGA analogue of 06_build_exposure_windowed.py, for the PGA-derived-MMI
measurement robustness. Uses the SAME May-aligned survey windows as the MMI
exposure so the PGA robustness is timing-consistent with the main treatment
(avoiding the calendar-year timing artifact documented in the paper).

Per village-parent x wave x window: max of pga_mmi_event (Wald 1999 MMI derived
import os
from event PGA, %g) over events in the window; dummy >=VI on that max.

Input:  4. cleandata/pga_event_raw.csv  (event-level, from 04a_pga_spatial_join.py)
Output: 3. temp/exposure_windowed_pga_nb2005.csv
"""
import logging
from pathlib import Path
import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s",
                    datefmt="%H:%M:%S")
log = logging.getLogger(__name__)

PROJECT_ROOT = Path(os.environ.get("PROJECT_ROOT", "/Users/billytulungen/PhD Project/2. paper 1"))
WAVES = [2005, 2008, 2011, 2014, 2018, 2021, 2024]
LAGS = [0, 1, 2, 3]

ev = pd.read_csv(PROJECT_ROOT / "4. cleandata" / "pga_event_raw.csv",
                 usecols=["id_parent_2003", "pga_mmi_event", "event_date"],
                 dtype={"id_parent_2003": str})
ev["id_parent_2003"] = ev["id_parent_2003"].str.zfill(10)
ev["event_date"] = pd.to_datetime(ev["event_date"], errors="coerce")
ev = ev.dropna(subset=["event_date", "pga_mmi_event"])
log.info(f"events loaded: {len(ev):,}")

wave_frames = []
for t in WAVES:
    lag_series = []
    for k in LAGS:
        lo = pd.Timestamp(f"{t - k - 1}-05-01")
        hi = pd.Timestamp(f"{t - k}-05-01")
        sub = ev[(ev.event_date > lo) & (ev.event_date <= hi)]
        lag_series.append(sub.groupby("id_parent_2003")["pga_mmi_event"]
                          .max().rename(f"pga_mmi_w{k}"))
    w = pd.concat(lag_series, axis=1).reset_index()
    w["year_podes"] = t
    wave_frames.append(w)
    log.info(f"wave {t} done  villages={len(w):,}")

out = pd.concat(wave_frames, ignore_index=True)
for k in LAGS:
    c = f"pga_mmi_w{k}"
    # events below the Wald floor give large-negative MMI; treat missing as no exposure
    out[c] = out[c].fillna(-99)
    out[f"Dpga6_w{k}"] = (out[c] >= 6).astype(int)

dest = PROJECT_ROOT / "3. temp" / "exposure_windowed_pga_nb2005.csv"
out.to_csv(dest, index=False)
log.info(f"saved {dest} rows={len(out):,}")
log.info("\n" + out.groupby("year_podes")[["Dpga6_w0", "Dpga6_w1", "Dpga6_w2", "Dpga6_w3"]]
         .sum().to_string())
