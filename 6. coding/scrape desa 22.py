#!/usr/bin/env python3
"""
scrape_desa_fixed.py
====================
Scrapes village-level (desa) metadata from BPS SIG Bridging V02 API.
Designed to be **fault-tolerant** in the face of missing keys (e.g. `kode_bps`),
intermittent network errors, and SSL quirks on macOS.
"""

import csv
import json
import logging
import ssl
import sys
import time
from pathlib import Path
from typing import Any, Dict, List

import requests
from requests.adapters import HTTPAdapter
from tqdm.auto import tqdm
from urllib3.util.retry import Retry

try:
    import pandas as pd
except ImportError:
    pd = None

# Configuration
PERIOD = "2024_1.2022"
OUT_DIR = Path("output_desa")
LOG_DIR = Path("logs")
PROVINCE_CODES = list(range(11, 95))
BASE_URL = "https://sig.bps.go.id/rest-bridging/V02/getDesa?periode={period}&prov={prov:02d}"


def init_logging() -> None:
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    log_file = LOG_DIR / "scrape_desa.log"
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        handlers=[
            logging.FileHandler(log_file, encoding="utf-8"),
            logging.StreamHandler(sys.stdout),
        ],
    )


def new_session() -> requests.Session:
    session = requests.Session()
    retries = Retry(
        total=5,
        backoff_factor=0.5,
        status_forcelist=[500, 502, 503, 504],
        allowed_methods=["GET"],
        raise_on_status=False,
    )
    adapter = HTTPAdapter(max_retries=retries)
    session.mount("https://", adapter)
    return session


def safe_get(obj: Dict[str, Any], key: str, default: Any = None) -> Any:
    if key in obj:
        return obj[key]
    logging.warning("Missing key %s in entry: %s", key, json.dumps(obj, ensure_ascii=False)[:200])
    return default


def fetch_desa(session: requests.Session, period: str, prov: int) -> List[Dict[str, Any]]:
    url = BASE_URL.format(period=period, prov=prov)
    try:
        r = session.get(url, timeout=30)
        r.raise_for_status()
        data = r.json()
        if isinstance(data, list):
            return data
    except requests.HTTPError as exc:
        logging.error("HTTP error for province %d: %s", prov, exc)
    except Exception as exc:
        logging.error("General error for province %d: %s", prov, exc)
    return []


def to_flat_record(d: Dict[str, Any], prov: int) -> Dict[str, Any]:
    return {
        "prov_code": prov,
        "kab_code": safe_get(d, "kode_bps_kab"),
        "kec_code": safe_get(d, "kode_bps_kec"),
        "desa_code": safe_get(d, "kode_bps"),
        "desa_name": safe_get(d, "nama_desa"),
        "latitude": safe_get(d, "latitude"),
        "longitude": safe_get(d, "longitude"),
        "periode": PERIOD,
    }


def export_csv(rows: List[Dict[str, Any]], dest: Path) -> None:
    if not rows:
        logging.info("No rows to export to CSV: %s", dest)
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    with dest.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    logging.info("CSV written to %s (%d rows)", dest, len(rows))


def export_parquet(rows: List[Dict[str, Any]], dest: Path) -> None:
    if pd is None:
        logging.warning("pandas not installed – skipping Parquet export")
        return
    if not rows:
        logging.info("No rows to export to Parquet: %s", dest)
        return
    df = pd.DataFrame(rows)
    df.to_parquet(dest, index=False)
    logging.info("Parquet written to %s (%d rows)", dest, len(rows))


def main() -> None:
    init_logging()
    session = new_session()
    all_rows: List[Dict[str, Any]] = []

    for prov in tqdm(PROVINCE_CODES, desc="Provinsi", unit="prov"):
        desa_list = fetch_desa(session, PERIOD, prov)
        if not desa_list:
            logging.warning("No data returned for province %d", prov)
            continue
        for d in tqdm(desa_list, desc=f"Prov {prov:02d}", unit="desa", leave=False):
            record = to_flat_record(d, prov)
            all_rows.append(record)
        time.sleep(0.2)

    export_csv(all_rows, OUT_DIR / f"desa_{PERIOD}.csv")
    export_parquet(all_rows, OUT_DIR / f"desa_{PERIOD}.parquet")


if __name__ == "__main__":
    main()
