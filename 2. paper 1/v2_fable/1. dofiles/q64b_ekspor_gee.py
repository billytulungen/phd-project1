"""
q64b_ekspor_gee.py  (v2_fable; deviations D226/D226a, logged BEFORE this code; satellite outcomes, no estimation)
------------------
Zonal statistics of granular satellite products for the D226 village panel, computed on Google Earth Engine
(project phd-project-461911) and exported as CSV to Google Drive folder `paper1_satelit_d226` (Billy's request).
Only geometry with random IDs (q64a poligon_rid.gpkg) is sent; no BPS code leaves the laptop. No asset is stored.
Products (band names <product>_<variable>_<year>):
  ob  : Open Buildings 2.5D Temporal v1, 2016-2023 (annual mosaic per calendar year): cnt = sum of
        building_fractional_count (pyramid mean at 10 m x 400; D226a validation), hcnt = sum of height x count,
        n = valid 10 m pixels
  glc : GLC_FCS30D annual, 2012-2022 (b13..b23): shares x100 of impervious (190), cropland (10, 11, 12, 20),
        forest (51-92); n = valid 30 m pixels
  gfc : Hansen GFC v1.13: tree-cover loss in year t (lossyear == t-2000) as share x100 of village area, 2012-2025;
        tc30 = share x100 with treecover2000 >= 30 (time-invariant)
  vnl : VIIRS VNL v2.1 annual, 2013-2021 (first image in the EE collection is 2013): mean average_masked radiance; n = valid pixels
Modes: --test (20 polygons, getInfo, no export) | --export (start Drive export tasks) | --status (list tasks)
Output: Drive/paper1_satelit_d226/q64b_<product>_k<chunk>.csv; 3. temp/q64a/q64b_tugas.csv; 2. log/q64b_ekspor_gee.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/q64b_ekspor_gee.py" --test
"""
import json
import sys
from pathlib import Path

import ee
import geopandas as gpd
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import p73_umum as U  # noqa: E402

K = U.K
V2 = HERE.parent
TEMP = V2 / "3. temp" / "q64a"
log = K.get_log("q64b_ekspor_gee")
PROJECT = "phd-project-461911"
FOLDER = "paper1_satelit_d226"
MAX_CHUNK_BYTES = 3_000_000          # GeoJSON payload per request, well under the EE request limit
TILE_SCALE = 4
MODE = sys.argv[1] if len(sys.argv) > 1 else "--test"
log.info(f"# q64b started (D226/D226a), mode {MODE}")
ee.Initialize(project=PROJECT)

OB_YEARS, GLC_YEARS, GFC_YEARS, VNL_YEARS = range(2016, 2024), range(2012, 2023), range(2012, 2026), range(2013, 2022)
CROP, FOREST = [10, 11, 12, 20], [51, 52, 61, 62, 71, 72, 81, 82, 91, 92]


def ob_image() -> ee.Image:
    """Open Buildings: per-year count (x400 at 10 m), height x count, valid-pixel indicator."""
    col = ee.ImageCollection("GOOGLE/Research/open-buildings-temporal/v1")
    bands = []
    for y in OB_YEARS:
        m = col.filterDate(f"{y}-01-01", f"{y + 1}-01-01").mosaic()
        c = m.select("building_fractional_count").multiply(400.0)
        bands += [c.rename(f"ob_cnt_{y}"), c.multiply(m.select("building_height")).rename(f"ob_hcnt_{y}"),
                  c.mask().gt(0).rename(f"ob_n_{y}")]
    return ee.Image.cat(bands)


def glc_image() -> ee.Image:
    """GLC_FCS30D: per-year class shares x100 and valid-pixel indicator (b1 = 2000)."""
    glc = ee.ImageCollection("projects/sat-io/open-datasets/GLC-FCS30D/annual").mosaic()
    bands = []
    for y in GLC_YEARS:
        b = glc.select(f"b{y - 1999}")
        v = b.gt(0).And(b.lt(250))
        bands += [b.eq(190).multiply(100).updateMask(v).rename(f"glc_imp_{y}"),
                  b.remap(CROP, [1] * len(CROP), 0).multiply(100).updateMask(v).rename(f"glc_crop_{y}"),
                  b.remap(FOREST, [1] * len(FOREST), 0).multiply(100).updateMask(v).rename(f"glc_for_{y}"),
                  v.rename(f"glc_n_{y}")]
    return ee.Image.cat(bands)


def gfc_image() -> ee.Image:
    """Hansen v1.13: loss in year t (share x100 of land), baseline tree cover >= 30 share x100."""
    h = ee.Image("UMD/hansen/global_forest_change_2025_v1_13")
    land = h.select("datamask").eq(1)
    ly = h.select("lossyear")
    bands = [ly.eq(y - 2000).multiply(100).updateMask(land).rename(f"gfc_loss_{y}") for y in GFC_YEARS]
    bands += [h.select("treecover2000").gte(30).multiply(100).updateMask(land).rename("gfc_tc30"),
              land.rename("gfc_n")]
    return ee.Image.cat(bands)


def vnl_image() -> ee.Image:
    """VIIRS VNL v2.1 annual average_masked radiance."""
    col = ee.ImageCollection("NOAA/VIIRS/DNB/ANNUAL_V21")
    bands = []
    for y in VNL_YEARS:
        a = col.filterDate(f"{y}-01-01", f"{y + 1}-01-01").first().select("average_masked")
        bands += [a.rename(f"vnl_rad_{y}"), a.mask().gt(0).rename(f"vnl_n_{y}")]
    return ee.Image.cat(bands)


# (image, scale m, reducer); sums for counts, means for shares
PROD = {
    "ob": (ob_image, 10, "sum"),
    "glc": (glc_image, 30, "mean"),
    "gfc": (gfc_image, 30, "mean"),
    "vnl": (vnl_image, 463.83, "mean"),
}


def reducer(kind: str) -> ee.Reducer:
    """Sum or mean, plus nothing else (valid-pixel indicators are reduced with the same reducer)."""
    return ee.Reducer.sum() if kind == "sum" else ee.Reducer.mean()


def chunks(gdf: gpd.GeoDataFrame) -> list:
    """Split polygons into GeoJSON chunks under MAX_CHUNK_BYTES."""
    out, cur, size = [], [], 0
    for rec in json.loads(gdf[["rid", "geometry"]].to_json(drop_id=True))["features"]:
        b = len(json.dumps(rec))
        if cur and size + b > MAX_CHUNK_BYTES:
            out.append(cur)
            cur, size = [], 0
        cur.append(rec)
        size += b
    out.append(cur)
    return out


geo = gpd.read_file(TEMP / "poligon_rid.gpkg")
assert geo.crs.to_epsg() == 4326 and geo.rid.is_unique and "code2011" not in geo.columns
CH = chunks(geo)
log.info(f"polygons {len(geo):,}; chunks {len(CH)} (sizes {[len(c) for c in CH]})")
assert sum(len(c) for c in CH) == len(geo)

if MODE == "--test":
    fc = ee.FeatureCollection(CH[0][:20])
    for k, (fn, sc, kind) in PROD.items():
        r = fn().reduceRegions(fc, reducer(kind), scale=sc, crs="EPSG:4326", tileScale=TILE_SCALE)
        f0 = r.getInfo()["features"]
        if k == "ob":
            P = pd.DataFrame([f["properties"] for f in f0])
            log.info(f"TEST ob over 20 polygons: share cnt_2023 > 0 {(P.ob_cnt_2023 > 0).mean():.2f}; "
                     f"median cnt_2023 {P.ob_cnt_2023.median():.1f}; median n_2023 {P.ob_n_2023.median():.0f}; "
                     f"median cnt 2016 {P.ob_cnt_2016.median():.1f}")
        log.info(f"TEST {k}: {len(f0[0]['properties'])} properties; first feature sample "
                 f"{ {kk: (round(v, 3) if isinstance(v, float) else v) for kk, v in list(f0[0]['properties'].items())[:8]} }")
    # Palu block: OB count in EPSG:4326 at 10 m equals the D226a validation (~25,200)
    aoi = ee.Geometry.Rectangle([119.86, -0.91, 119.88, -0.89])
    v = ob_image().select("ob_cnt_2023").reduceRegion(ee.Reducer.sum(), aoi, scale=10, crs="EPSG:4326",
                                                      maxPixels=1e9).getInfo()
    log.info(f"CHECK OB Palu block 2023 count in EPSG:4326 at 10 m: {v} (validation native 25,217)")
    assert abs(v["ob_cnt_2023"] / 25216.6 - 1) < 0.02, "OB count method"

elif MODE == "--export":
    T = []
    for k, (fn, sc, kind) in PROD.items():
        img = fn()
        sel = ["rid"] + img.bandNames().getInfo()
        for i, c in enumerate(CH):
            r = img.reduceRegions(ee.FeatureCollection(c), reducer(kind), scale=sc, crs="EPSG:4326", tileScale=TILE_SCALE)
            name = f"q64b_{k}_k{i:02d}"
            t = ee.batch.Export.table.toDrive(collection=r, description=name, folder=FOLDER, fileNamePrefix=name,
                                              fileFormat="CSV", selectors=sel)
            t.start()
            T.append(dict(product=k, chunk=i, n=len(c), task=name, id=t.id))
            log.info(f"started {name} ({len(c)} polygons) id {t.id}")
    pd.DataFrame(T).to_csv(TEMP / "q64b_tugas.csv", index=False)
    log.info(f"{len(T)} export tasks started -> Drive/{FOLDER}")

elif MODE == "--status":
    T = pd.read_csv(TEMP / "q64b_tugas.csv")
    st = {s["id"]: s for s in ee.data.getTaskList() if s.get("id") in set(T.id)}
    T["state"] = T.id.map(lambda i: st.get(i, {}).get("state", "?"))
    T["err"] = T.id.map(lambda i: st.get(i, {}).get("error_message", ""))
    log.info(f"states: {T.state.value_counts().to_dict()}")
    for _, r in T[T.state == "FAILED"].iterrows():
        log.info(f"FAILED {r.task}: {r.err[:200]}")
log.info("# done")
