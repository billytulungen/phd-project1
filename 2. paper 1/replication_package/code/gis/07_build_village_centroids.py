"""
07_build_village_centroids.py

Build village centroid coordinates (lon, lat) per 2005-parent boundary from the
Peta Desa boundary layer. These centroids feed the spatial-HAC (Conley) and the
spatial-randomization placebo do-files.

Input  : $PROJECT_ROOT/3. temp/peta_desa_2005.gpkg  (layer peta_desa_2005,
          key id_parent_2005, EPSG:4326; a Tier-A GIS product from build_peta)
Output : $PROJECT_ROOT/3. temp/village_centroids_p2005.csv  (id_parent_2005, lon, lat)

The id_parent_2003-keyed analogue (village_centroids_2003.csv), read by the
legacy Conley export, is the same construction on the 2003-vintage boundary
layer; the two anchors are unit-equivalent, so the spatial-HAC result is
anchor-invariant (see DATA_AVAILABILITY.md).

Portable: set PROJECT_ROOT (env) or edit the fallback below.
"""
import os
from pathlib import Path
import geopandas as gpd
import pandas as pd

ROOT = Path(os.environ.get("PROJECT_ROOT",
                           "/Users/billytulungen/PhD Project/2. paper 1"))
GPKG = ROOT / "3. temp" / "peta_desa_2005.gpkg"
OUT  = ROOT / "3. temp" / "village_centroids_p2005.csv"

def main():
    peta = gpd.read_file(GPKG, layer="peta_desa_2005")
    if peta.crs is None:
        peta = peta.set_crs("EPSG:4326")
    elif peta.crs.to_epsg() != 4326:
        peta = peta.to_crs("EPSG:4326")

    # keep valid, non-empty geometries
    peta = peta[peta.geometry.notna() & ~peta.geometry.is_empty & peta.geometry.is_valid].copy()

    # one polygon per id_parent_2005 (union), then a point guaranteed inside it
    dissolved = peta.dissolve(by="id_parent_2005")
    pts = dissolved.geometry.representative_point()

    out = pd.DataFrame({
        "id_parent_2005": dissolved.index.astype(str),
        "lon": pts.x.values,
        "lat": pts.y.values,
    })
    OUT.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(OUT, index=False)
    print(f"wrote {OUT}  ({len(out):,} parents)")

if __name__ == "__main__":
    main()
