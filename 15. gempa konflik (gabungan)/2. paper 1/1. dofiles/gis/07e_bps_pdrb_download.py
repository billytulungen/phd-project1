"""07e_bps_pdrb_download.py (2026-10-06)
District GRDP (PDRB) at constant 2010 prices by industry (lapangan usaha), from the BPS Web API
(webapi.bps.go.id), one district (kabupaten/kota) domain at a time.

The API key is read from ~/.bps_api_key (the user's own key; never written to code, logs or outputs).
For each of the 514 district domains (/domain/type/kab): search the domain's variables for "Lapangan Usaha" (titles
use both "PDRB" and "Produk Domestik Regional Bruto") and keep every annual table at constant prices by industry,
i.e. a title with "Harga Konstan" (or "ADHK") and "Lapangan Usaha" and without "Triwulan", "Laju", "Distribusi", "Indeks",
"Implisit", "Kapita", "Pengeluaran", "Seri 2000". Districts often hold two such tables covering different years;
all are fetched and kept (var_id identifies the table). Years come from /list/model/th; data are fetched two years
per call (the API limit). Each domain's result is cached as raw/{domain}.json, so the script resumes where it
stopped.

Output: 00. input/bps_pdrb/raw/{domain}.json; 00. input/bps_pdrb/bps_pdrb_kab_long.csv
        (domain, domain_name, var_id, title, year, industry, value [billion or million rupiah as published])
"""
import json
import logging
import re
import time
from pathlib import Path

import pandas as pd
import requests

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S")
log = logging.getLogger(__name__)

ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
OUT = ROOT / "00. input" / "bps_pdrb"
RAW = OUT / "raw"
RAW.mkdir(parents=True, exist_ok=True)
KEY = (Path.home() / ".bps_api_key").read_text().strip()
B = "https://webapi.bps.go.id/v1/api"
H = {"User-Agent": "Mozilla/5.0"}
PAUSE = 0.5
BAD = re.compile(r"triwulan|laju|distribusi|indeks|implisit|kapita|pengeluaran|seri 2000", re.I)


def g(path: str) -> dict:
    """GET an API path with retries; {} on failure."""
    for i in range(5):
        try:
            r = requests.get(f"{B}/{path}/key/{KEY}/", headers=H, timeout=120)
            time.sleep(PAUSE)
            if r.status_code == 200:
                j = r.json()
                if isinstance(j, dict):
                    return j
        except (requests.RequestException, ValueError):
            pass
        time.sleep(5 * (i + 1))
    return {}


def fetch_table(dom: str, v: dict) -> list:
    """All years of one table: (year, industry, turvar, turtahun, value)."""
    th = g(f"list/model/th/domain/{dom}/var/{v['var_id']}")
    ths = sorted(int(t["th_id"]) for t in th["data"][1]) if th.get("data") else []
    rows = []
    for i in range(0, len(ths), 2):
        sel = ":".join(str(x) for x in ths[i:i + 2])
        d = g(f"list/model/data/lang/ind/domain/{dom}/var/{v['var_id']}/th/{sel}")
        if not d.get("datacontent"):
            continue
        for yy in d["tahun"]:
            for vv in d["vervar"]:
                for tv in d["turvar"]:
                    for tt in d.get("turtahun") or [{"val": 0, "label": ""}]:
                        k = f"{vv['val']}{v['var_id']}{tv['val']}{yy['val']}{tt['val']}"
                        if k in d["datacontent"]:
                            rows.append((yy["label"], vv["label"], tv["label"], tt.get("label", ""),
                                         d["datacontent"][k]))
    return rows


def one_domain(dom: str) -> dict:
    """Find and fetch the annual constant-price GRDP-by-industry tables of one district domain."""
    vs, p = [], 1
    while True:
        r = g(f"list/model/var/domain/{dom}/keyword/Lapangan%20Usaha/page/{p}")
        if not r.get("data") or r["data"] == "":
            break
        vs += r["data"][1]
        if p >= r["data"][0]["pages"]:
            break
        p += 1
    cand = [v for v in vs if re.search(r"harga konstan|\badhk\b", v["title"], re.I)
            and re.search(r"lapangan usaha", v["title"], re.I) and not BAD.search(v["title"])]
    if not cand:
        return {"status": "no_table", "n_vars": len(vs)}
    tabs = [{"var_id": v["var_id"], "title": v["title"], "unit": v.get("unit"), "rows": fetch_table(dom, v)}
            for v in cand]
    return {"status": "ok", "tables": tabs}


doms = g("domain/type/kab")["data"][1]
log.info(f"district domains: {len(doms)}")
for i, d in enumerate(doms):
    f = RAW / f"{d['domain_id']}.json"
    if f.exists() and json.loads(f.read_text())["status"] != "no_table":
        continue
    res = one_domain(d["domain_id"])
    res["domain_name"] = d["domain_name"]
    f.write_text(json.dumps(res, ensure_ascii=False))
    if i % 25 == 0:
        n = sum(len(t["rows"]) for t in res.get("tables", []))
        log.info(f"  {i}/{len(doms)} {d['domain_name']}: {res['status']}, tables {len(res.get('tables', []))}, rows {n}")

rows = []
for d in doms:
    f = RAW / f"{d['domain_id']}.json"
    if not f.exists():
        continue
    res = json.loads(f.read_text())
    for t in res.get("tables", []):
        for yy, ind, tv, tt, val in t["rows"]:
            rows.append((d["domain_id"], d["domain_name"], t["var_id"], t["title"], t.get("unit"), yy, ind, tv, tt, val))
L = pd.DataFrame(rows, columns=["domain", "domain_name", "var_id", "title", "unit", "year", "industry", "turvar",
                                "turtahun", "value"])
L.to_csv(OUT / "bps_pdrb_kab_long.csv", index=False)
st = pd.Series([json.loads((RAW / f"{d['domain_id']}.json").read_text())["status"] for d in doms
                if (RAW / f"{d['domain_id']}.json").exists()]).value_counts().to_dict()
log.info(f"domains fetched: {st}; rows {len(L):,}; years {L.year.min()}-{L.year.max() if len(L) else ''}")
