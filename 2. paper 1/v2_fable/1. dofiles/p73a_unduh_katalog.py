"""
p73a_unduh_katalog.py  (v2_fable; deviations D104 and D104a, logged BEFORE this code; no conflict data)
---------------------
Downloads the ComCat catalogue M >= 4.5, 1990-2024, on the box widened by 5 degrees (lat -17..12, lon 89..147),
one file per year, with the same query form as the old manifest (00. input/usgs_comcat_m45/manifest.csv). The old
folder is not touched. Requests are paced and retried; the User-Agent is generic; nothing about the project is sent.
Output: ../../0. dataset/gempa/usgs_comcat_m45_lebar/{YYYY.csv, manifest.csv}; symlink 00. input/usgs_comcat_m45_lebar;
        2. log/p73a_unduh_katalog.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/p73a_unduh_katalog.py"
"""
import hashlib
import io
import sys
import time
import urllib.request
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

log = K.get_log("p73a_unduh_katalog")
OUT = Path("/Users/billytulungen/PhD Project/0. dataset/gempa/usgs_comcat_m45_lebar")
OUT.mkdir(parents=True, exist_ok=True)
BOX = dict(minlatitude=-17, maxlatitude=12, minlongitude=89, maxlongitude=147)
UA = {"User-Agent": "research-client/1.0"}
old = pd.read_csv(K.INPUT / "usgs_comcat_m45/manifest.csv")
log.info(f"old manifest form: {old.url.iloc[0]}")
rows = []
for y in range(1990, 2025):
    url = ("https://earthquake.usgs.gov/fdsnws/event/1/query?" + "&".join(f"{k}={v}" for k, v in BOX.items())
           + f"&minmagnitude=4.5&starttime={y}-01-01&endtime={y + 1}-01-01&format=csv&orderby=time-asc&limit=20000")
    f = OUT / f"{y}.csv"
    if not f.exists():
        for k in range(5):
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
                    raw = r.read()
                assert raw.startswith(b"time,latitude"), raw[:80]
                f.write_bytes(raw)
                break
            except Exception as e:  # noqa: BLE001
                log.warning(f"{y}: attempt {k + 1} failed ({type(e).__name__}: {e}); waiting {5 * (k + 1)} s")
                time.sleep(5 * (k + 1))
        else:
            raise RuntimeError(f"{y}: download failed after 5 attempts")
        time.sleep(1.0)
    raw = f.read_bytes()
    n = len(pd.read_csv(io.BytesIO(raw)))
    assert n < 20000, f"{y}: hit the row limit"
    rows.append(dict(file=f.name, url=url, retrieved_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(f.stat().st_mtime)),
                     sha256=hashlib.sha256(raw).hexdigest(), bytes=len(raw), n_events=n))
    log.info(f"{y}: {n:,} rows, {len(raw):,} bytes (old box file: {int(old.n_events[old.file == f.name].iloc[0]):,} rows)")
M = pd.DataFrame(rows)
M.to_csv(OUT / "manifest.csv", index=False)
link = K.INPUT / "usgs_comcat_m45_lebar"
if not link.exists():
    link.symlink_to(OUT)
log.info(f"manifest written: {len(M)} files, {int(M.n_events.sum()):,} rows; symlink {link} -> {OUT}; manifest sha256 {K.sha256(OUT / 'manifest.csv')}")
log.info("# done")
