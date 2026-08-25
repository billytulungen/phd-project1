#!/usr/bin/env python3
"""
10_build_event_assignment.py
----------------------------
Assign each village to the EARLIEST earthquake event that exposed it to MMI>=VI
(its "first-exposure event"), and map that event's date to the PODES onset wave
(first wave enumerated after the event, May-1 cutoffs). This is the event-level
backbone for the stacked event-by-event design and for the event-audit table.

Onset-wave map (PODES enumerated ~May): 2005->2, 2008->3, 2011->4, 2014->5,
2018->6, 2021->7, 2024->8. Events before 2005-05-01 -> onset_wave=2 (villages
always-treated at the panel start; excluded from staggered stacks).

Input:  3. temp/mmi_event_native_b2005.csv (id_parent_2005, event_id, event_date, mmi_mean_event)
Output: 3. temp/event_assignment_nb2005.csv  (id_parent_2005, first_event_id, first_event_date, first_mmi, onset_wave)
        3. temp/event_summary_nb2005.csv      (event_id, event_date, max_mmi, n_first_treated, onset_wave)
"""
import os
import logging
from pathlib import Path
import numpy as np
import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S")
log = logging.getLogger(__name__)

ROOT = Path(os.environ.get("PROJECT_ROOT", "/Users/billytulungen/PhD Project/2. paper 1"))
CUTS = [("2005-05-01", 2), ("2008-05-01", 3), ("2011-05-01", 4), ("2014-05-01", 5),
        ("2018-05-01", 6), ("2021-05-01", 7), ("2024-05-01", 8)]
CUTS = [(pd.Timestamp(d), w) for d, w in CUTS]

def onset_wave(dt: pd.Timestamp) -> int:
    """First PODES wave whose May-1 enumeration is on/after the event date."""
    for cut, w in CUTS:
        if dt <= cut:
            return w
    return 99  # after the last wave -> never observed post

ev = pd.read_csv(ROOT / "3. temp" / "mmi_event_native_b2005.csv", dtype={"id_parent_2005": str})
ev["event_date"] = pd.to_datetime(ev["event_date"], errors="coerce")
ev = ev.dropna(subset=["event_date", "mmi_mean_event"])
log.info(f"[load] event-village rows={len(ev):,}")

strong = ev[ev["mmi_mean_event"] >= 6].copy()
log.info(f"[strong] MMI>=VI rows={len(strong):,}  events={strong.event_id.nunique():,}  villages={strong.id_parent_2005.nunique():,}")

# first MMI>=VI event per village
strong = strong.sort_values(["id_parent_2005", "event_date"])
first = strong.groupby("id_parent_2005", as_index=False).first()
first = first.rename(columns={"event_id": "first_event_id", "event_date": "first_event_date", "mmi_mean_event": "first_mmi"})
first["onset_wave"] = first["first_event_date"].apply(onset_wave)
first[["id_parent_2005", "first_event_id", "first_event_date", "first_mmi", "onset_wave"]].to_csv(
    ROOT / "3. temp" / "event_assignment_nb2005.csv", index=False)
log.info(f"[assign] villages assigned={len(first):,}")
log.info("[assign] onset-wave distribution:\n" + first["onset_wave"].value_counts().sort_index().to_string())

# event summary (count villages whose FIRST exposure is this event = staggered cohort size)
esum = (first.groupby("first_event_id")
        .agg(event_date=("first_event_date", "first"),
             max_mmi=("first_mmi", "max"),
             n_first_treated=("id_parent_2005", "nunique"),
             onset_wave=("onset_wave", "first"))
        .reset_index().rename(columns={"first_event_id": "event_id"}))
esum = esum.sort_values("n_first_treated", ascending=False)
esum.to_csv(ROOT / "3. temp" / "event_summary_nb2005.csv", index=False)
log.info(f"[summary] events assigning >=1 first-treated village={len(esum):,}  "
         f">=20={int((esum.n_first_treated>=20).sum())}  >=50={int((esum.n_first_treated>=50).sum())}")
log.info("[summary] top staggered events (onset_wave>=3, usable in stacks):")
usable = esum[esum.onset_wave.between(3, 8)].head(15)
for _, r in usable.iterrows():
    log.info(f"    {str(r.event_date)[:10]}  onset_w={int(r.onset_wave)}  first_treated={int(r.n_first_treated):5d}  maxMMI={r.max_mmi:.1f}  {r.event_id}")
log.info(f"[summary] usable staggered events (onset 3-8, >=20 villages): "
         f"{int(((esum.onset_wave.between(3,8))&(esum.n_first_treated>=20)).sum())}")
