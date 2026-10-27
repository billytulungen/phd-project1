"""
07g_chirps_monthly_cog.py
-------------------------
Download CHIRPS v2.0 monthly precipitation for the Indonesia box (1981-01 to 2025-06) by windowed reads of the
CHC cloud-optimised GeoTIFFs, so no Earth Engine quota is used and no global file is stored.

Input:  https://data.chc.ucsb.edu/products/CHIRPS-2.0/global_monthly/cogs/chirps-v2.0.YYYY.MM.cog (0.05 deg, mm/month)
Output: 00. input/chirps_monthly/chirps-v2.0.YYYY.MM.tif (float32, nodata -9999, DEFLATE)
        00. input/chirps_monthly/_manifest.csv (file, url, download time, md5, shape, min, max, n_nodata)

Notes:
  - Box 94.5-141.5 E, 11.5 S-6.5 N covers every a3 polygon (extent 95.01-141.02 E, 11.01 S-6.08 N).
  - The source has no nodata tag; sea cells are -9999, which is written as nodata.
  - Rerunning skips months already on disk (resumable); a month is written to .part and renamed only after checks.
  - Purpose: rainfall shock as a positive control for Paper 1 (PAP v3); see quality_reports/plans/2026-10-19_rombak_jde.md.
"""

import csv
import hashlib
import logging
import os
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path

import numpy as np
import rasterio
from rasterio.windows import from_bounds

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S")
log = logging.getLogger(__name__)

PROJECT_ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
OUT = PROJECT_ROOT / "00. input" / "chirps_monthly"
BASE = "https://data.chc.ucsb.edu/products/CHIRPS-2.0/global_monthly/cogs"
BOX = (94.5, -11.5, 141.5, 6.5)  # W, S, E, N
NODATA = -9999.0
MONTHS = [(y, m) for y in range(1981, 2026) for m in range(1, 13) if (y, m) <= (2025, 6)]

os.environ.setdefault("GDAL_HTTP_MAX_RETRY", "5")
os.environ.setdefault("GDAL_HTTP_RETRY_DELAY", "3")
os.environ.setdefault("GDAL_DISABLE_READDIR_ON_OPEN", "EMPTY_DIR")
os.environ.setdefault("CPL_VSIL_CURL_ALLOWED_EXTENSIONS", ".cog")


def md5(path: Path) -> str:
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def fetch(y: int, m: int) -> dict:
    name = f"chirps-v2.0.{y}.{m:02d}"
    dst = OUT / f"{name}.tif"
    url = f"{BASE}/{name}.cog"
    if dst.exists():
        return {"file": dst.name, "url": url, "status": "exists"}
    last = None
    for i in range(6):
        try:
            with rasterio.open(f"/vsicurl/{url}") as src:
                assert src.crs.to_epsg() == 4326, f"{name}: unexpected CRS {src.crs}"
                assert abs(src.transform.a - 0.05) < 1e-9, f"{name}: unexpected resolution {src.transform.a}"
                win = from_bounds(*BOX, src.transform).round_offsets().round_lengths()
                a = src.read(1, window=win)
                tr = src.window_transform(win)
            assert a.shape == (360, 940), f"{name}: unexpected window shape {a.shape}"
            valid = a[a != NODATA]
            assert valid.size > 50_000, f"{name}: too few land cells ({valid.size})"
            assert valid.min() >= 0, f"{name}: negative precipitation {valid.min()}"
            part = dst.with_suffix(".tif.part")
            prof = dict(driver="GTiff", width=a.shape[1], height=a.shape[0], count=1, dtype="float32", crs="EPSG:4326",
                        transform=tr, nodata=NODATA, compress="deflate", tiled=True, blockxsize=256, blockysize=256)
            with rasterio.open(part, "w", **prof) as d:
                d.write(a.astype(np.float32), 1)
            part.rename(dst)
            return {"file": dst.name, "url": url, "status": "ok", "downloaded": datetime.now().isoformat(timespec="seconds"),
                    "md5": md5(dst), "rows": a.shape[0], "cols": a.shape[1], "min": float(valid.min()),
                    "max": float(valid.max()), "n_nodata": int((a == NODATA).sum())}
        except Exception as e:  # network errors: retry with backoff, then fail loudly
            last = e
            time.sleep(5 * (i + 1))
    raise RuntimeError(f"{name}: failed after retries: {last}")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    log.info(f"months requested: {len(MONTHS)} ({MONTHS[0]} to {MONTHS[-1]}); output {OUT}")
    rows, failed = [], []
    with ThreadPoolExecutor(max_workers=4) as ex:
        futs = {ex.submit(fetch, y, m): (y, m) for y, m in MONTHS}
        for k, f in enumerate(as_completed(futs), 1):
            try:
                rows.append(f.result())
            except Exception as e:
                failed.append(futs[f])
                log.error(str(e))
            if k % 50 == 0:
                log.info(f"  {k}/{len(MONTHS)} done")
    man = OUT / "_manifest.csv"
    old = {}
    if man.exists():
        with open(man) as f:
            old = {r["file"]: r for r in csv.DictReader(f)}
    for r in rows:
        if r["status"] == "ok":
            old[r["file"]] = r
    cols = ["file", "url", "status", "downloaded", "md5", "rows", "cols", "min", "max", "n_nodata"]
    with open(man, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for k in sorted(old):
            w.writerow({c: old[k].get(c, "") for c in cols})
    n_files = len(list(OUT.glob("chirps-v2.0.*.tif")))
    log.info(f"files on disk: {n_files}/{len(MONTHS)}; new this run: {sum(r['status'] == 'ok' for r in rows)}; "
             f"failed: {len(failed)} {failed[:10]}")
    if failed or n_files != len(MONTHS):
        raise SystemExit("ERROR: incomplete download; rerun to resume")


if __name__ == "__main__":
    main()
