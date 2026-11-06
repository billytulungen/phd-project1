"""11_copernicus_damage_unit_a3.py (2026-10-05)
Damage counts per a3 unit from Copernicus EMS rapid-mapping grading (gis/07c_copernicus_ems_download.py).
Coverage is uneven: Palu 2018 (EMSR317) lists only damaged buildings (about 9,500 points) and damaged roads/bridges in
the mapped towns; Cianjur 2022 (EMSR641) maps all buildings but flags almost none as damaged from imagery (BNPB
reports 13,650 heavily damaged houses), and Lombok 2018 (EMSR304) has a handful of points. The file is therefore a
damage validation for Palu, not a census.

Output: 4. cleandata/copernicus_damage_unit_a3.csv (unit_id2005, code, bld_destroyed, bld_damaged, bld_possibly,
        bld_mapped, road_seg_damaged, road_seg_mapped, bridge_damaged)
"""
import zipfile
from pathlib import Path

import geopandas as gpd
import pandas as pd

ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
IN = ROOT / "00. input" / "copernicus_ems"
U = gpd.read_file(ROOT / "4. cleandata" / "peta_satuan_a3.gpkg")[["unit_id2005", "geometry"]].to_crs(4326)
DMG = {"Destroyed": "destroyed", "Damaged": "damaged", "Possibly damaged": "possibly"}

pts, roads = [], []
for z in sorted(IN.glob("*/*GRA*_vector.zip")):
    for n in zipfile.ZipFile(z).namelist():
        low = n.lower()
        if not low.endswith(".shp"):
            continue
        if "built_up_p" in low or "builtupp" in low:
            g = gpd.read_file(f"zip://{z}!{n}").to_crs(4326)
            pts.append(g.assign(code=z.parent.name)[["code", "damage_gra", "geometry"]])
        elif "transportation_l" in low or "transportationl" in low:
            g = gpd.read_file(f"zip://{z}!{n}").to_crs(4326)
            roads.append(g.assign(code=z.parent.name, kind="road")[["code", "kind", "damage_gra", "geometry"]])
        elif "transportation_p" in low:
            g = gpd.read_file(f"zip://{z}!{n}").to_crs(4326)
            roads.append(g.assign(code=z.parent.name, kind="bridge")[["code", "kind", "damage_gra", "geometry"]])
P = pd.concat(pts, ignore_index=True).drop_duplicates(subset=["code", "geometry"])
R = pd.concat(roads, ignore_index=True)
P = gpd.GeoDataFrame(P, crs=4326).sjoin(U, predicate="within", how="inner")
R = gpd.GeoDataFrame(R, crs=4326)
R["geometry"] = R.geometry.representative_point()
R = R.sjoin(U, predicate="within", how="inner")
P["g"] = P.damage_gra.map(DMG).fillna("none")
b = P.pivot_table(index=["unit_id2005", "code"], columns="g", values="damage_gra", aggfunc="size", fill_value=0)
b = b.reindex(columns=["destroyed", "damaged", "possibly", "none"], fill_value=0).add_prefix("bld_")
b["bld_mapped"] = b.sum(axis=1)
rd = R[R.kind == "road"].assign(dm=lambda x: x.damage_gra.isin(list(DMG)))
r = rd.groupby(["unit_id2005", "code"]).agg(road_seg_damaged=("dm", "sum"), road_seg_mapped=("dm", "size"))
br = R[(R.kind == "bridge") & R.damage_gra.isin(list(DMG))].groupby(["unit_id2005", "code"]).size().rename("bridge_damaged")
out = b.join(r, how="outer").join(br, how="outer").fillna(0).reset_index()
op = ROOT / "4. cleandata" / "copernicus_damage_unit_a3.csv"
out.to_csv(op, index=False)
print(out.groupby("code")[["bld_destroyed", "bld_damaged", "bld_possibly", "bld_mapped", "road_seg_damaged",
                           "bridge_damaged"]].sum().to_string())
print(f"saved {op}: {len(out):,} unit-activation rows, {out.unit_id2005.nunique():,} units")
