"""07c_copernicus_ems_download.py (2026-10-05)
Downloads Copernicus EMS rapid-mapping damage GRADING products (vector zip: damaged buildings, roads, bridges by
grade) for the Indonesian earthquake activations: EMSR304 Lombok 2018, EMSR317 Palu 2018, EMSR393 Ambon 2019,
EMSR493 Majene 2021, EMSR641 Cianjur 2022. Grading maps cover only the mapped areas of interest (mostly towns),
so they serve as damage and road-damage validation, not as a full census.
The activation pages link the products on a public S3 bucket. Data acquisition step, not run by the master.
Output: 00. input/copernicus_ems/<code>/<product>.zip, 00. input/copernicus_ems/manifest.csv
"""
import csv
import re
import time
import urllib.request
from pathlib import Path

ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
OUT = ROOT / "00. input" / "copernicus_ems"
CODES = ["EMSR304", "EMSR317", "EMSR393", "EMSR493", "EMSR641"]
UA = {"User-Agent": "Mozilla/5.0"}


def get(url: str) -> bytes:
    for i in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=180) as r:
                return r.read()
        except Exception as e:  # transient network errors
            print(f"  retry {i + 1}: {url[-70:]} ({e})", flush=True)
            time.sleep(5 * (i + 1))
    raise RuntimeError(url)


rows = []
for c in CODES:
    html = get(f"https://mapping.emergency.copernicus.eu/activations/{c}/").decode("utf-8", "ignore")
    links = sorted(set(re.findall(r"https://cems-mapping-website[^\"' ]+?_vector\.zip", html)))
    d = OUT / c
    d.mkdir(parents=True, exist_ok=True)
    for u in links:
        f = d / u.rsplit("/", 1)[-1]
        if not f.exists():
            f.write_bytes(get(u))
        rows.append({"code": c, "file": str(f.relative_to(OUT)), "url": u, "bytes": f.stat().st_size,
                     "grading": int("GRADING" in f.name)})
    print(f"{c}: {len(links)} vector products, grading {sum(1 for u in links if 'GRADING' in u)}", flush=True)
with open(OUT / "manifest.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
print(f"saved {len(rows)} files")
