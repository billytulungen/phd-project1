#!/usr/bin/env python3
"""
06_build_exposure_windowed_native.py
------------------------------------
Year-generic survey-window-aligned MMI exposure at native anchor boundaries.

Usage:
    python3 "1. dofiles/12_reanchor_native/06_build_exposure_windowed_native.py" 2008
    (valid anchor: 2003, 2005, 2008, 2011)

PODES conflict at wave t covers the 12 months before enumeration, so exposure is
cut on enumeration dates rather than wave labels:

  w0(t) = (E[t-1], E[t]]   contemporaneous
  w1(t) = (E[t-2], E[t-1]] primary lag, fully pre-outcome
  w2(t) = (E[t-3], E[t-2]]
  w3(t) = (E[t-4], E[t-3]]

where E[y] is the wave's own enumeration date. That is 1 May for every wave
except PODES 2003, which was fielded in August 2002. Deriving the windows from
wave labels would shift the 2002 wave by nine months and let events that
occurred after enumeration count as exposure.

Per village-parent x wave x window: max mmi_mean_event over events in the
window, plus dummies at MMI >= V / VI / VII on that max.

Input:  3. temp/mmi_event_native_b<ANCHOR>.csv
Output: 3. temp/exposure_windowed_p<ANCHOR>.csv
"""
import os
import logging
import sys
from pathlib import Path

import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s",
                    datefmt="%H:%M:%S")
log = logging.getLogger(__name__)

VALID_ANCHORS = {"2003", "2005", "2008", "2011"}
ANCHOR = sys.argv[1] if len(sys.argv) > 1 else ""
if ANCHOR not in VALID_ANCHORS:
    raise SystemExit(f"Usage: 06_build_exposure_windowed_native.py <{'|'.join(sorted(VALID_ANCHORS))}>")

PROJECT_ROOT = Path(os.environ.get("PROJECT_ROOT", "/Users/billytulungen/PhD Project/2. paper 1"))
KEY = f"id_parent_{ANCHOR}"
LAGS = [0, 1, 2, 3]

ALL_WAVES = [2003, 2005, 2008, 2011, 2014, 2018, 2021, 2024]
FIRST_WAVE = int(ANCHOR)
WAVES = [w for w in ALL_WAVES if w >= FIRST_WAVE]

# Enumeration DATE per wave LABEL. The wave labelled 2003 was fielded in August
# 2002, so neither its month nor its year can be read off the label. Upstream
# files disagree about this label (the pre-aggregate says 2003, the harmonized
# panel says 2002), which is exactly why the date is tabulated, not derived.
ENUM_DATE = {w: ((2002, 8) if w == 2003 else (w, 5)) for w in ALL_WAVES}

log.info(f"anchor={ANCHOR}  key={KEY}  waves={WAVES}")

src = PROJECT_ROOT / "3. temp" / f"mmi_event_native_b{ANCHOR}.csv"
assert src.exists(), f"missing native event file: {src} (run the GIS event dump first)"
ev = pd.read_csv(src, usecols=[KEY, "mmi_mean_event", "event_date"], dtype={KEY: str})
ev[KEY] = ev[KEY].str.zfill(10)
ev["event_date"] = pd.to_datetime(ev["event_date"], errors="coerce")
ev = ev.dropna(subset=["event_date", "mmi_mean_event"])
log.info(f"native events loaded: {len(ev):,}  villages={ev[KEY].nunique():,}")

wave_frames = []
for t in WAVES:
    ey, m = ENUM_DATE[t]
    lag_series = []
    for k in LAGS:
        lo = pd.Timestamp(year=ey - k - 1, month=m, day=1)
        hi = pd.Timestamp(year=ey - k, month=m, day=1)
        sub = ev[(ev.event_date > lo) & (ev.event_date <= hi)]
        lag_series.append(sub.groupby(KEY)["mmi_mean_event"].max().rename(f"mmi_w{k}"))
    w = pd.concat(lag_series, axis=1).reset_index()
    w["year_podes"] = t
    wave_frames.append(w)
    log.info(f"wave {t} (enumerated {m:02d}/{ey}) done  villages={len(w):,}")

out = pd.concat(wave_frames, ignore_index=True)
for k in LAGS:
    c = f"mmi_w{k}"
    out[c] = out[c].fillna(0)
    out[f"D6_w{k}"] = (out[c] >= 6).astype(int)
out["D5_w1"] = (out["mmi_w1"] >= 5).astype(int)
out["D7_w1"] = (out["mmi_w1"] >= 7).astype(int)

# lowercase to match the do-file expectations (mmi_w1, d6_w1, ...)
out = out.rename(columns={f"D6_w{k}": f"d6_w{k}" for k in LAGS})
out = out.rename(columns={"D5_w1": "d5_w1", "D7_w1": "d7_w1"})

assert len(out) > 0, "empty exposure output"
dest = PROJECT_ROOT / "3. temp" / f"exposure_windowed_p{ANCHOR}.csv"
out.to_csv(dest, index=False)
log.info(f"saved {dest} rows={len(out):,}")
log.info("\n" + out.groupby("year_podes")[["d6_w0", "d6_w1", "d6_w2", "d6_w3"]]
         .sum().to_string())
