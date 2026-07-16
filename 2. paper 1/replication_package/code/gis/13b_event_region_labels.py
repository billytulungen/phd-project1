#!/usr/bin/env python3
"""
13b_event_region_labels.py
--------------------------
Build short region labels for the 26 stacked earthquakes (Figure 6), from the
USGS ShakeMap catalog `place` field. Each label is the nearest named place
(the token after "of ") plus the two-digit event year.

Input:  3. temp/stacked_event_xwalk.csv           (ev_id, stack_id)
        00. rawdata/Earthquake/usgs_earthquakes_indonesia.csv (id, place, time)
Output: 3. temp/event_region_labels.csv           (stack_id, region_short, ev_year)
"""
import os
import logging
import re
from pathlib import Path
import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S")
log = logging.getLogger(__name__)
ROOT = Path(os.environ.get("PROJECT_ROOT", "/Users/billytulungen/PhD Project/2. paper 1"))


def short_place(place: str) -> str:
    """Extract a readable region tag from a USGS place string."""
    if not isinstance(place, str):
        return ""
    p = place.strip().strip('"')
    p = re.sub(r",\s*Indonesia\s*$", "", p, flags=re.IGNORECASE)
    # take the token after the last " of " if present ("14 km WNW of Reuleuet" -> "Reuleuet")
    m = re.search(r"\bof\s+(.+)$", p, flags=re.IGNORECASE)
    if m:
        p = m.group(1)
    # keep the first place token before any comma
    p = p.split(",")[0].strip()
    # clean edge cases where place is not "X km DIR of TOWN"
    p = re.sub(r"^\d{4}\s+", "", p)                       # leading year
    p = re.sub(r"\s+Earthquake$", "", p, flags=re.IGNORECASE)  # trailing 'Earthquake'
    p = re.sub(r"^Pulau\s+Pulau\s+", "", p)               # "Pulau Pulau Tanimbar" -> "Tanimbar"
    if len(p) > 16:
        p = p[:16].strip()
    return p


xw = pd.read_csv(ROOT / "3. temp" / "stacked_event_xwalk.csv", dtype={"ev_id": str})
cat = pd.read_csv(ROOT / "00. rawdata" / "Earthquake" / "usgs_earthquakes_indonesia.csv",
                  dtype={"id": str}, usecols=["id", "place", "time"])
log.info(f"[load] stacks={len(xw)}  catalog rows={len(cat):,}")

cat = cat.drop_duplicates("id")
m = xw.merge(cat, left_on="ev_id", right_on="id", how="left")
n_missing = m["place"].isna().sum()
log.info(f"[merge] matched place for {len(m) - n_missing}/{len(m)} events; missing={n_missing}")

m["region_short"] = m["place"].apply(short_place)
m["ev_year"] = pd.to_datetime(m["time"], errors="coerce").dt.year
# fall back to blank region if unmatched (Stata will show year + n only)
m["region_short"] = m["region_short"].fillna("")

out = m[["stack_id", "region_short", "ev_year"]].sort_values("stack_id")
out.to_csv(ROOT / "3. temp" / "event_region_labels.csv", index=False)
log.info(f"[save] event_region_labels.csv ({len(out)} rows)")
for _, r in out.iterrows():
    log.info(f"   stack {int(r.stack_id):2d}: {r.region_short}  {r.ev_year}")
