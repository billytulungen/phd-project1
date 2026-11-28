"""
p73b_unduh_intensitas.py  (v2_fable; deviations D104 and D104a, logged BEFORE this code; no conflict data)
------------------------
Observed intensities from the public USGS event API for M >= 5 events since 2000 in the wide box (lat -17..12,
lon 89..147) that have a ShakeMap or a DYFI product:
  - ShakeMap `download/stationlist.json` of the first (USGS-preferred) ShakeMap product that has one;
  - DYFI `cdi_geo.txt` (10 km geocoded boxes); if absent, `cdi_zip.txt` (city level), flagged.
One yearly geojson list (the `types` field marks events with products), one detail request per event, then the files.
Requests are paced and retried (at most three in flight) with growing waits; generic User-Agent; nothing about the project is sent.
Event detail files are not kept (only product metadata). The run resumes from the cache. Failures are recorded, not filled.
Output: ../../0. dataset/gempa/usgs_intensitas_teramati/{daftar/YYYY.geojson.gz, meta/<id>.json, stationlist/<id>.json.gz,
        dyfi/<id>_cdi_geo.txt | <id>_cdi_zip.txt, manifest.csv}; symlink 00. input/usgs_intensitas_teramati;
        2. log/p73b_unduh_intensitas.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/p73b_unduh_intensitas.py"   (smoke: P73_MAX=5)
"""
import gzip
import hashlib
import json
import os
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

MAXEV = int(os.environ.get("P73_MAX", "0"))
log = K.get_log("p73b_unduh_intensitas" + ("_smoke" if MAXEV else ""))
OUT = Path("/Users/billytulungen/PhD Project/0. dataset/gempa/usgs_intensitas_teramati")
for d in ("daftar", "meta", "stationlist", "dyfi"):
    (OUT / d).mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "research-client/1.0"}
PAUSE = 0.2
BASE = "https://earthquake.usgs.gov/fdsnws/event/1/query?"
NREQ = 0


def get(url: str, tries: int = 5) -> bytes:
    global NREQ
    for k in range(tries):
        try:
            time.sleep(PAUSE)
            NREQ += 1
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 404:
                raise
            wait = 30 * (k + 1) if e.code in (429, 503) else 5 * (k + 1)
        except Exception:  # noqa: BLE001
            wait = 5 * (k + 1)
        time.sleep(wait)
    raise RuntimeError(f"failed after {tries} attempts: {url}")


EV = []
for y in range(2000, 2025):
    f = OUT / "daftar" / f"{y}.geojson.gz"
    if not f.exists():
        raw = get(BASE + f"minlatitude=-17&maxlatitude=12&minlongitude=89&maxlongitude=147&minmagnitude=5&starttime={y}-01-01"
                  f"&endtime={y + 1}-01-01&format=geojson&orderby=time-asc&limit=20000")
        f.write_bytes(gzip.compress(raw))
    J = json.loads(gzip.decompress(f.read_bytes()))
    for ft in J["features"]:
        p = ft["properties"]
        ty = (p.get("types") or "").strip(",").split(",")
        if p.get("type") == "earthquake" and ("shakemap" in ty or "dyfi" in ty):
            EV.append(dict(id=ft["id"], year=y, mag=p.get("mag"), shakemap="shakemap" in ty, dyfi="dyfi" in ty))
EV = pd.DataFrame(EV)
log.info(f"M >= 5 events 2000-2024 in the wide box with a ShakeMap or DYFI product: {len(EV):,} (ShakeMap {int(EV.shakemap.sum()):,}, "
         f"DYFI {int(EV.dyfi.sum()):,}, both {int((EV.shakemap & EV.dyfi).sum()):,}); by year {EV.groupby('year').size().to_dict()}")
if MAXEV:
    EV = EV.sort_values("mag", ascending=False).head(MAXEV)
t0 = time.time()


def satu(e) -> None:
    """Detail request and files of one event; writes meta/<id>.json unless the network failed."""
    mf = OUT / "meta" / f"{e.id}.json"
    if mf.exists():
        return
    meta = dict(id=e.id, retrieved_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), files=[], status="ok")
    try:
        P = json.loads(get(BASE + f"eventid={e.id}&format=geojson"))["properties"]["products"]
        sm = next((p for p in P.get("shakemap", []) if "download/stationlist.json" in p["contents"]), None)
        meta["n_shakemap_products"], meta["n_dyfi_products"] = len(P.get("shakemap", [])), len(P.get("dyfi", []))
        if sm is not None:
            c = sm["contents"]["download/stationlist.json"]
            raw = get(c["url"])
            f = OUT / "stationlist" / f"{e.id}.json.gz"
            f.write_bytes(gzip.compress(raw))
            meta["files"].append(dict(kind="stationlist", file=f"stationlist/{f.name}", url=c["url"], sha256_raw=hashlib.sha256(raw).hexdigest(),
                                      bytes_raw=len(raw), source=sm.get("source"), code=sm.get("code"), update_time=sm.get("updateTime"),
                                      version=sm["properties"].get("version"), map_status=sm["properties"].get("map-status"),
                                      review_status=sm["properties"].get("review-status")))
        elif P.get("shakemap"):
            meta["status"] = "shakemap_without_stationlist_json"
        dy = P.get("dyfi", [None])[0]
        if dy is not None:
            key = next((k for k in ("cdi_geo.txt", "cdi_zip.txt") if k in dy["contents"]), None)
            if key is not None:
                c = dy["contents"][key]
                raw = get(c["url"])
                f = OUT / "dyfi" / f"{e.id}_{key}"
                f.write_bytes(raw)
                meta["files"].append(dict(kind="dyfi_" + key[:-4], file=f"dyfi/{f.name}", url=c["url"], sha256_raw=hashlib.sha256(raw).hexdigest(),
                                          bytes_raw=len(raw), source=dy.get("source"), code=dy.get("code"), update_time=dy.get("updateTime")))
            else:
                meta["status"] = (meta["status"] + ";dyfi_without_cdi_file").lstrip("ok;")
    except Exception as ex:  # noqa: BLE001
        meta["status"] = f"FAILED {type(ex).__name__}: {str(ex)[:150]}"
        log.warning(f"{e.id}: {meta['status']}")
        if "FAILED" in meta["status"] and not isinstance(ex, urllib.error.HTTPError):
            return                                                # network trouble: leave no meta, the next run retries
    mf.write_text(json.dumps(meta))


with ThreadPoolExecutor(max_workers=3) as ex_:                      # at most three requests in flight, each paced
    for n, _ in enumerate(ex_.map(satu, list(EV.itertuples()))):
        if (n + 1) % 200 == 0:
            log.info(f"  {n + 1}/{len(EV)} events, {NREQ} requests, {time.time() - t0:.0f} s")
rows = []
for e in EV.itertuples():
    mf = OUT / "meta" / f"{e.id}.json"
    if not mf.exists():
        rows.append(dict(id=e.id, status="NOT RETRIEVED"))
        continue
    m = json.loads(mf.read_text())
    if not m["files"]:
        rows.append(dict(id=e.id, status=m["status"], retrieved_utc=m["retrieved_utc"]))
    for fl in m["files"]:
        rows.append(dict(id=e.id, status=m["status"], retrieved_utc=m["retrieved_utc"], **fl))
M = pd.DataFrame(rows)
if not MAXEV:
    M.to_csv(OUT / "manifest.csv", index=False)
    link = K.INPUT / "usgs_intensitas_teramati"
    if not link.exists():
        link.symlink_to(OUT)
log.info(f"manifest: {len(M):,} rows; files by kind {M.kind.value_counts().to_dict() if 'kind' in M else {}}; status "
         f"{M.drop_duplicates('id').status.str[:40].value_counts().to_dict()}; requests this run {NREQ}")
log.info("# done")
