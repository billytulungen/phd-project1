#!/usr/bin/env python3
"""
10_build_event_assignment_native.py
-----------------------------------
Year-generic version of gis/10_build_event_assignment.py.

Assign each village to the EARLIEST earthquake that exposed it to MMI>=VI (its
first-exposure event) and map that event's date to the PODES onset wave: the
first wave enumerated after the event. This is the event-level backbone for the
stacked event-by-event design and for the event-audit table.

Usage:
    python3 "1. dofiles/12_reanchor_native/10_build_event_assignment_native.py" 2008
    (valid anchor: 2003, 2005, 2008, 2011)

Enumeration dates are August for the 2002 wave and May for every other, so
cutoffs are built from the wave calendar rather than assumed to be May.

Wave indexing starts at 2 in every version, matching 12d and 00b: the 2005-era
battery reads `onset_wave >= 3` to mean "not always-treated at the panel start",
and that literal only keeps its meaning if the first panel wave is index 2
everywhere. Villages first hit before the anchor wave's enumeration get
onset_wave = 2 (always-treated, excluded from staggered stacks); villages hit
after the last wave get 99.

Input:  3. temp/mmi_event_native_b<ANCHOR>.csv
Output: 3. temp/event_assignment_v<ANCHOR>.csv
        3. temp/event_summary_v<ANCHOR>.csv
"""
import os
import logging
import sys
from pathlib import Path

import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s",
                    datefmt="%H:%M:%S")
log = logging.getLogger(__name__)

VALID = {"2003", "2005", "2008", "2011"}
ANCHOR = sys.argv[1] if len(sys.argv) > 1 else ""
if ANCHOR not in VALID:
    raise SystemExit(f"Usage: 10_build_event_assignment_native.py <{'|'.join(sorted(VALID))}>")

ROOT = Path(os.environ.get("PROJECT_ROOT", "/Users/billytulungen/PhD Project/2. paper 1"))
KEY = f"id_parent_{ANCHOR}"

ALL_WAVES = [2003, 2005, 2008, 2011, 2014, 2018, 2021, 2024]
FIRST_WAVE = int(ANCHOR)
WAVES = [w for w in ALL_WAVES if w >= FIRST_WAVE]
ENUM_DATE = {w: ((2002, 8) if w == 2003 else (w, 5)) for w in ALL_WAVES}

CUTS = [(pd.Timestamp(year=ENUM_DATE[w][0], month=ENUM_DATE[w][1], day=1), i)
        for i, w in enumerate(WAVES, start=2)]
LAST_INDEX = CUTS[-1][1]
log.info(f"anchor={ANCHOR}  waves={WAVES}  wave index {CUTS[0][1]}..{LAST_INDEX}")


def onset_wave(dt: pd.Timestamp) -> int:
    """First panel wave whose enumeration is on/after the event date."""
    for cut, w in CUTS:
        if dt <= cut:
            return w
    return 99  # after the last wave -> never observed post-treatment


src = ROOT / "3. temp" / f"mmi_event_native_b{ANCHOR}.csv"
assert src.exists(), f"missing native event file: {src}"
ev = pd.read_csv(src, dtype={KEY: str})
ev["event_date"] = pd.to_datetime(ev["event_date"], errors="coerce")
ev = ev.dropna(subset=["event_date", "mmi_mean_event"])
log.info(f"[load] event-village rows={len(ev):,}")

strong = ev[ev["mmi_mean_event"] >= 6].copy()
log.info(f"[strong] MMI>=VI rows={len(strong):,}  events={strong.event_id.nunique():,}  "
         f"villages={strong[KEY].nunique():,}")

strong = strong.sort_values([KEY, "event_date"])
first = strong.groupby(KEY, as_index=False).first()
first = first.rename(columns={"event_id": "first_event_id",
                              "event_date": "first_event_date",
                              "mmi_mean_event": "first_mmi"})
first["onset_wave"] = first["first_event_date"].apply(onset_wave)
out_cols = [KEY, "first_event_id", "first_event_date", "first_mmi", "onset_wave"]
first[out_cols].to_csv(ROOT / "3. temp" / f"event_assignment_v{ANCHOR}.csv", index=False)
log.info(f"[assign] villages assigned={len(first):,}")
log.info("[assign] onset-wave distribution:\n"
         + first["onset_wave"].value_counts().sort_index().to_string())

esum = (first.groupby("first_event_id")
        .agg(event_date=("first_event_date", "first"),
             max_mmi=("first_mmi", "max"),
             n_first_treated=(KEY, "nunique"),
             onset_wave=("onset_wave", "first"))
        .reset_index().rename(columns={"first_event_id": "event_id"}))
esum = esum.sort_values("n_first_treated", ascending=False)
esum.to_csv(ROOT / "3. temp" / f"event_summary_v{ANCHOR}.csv", index=False)

usable_mask = esum.onset_wave.between(3, LAST_INDEX)
log.info(f"[summary] events assigning >=1 first-treated village={len(esum):,}  "
         f">=20={int((esum.n_first_treated >= 20).sum())}  "
         f">=50={int((esum.n_first_treated >= 50).sum())}")
log.info(f"[summary] top staggered events (onset_wave 3..{LAST_INDEX}, usable in stacks):")
for _, r in esum[usable_mask].head(15).iterrows():
    log.info(f"    {str(r.event_date)[:10]}  onset_w={int(r.onset_wave)}  "
             f"first_treated={int(r.n_first_treated):5d}  maxMMI={r.max_mmi:.1f}  {r.event_id}")
log.info(f"[summary] usable staggered events (onset 3..{LAST_INDEX}, >=20 villages): "
         f"{int((usable_mask & (esum.n_first_treated >= 20)).sum())}")
