"""07f_simas_download.py (2026-10-06)
Mosque and musala registry of the Ministry of Religious Affairs (SIMAS, simas.kemenag.go.id). The site lists every
public profile in its sitemaps (/sitemap/m-*.xml for mosques, /sitemap/u-*.xml for musala). Each profile page is a
Next.js page whose flight payload (self.__next_f.push) carries the full record: ids (old and new card number),
coordinates, province/district/subdistrict ids and names, typology, land status, founding year (tahun), number of
board members, imams, khatib, muazin and youth members, facilities and activities. robots.txt allows /profil/.

Card numbers look like TT.K.PP.DD.SS.NNNNNN: TT 01 mosque / 02 musala, K typology, PP Kemenag province code (not BPS),
DD district, SS subdistrict, NNNNNN sequence. --prov filters on PP (e.g. 18 25 29 for a pilot).

Resumable: parsed records are appended to records_{type}.jsonl (one JSON object per line); ids already there are
skipped. Pages that fail to parse are logged to failed.txt and retried on the next run.
Options: --type masjid|mushalla|all, --prov PP [PP ...], --workers N (default 4), --pause S (default 0.5),
--limit N (first N urls, for testing), --flat-only (no network: rebuild simas_flat.csv from the jsonl files).

Output: 00. input/simas/sitemaps/*.txt, records_masjid.jsonl, records_mushalla.jsonl, simas_flat.csv
"""
import argparse
import json
import logging
import re
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd
import requests
import urllib3

urllib3.disable_warnings()
logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S")
log = logging.getLogger(__name__)

ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
OUT = ROOT / "00. input" / "simas"
SM = OUT / "sitemaps"
SM.mkdir(parents=True, exist_ok=True)
BASE = "https://simas.kemenag.go.id"
H = {"User-Agent": "Mozilla/5.0 (research; billythandy@gmail.com)"}
SITEMAPS = {"masjid": [f"m-{i}" for i in range(8)], "mushalla": [f"u-{i}" for i in range(10)]}

ap = argparse.ArgumentParser()
ap.add_argument("--type", default="all", choices=["masjid", "mushalla", "all"])
ap.add_argument("--prov", nargs="*", default=None)
ap.add_argument("--workers", type=int, default=4)
ap.add_argument("--pause", type=float, default=0.5)
ap.add_argument("--limit", type=int, default=None)
ap.add_argument("--flat-only", action="store_true")
ARGS = ap.parse_args()

TIMEOUT = (10, 60)  # connect, read; new TLS handshakes sometimes hang, so fail fast and retry
local = threading.local()
PUSH = re.compile(r'self\.__next_f\.push\(\[1,(".*?")\]\)</script>', re.S)
lock = threading.Lock()


def sitemap_urls(kind: str) -> list[str]:
    urls = []
    for s in SITEMAPS[kind]:
        f = SM / f"{s}.txt"
        if not f.exists():
            r = requests.get(f"{BASE}/sitemap/{s}.xml", headers=H, timeout=180, verify=False)
            r.raise_for_status()
            f.write_text("\n".join(re.findall(r"<loc>([^<]+)</loc>", r.text)) + "\n")
        urls += [u for u in f.read_text().split() if "/profil/" in u]
    return urls


def parse(html: str) -> dict | None:
    """Join the flight-payload strings and decode the object that starts at {"tipe":...}."""
    payload = "".join(json.loads(s) for s in PUSH.findall(html))
    i = payload.find('{"tipe":"')
    if i < 0:
        return None
    obj, _ = json.JSONDecoder().raw_decode(payload, i)
    return obj


def session() -> requests.Session:
    """One keep-alive session per worker thread; reusing the connection avoids most handshake stalls."""
    if not hasattr(local, "s"):
        local.s = requests.Session()
        local.s.headers.update(H)
    return local.s


def fetch(url: str, sink, failed) -> None:
    for attempt in range(4):
        try:
            r = session().get(url, timeout=TIMEOUT, verify=False)
            if r.status_code == 200:
                obj = parse(r.text)
                if obj is None:
                    break
                obj["url"] = url
                with lock:
                    sink.write(json.dumps(obj, ensure_ascii=False) + "\n")
                    sink.flush()
                time.sleep(ARGS.pause)
                return
            if r.status_code == 404:
                break
        except (requests.RequestException, ValueError):
            local.__dict__.pop("s", None)  # drop a possibly stuck connection
        time.sleep(5 * (attempt + 1))
    with lock:
        failed.write(url + "\n")
        failed.flush()


def download(kind: str) -> None:
    urls = sitemap_urls(kind)
    if ARGS.prov:
        urls = [u for u in urls if u.rsplit("/", 1)[1].split(".")[2] in ARGS.prov]
    rec = OUT / f"records_{kind}.jsonl"
    done = set()
    if rec.exists():
        with rec.open() as f:
            done = {json.loads(line)["url"] for line in f if line.strip()}
    todo = [u for u in urls if u not in done][: ARGS.limit]
    log.info("%s: %d urls in scope, %d done, %d to fetch", kind, len(urls), len(done), len(todo))
    with rec.open("a") as sink, (OUT / "failed.txt").open("a") as failed, ThreadPoolExecutor(ARGS.workers) as ex:
        for k, _ in enumerate(ex.map(lambda u: fetch(u, sink, failed), todo), 1):
            if k % 1000 == 0:
                log.info("%s: %d / %d", kind, k, len(todo))


def flatten() -> None:
    keep = ["card", "card_new", "card_lama", "name", "lat", "lng", "provinsi_id", "kabupaten_id", "kecamatan_id",
            "provinsi_name", "kabupaten_name", "kecamatan_name", "tipologi_name", "tanah_name", "tahun", "pengurus",
            "imam", "khatib", "muazin", "remaja"]
    rows = []
    for kind in SITEMAPS:
        rec = OUT / f"records_{kind}.jsonl"
        if not rec.exists():
            continue
        with rec.open() as f:
            for line in f:
                o = json.loads(line)
                d = o.get("data") or {}
                row = {k: d.get(k) for k in keep}
                row["type"] = kind
                row["n_fasilitas"] = len(o.get("fasilitas") or [])
                row["kegiatan"] = "|".join(o.get("kegiatan") or [])
                rows.append(row)
    df = pd.DataFrame(rows).drop_duplicates("card")
    df.to_csv(OUT / "simas_flat.csv", index=False)
    log.info("simas_flat.csv: %d rows", len(df))


if __name__ == "__main__":
    if not ARGS.flat_only:
        for kind in (["masjid", "mushalla"] if ARGS.type == "all" else [ARGS.type]):
            download(kind)
    flatten()
