"""07d_djpk_apbd_download.py (2026-10-06)
District budgets and realisations (APBD) per local government, 2011-2025, from the DJPK Kemenkeu data portal
(djpk.kemenkeu.go.id/portal/data/apbd). For every year, province and local government the portal's own export is
fetched: /portal/csv_apbd?type=apbd&periode=12&tahun=Y&provinsi=P&pemda=K (an Excel-XML sheet of accounts with
budget, realisation and percentage; periode 12 = December, i.e. the full year). The list of local governments comes
from /portal/provinsi/{year} and /portal/pemda/{province}/{year}. Provinces and districts use DJPK codes, not BPS
codes; names are kept for matching.

Resumable: each response is stored as raw/{year}_{prov}_{pemda}.xml and skipped if present; the list of local
governments per year is saved to pemda_list.csv as it is fetched, so years already listed are not asked again.
Options: --workers N (default 1), --pause S (seconds between requests per worker, default 2), --parse-only (no
network: build the long file from raw/ and pemda_list.csv). After the portal slowed down on 2026-10-06 (requests
timing out after ~3,300 + 2,000 files with three workers) the default is one request at a time.

Output: 00. input/djpk_apbd/raw/*.xml, 00. input/djpk_apbd/djpk_apbd_long.csv
        (year, prov, pemda, name, account, budget, realised)
"""
import argparse
import json
import logging
import re
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S")
log = logging.getLogger(__name__)

ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
OUT = ROOT / "00. input" / "djpk_apbd"
RAW = OUT / "raw"
RAW.mkdir(parents=True, exist_ok=True)
BASE = "https://djpk.kemenkeu.go.id/portal"
H = {"User-Agent": "Mozilla/5.0"}
YEARS = range(2011, 2026)
ap = argparse.ArgumentParser()
ap.add_argument("--workers", type=int, default=1)
ap.add_argument("--pause", type=float, default=2.0)
ap.add_argument("--parse-only", action="store_true")
ARGS = ap.parse_args()
PAUSE = ARGS.pause
LIST = OUT / "pemda_list.csv"


HOST = "djpk.kemenkeu.go.id"


def host_ip() -> str | None:
    """Address of the portal from dig. The Mac resolver failed for this host for some hours on 2026-10-06 while dig
    answered; later the dig address went dead while the normal resolver worked again. Requests therefore use the
    normal resolver first and fall back to curl --resolve with the dig address."""
    out = subprocess.run(["dig", "+short", HOST], capture_output=True, text=True).stdout.split()
    ips = [x for x in out if re.fullmatch(r"\d+\.\d+\.\d+\.\d+", x)]
    return ips[0] if ips else None


IP = host_ip()


def get(url: str, as_json: bool = False):
    """GET with retries; None when the portal answers 500 twice (it does so for local governments without data)."""
    n500 = 0
    for i in range(6):
        out = ""
        for pin in ([False, True] if IP else [False]):
            cmd = ["curl", "-s", "-m", "90", "-A", H["User-Agent"], "-w", "\n%{http_code}", url]
            if pin:
                cmd[1:1] = ["--resolve", f"{HOST}:443:{IP}"]
            out = subprocess.run(cmd, capture_output=True, text=True).stdout
            if not out.endswith("\n000"):
                break
        body, _, code = out.rpartition("\n")
        if code == "200":
            try:
                return json.loads(body) if as_json else body
            except ValueError:
                pass
        if code == "500":
            n500 += 1
            if n500 >= 2:
                return None
        time.sleep(5 * (i + 1))
    raise RuntimeError(f"failed: {url}")


names = {}
if LIST.exists():
    for r in pd.read_csv(LIST, dtype=str).itertuples():
        names[(int(r.year), r.prov, r.pemda)] = r.name
listed = {k[0] for k in names}
if not ARGS.parse_only:
    for y in [y for y in YEARS if y not in listed]:
        try:
            provs = get(f"{BASE}/provinsi/{y}", as_json=True)
            new = {}
            for p in [k for k in provs if k != "--"]:
                pem = get(f"{BASE}/pemda/{p}/{y}", as_json=True)
                time.sleep(PAUSE)
                for k, nm in pem.items():
                    if k not in ("--", "00"):        # all local governments; the province itself
                        new[(y, p, k)] = nm
        except RuntimeError as e:                    # portal unavailable: keep what is listed, try later
            log.warning(f"listing {y} stopped: {e}")
            break
        names.update(new)
        pd.DataFrame([(a, b, c, n) for (a, b, c), n in sorted(names.items())],
                     columns=["year", "prov", "pemda", "name"]).to_csv(LIST, index=False)
        log.info(f"listed {y}: {len(new)} local governments")
log.info(f"local governments per year: " + str(pd.Series([k[0] for k in names]).value_counts().sort_index().to_dict()))


def fetch(key: tuple) -> None:
    """Download one local government-year unless already stored."""
    y, p, k = key
    f = RAW / f"{y}_{p}_{k}.xml"
    nd = RAW / f"{y}_{p}_{k}.nodata"
    if (f.exists() and f.stat().st_size > 500) or nd.exists():
        return
    try:
        txt = get(f"{BASE}/csv_apbd?type=apbd&periode=12&tahun={y}&provinsi={p}&pemda={k}")
    except RuntimeError as e:          # left for the next run
        log.warning(str(e))
        return
    if txt is None:
        nd.write_text("portal returned HTTP 500\n")
    else:
        f.write_text(txt)
    time.sleep(PAUSE)


todo = [] if ARGS.parse_only else sorted(names)
with ThreadPoolExecutor(ARGS.workers) as ex:
    for i, _ in enumerate(ex.map(fetch, todo)):
        if i % 500 == 0:
            log.info(f"  {i:,}/{len(todo):,}")

rows = []
nodata = {key for key in names if (RAW / "{}_{}_{}.nodata".format(*key)).exists()}
log.info(f"local government-years without data on the portal (HTTP 500): {len(nodata)}")
missing = [key for key in names if key not in nodata and not (RAW / "{}_{}_{}.xml".format(*key)).exists()]
log.info(f"still missing after this run (rerun the script): {len(missing)}")
for (y, p, k), nm in names.items():
    if (y, p, k) in nodata or (y, p, k) in missing:
        continue
    s = (RAW / f"{y}_{p}_{k}.xml").read_text()
    for r in re.findall(r"<Row>(.*?)</Row>", s, re.S)[1:]:
        c = re.findall(r"<Data[^>]*>(.*?)</Data>", r)
        if len(c) >= 3:
            rows.append((y, p, k, nm, c[0].strip(), pd.to_numeric(c[1], errors="coerce"),
                         pd.to_numeric(c[2], errors="coerce")))
L = pd.DataFrame(rows, columns=["year", "prov", "pemda", "name", "account", "budget", "realised"])
L = L.drop_duplicates(["year", "prov", "pemda", "account"])
L.to_csv(OUT / "djpk_apbd_long.csv", index=False)
log.info(f"saved {OUT / 'djpk_apbd_long.csv'}: {len(L):,} rows, {L.groupby('year').pemda.size().to_dict()}")
