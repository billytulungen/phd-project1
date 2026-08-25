"""
zz_check_shakemap_availability.py
=================================
Which earthquakes have a ShakeMap at USGS that this project does not have on disk?

WHY
The cohort variable is built only from events with a local ShakeMap raster.
Coverage is zero for 1990-1999 while the USGS catalogue lists 224 events at
M>=6.0 in that decade, several of them major (Flores 1992 M7.8, Biak 1996 M8.1).
A screening model calibrated on the 1,427 events that do have rasters puts the
expected number of unseen MMI>=VI events at ~38 for the 1990s and ~0 afterwards.
Before choosing between downloading historical ShakeMaps, moving to a
GMPE-predicted exposure measure, or restricting the analysis window, we need to
know which of the missing events actually HAVE a ShakeMap to download.

METHOD
Query ComCat in BULK with `producttype=shakemap` rather than asking about each
event individually: one request per year returns every catalogue event that
carries a ShakeMap product. Thousands of single-event lookups would be slower,
ruder to the service, and no more informative. The bbox, magnitude floor and
pagination convention are copied from fetch_usgs_catalog.py (lines 75-78, 116-118)
so this is measured over the same region the catalogue was built for.

Then compare three sets:
  A: events with a ShakeMap product at USGS
  B: events with a raster on local disk (from mmi_event_native_b2005.csv)
  A \\ B = downloadable and currently missing  <- the actionable set

Read-only: queries the public FDSN endpoint, downloads nothing, writes one CSV.

Output: 5. output/tables/shakemap_availability_audit.csv
"""

import os
import sys
import time
import logging
from pathlib import Path

import requests
import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s",
                    datefmt="%H:%M:%S")
log = logging.getLogger(__name__)

ROOT = Path(os.environ.get("PROJECT_ROOT", "/Users/billytulungen/PhD Project/2. paper 1"))
EV = ROOT / "3. temp/mmi_event_native_b2005.csv"
CAT = ROOT / "00. rawdata/Earthquake/usgs_earthquakes_indonesia.csv"
OUT = ROOT / "5. output/tables/shakemap_availability_audit.csv"

API = "https://earthquake.usgs.gov/fdsnws/event/1/query"
BBOX = dict(minlatitude=-15, maxlatitude=10, minlongitude=90, maxlongitude=145)
MAG_MIN = 5.0          # below this an event cannot realistically reach MMI VI on land
YEARS = range(1990, 2025)
TIMEOUT = 60
PAUSE = 0.4            # be polite to the service


def fetch_year(year: int, session: requests.Session) -> pd.DataFrame:
    params = {
        **BBOX,
        "format": "geojson",
        "starttime": f"{year}-01-01T00:00:00",
        "endtime": f"{year}-12-31T23:59:59",
        "minmagnitude": MAG_MIN,
        "producttype": "shakemap",
        "orderby": "time",
    }
    for attempt in range(4):
        try:
            r = session.get(API, params=params, timeout=TIMEOUT)
            if r.status_code == 404:      # no matching events
                return pd.DataFrame(columns=["id", "year", "mag", "place"])
            r.raise_for_status()
            feats = r.json().get("features", [])
            rows = [{"id": f.get("id"),
                     "year": year,
                     "mag": (f.get("properties") or {}).get("mag"),
                     "place": (f.get("properties") or {}).get("place")}
                    for f in feats]
            return pd.DataFrame(rows)
        except Exception as e:                      # noqa: BLE001 - retry any transport error
            if attempt == 3:
                log.error(f"  {year}: giving up after 4 attempts ({e})")
                return pd.DataFrame(columns=["id", "year", "mag", "place"])
            time.sleep(2 * (attempt + 1))
    return pd.DataFrame(columns=["id", "year", "mag", "place"])


def main():
    log.info("local rasters on disk ...")
    ev = pd.read_csv(EV, usecols=["event_id"])
    have = set(ev["event_id"].astype(str).unique())
    log.info(f"  {len(have):,} events with a local raster")

    log.info("catalogue (for magnitudes of events USGS has but we do not) ...")
    cat = pd.read_csv(CAT, low_memory=False, usecols=["id", "time", "mag", "depth", "place"])
    cat["id"] = cat["id"].astype(str)
    catmag = cat.set_index("id")[["mag", "depth", "place"]]

    session = requests.Session()
    frames = []
    log.info(f"querying ComCat for ShakeMap products, {YEARS.start}-{YEARS.stop - 1} ...")
    for y in YEARS:
        df = fetch_year(y, session)
        frames.append(df)
        log.info(f"  {y}: {len(df):4d} events carry a ShakeMap")
        time.sleep(PAUSE)

    usgs = pd.concat(frames, ignore_index=True)
    usgs["id"] = usgs["id"].astype(str)
    usgs = usgs.drop_duplicates(subset="id")
    log.info(f"total events with a ShakeMap at USGS (M>={MAG_MIN}): {len(usgs):,}")

    usgs["on_disk"] = usgs["id"].isin(have)
    missing = usgs[~usgs["on_disk"]].copy()
    missing = missing.join(catmag, on="id", rsuffix="_cat")
    missing["mag"] = missing["mag"].fillna(missing.get("mag_cat"))

    def bucket(y):
        return "1990-1999" if y <= 1999 else ("2000-2009" if y <= 2009 else "2010-2024")

    usgs["period"] = usgs["year"].map(bucket)
    missing["period"] = missing["year"].map(bucket)

    print("\n" + "=" * 78)
    print("SHAKEMAP AVAILABLE AT USGS BUT NOT ON DISK")
    print("=" * 78)
    print(f"{'period':<12}{'USGS has':>10}{'on disk':>10}{'MISSING':>10}"
          f"{'miss M>=6':>11}{'miss M>=7':>11}")
    rows = []
    for p in ["1990-1999", "2000-2009", "2010-2024"]:
        u = usgs[usgs.period == p]
        m = missing[missing.period == p]
        m6 = int((m["mag"] >= 6.0).sum())
        m7 = int((m["mag"] >= 7.0).sum())
        print(f"{p:<12}{len(u):>10,}{int(u.on_disk.sum()):>10,}{len(m):>10,}{m6:>11,}{m7:>11,}")
        rows.append({"period": p, "usgs_has_shakemap": len(u),
                     "on_disk": int(u.on_disk.sum()), "missing": len(m),
                     "missing_M6plus": m6, "missing_M7plus": m7})

    print("\nlargest downloadable events currently missing:")
    top = missing.sort_values("mag", ascending=False).head(25)[
        ["id", "year", "mag", "depth", "place"]]
    with pd.option_context("display.width", 200, "display.max_colwidth", 46):
        print(top.to_string(index=False, na_rep="?",
                            formatters={"depth": lambda v: "?" if pd.isna(v) else f"{v:.0f}"}))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(OUT, index=False)
    missing.sort_values(["year", "mag"], ascending=[True, False]).to_csv(
        OUT.with_name("shakemap_missing_downloadable.csv"), index=False)
    print(f"\nSummary : {OUT}")
    print(f"Full list: {OUT.with_name('shakemap_missing_downloadable.csv')}")


if __name__ == "__main__":
    main()
