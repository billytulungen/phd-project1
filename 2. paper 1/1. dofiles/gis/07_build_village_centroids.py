#!/usr/bin/env python3
"""
07_build_village_centroids.py - one representative point per id_parent_2005 village.

WHY THIS FILE EXISTS. Until 2026-09-21 `3. temp/village_centroids_p2005.csv`
had no producer anywhere in the live tree, although every spatial result reads
it: Conley SEs (08_conley_fwl_export -> gis/08_conley_kdtree), the SUTVA donut
(08_sutva_export), displacement rings (08_displacement_export), the NDIS
spillover (08_ndis_export), the spatial placebo (gis/11_build_spatial_
randomization) and the local calipers (gis/12_build_local_calipers). The
deposit's DATA_AVAILABILITY.md already named this script as the producer; the
script did not exist. It was reconstructed from the file itself: the 72,744
coordinates on disk coincide to the millimetre with
`GeoSeries.representative_point()` of the 2005-anchored polygons (verified
2026-09-21 on all rows; plain centroids are off by a median 243 m), so that is
the construction used here.

Input : 3. temp/peta_desa_2005.gpkg, layer peta_desa_2005 (master step A.4,
        built by gis/build_peta_2005_from2014.py; key id_parent_2005, EPSG:4326)
Output: 3. temp/village_centroids_p2005.csv  (id_parent_2005, lon, lat)

The point is guaranteed to lie inside the polygon (a centroid of a concave or
multi-part village need not), which is what the KD-tree distance code assumes.
Coordinates are geographic (EPSG:4326), as every consumer expects.

The file carries the BPS village identifier and is therefore confidential-
derived: it is rebuilt here, never redistributed.

Usage:  python3 07_build_village_centroids.py [--out PATH]
        PROJECT_ROOT env var overrides the project root; --out redirects the
        output (used for verification against an existing file).
"""
import argparse
import logging
import os
import sys
from pathlib import Path

import geopandas as gpd
import pandas as pd

ROOT = Path(os.environ.get("PROJECT_ROOT", "/Users/billytulungen/PhD Project/2. paper 1"))
GPKG = ROOT / "3. temp/peta_desa_2005.gpkg"
LAYER = "peta_desa_2005"
KEY = "id_parent_2005"
OUT_DEFAULT = ROOT / "3. temp/village_centroids_p2005.csv"

ap = argparse.ArgumentParser()
ap.add_argument("--out", default=str(OUT_DEFAULT))
args = ap.parse_args()
OUT = Path(args.out)

(ROOT / "2. log").mkdir(exist_ok=True)
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s  %(levelname)-7s %(message)s", datefmt="%H:%M:%S",
    handlers=[logging.FileHandler(ROOT / "2. log/07_build_village_centroids.log", mode="w"),
              logging.StreamHandler(sys.stdout)])
log = logging.getLogger(__name__)

if not GPKG.exists():
    log.error(f"input missing: {GPKG}  (run master step A.4 / gis/build_peta_2005_from2014.py first)")
    sys.exit(2)

peta = gpd.read_file(GPKG, layer=LAYER)
log.info(f"[load] {len(peta):,} polygons from {GPKG.name}:{LAYER}  crs={peta.crs}")
if peta.crs is None:
    peta = peta.set_crs("EPSG:4326")
elif peta.crs.to_epsg() != 4326:
    peta = peta.to_crs("EPSG:4326")
peta[KEY] = peta[KEY].astype(str).str.strip().str.zfill(10)

bad = peta.geometry.isna() | peta.geometry.is_empty
if bad.any():
    log.warning(f"[geom] {int(bad.sum())} null/empty geometries dropped")
    peta = peta[~bad]
if peta[KEY].duplicated().any():
    n = int(peta[KEY].duplicated().sum())
    log.error(f"[key] {n} duplicate {KEY} values in the boundary file; the map must be one row per village")
    sys.exit(3)

pt = peta.geometry.representative_point()
out = pd.DataFrame({KEY: peta[KEY].values, "lon": pt.x.values, "lat": pt.y.values})

# sanity: Indonesia's bounding box, generous
if not (out.lon.between(94, 142).all() and out.lat.between(-12, 7).all()):
    log.error("[bbox] coordinates outside the Indonesian bounding box; CRS handling is wrong")
    sys.exit(4)

OUT.parent.mkdir(parents=True, exist_ok=True)
out.to_csv(OUT, index=False)
log.info(f"[write] {OUT}  rows={len(out):,}  unique ids={out[KEY].nunique():,}")
log.info(f"[bbox]  lon [{out.lon.min():.4f}, {out.lon.max():.4f}]  lat [{out.lat.min():.4f}, {out.lat.max():.4f}]")
