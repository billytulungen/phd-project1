"""07b_bnpb_download.py (2026-10-05)
Downloads public BNPB disaster-impact data (Satu Data Bencana, CKAN at data.bnpb.go.id) for the mechanism tests:
damage by district and year (houses, bridges, schools, places of worship, offices, shops), deaths and displaced,
and the rehabilitation/reconstruction damage-and-loss valuations. The web pages sit behind a bot check, but the CKAN
API is open. Resource downloads are blocked, so files are rebuilt from the CKAN datastore, and the yearly files for
2004-2023 are taken from the public Google Drive folders the catalogue links to.

Packages: jumlah-kejadian-dan-dampak-bencana-tahun-2001 ... 2023 and datakejadian2000 (one XLSX per province with
rows by district), data-bencana-indonesia (compilation 2010-2024 incl. bridges and shops, plus rehab-rekon damage
valuations), jumlah-penyediaan-dan-rehabilitasi-rumah-yang-layak-huni-bagi-korban-bencana, data-rumah-realisasi,
gempabumi-cianjur-2022 (XLSX resources only).
Data acquisition step, not run by the master. Existing files are skipped.

Output: 00. input/bnpb/<package>/<file>, 00. input/bnpb/manifest.csv (package, resource name, url, file, bytes)
"""
import csv
import json
import time
import urllib.request
from pathlib import Path

ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
OUT = ROOT / "00. input" / "bnpb"
API = "https://data.bnpb.go.id/api/3/action"
UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/129.0 Safari/537.36"}
PACKAGES = (["datakejadian2000"] + [f"jumlah-kejadian-dan-dampak-bencana-tahun-{y}" for y in range(2001, 2024)]
            + ["data-bencana-indonesia", "jumlah-penyediaan-dan-rehabilitasi-rumah-yang-layak-huni-bagi-korban-bencana",
               "data-rumah-realisasi", "gempabumi-cianjur-2022"])


def get(url: str, tries: int = 5) -> bytes:
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
                return r.read()
        except Exception as e:  # transient network errors: back off and retry
            print(f"  retry {i + 1}: {url[:90]} ({e})", flush=True)
            time.sleep(5 * (i + 1))
    raise RuntimeError(f"failed: {url}")


import re
import urllib.parse


def drive_folder(fid: str) -> list:
    """(file id, name) pairs listed in a public Google Drive folder."""
    html = get(f"https://drive.google.com/embeddedfolderview?id={fid}").decode("utf-8", "ignore")
    return re.findall(r'href="https://drive\.google\.com/file/d/([^/"?]+)[^"]*"[^>]*>.*?<div class="flip-entry-title">([^<]+)</div>',
                      html, flags=re.S)


def datastore_csv(rid: str, path: Path) -> None:
    """Rebuild a resource from the CKAN datastore (the file download itself sits behind a bot check)."""
    recs, off = [], 0
    while True:
        r = json.loads(get(f"{API}/datastore_search?resource_id={rid}&limit=5000&offset={off}"))["result"]
        recs += r["records"]
        off += 5000
        if off >= r.get("total", 0):
            break
    cols = [f["id"] for f in r["fields"] if f["id"] != "_id"]
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(recs)


OUT.mkdir(parents=True, exist_ok=True)
rows = []
for p in PACKAGES:
    meta = json.loads(get(f"{API}/package_show?id={p}"))["result"]
    d = OUT / p
    d.mkdir(exist_ok=True)
    for r in meta["resources"]:
        url = r.get("url", "")
        m = re.search(r"drive\.google\.com/drive/folders/([^/?]+)", url)
        if m:
            for fid, name in drive_folder(m.group(1)):
                f = d / name
                if not f.exists():
                    f.write_bytes(get(f"https://drive.google.com/uc?export=download&id={fid}"))
                rows.append({"package": p, "resource": name, "url": f"drive:{fid}", "file": str(f.relative_to(OUT)),
                             "bytes": f.stat().st_size})
        elif r.get("datastore_active"):
            f = d / (Path(urllib.parse.urlparse(url).path).stem + ".csv")
            if not f.exists():
                datastore_csv(r["id"], f)
            rows.append({"package": p, "resource": r.get("name", ""), "url": f"datastore:{r['id']}",
                         "file": str(f.relative_to(OUT)), "bytes": f.stat().st_size})
        else:
            print(f"  skipped (no datastore copy, not a Drive folder): {p} / {r.get('name', '')[:60]}")
    print(f"{p}: {sum(1 for x in rows if x['package'] == p)} files", flush=True)
with open(OUT / "manifest.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
print(f"saved {len(rows)} files to {OUT}")
