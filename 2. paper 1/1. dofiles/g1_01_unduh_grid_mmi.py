"""
g1_01_unduh_grid_mmi.py
-----------------------
Unduh grid MMI ShakeMap resolusi menengah untuk semua gempa ComCat M>=5,5 (1989-2024) dengan MMI maksimum >= 6.
Hanya data paparan; tidak ada data konflik. Logika sama dengan skrip kelayakan
`0. dataset/gempa/usgs_comcat_global_m55_1989_2024/skrip_salinan/02c_unduh_coverage_medium.py`, diperluas dari
MMI >= 7 ke MMI >= 6 (gempa VI diperlukan untuk menandai sel yang tercemar gempa lain).

Urutan pilihan per gempa: coverage_mmi_medium_res.covjson dari produk ShakeMap dengan preferredWeight tertinggi;
bila tidak ada, produk ShakeMap lain yang punya; bila tetap tidak ada, grid.xml produk pilihan.

Input : 0. dataset/gempa/usgs_comcat_global_m55_1989_2024/search/*.geojson, detail/<id>.json.gz
Output: 0. dataset/gempa/usgs_comcat_global_m55_1989_2024/mmi_grid_medium/<id>__<source>__v<ver>__<pref|alt>__*.gz
        2. log/g1_01_unduh_grid_mmi.log; daftar status per gempa di 3. temp/g1_01_status_unduh.csv
"""
import gzip
import json
import logging
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
D = PROJECT_ROOT / "00. input" / "usgs_comcat_global_m55_1989_2024"
OUTDIR = D / "mmi_grid_medium"
MMI_MIN = 6.0
UA = {"User-Agent": "Mozilla/5.0 (academic research script)"}
logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(PROJECT_ROOT / "2. log" / "g1_01_unduh_grid_mmi.log", mode="w"),
                              logging.StreamHandler(sys.stdout)])
log = logging.getLogger("g1_01")


def get(url: str, tries: int = 5) -> bytes | None:
    """HTTP GET with simple backoff."""
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=300) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001 - network errors are retried, then reported
            log.warning(f"retry {k + 1}: {url} ({e})")
            time.sleep(5 * (k + 1))
    return None


def existing(eid: str) -> str | None:
    """Name of an already downloaded grid for this event, if any."""
    hits = sorted(OUTDIR.glob(f"{eid}__*"))
    return hits[0].name if hits else None


def job(eid: str) -> tuple[str, str, str]:
    """Download the medium-resolution MMI grid of one event."""
    have = existing(eid)
    if have:
        return eid, "sudah_ada", have
    fd = D / "detail" / f"{eid}.json.gz"
    if not fd.exists():
        return eid, "tanpa_detail", ""
    pr = json.loads(gzip.decompress(fd.read_bytes()))["properties"]["products"]
    sm = sorted(pr.get("shakemap", []), key=lambda x: -x.get("preferredWeight", 0))
    if not sm:
        return eid, "tanpa_shakemap", ""
    for i, p in enumerate(sm):
        k = "download/coverage_mmi_medium_res.covjson"
        if k in p["contents"]:
            fo = OUTDIR / (f"{eid}__{p['source']}__v{p['properties'].get('version', '')}__"
                           f"{'pref' if i == 0 else 'alt'}__medium.covjson.gz")
            b = get(p["contents"][k]["url"])
            if b is None:
                continue
            fo.write_bytes(gzip.compress(b))
            return eid, "cov" + ("" if i == 0 else "_alt"), fo.name
    p = sm[0]
    k = "download/grid.xml"
    if k in p["contents"]:
        fo = OUTDIR / f"{eid}__{p['source']}__v{p['properties'].get('version', '')}__pref__grid.xml.gz"
        b = get(p["contents"][k]["url"])
        if b is None:
            return eid, "gagal", ""
        fo.write_bytes(gzip.compress(b))
        return eid, "gridxml", fo.name
    return eid, "tidak_ada_grid", ""


def main() -> None:
    ev = []
    for f in sorted((D / "search").glob("*.geojson")):
        for e in json.load(open(f))["features"]:
            m = e["properties"]["mmi"]
            if m is not None and m >= MMI_MIN:
                ev.append(e["id"])
    ev = sorted(set(ev))
    log.info(f"events with ShakeMap max MMI >= {MMI_MIN}: {len(ev):,}")
    with ThreadPoolExecutor(6) as ex:
        res = list(ex.map(job, ev))
    S = pd.DataFrame(res, columns=["id", "status", "file"])
    S.to_csv(PROJECT_ROOT / "3. temp" / "g1_01_status_unduh.csv", index=False)
    log.info("status:\n" + S.status.value_counts().to_string())
    assert (S.status.isin(["sudah_ada", "cov", "cov_alt", "gridxml"])).mean() > 0.95, "too many events without grid"


if __name__ == "__main__":
    main()
