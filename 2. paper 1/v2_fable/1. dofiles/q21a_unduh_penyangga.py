"""
q21a_unduh_penyangga.py  (v2_fable; deviation D139a; DATA ONLY)
-----------------------
Downloads the USGS ComCat buffer catalogue (M >= 4.5, the same wide box as 00. input/usgs_comcat_m45_lebar:
lat -17..12, lon 89..147) for 2025-01-01 to 2026-11-27, one CSV per year, with a manifest (url, retrieval time,
sha256, bytes, events) in the same format as the existing folder. Used only to complete Gardner-Knopoff sequence
membership of sequences that start before the 2024 enumeration (D139).
Output: 0. dataset/gempa/usgs_comcat_m45_lebar_penyangga/{2025,2026}.csv, manifest.csv; symlink 00. input/
Usage : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/q21a_unduh_penyangga.py"
"""
import hashlib
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import d00_konfig_v3 as K  # noqa: E402

log = K.get_log("q21a_unduh_penyangga")
DST = HERE.parents[2] / "0. dataset" / "gempa" / "usgs_comcat_m45_lebar_penyangga"
LINK = K.INPUT / "usgs_comcat_m45_lebar_penyangga"
BOX = dict(minlatitude=-17, maxlatitude=12, minlongitude=89, maxlongitude=147, minmagnitude=4.5)
PERIODS = {"2025.csv": ("2025-01-01", "2026-01-01"), "2026.csv": ("2026-01-01", "2026-11-28")}
DST.mkdir(parents=True, exist_ok=False)
rows = []
for f, (a, b) in PERIODS.items():
    url = ("https://earthquake.usgs.gov/fdsnws/event/1/query?" + "&".join(f"{k}={v}" for k, v in BOX.items())
           + f"&starttime={a}&endtime={b}&format=csv&orderby=time-asc&limit=20000")
    with urllib.request.urlopen(url, timeout=120) as r:
        data = r.read()
    (DST / f).write_bytes(data)
    n = len(pd.read_csv(DST / f))
    assert n < 20000, "query limit reached"
    rows.append(dict(file=f, url=url, retrieved_utc=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                     sha256=hashlib.sha256(data).hexdigest(), bytes=len(data), n_events=n))
    log.info(f"{f}: {n:,} events, {len(data):,} bytes")
pd.DataFrame(rows).to_csv(DST / "manifest.csv", index=False)
if not LINK.exists():
    LINK.symlink_to(DST)
log.info(f"symlink {LINK} -> {DST}")
log.info("# done (D139a)")
