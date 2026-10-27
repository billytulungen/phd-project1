"""
build_peta_native_from2014.py
=============================
Year-generic native village-boundary map. Back-casts the accurate BPS 2014
shapefile onto the village identity of a chosen anchor year, with a layered
fill and province validation at every layer.

Usage:
    python3 "1. dofiles/gis/build_peta_native_from2014.py" 2008
    (valid anchor: 2003, 2005, 2008, 2011)

Generalizes build_peta_2005_from2014.py. What varies by anchor year is the BPS
MFD column carrying the anchor identity and which lineage file holds it:

    anchor  column      lineage source            L0 reach (measured 2026-08-10)
    2003    id2003      village_crosswalk_1998_2013   84.1%
    2005    id2005      village_crosswalk_1998_2013   91.0%
    2008    idpodes     village_crosswalk_1998_2013   97.8%
    2011    id2011_1    village_crosswalk_2010_2015   97.8%

("reach" = share of that wave's PODES village codes that both appear in the
anchor column and chain to a polygon surviving in the 2014 shapefile.)

Layers, highest accuracy first:
  L0  native anchor   : 2014 polygons dissolved by the anchor MFD column
  L1  MFD alt-vintage : anchor codes missed by L0 are looked up in the other MFD
                        id columns and borrow that row's 2014 polygon. PODES
                        iddesa_gab rosters mix code vintages, so this recovers
                        real villages, not noise. Province-validated.
  L2  chain crosswalk : remaining codes filled through chain_crosswalk_to_<Y>,
                        which carries the fuzzy and manual tiers the raw MFD
                        columns do not. Province-validated.
  L3  parent-2003     : last resort, borrow the peta_desa_2003 polygon of the
                        code's 2003 ancestor. Province-validated.

Input:
  - 00. rawdata/Map Indonesia (village)/Batas Desa BPS 2014/Batas_Desa_Terbaru_2014_BPS.shp
  - 00. rawdata/Crosswalks/village_crosswalk_1998_2013/*.dbf
  - 00. rawdata/Crosswalks/village_crosswalk_2010_2015/*.dbf
  - 00. rawdata/PODES/PODES <Y>/podes<Y>_iddesa_gab.csv
  - 00. rawdata/PODES/PODES 2021/podes21_desa_1.dta          (GPS validation)
  - 3. temp/chain_crosswalk_to_<Y>.csv                        (L2)
  - 3. temp/chain_crosswalk_to_2003.csv                       (L3 mapping)
  - 4. cleandata/peta_desa_2003.gpkg                               (L3 geometry)
Output:
  - 4. cleandata/peta_desa_<Y>.gpkg   (key = id_parent_<Y>, plus a `source` column)
"""

import os
import glob
import logging
import sys
import time
import warnings
from pathlib import Path

import geopandas as gpd
import pandas as pd
from pyogrio import read_dataframe
from shapely.geometry import Point
from shapely.validation import make_valid

warnings.filterwarnings("ignore")

VALID_ANCHORS = {"2003", "2005", "2008", "2011"}
ANCHOR = sys.argv[1] if len(sys.argv) > 1 else ""
if ANCHOR not in VALID_ANCHORS:
    raise SystemExit(f"Usage: build_peta_native_from2014.py <{'|'.join(sorted(VALID_ANCHORS))}>")

PROJECT_ROOT = Path(os.environ.get("PROJECT_ROOT", "/Users/billytulungen/PhD Project/2. paper 1"))
LOG_FILE = PROJECT_ROOT / f"2. log/build_peta_native_{ANCHOR}.log"
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S",
    handlers=[logging.FileHandler(LOG_FILE, mode="w", encoding="utf-8"),
              logging.StreamHandler()])
log = logging.getLogger()

SHP_2014 = PROJECT_ROOT / "00. rawdata/Map Indonesia (village)/Batas Desa BPS 2014/Batas_Desa_Terbaru_2014_BPS.shp"
DBF98    = PROJECT_ROOT / "00. rawdata/Crosswalks/village_crosswalk_1998_2013"
DBF10    = PROJECT_ROOT / "00. rawdata/Crosswalks/village_crosswalk_2010_2015"
PODESA   = PROJECT_ROOT / f"00. rawdata/PODES/PODES {ANCHOR}/podes{ANCHOR}_iddesa_gab.csv"
PODES21  = PROJECT_ROOT / "00. rawdata/PODES/PODES 2021/podes21_desa_1.dta"
CHAIN_A  = PROJECT_ROOT / f"3. temp/chain_crosswalk_to_{ANCHOR}.csv"
CHAIN_03 = PROJECT_ROOT / "3. temp/chain_crosswalk_to_2003.csv"
PETA2003 = PROJECT_ROOT / "4. cleandata/peta_desa_2003.gpkg"
OUT_GPKG = PROJECT_ROOT / f"4. cleandata/peta_desa_{ANCHOR}.gpkg"

CRS = 4326
KEY = f"id_parent_{ANCHOR}"
COLS = [KEY, "prov_kode", "kab_kode", "nm_prov", "nm_kab", "nm_kec", "nm_desa", "source", "geometry"]

# anchor column, its lineage file, and the alt columns L1 may borrow from
ANCHOR_COL = {"2003": "id2003", "2005": "id2005", "2008": "idpodes", "2011": "id2011_1"}[ANCHOR]
ANCHOR_SRC = "dbf10" if ANCHOR == "2011" else "dbf98"
ALT_COLS = {
    "2003": ["id2002", "id2005", "idpodes", "idpodes11"],
    "2005": ["id2003", "idpodes11", "idpodes", "id2002"],
    "2008": ["idpodes11", "id2005", "id2003", "id2011_1"],
    "2011": ["idpodes11", "idpodes", "id2012_1", "id2010_1"],
}[ANCHOR]

# minimum acceptable cumulative coverage. 2003 sits lower because the 2014 map is
# eleven years downstream of its identity; the floor is set from the measured L0
# reach plus the fill layers, not copied across years.
MIN_COVERAGE = {"2003": 0.90, "2005": 0.94, "2008": 0.96, "2011": 0.96}[ANCHOR]


def is_desa(s: pd.Series) -> pd.Series:
    """A 10-digit BPS code that identifies a village, not a kecamatan aggregate."""
    return (s.str.len() == 10) & (s.str[7:10] != "000") & (s != "0000000000")


def load_dbf_dir(path: Path, wanted: list) -> pd.DataFrame:
    """Stack every province DBF in a folder, keeping whichever wanted columns exist."""
    frames = []
    for f in sorted(glob.glob(str(path / "*.dbf"))):
        d = read_dataframe(f, read_geometry=False)
        d.columns = [c.lower() for c in d.columns]
        if "id_podes11" in d.columns:
            d = d.rename(columns={"id_podes11": "idpodes11"})
        keep = [c for c in wanted if c in d.columns]
        if "id2013_1" not in keep:
            continue
        frames.append(d[keep].astype(str))
    out = pd.concat(frames, ignore_index=True)
    for c in out.columns:
        out[c] = out[c].str.strip().str.zfill(10)
    for c in wanted:
        if c not in out.columns:
            out[c] = ""
    return out


t0 = time.time()
log.info("=" * 74)
log.info(f"build_peta_native_from2014.py   ANCHOR = {ANCHOR}")
log.info(f"  anchor column = {ANCHOR_COL}   lineage = {ANCHOR_SRC}")
log.info(f"  L1 alt columns = {ALT_COLS}")
log.info(f"  coverage floor = {MIN_COVERAGE:.0%}")
log.info("=" * 74)

# ── anchor-year PODES universe ────────────────────────────────────────────────
pA = pd.read_csv(PODESA, dtype=str)
idc = [c for c in pA.columns if "iddesa" in c.lower()][0]
uAs = pA[idc].astype(str).str.strip().str.zfill(10)
UA = set(uAs[is_desa(uAs)])
log.info(f"PODES {ANCHOR} universe: {len(UA):,}")

# ══ STEP 1: 2014 shapefile ════════════════════════════════════════════════════
log.info("\nSTEP 1: Load BPS 2014 shapefile")
shp = gpd.read_file(SHP_2014)
if shp.crs is None:
    shp = shp.set_crs(f"EPSG:{CRS}")
elif shp.crs.to_epsg() != CRS:
    shp = shp.to_crs(f"EPSG:{CRS}")
n_inv = (~shp.geometry.is_valid).sum()
if n_inv:
    shp["geometry"] = shp.geometry.apply(
        lambda g: make_valid(g) if g is not None and not g.is_valid else g)
shp["id_shp"]  = shp["ID2013"].astype(str).str.strip().str.zfill(10)
shp["nm_prov"] = shp["PROVINSI"].astype(str).str.strip()
shp["nm_kab"]  = shp["KABKOT"].astype(str).str.strip()
shp["nm_kec"]  = shp["KECAMATAN"].astype(str).str.strip()
shp["nm_desa"] = shp["DESA"].astype(str).str.strip()
POLY13 = set(shp["id_shp"])
log.info(f"  Polygons: {len(shp):,} (fixed {n_inv} invalid) | unique ID2013: {len(POLY13):,}")

# ══ STEP 2: MFD lineage lookups ═══════════════════════════════════════════════
log.info("\nSTEP 2: Build MFD vintage lookups")
mfd98 = load_dbf_dir(DBF98, ["id2002", "id2003", "id2005", "idpodes",
                             "idpodes11", "id2011_1", "id2013_1"])
mfd10 = load_dbf_dir(DBF10, ["id2010_1", "id2011_1", "id2012_1",
                             "idpodes14", "id2013_1"])
mfd98 = mfd98[is_desa(mfd98["id2013_1"])]
mfd10 = mfd10[is_desa(mfd10["id2013_1"])]
log.info(f"  1998-2013 rows: {len(mfd98):,} | 2010-2015 rows: {len(mfd10):,}")

mfd_anchor = mfd10 if ANCHOR_SRC == "dbf10" else mfd98
# the alt-column pool is the union of both files, aligned on id2013_1
mfd_alt = pd.concat(
    [mfd98[[c for c in ["id2013_1"] + ALT_COLS if c in mfd98.columns]],
     mfd10[[c for c in ["id2013_1"] + ALT_COLS if c in mfd10.columns]]],
    ignore_index=True)
for c in ALT_COLS:
    if c not in mfd_alt.columns:
        mfd_alt[c] = ""
mfd_alt = mfd_alt.fillna("")

def dissolve_layer(assign: pd.DataFrame, label: str) -> gpd.GeoDataFrame:
    """assign: columns id_shp, KEY -> dissolved polygons carrying attributes."""
    if not len(assign):
        return gpd.GeoDataFrame(columns=COLS, crs=f"EPSG:{CRS}")
    s = shp.merge(assign[["id_shp", KEY]], on="id_shp", how="inner")
    if not len(s):
        return gpd.GeoDataFrame(columns=COLS, crs=f"EPSG:{CRS}")
    s["prov_kode"] = s[KEY].str[:2]
    s["kab_kode"]  = s[KEY].str[:4]
    g = s.dissolve(by=KEY, as_index=False,
                   aggfunc={"prov_kode": "first", "kab_kode": "first",
                            "nm_prov": "first", "nm_kab": "first",
                            "nm_kec": "first", "nm_desa": "first"})
    g["source"] = label
    return g

# ══ STEP 3: L0, native anchor dissolve ═══════════════════════════════════════
log.info(f"\nSTEP 3: L0 native {ANCHOR_COL}")
lk = mfd_anchor[is_desa(mfd_anchor[ANCHOR_COL])].drop_duplicates("id2013_1")[["id2013_1", ANCHOR_COL]]
lk = lk.rename(columns={"id2013_1": "id_shp", ANCHOR_COL: KEY})
L0 = dissolve_layer(lk, "L0_native")
covered = set(L0[KEY]) & UA
log.info(f"  L0 polygons: {len(L0):,}  | covers {len(covered):,} PODES-{ANCHOR} "
         f"({len(covered)/len(UA)*100:.1f}%)")

# ══ STEP 4: L1, MFD alt-vintage fill (province-validated) ════════════════════
log.info("\nSTEP 4: L1 MFD alt-vintage fill")
missing = UA - set(L0[KEY])
rows = []
for prio, col in enumerate(ALT_COLS):
    m = mfd_alt[is_desa(mfd_alt[col]) & mfd_alt["id2013_1"].isin(POLY13)][[col, "id2013_1"]].copy()
    m = m[m[col].isin(missing)]
    # Province validation alone is far too weak here. Audited on the 2011 anchor:
    # of 267 L1 fills, only 61.8% carried the same village name as the polygon
    # they borrowed and 50.6% sat in a different kecamatan. BPS resequences codes
    # between vintages, so the same 10 digits can denote different villages, and a
    # province gate cannot see that. Requiring the kecamatan prefix (first 7
    # digits) to agree removes the resequencing cases while keeping genuine
    # split-off children, which stay inside their parent's kecamatan.
    m = m[m[col].str[:7] == m["id2013_1"].str[:7]]          # kecamatan validation
    m = m.rename(columns={col: KEY, "id2013_1": "id_shp"})
    m["prio"] = prio
    rows.append(m)
    missing = missing - set(m[KEY])
asg = pd.concat(rows, ignore_index=True) if rows else pd.DataFrame(columns=[KEY, "id_shp", "prio"])
if len(asg):
    best = asg.sort_values("prio").drop_duplicates([KEY, "id_shp"])
    best = best.merge(best.groupby(KEY)["prio"].min().rename("mp"), on=KEY)
    best = best[best["prio"] == best["mp"]]
else:
    best = asg
L1 = dissolve_layer(best, "L1_mfd_altvintage")
log.info(f"  L1 recovered: {len(L1):,} villages (kecamatan-validated)")

# ══ STEP 5: L2, chain-crosswalk fill (province-validated) ════════════════════
# The chain carries fuzzy and manual tiers the raw MFD columns do not. Route:
# anchor code <- wave-2014 PODES id (chain) <- id2013_1 (MFD 2010-2015) -> polygon.
log.info("\nSTEP 5: L2 chain-crosswalk fill")
done = set(L0[KEY]) | set(L1[KEY])
still = UA - done
L2 = gpd.GeoDataFrame(columns=COLS, crs=f"EPSG:{CRS}")
if still and CHAIN_A.exists():
    ch = pd.read_csv(CHAIN_A, dtype=str)
    ch["wave_id"] = ch["wave_id"].str.strip().str.zfill(10)
    ch[KEY] = ch[KEY].str.strip().str.zfill(10)
    ch14 = ch[ch["year_podes"].astype(str).str.strip() == "2014"][["wave_id", KEY]]
    ch14 = ch14[ch14[KEY].isin(still)]
    p14 = mfd10[is_desa(mfd10["idpodes14"])][["idpodes14", "id2013_1"]].drop_duplicates("idpodes14")
    j = ch14.merge(p14, left_on="wave_id", right_on="idpodes14", how="inner")
    j = j[j["id2013_1"].isin(POLY13)]
    j = j[j[KEY].str[:2] == j["id2013_1"].str[:2]]          # province validation
    j = j.rename(columns={"id2013_1": "id_shp"})[["id_shp", KEY]].drop_duplicates()
    L2 = dissolve_layer(j, "L2_chain2014")
elif not CHAIN_A.exists():
    log.warning(f"  chain crosswalk not found ({CHAIN_A.name}); L2 skipped")
log.info(f"  L2 filled: {len(L2):,} villages (province-validated)")

# ══ STEP 6: L3, parent-2003 polygon borrow ═══════════════════════════════════
log.info("\nSTEP 6: L3 parent-2003 borrow")
done |= set(L2[KEY]) if len(L2) else set()
still2 = UA - done
L3 = gpd.GeoDataFrame(columns=COLS, crs=f"EPSG:{CRS}")
if still2:
    xw = pd.read_csv(CHAIN_03, dtype=str)
    xw["wave_id"] = xw["wave_id"].str.strip().str.zfill(10)
    xw["id_parent_2003"] = xw["id_parent_2003"].str.strip().str.zfill(10)
    # the chain labels the first wave 2003 (BPS release label)
    xA = (xw[xw["year_podes"].astype(str).str.strip() == ANCHOR]
          .drop_duplicates("wave_id").set_index("wave_id")["id_parent_2003"].to_dict())
    p03 = gpd.read_file(PETA2003)
    if p03.crs is None:
        p03 = p03.set_crs(f"EPSG:{CRS}")
    p03g = p03.set_index("id_parent_2003")["geometry"].to_dict()
    rws = []
    for c in still2:
        par = xA.get(c)
        if par and par in p03g and par[:2] == c[:2]:        # province validation
            rws.append({KEY: c, "prov_kode": c[:2], "kab_kode": c[:4],
                        "nm_prov": "", "nm_kab": "", "nm_kec": "", "nm_desa": "",
                        "source": "L3_parent2003", "geometry": p03g[par]})
    if rws:
        L3 = gpd.GeoDataFrame(rws, geometry="geometry", crs=f"EPSG:{CRS}")
log.info(f"  L3 borrowed: {len(L3):,} villages (parent-2003 polygon, province-validated)")

# ══ STEP 7: Combine + export ══════════════════════════════════════════════════
log.info("\nSTEP 7: Combine layers + export")
parts = [g[COLS] for g in [L0, L1, L2, L3] if len(g)]
peta = gpd.GeoDataFrame(pd.concat(parts, ignore_index=True),
                        geometry="geometry", crs=f"EPSG:{CRS}")
order = {"L0_native": 0, "L1_mfd_altvintage": 1, "L2_chain2014": 2, "L3_parent2003": 3}
peta["prio"] = peta["source"].map(order)
peta = peta.sort_values("prio").drop_duplicates(KEY, keep="first").drop(columns="prio")
n_inv = (~peta.geometry.is_valid).sum()
if n_inv:
    peta["geometry"] = peta.geometry.apply(
        lambda g: make_valid(g) if g is not None and not g.is_valid else g)

cov = len(set(peta[KEY]) & UA)
log.info("\n" + "=" * 74)
log.info("COVERAGE SUMMARY")
log.info(f"  Total polygons        : {len(peta):,}")
log.info(f"  PODES-{ANCHOR} covered    : {cov:,}/{len(UA):,} = {cov/len(UA)*100:.1f}%")
log.info("  Per source:")
for s, n in peta["source"].value_counts().items():
    log.info(f"    {s:22}: {n:,}")
log.info(f"  Unrecoverable         : {len(UA)-cov:,} ({(len(UA)-cov)/len(UA)*100:.2f}%)")

# GPS province-match validation against PODES 2021 village coordinates
try:
    r21 = pd.read_stata(PODES21, columns=["r101", "r307b1_lat", "r307b1_la0", "r307b1_lon"],
                        convert_categoricals=False)
    r21["prov_pt"] = r21["r101"].astype(str).str.zfill(2)
    r21["lat"] = r21.apply(
        lambda r: -abs(float(r["r307b1_lat"])) if r["r307b1_la0"] == 2 else abs(float(r["r307b1_lat"])),
        axis=1)
    r21["lon"] = pd.to_numeric(r21["r307b1_lon"], errors="coerce")
    ok = (r21.lat.notna() & r21.lon.notna()
          & r21.lat.between(-12, 8) & r21.lon.between(94, 142))
    g = gpd.GeoDataFrame(r21[ok][["prov_pt"]],
                         geometry=[Point(x, y) for x, y in zip(r21[ok].lon, r21[ok].lat)],
                         crs=f"EPSG:{CRS}")
    v = gpd.sjoin(g, peta[["prov_kode", "geometry"]], how="left", predicate="within")
    ins = v["prov_kode"].notna()
    log.info(f"  GPS province-match    : "
             f"{(v.loc[ins,'prov_kode']==v.loc[ins,'prov_pt']).mean()*100:.1f}% "
             f"(2005 reference ~98%)")
except Exception as e:
    log.warning(f"  GPS validation skipped: {e}")

assert cov / len(UA) >= MIN_COVERAGE, (
    f"Coverage {cov/len(UA):.1%} below the {MIN_COVERAGE:.0%} floor for anchor {ANCHOR} "
    f"; investigate rather than lowering the floor")
peta.to_file(OUT_GPKG, driver="GPKG", layer=f"peta_desa_{ANCHOR}")
assert OUT_GPKG.exists()
log.info(f"\n  Saved: {OUT_GPKG.name} ({OUT_GPKG.stat().st_size/1e6:.1f} MB)"
         f"  | {(time.time()-t0)/60:.1f} min")
log.info("DONE.")
log.info("=" * 74)
