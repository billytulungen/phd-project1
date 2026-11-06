"""
07h_pink_sheet_download.py
--------------------------
Download the World Bank Commodity Price Data (Pink Sheet), monthly prices in nominal US dollars, for the commodity price
positive control of Paper 1 (PAP v3).

Input:  https://thedocs.worldbank.org/en/doc/18675f1d1639c7a34d463f59263ba0a2-0050012025/related/CMO-Historical-Data-Monthly.xlsx
Output: 00. input/pink_sheet/CMO-Historical-Data-Monthly.xlsx and 00. input/pink_sheet/_manifest.csv (url, date, md5, size)

Notes:
  - The file is replaced only after it opens and its "Monthly Prices" sheet covers 2004M01-2025M06.
"""
import csv
import hashlib
import logging
import urllib.request
from datetime import datetime
from pathlib import Path

import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S")
log = logging.getLogger(__name__)

PROJECT_ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
OUT = PROJECT_ROOT / "00. input" / "pink_sheet"
URL = ("https://thedocs.worldbank.org/en/doc/18675f1d1639c7a34d463f59263ba0a2-0050012025/related/"
       "CMO-Historical-Data-Monthly.xlsx")

OUT.mkdir(parents=True, exist_ok=True)
dst = OUT / "CMO-Historical-Data-Monthly.xlsx"
part = dst.with_suffix(".xlsx.part")
with urllib.request.urlopen(urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"}), timeout=120) as r:
    part.write_bytes(r.read())
m = pd.read_excel(part, "Monthly Prices", header=None)
months = m.iloc[6:, 0].astype(str).tolist()
assert "2004M01" in months and "2025M06" in months, "monthly sheet does not cover 2004M01-2025M06"
part.rename(dst)
md5 = hashlib.md5(dst.read_bytes()).hexdigest()
with open(OUT / "_manifest.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["file", "url", "downloaded", "md5", "bytes", "sheet_note"])
    w.writerow([dst.name, URL, datetime.now().isoformat(timespec="seconds"), md5, dst.stat().st_size, str(m.iloc[3, 0])])
log.info(f"saved {dst} ({dst.stat().st_size / 1e6:.2f} MB, md5 {md5}); months {months[0]}-{months[-1]}; {m.iloc[3, 0]}")
