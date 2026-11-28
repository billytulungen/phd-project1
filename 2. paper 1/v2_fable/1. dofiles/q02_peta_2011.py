"""
q02_peta_2011.py  (v2_fable; D119 step 3, implementation D119b in quality_reports/log_deviasi_v3.md)
----------------
Polygons of the BPS 2011 village map (Admin_Desa_Indonesia_BPS_2011, field KODE2010) matched to PODES 2011
villages (wave-2011 codes with has_podes in crosswalk_cassidy_v3). Village level; 2011-anchored units are formed
later by aggregating these outputs. Data only: no conflict outcome is read.

Matching, per polygon, in this order (name helpers norm/core/similar read from 01c with ast exactly as in
c11_peta_cas26.py; lenient rule = similar_lenient of 03a/c11):
  1. KODE2010 = PODES 2011 code and similar name;
  2. exactly one PODES 2011 village in the same kecamatan (7-digit code) with a similar name;
  3. KODE2010 = PODES 2011 code and lenient similar name;
  4. (D119c) among polygons and villages still unmatched: similar name (01c rule) that is unique in both
     directions within the same kabupaten (new kecamatan formed after the map vintage).
Stage 0 (D119d): the .dbf rows of the 2011 map are not in the order of the .shp geometries (dbf re-sorted
alphabetically); each geometry is relinked to a dbf row through its dominant BPS 2014 polygon (same code ID2013/ID2012
and similar name, else unique similar name in the 2014 kecamatan among dbf rows not yet linked); unlinked geometries
are not used. Then, for linked geometries:
Polygons with codes ending 999/888/555 (forest, lakes, uninhabited islands) and empty geometries are not used.
Nine-digit KODE2010 (20 polygons, Sumatera Utara) are repaired by inserting '0' at position 7.
Several polygons of one village are dissolved. Villages without a polygon take the centroid of their kecamatan in
the 2011 map (geo_src = kec_centroid_2011), else no location (geo_src = none).

Output: 4. cleandata/q02_peta_desa_2011.gpkg (layer desa: code2011, src, area_km2, n_poly, geometry),
        4. cleandata/q02_titik_desa_2011.parquet (code2011, lon, lat, geo_src, area_km2, n_poly, how),
        5. output/tables/q02_cocok_ringkas.csv, q02_cocok_provinsi.csv, q02_alasan_desa.csv,
        q02_alasan_poligon.csv (aggregates, no village codes); log 2. log/q02_peta_2011.log
"""
import ast
import difflib
import hashlib
import logging
import re
import sys
import time
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import shapely

PROJECT_ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
CD = PROJECT_ROOT / "4. cleandata"
V2 = PROJECT_ROOT / "v2_fable"
CDV = V2 / "4. cleandata"
TAB = V2 / "5. output" / "tables"
C01 = PROJECT_ROOT / "1. dofiles" / "indonesia" / "01_crosswalk" / "01c_satuan_stabil.py"
MAP11 = PROJECT_ROOT / "00. input" / "Map Indonesia (village)" / "Admin_Desa_Indonesia_BPS_2011" / \
    "Admin_Desa_Indonesia_BPS_2011.shp"
N_MAP = 77861
BPS14 = PROJECT_ROOT / "00. input" / "Map Indonesia (village)" / "Batas Desa BPS 2014" / \
    "Batas_Desa_Terbaru_2014_BPS.shp"
N_BPS14 = 81133
F1_MIN = 0.3                       # D119d: minimum share of a 2011 geometry in its dominant BPS 2014 polygon
CRS_TARGET, CRS_AREA = 4326, 6933
NONVILLAGE = ("999", "888", "555")
ABBR = {"TJ": "TANJUNG", "TG": "TANJUNG", "SEI": "SUNGAI", "SG": "SUNGAI", "SP": "SIMPANG", "SPG": "SIMPANG",
        "PGR": "PAGARAN", "MNS": "MEUNASAH", "KP": "KAMPUNG", "KPG": "KAMPUNG", "LB": "LUBUK", "PDG": "PADANG",
        "BTG": "BATANG", "BT": "BATANG", "DSN": "DUSUN", "KEL": "", "DS": "", "PERSIAPAN": ""}
ROMAN = {"I": "SATU", "II": "DUA", "III": "TIGA", "IV": "EMPAT", "V": "LIMA", "VI": "ENAM", "VII": "TUJUH",
         "VIII": "DELAPAN", "IX": "SEMBILAN", "X": "SEPULUH", "1": "SATU", "2": "DUA", "3": "TIGA", "4": "EMPAT",
         "5": "LIMA"}

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(V2 / "2. log" / "q02_peta_2011.log", mode="w"),
                              logging.StreamHandler(sys.stdout)])
log = logging.getLogger(__name__)


def load_01c_helpers() -> dict:
    """norm, core, similar (and the constants they use) from 01c, without running 01c (as c11_peta_cas26)."""
    tree = ast.parse(C01.read_text())
    keep = [n for n in tree.body
            if (isinstance(n, ast.FunctionDef) and n.name in {"norm", "core", "similar"})
            or (isinstance(n, ast.Assign) and any(getattr(t, "id", "") in {"PREFIX", "NAME_MIN"} for t in n.targets))]
    assert len(keep) == 5, f"01c helpers not found ({len(keep)})"
    ns = {"difflib": difflib, "re": re, "pd": pd, "np": np}
    exec(compile(ast.Module(body=keep, type_ignores=[]), str(C01), "exec"), ns)
    return ns


H_ = load_01c_helpers()
norm, core, similar = H_["norm"], H_["core"], H_["similar"]


def lenient(x: str) -> str:
    """Name core with common abbreviations spelled out and numerals as words (03a/c11)."""
    t = [ABBR.get(w, ROMAN.get(w, w)) for w in (x or "").split()]
    return core(" ".join(w for w in t if w))


def similar_lenient(a: str, b: str) -> bool:
    """01c rule, else the same after spelling out abbreviations, else one name contains the other (03a/c11)."""
    if similar(a, b):
        return True
    la, lb = lenient(a), lenient(b)
    if not la or not lb:
        return False
    if la == lb or difflib.SequenceMatcher(None, la, lb).ratio() >= H_["NAME_MIN"]:
        return True
    return min(len(la), len(lb)) >= 5 and (la in lb or lb in la)


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


t_start = time.time()
log.info(f"Python {sys.version.split()[0]}, geopandas {gpd.__version__}, shapely {shapely.__version__}")

# ── PODES 2011 villages ──────────────────────────────────────────────────────
X = pd.read_parquet(CDV / "crosswalk_cassidy_v3.parquet", columns=["wave", "code", "has_podes"])
X = X[(X.wave == 2011) & X.has_podes]
N = pd.read_parquet(CD / "crosswalk_unit_induk2005.parquet", columns=["wave", "code", "name"])
P = X.merge(N[N.wave == 2011], on=["wave", "code"], how="left", validate="1:1")
assert P.code.is_unique and P.code.str.fullmatch(r"\d{10}").all() and P.name.notna().all()
P = P.rename(columns={"code": "code2011"})[["code2011", "name"]].reset_index(drop=True)
P["nm"] = norm(P.name)
P["kec"] = P.code2011.str[:7]
log.info(f"PODES 2011 villages {len(P):,} (crosswalk_cassidy_v3 sha256 {sha(CDV / 'crosswalk_cassidy_v3.parquet')[:12]}…)")
by_code = P.set_index("code2011").nm
by_kec = {k: g[["code2011", "nm"]] for k, g in P.groupby("kec")}

# ── BPS 2011 map: geometries and (misaligned) attribute table ───────────────
G0 = gpd.read_file(MAP11)
assert len(G0) == N_MAP and G0.crs is not None and G0.crs.to_epsg() == CRS_TARGET, (len(G0), G0.crs)
log.info(f"map: {len(G0):,} features, sha256 .shp {sha(MAP11)[:12]}…, .dbf {sha(MAP11.with_suffix('.dbf'))[:12]}…")
DBF = pd.DataFrame(G0.drop(columns="geometry"))
DBF["code"] = DBF.KODE2010.astype(str).str.strip()
nine = DBF.code.str.len() == 9
DBF.loc[nine, "code"] = DBF.code[nine].str[:6] + "0" + DBF.code[nine].str[6:]
assert DBF.code.str.fullmatch(r"\d{10}").all()
DBF["nm"] = norm(DBF.DESA.fillna(""))
log.info(f"nine-digit KODE2010 repaired: {int(nine.sum())}; names equal to PODES 2011 at the repaired code: "
         f"{int(sum(similar(a, b) for a, b in zip(DBF.nm[nine], DBF.code[nine].map(by_code).fillna(''))))}")
GEO = gpd.GeoDataFrame({"gid": np.arange(len(G0))}, geometry=G0.geometry.values, crs=CRS_TARGET)
empty = GEO.geometry.isna() | GEO.geometry.is_empty
bad = ~empty & ~GEO.is_valid
GEO.loc[bad, "geometry"] = shapely.make_valid(GEO.geometry[bad].values)
log.info(f"empty geometries {int(empty.sum())}; invalid repaired with make_valid {int(bad.sum())}; "
         f"duplicated codes in dbf (rows) {int(DBF.code.duplicated(keep=False).sum())}")

# D119d check: the dbf row order does not follow the geometry order
B14 = gpd.read_file(BPS14)
assert len(B14) == N_BPS14 and B14.crs is not None and B14.crs.to_epsg() == CRS_TARGET
bad14 = ~B14.is_valid
B14.loc[bad14, "geometry"] = shapely.make_valid(B14.geometry[bad14].values)
B14["c13"], B14["c12"] = B14.ID2013.astype(str).str.strip(), B14.ID2012.astype(str).str.strip()
B14["nm14"] = norm(B14.DESA.fillna(""))
ge = GEO[~empty]
rp0 = gpd.GeoDataFrame({"gid": ge.gid.values}, geometry=ge.geometry.representative_point().values, crs=CRS_TARGET)
sj = gpd.sjoin(rp0, B14[["c13", "nm14", "geometry"]], how="left", predicate="within").drop_duplicates("gid")
same_row = sj.gid.map(DBF.code).str[:2] == sj.c13.str[:2]
same_nm = [similar(a, b) for a, b in zip(sj.gid.map(DBF.nm), sj.nm14.fillna(""))]
log.info(f"D119d alignment check (dbf row i vs geometry i, through the BPS 2014 polygon at the geometry's point): "
         f"same province {same_row.mean():.2%}, similar name {np.mean(same_nm):.2%}")

# D119d relink: geometry -> dominant BPS 2014 polygon -> dbf row with that code (ID2013/ID2012) and similar name
gm = ge.to_crs(epsg=CRS_AREA).geometry.values
bm = B14.to_crs(epsg=CRS_AREA).geometry.values
ii, jj = shapely.STRtree(bm).query(gm, predicate="intersects")
f1 = shapely.area(shapely.intersection(gm[ii], bm[jj])) / shapely.area(gm)[ii]
O = pd.DataFrame({"gid": ge.gid.values[ii], "j": jj, "f1": f1}).sort_values("f1", ascending=False)
best = O.drop_duplicates("gid").set_index("gid")
best = best[best.f1 >= F1_MIN]
log.info(f"geometries with a dominant BPS 2014 polygon (share >= {F1_MIN}): {len(best):,} of {len(ge):,}; "
         f"share median {best.f1.median():.4f}")
dbf_by_code = {c: g_.nm.tolist() for c, g_ in DBF.groupby("code")}
link = {}
for gid, r in best.iterrows():
    j = int(r.j)
    nm14 = B14.nm14.iat[j]
    cs = {c for c in (B14.c13.iat[j], B14.c12.iat[j]) if c in dbf_by_code and any(similar(x, nm14) for x in dbf_by_code[c])}
    if len(cs) == 1:
        link[gid] = (cs.pop(), "kode2014+nama")
        continue
    if not cs:                                                    # D119e (b'): lenient name, same code
        cs = {c for c in (B14.c13.iat[j], B14.c12.iat[j])
              if c in dbf_by_code and any(similar_lenient(x, nm14) for x in dbf_by_code[c])}
        if len(cs) == 1:
            link[gid] = (cs.pop(), "kode2014+nama_longgar")
linked_codes = {c for c, _ in link.values()}
DBFu = DBF[~DBF.code.isin(linked_codes)].assign(kec=lambda d: d.code.str[:7])
by_kec_dbf = {k: g_[["code", "nm"]].drop_duplicates() for k, g_ in DBFu.groupby("kec")}
for gid, r in best.iterrows():
    if gid in link:
        continue
    j = int(r.j)
    nm14 = B14.nm14.iat[j]
    cand = pd.concat([by_kec_dbf[k] for k in {B14.c13.iat[j][:7], B14.c12.iat[j][:7]} if k in by_kec_dbf]) \
        if any(k in by_kec_dbf for k in {B14.c13.iat[j][:7], B14.c12.iat[j][:7]}) else None
    if cand is None:
        continue
    hit = cand[cand.nm.map(lambda x: similar(x, nm14))].code.unique()
    if len(hit) == 1:
        link[gid] = (hit[0], "nama_kec2014")
L = pd.DataFrame([(g_, c, h) for g_, (c, h) in link.items()], columns=["gid", "code", "relink"])
L["f1"] = L.gid.map(best.f1)
L["j"] = L.gid.map(best.j)
nrow = DBF.code.value_counts()
L = L.sort_values("f1", ascending=False)
L["rank"] = L.groupby("code").cumcount() + 1
konf = L["rank"] > L.code.map(nrow)
log.info(f"relinked geometries: {len(L):,} ({L.relink.value_counts().to_dict()}); dropped as conflicts "
         f"(more geometries than dbf rows for a code): {int(konf.sum())}")
konf_gid = set(L.gid[konf])
L = L[~konf]
# name of the dbf row: the one similar to the BPS 2014 name
def dbf_name(c: str, j: int) -> str:
    xs = dbf_by_code[c]
    m = [x for x in xs if similar(x, B14.nm14.iat[j])]
    return m[0] if m else xs[0]
L["nm"] = [dbf_name(c, int(j)) for c, j in zip(L.code, L.j)]
prov_of = DBF.drop_duplicates("code").set_index("code").PROVINSI
G = GEO.copy()
G = G.merge(L[["gid", "code", "nm", "relink", "f1"]], on="gid", how="left")
G["PROVINSI"] = G.code.map(prov_of)
G["relink"] = np.where(empty.values, "geometri kosong", G.relink.fillna("tak tertaut"))
G.loc[G.gid.isin(konf_gid), "relink"] = "konflik"
# D119e (e): geometries whose dominant BPS 2014 polygon has codes absent from the 2011 attributes take the 2014 label
dcodes = set(DBF.code)
for i in G.index[G.relink == "tak tertaut"]:
    gid = G.at[i, "gid"]
    if gid not in best.index:
        continue
    j = int(best.at[gid, "j"])
    c13, c12 = B14.c13.iat[j], B14.c12.iat[j]
    if c13 in dcodes or c12 in dcodes:
        continue
    G.at[i, "code"] = c12 if c12 in by_code.index else c13
    G.at[i, "nm"], G.at[i, "relink"] = B14.nm14.iat[j], "label2014"
    G.at[i, "f1"] = best.at[gid, "f1"]
log.info("geometries by relink outcome: " + str(G.relink.value_counts().to_dict()))
log.info("geometries by relink outcome (after D119e): " + str(G.relink.value_counts().to_dict()))
G["code"] = G.code.fillna("")
G["nm"] = G.nm.fillna("")
G["kec"] = G.code.str[:7]
G["area_km2"] = np.nan
G.loc[~empty.values, "area_km2"] = G[~empty.values].to_crs(epsg=CRS_AREA).area / 1e6
nonv = G.code.str[-3:].isin(NONVILLAGE)
G["code2011"] = None
G["how"] = np.where(empty.values, "empty_geom", np.where(G.relink.isin(["tak tertaut", "konflik"]), "unlinked",
                                                         np.where(nonv, "nonvillage", "unassigned")))
empty = pd.Series(empty.values, index=G.index)

# 1. same code, similar name
todo = G.index[G.how == "unassigned"]
for i in todo:
    c = G.at[i, "code"]
    if c in by_code.index and similar(G.at[i, "nm"], by_code.at[c]):
        G.at[i, "code2011"], G.at[i, "how"] = c, "code"
# 2. exactly one PODES 2011 village in the kecamatan with a similar name
amb = set()
for i in G.index[G.how == "unassigned"]:
    g = by_kec.get(G.at[i, "kec"])
    if g is None:
        continue
    hit = g[g.nm.map(lambda x: similar(G.at[i, "nm"], x))]
    if len(hit) == 1:
        G.at[i, "code2011"], G.at[i, "how"] = hit.code2011.iat[0], "name_kec"
    elif len(hit) > 1:
        amb.add(i)
# 3. same code, lenient name
for i in G.index[G.how == "unassigned"]:
    c = G.at[i, "code"]
    if c in by_code.index and similar_lenient(G.at[i, "nm"], by_code.at[c]):
        G.at[i, "code2011"], G.at[i, "how"] = c, "code_lenient"
# 4. (D119c) mutual unique similar name within the kabupaten, among polygons and villages still unmatched
done = set(G.code2011.dropna())
Pu = P[~P.code2011.isin(done)].assign(kab=lambda d: d.code2011.str[:4])
Gu = G[G.how == "unassigned"].assign(kab=lambda d: d.code.str[:4])
n4 = 0
for kab, gp in Gu.groupby("kab"):
    pv_ = Pu[Pu.kab == kab]
    if not len(pv_):
        continue
    hits = {i: pv_.code2011[pv_.nm.map(lambda x: similar(G.at[i, "nm"], x))].tolist() for i in gp.index}
    back = {}
    for i, cs in hits.items():
        for c in cs:
            back.setdefault(c, []).append(i)
    for i, cs in hits.items():
        if len(cs) == 1 and len(back[cs[0]]) == 1:
            G.at[i, "code2011"], G.at[i, "how"] = cs[0], "name_kab"
            n4 += 1
log.info(f"step 4 (D119c, mutual unique name in kabupaten): {n4} polygons")
log.info("polygons by step:\n" + pd.DataFrame({"n": G.how.value_counts(),
                                               "km2": G.groupby("how").area_km2.sum().round(0)}).to_string())

# polygon reasons for the rest
una = G.how == "unassigned"
code_in = G.code.isin(by_code.index)
kec_in = G.kec.isin(by_kec.keys())
G["alasan"] = np.select(
    [G.how == "empty_geom", G.how == "unlinked", G.how == "nonvillage", G.code2011.notna(),
     una & code_in, una & G.index.isin(list(amb)), una & ~code_in & kec_in, una & ~kec_in],
    ["geometri kosong", "geometri tak tertaut ke atribut 2011 (D119d)", "bukan desa (999/888/555)", "cocok",
     "kode ada di PODES 2011, nama beda", "nama mirip >1 desa di kecamatan", "kode tidak ada di PODES 2011, kecamatan ada",
     "kecamatan tidak ada di PODES 2011"], "lain")
assert (G.alasan != "lain").all()
RP = G.groupby("alasan").agg(n_poligon=("code", "size"), luas_km2=("area_km2", "sum")).round(1)
log.info("polygon outcome:\n" + RP.to_string())
TU = pd.crosstab(G.relink, G.code2011.notna().map({True: "cocok_PODES2011", False: "tidak_cocok"}))
TU.to_csv(TAB / "q02_tautan_ulang.csv")
log.info("relink path x matched to PODES 2011:\n" + TU.to_string())

# ── dissolve per village ─────────────────────────────────────────────────────
A = G[G.code2011.notna()].copy()
D = A[["code2011", "geometry"]].dissolve(by="code2011")
D["n_poly"] = A.groupby("code2011").size()
D["how"] = A.groupby("code2011").how.agg(lambda s: "+".join(sorted(set(s))))
D["relink"] = A.groupby("code2011").relink.agg(lambda s: "+".join(sorted(set(s))))
Dm = D.to_crs(epsg=CRS_AREA)
D["area_km2"] = Dm.area / 1e6
D = D.reset_index().assign(src="bps2011")
log.info(f"villages with a polygon {len(D):,}; with >1 polygon {int((D.n_poly > 1).sum()):,}; "
         f"by step {D.how.value_counts().to_dict()}")
rp = Dm.geometry.representative_point().to_crs(epsg=CRS_TARGET)

# overlap between village polygons
tree = shapely.STRtree(Dm.geometry.values)
pa, pb = tree.query(Dm.geometry.values, predicate="intersects")
k = pa < pb
ov = shapely.area(shapely.intersection(Dm.geometry.values[pa[k]], Dm.geometry.values[pb[k]])) / 1e6
log.info(f"intersecting village pairs {int(k.sum()):,}; overlap > 0.01 km2: {int((ov > 0.01).sum()):,} pairs; "
         f"total overlap {ov.sum():,.2f} km2 = {ov.sum() / D.area_km2.sum():.4%} of village area")

# ── kecamatan centroids of the 2011 map ──────────────────────────────────────
K = G[~empty & (G.kec != "")][["kec", "geometry"]].dissolve(by="kec")
kc = K.to_crs(epsg=CRS_AREA).centroid.to_crs(epsg=CRS_TARGET)
log.info(f"kecamatan in the 2011 map {len(K):,}")

# ── village table ────────────────────────────────────────────────────────────
T = P[["code2011", "kec"]].merge(D[["code2011", "area_km2", "n_poly", "how", "relink"]], on="code2011", how="left",
                                 validate="1:1")
has = T.area_km2.notna()
T["geo_src"] = np.where(has, "bps2011", "none")
T["lon"] = T.code2011.map(rp.x.set_axis(D.code2011))
T["lat"] = T.code2011.map(rp.y.set_axis(D.code2011))
kk = ~has & T.kec.isin(kc.index)
T.loc[kk, "lon"] = T.kec[kk].map(kc.x).values
T.loc[kk, "lat"] = T.kec[kk].map(kc.y).values
T.loc[kk, "geo_src"] = "kec_centroid_2011"
T["n_poly"] = T.n_poly.fillna(0).astype(int)
T["how"] = T.how.fillna("tidak cocok")
assert T.code2011.is_unique and len(T) == len(P)
assert (T.lon.notna() == (T.geo_src != "none")).all()
# village reasons
c_in_map = T.code2011.isin(set(G.code[~empty & ~nonv & (G.code != "")]))
c_in_dbf = T.code2011.isin(set(DBF.code))
kec_in_map = T.kec.isin(set(G.kec[~empty & (G.kec != "")]))
T["alasan"] = np.select([has, c_in_map, c_in_dbf, kec_in_map],
                        ["cocok", "kode ada di peta (tertaut), nama beda (juga longgar)",
                         "kode ada di atribut peta, geometrinya tak tertaut (D119d)",
                         "kode tidak ada di peta, kecamatan ada"], "kecamatan tidak ada di peta")
log.info("villages by location source: " + str(T.geo_src.value_counts().to_dict()))

# ── QA tables (no village codes) ─────────────────────────────────────────────
T["prov"] = T.code2011.str[:2]
pv = T.groupby("prov").agg(desa_podes2011=("code2011", "size"), cocok_poligon=("geo_src", lambda s: (s == "bps2011").sum()),
                           titik_kecamatan=("geo_src", lambda s: (s == "kec_centroid_2011").sum()),
                           tanpa_lokasi=("geo_src", lambda s: (s == "none").sum()))
pv["pangsa_cocok"] = (pv.cocok_poligon / pv.desa_podes2011).round(4)
pnm = G.assign(prov=G.code.str[:2]).groupby("prov").PROVINSI.agg(lambda s: s.dropna().mode().iat[0] if s.notna().any() else "")
pv.insert(0, "nama_provinsi_peta", pnm.reindex(pv.index).fillna(""))
tot = pd.DataFrame({"nama_provinsi_peta": ["TOTAL"], "desa_podes2011": [len(T)], "cocok_poligon": [int(has.sum())],
                    "titik_kecamatan": [int(kk.sum())], "tanpa_lokasi": [int((T.geo_src == "none").sum())],
                    "pangsa_cocok": [round(has.mean(), 4)]}, index=["ALL"])
pv = pd.concat([pv, tot]).rename_axis("prov")
pv.to_csv(TAB / "q02_cocok_provinsi.csv")
step = T.how.str.split("+").explode().value_counts()
R = pd.DataFrame({"butir": ["geometri peta 2011", "geometri tertaut ulang kode2014+nama (D119d)",
                            "geometri tertaut ulang nama_kec2014 (D119d)", "geometri tertaut ulang kode2014+nama_longgar (D119e)",
                            "geometri berlabel poligon 2014 (D119e)", "geometri konflik (D119d)", "geometri tak tertaut (D119d)",
                            "desa PODES 2011", "desa dengan poligon", "pangsa dengan poligon", "desa >1 poligon",
                            "desa titik pusat kecamatan", "desa tanpa lokasi", "poligon peta", "poligon dipakai",
                            "poligon langkah 1 (kode+nama)", "poligon langkah 2 (nama unik di kecamatan)",
                            "poligon langkah 3 (kode+nama longgar)",
                            "poligon langkah 4 (nama unik timbal balik di kabupaten, D119c)", "pasangan poligon desa tumpang >0,01 km2",
                            "luas tumpang km2"],
                  "nilai": [len(G), int((G.relink == "kode2014+nama").sum()), int((G.relink == "nama_kec2014").sum()),
                            int((G.relink == "kode2014+nama_longgar").sum()), int((G.relink == "label2014").sum()),
                            int((G.relink == "konflik").sum()), int((G.relink == "tak tertaut").sum()), len(T), int(has.sum()), round(has.mean(), 4), int((T.n_poly > 1).sum()), int(kk.sum()),
                            int((T.geo_src == "none").sum()), len(G), len(A), int((G.how == "code").sum()),
                            int((G.how == "name_kec").sum()), int((G.how == "code_lenient").sum()),
                            int((G.how == "name_kab").sum()), int((ov > 0.01).sum()), round(float(ov.sum()), 2)]})
R.to_csv(TAB / "q02_cocok_ringkas.csv", index=False)
T.groupby(["alasan", "geo_src"]).size().rename("n_desa").reset_index().to_csv(TAB / "q02_alasan_desa.csv", index=False)
RP.reset_index().to_csv(TAB / "q02_alasan_poligon.csv", index=False)
log.info("match by province:\n" + pv.to_string())
log.info("village reasons:\n" + T.groupby(["alasan", "geo_src"]).size().to_string())

# ── write ────────────────────────────────────────────────────────────────────
D[["code2011", "src", "area_km2", "n_poly", "geometry"]].to_file(CDV / "q02_peta_desa_2011.gpkg", layer="desa",
                                                                  driver="GPKG")
T["relink"] = T.relink.fillna("")
T[["code2011", "lon", "lat", "geo_src", "area_km2", "n_poly", "how", "relink"]].to_parquet(CDV / "q02_titik_desa_2011.parquet",
                                                                                 index=False)
# read-back check
D2 = gpd.read_file(CDV / "q02_peta_desa_2011.gpkg")
T2 = pd.read_parquet(CDV / "q02_titik_desa_2011.parquet")
assert len(D2) == len(D) and D2.code2011.is_unique and set(D2.code2011) <= set(T2.code2011) and len(T2) == len(P)
for f in ("q02_peta_desa_2011.gpkg", "q02_titik_desa_2011.parquet"):
    log.info(f"Output {f}: {(CDV / f).stat().st_size / 1e6:.1f} MB, sha256 {sha(CDV / f)}")
for f in ("q02_cocok_ringkas.csv", "q02_cocok_provinsi.csv", "q02_alasan_desa.csv", "q02_alasan_poligon.csv",
          "q02_tautan_ulang.csv"):
    log.info(f"Output {f}: sha256 {sha(TAB / f)}")
log.info(f"done in {time.time() - t_start:,.0f} s")
