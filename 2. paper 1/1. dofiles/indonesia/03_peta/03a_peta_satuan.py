# Asal: /Users/billytulungen/GDrive/01. Arsip/PhD Project/15. gempa konflik (gabungan)/12. paper 1 baru/1. code/03_peta/03a_peta_satuan.py, diubah: path saja
"""
03a_peta_satuan.py
------------------
Stage 3: one polygon per stable unit, dissolved from the HDX COD-AB village boundaries (valid 1 Apr 2020).

HDX adm4_pcode = "ID" + BPS 10-digit code. A polygon is assigned to a unit through the PODES villages of 01c
(crosswalk_unit), in this order:
  1. same code in PODES 2021, 2018 or 2024 (in that order: 2021 uses vintage 2021_1/2020_2, closest to Apr 2020)
     and a similar name (01c rule);
  2. unique similar name (01c rule) among the PODES 2021/2018/2024 villages of the same kecamatan;
  3. same code in PODES 2021/2018/2024 and a lenient name match (abbreviations such as Tj/Sei/Pgr/Mns spelled out,
     roman numerals as words, "Persiapan"/"Kelurahan" dropped, or one name containing the other, >= 5 letters).
A polygon whose village belongs to a unit outside the 2005 lineages (in_2005_unit = False) is kept as
'outside_2005' and not used. Codes ending in 999/888/555 are forest, lakes and uninhabited islands, not villages.
Units without an HDX polygon take the BPS 2014 village map (code ID2013 = PODES 2014 code, similar name), cut to
the area not covered by HDX units and kept if at least half remains (geo_src = 'bps2014'); units still without a
polygon get the centroid of their kecamatan (HDX adm3, through the unit's latest PODES code), geo_src =
'kec_centroid'. Units with no PODES record at all may stay without location (geo_src = 'none').

Input:  00. input/hdx_cod_ab/gdb/*.gdb (layers idn_admin3, idn_admin4; HDX cod-ab-idn, CC BY-IGO, downloaded
        27 Oct 2026, SHA256SUMS in the folder);
        00. input/billy/Map Indonesia (village)/Batas Desa BPS 2014/ (BPS 2014 village map); 4. cleandata/crosswalk_unit_induk2005.parquet, units.parquet (01c)
Output: 4. cleandata/units_peta.gpkg (layer units: unit_id, src, area_km2, n_poly, adm1, adm2, geometry),
        4. cleandata/units_titik.parquet (unit_id, lon, lat, geo_src, area_km2, n_poly, n_adm1, n_adm2),
        4. cleandata/hdx_desa_satuan.parquet (adm4_pcode, code, adm4_name, unit_id, how),
        quality_reports/qa/03a_peta_satuan_qa.md

Notes:
  - The name helpers norm/core/similar are read from 01c with ast (01c is a script without a main guard), so the
    rule stays identical to the crosswalk.
  - Areas in EPSG:6933 (equal area); geometries stay in EPSG:4326.
"""
import ast
import difflib
import logging
import re
import sys
from datetime import date
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import shapely

PROJECT_ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
CD = PROJECT_ROOT / "4. cleandata"
HDX = PROJECT_ROOT / "00. input" / "hdx_cod_ab"
QA = PROJECT_ROOT / "quality_reports" / "qa" / "03a_peta_satuan_qa.md"
C01 = PROJECT_ROOT / "1. dofiles" / "indonesia" / "01_crosswalk" / "01c_satuan_stabil.py"
logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(PROJECT_ROOT / "2. log" / "03a_peta_satuan.log", mode="w"),
                              logging.StreamHandler(sys.stdout)])
log = logging.getLogger(__name__)
CRS_TARGET, CRS_AREA = 4326, 6933
WAVES = (2021, 2018, 2024)
NONVILLAGE = ("999", "888", "555")
N_HDX4, N_HDX3, N_BPS14 = 81912, 7069, 81133
BPS14 = PROJECT_ROOT / "00. input" / "Map Indonesia (village)" / "Batas Desa BPS 2014" / \
    "Batas_Desa_Terbaru_2014_BPS.shp"
ABBR = {"TJ": "TANJUNG", "TG": "TANJUNG", "SEI": "SUNGAI", "SG": "SUNGAI", "SP": "SIMPANG", "SPG": "SIMPANG",
        "PGR": "PAGARAN", "MNS": "MEUNASAH", "KP": "KAMPUNG", "KPG": "KAMPUNG", "LB": "LUBUK", "PDG": "PADANG",
        "BTG": "BATANG", "BT": "BATANG", "DSN": "DUSUN", "KEL": "", "DS": "", "PERSIAPAN": ""}
ROMAN = {"I": "SATU", "II": "DUA", "III": "TIGA", "IV": "EMPAT", "V": "LIMA", "VI": "ENAM", "VII": "TUJUH",
         "VIII": "DELAPAN", "IX": "SEMBILAN", "X": "SEPULUH", "1": "SATU", "2": "DUA", "3": "TIGA", "4": "EMPAT",
         "5": "LIMA"}


def load_01c_helpers() -> dict:
    """norm, core, similar (and the constants they use) from 01c, without running 01c."""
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
    """Name core with common abbreviations spelled out and numerals as words."""
    t = [ABBR.get(w, ROMAN.get(w, w)) for w in (x or "").split()]
    return core(" ".join(w for w in t if w))


def similar_lenient(a: str, b: str) -> bool:
    """01c rule, else the same after spelling out abbreviations, else one name contains the other."""
    if similar(a, b):
        return True
    la, lb = lenient(a), lenient(b)
    if not la or not lb:
        return False
    if la == lb or difflib.SequenceMatcher(None, la, lb).ratio() >= H_["NAME_MIN"]:
        return True
    return min(len(la), len(lb)) >= 5 and (la in lb or lb in la)


def md(d: pd.DataFrame, index: bool = True) -> str:
    """Plain markdown table (tabulate is not installed in gis-env)."""
    d = d.reset_index() if index else d
    rows = ["| " + " | ".join(map(str, d.columns)) + " |", "|" + "---|" * len(d.columns)]
    rows += ["| " + " | ".join(map(str, r)) + " |" for r in d.itertuples(index=False)]
    return "\n".join(rows)


def read_hdx(layer: str, n: int) -> gpd.GeoDataFrame:
    """One HDX layer, valid geometries in EPSG:4326."""
    gdb = next((HDX / "gdb").rglob("*.gdb"))
    g = gpd.read_file(gdb, layer=layer)
    assert len(g) == n, f"{layer}: {len(g)} rows, expected {n}"
    assert g.crs is not None
    if g.crs.to_epsg() != CRS_TARGET:
        log.info(f"{layer}: reprojecting from {g.crs} to EPSG:{CRS_TARGET}")
        g = g.to_crs(epsg=CRS_TARGET)
    bad = ~g.is_valid
    if bad.any():
        log.info(f"{layer}: {int(bad.sum()):,} invalid geometries repaired with make_valid")
        g.loc[bad, "geometry"] = shapely.make_valid(g.geometry[bad].values)
    assert not g.geometry.is_empty.any() and g.geometry.notna().all(), f"{layer}: empty geometry"
    return g


# ── HDX villages ─────────────────────────────────────────────────────────────
log.info(f"Python {sys.version.split()[0]}, geopandas {gpd.__version__}, shapely {shapely.__version__}")
G = read_hdx("idn_admin4", N_HDX4)
G["code"] = G.adm4_pcode.str[2:]
assert G.code.str.fullmatch(r"\d{10}").all() and G.code.is_unique
G["nm"] = norm(G.adm4_name)
G["area_km2"] = G.to_crs(epsg=CRS_AREA).area / 1e6
nonv = G.code.str[-3:].isin(NONVILLAGE)
log.info(f"HDX villages {len(G):,}; non-village areas (999/888/555) {int(nonv.sum()):,}, "
         f"{G.area_km2[nonv].sum():,.0f} km2")

# ── assignment ───────────────────────────────────────────────────────────────
C = pd.read_parquet(CD / "crosswalk_unit_induk2005.parquet")
C = C[C.wave.isin(WAVES) & C.unit.notna()].copy()
C["nm"] = norm(C.name)
by_code = {w: C[C.wave == w].drop_duplicates("code").set_index("code")[["nm", "unit_id"]] for w in WAVES}
C["kec"] = C.code.str[:7]
by_kec = {k: g[["nm", "unit_id"]].drop_duplicates() for k, g in C.groupby("kec")}
G["unit_id"], G["how"] = None, np.where(nonv, "nonvillage", "unassigned")
OUT = "outside_2005"


def put(i, uid, how: str) -> None:
    """Assign polygon i; a unit outside the 2005 lineages is recorded but not used."""
    G.at[i, "unit_id"] = uid if isinstance(uid, str) else None
    G.at[i, "how"] = how if isinstance(uid, str) else OUT


todo = G.index[G.how == "unassigned"]
for i in todo:                                                        # 1. same code, similar name
    code, nm = G.at[i, "code"], G.at[i, "nm"]
    for w in WAVES:
        c = by_code[w]
        if code in c.index and similar(nm, c.at[code, "nm"]):
            put(i, c.at[code, "unit_id"], f"code:{w}")
            break
step = {"code": int(G.how.str.startswith("code").sum()), OUT: int((G.how == OUT).sum())}
for i in G.index[G.how == "unassigned"]:                              # 2. unique similar name in the kecamatan
    g = by_kec.get(G.at[i, "code"][:7])
    if g is None:
        continue
    hit = g[g.nm.map(lambda x: similar(G.at[i, "nm"], x))]
    if len(hit) and hit.unit_id.nunique(dropna=False) == 1:
        put(i, hit.unit_id.iat[0], "name_kec")
step["name_kec"] = int((G.how == "name_kec").sum())
for i in G.index[G.how == "unassigned"]:                              # 3. same code, lenient name
    code, nm = G.at[i, "code"], G.at[i, "nm"]
    for w in WAVES:
        c = by_code[w]
        if code in c.index and similar_lenient(nm, c.at[code, "nm"]):
            put(i, c.at[code, "unit_id"], f"code_lenient:{w}")
            break
step["code_lenient"] = int(G.how.str.startswith("code_lenient").sum())
log.info(f"assignment steps: {step}")
hw = G.how.str.split(":").str[0]
log.info("polygons by assignment:\n" + pd.DataFrame({"n": hw.value_counts(),
                                                     "km2": G.groupby(hw).area_km2.sum().round(0)}).to_string())
vill = ~nonv
una = G.how == "unassigned"
log.info(f"unassigned villages {int(una.sum()):,} ({una.sum() / vill.sum():.2%} of villages, "
         f"{G.area_km2[una].sum() / G.area_km2[vill].sum():.2%} of village area)")
G[["adm4_pcode", "code", "adm4_name", "adm3_pcode", "adm2_pcode", "adm1_pcode", "area_km2", "unit_id", "how"]] \
    .to_parquet(CD / "hdx_desa_satuan.parquet", index=False)

# ── dissolve into units ──────────────────────────────────────────────────────
A = G[G.unit_id.notna()].copy()
n_adm = A.groupby("unit_id").agg(n_poly=("code", "size"), n_adm1=("adm1_pcode", "nunique"),
                                 n_adm2=("adm2_pcode", "nunique"),
                                 adm1=("adm1_pcode", lambda s: s.value_counts().index[0]),
                                 adm2=("adm2_pcode", lambda s: s.value_counts().index[0]))
D = A[["unit_id", "geometry"]].dissolve(by="unit_id").join(n_adm)
D["area_km2"] = D.to_crs(epsg=CRS_AREA).area / 1e6
D = D.reset_index().assign(src="hdx")
log.info(f"HDX unit polygons {len(D):,}; spanning >1 province {int((D.n_adm1 > 1).sum()):,}, "
         f">1 kabupaten {int((D.n_adm2 > 1).sum()):,}")

# ── second source for units without an HDX polygon: BPS 2014 village map ─────
# Mostly Papua and Papua Barat, where HDX 2020 names and codes often differ from BPS. The BPS 2014 polygons
# (code ID2013, matched to the PODES 2014 code with a similar name) are cut to the area not already covered by HDX
# units and used only if at least half of the polygon remains
B14 = gpd.read_file(BPS14)
assert len(B14) == N_BPS14 and B14.crs is not None and B14.crs.to_epsg() == CRS_TARGET
B14["code"], B14["nm"] = B14.ID2013.astype(str).str.strip(), norm(B14.DESA)
c14 = pd.read_parquet(CD / "crosswalk_unit_induk2005.parquet").query("wave == 2014").dropna(subset=["unit_id"])
c14 = c14.assign(nm=norm(c14.name)).drop_duplicates("code").set_index("code")[["unit_id", "nm"]]
B14 = B14.join(c14, on="code", rsuffix="_c")
B14 = B14[B14.unit_id.notna() & ~B14.unit_id.isin(D.unit_id)]
B14 = B14[[similar(a, b) for a, b in zip(B14.nm, B14.nm_c)]]
bad = ~B14.is_valid
B14.loc[bad, "geometry"] = shapely.make_valid(B14.geometry[bad].values)
B14 = B14.assign(n_poly=1)[["unit_id", "code", "n_poly", "geometry"]]
Bd = B14.dissolve(by="unit_id", aggfunc={"n_poly": "sum", "code": "first"})
Bm = Bd.to_crs(epsg=CRS_AREA)
cover = shapely.union_all(D.to_crs(epsg=CRS_AREA).geometry.values[
    np.unique(shapely.STRtree(D.to_crs(epsg=CRS_AREA).geometry.values).query(Bm.geometry.values)[1])])
rest = shapely.difference(Bm.geometry.values, cover)
kept = shapely.area(rest) >= 0.5 * shapely.area(Bm.geometry.values)
Bd = gpd.GeoDataFrame({"unit_id": Bd.index[kept], "n_poly": Bd.n_poly.values[kept],
                       "adm1": "ID" + Bd.code.str[:2].values[kept], "adm2": "ID" + Bd.code.str[:4].values[kept],
                       "n_adm1": 1, "n_adm2": 1, "src": "bps2014"},
                      geometry=gpd.GeoSeries(rest[kept], crs=CRS_AREA).to_crs(epsg=CRS_TARGET).values,
                      crs=CRS_TARGET)
Bd["area_km2"] = shapely.area(rest[kept]) / 1e6
log.info(f"BPS 2014 fallback: units with a matched polygon {len(kept):,}; kept {int(kept.sum()):,} "
         f"(dropped, mostly covered by HDX units: {int((~kept).sum()):,}); {Bd.area_km2.sum():,.0f} km2")
D = pd.concat([D, Bd[D.columns]], ignore_index=True)
D = gpd.GeoDataFrame(D, geometry="geometry", crs=CRS_TARGET)

# overlap between unit polygons (HDX villages should partition the country)
Dm = D.to_crs(epsg=CRS_AREA)
tree = shapely.STRtree(Dm.geometry.values)
pa, pb = tree.query(Dm.geometry.values, predicate="intersects")
keep = pa < pb
inter = shapely.intersection(Dm.geometry.values[pa[keep]], Dm.geometry.values[pb[keep]])
ov = shapely.area(inter) / 1e6
ov_total = float(ov.sum())
n_ov = int((ov > 0.01).sum())
log.info(f"intersecting unit pairs {int(keep.sum()):,}; overlap > 0.01 km2: {n_ov:,} pairs; total overlap "
         f"{ov_total:,.1f} km2 = {ov_total / D.area_km2.sum():.4%} of unit area")

# ── units without a polygon: kecamatan centroid ──────────────────────────────
U = pd.read_parquet(CD / "units_induk2005.parquet")[["unit_id", "has_podes05"]]
K3 = read_hdx("idn_admin3", N_HDX3)
K3["kec"] = K3.adm3_pcode.str[2:]
kc = K3.set_index("kec").geometry.to_crs(epsg=CRS_AREA).centroid.to_crs(epsg=CRS_TARGET)
Call = pd.read_parquet(CD / "crosswalk_unit_induk2005.parquet", columns=["wave", "code", "unit_id"]).dropna()
order = {2021: 0, 2018: 1, 2024: 2, 2014: 3, 2011: 4, 2008: 5, 2005: 6}
Call["o"] = Call.wave.map(order)
Call = Call[Call.code.str[:7].isin(kc.index)].sort_values(["unit_id", "o"])
kec_of = Call.drop_duplicates("unit_id").set_index("unit_id").code.str[:7]
pt = D.set_index("unit_id").to_crs(epsg=CRS_AREA).geometry.representative_point().to_crs(epsg=CRS_TARGET)
T = U.set_index("unit_id").join(D.set_index("unit_id")[["area_km2", "n_poly", "n_adm1", "n_adm2", "adm1", "src"]])
T["geo_src"] = T.pop("src").fillna("none")
T["lon"], T["lat"] = pt.reindex(T.index).x, pt.reindex(T.index).y
miss = T.geo_src == "none"
kk = kec_of.reindex(T.index[miss])
ok = kk.notna()
T.loc[kk.index[ok], "lon"] = kc.reindex(kk[ok]).x.values
T.loc[kk.index[ok], "lat"] = kc.reindex(kk[ok]).y.values
T.loc[kk.index[ok], "geo_src"] = "kec_centroid"
T = T.reset_index()
log.info("units by location source:\n" + T.geo_src.value_counts().to_string())
poly = T.geo_src.isin(["hdx", "bps2014"])
assert poly.mean() > 0.95, "fewer than 95% of units have a polygon"
D[["unit_id", "src", "area_km2", "n_poly", "adm1", "adm2", "geometry"]].to_file(CD / "units_peta.gpkg", layer="units",
                                                                          driver="GPKG")
T.to_parquet(CD / "units_titik.parquet", index=False)
for f in ("units_peta.gpkg", "units_titik.parquet", "hdx_desa_satuan.parquet"):
    assert (CD / f).exists()
    log.info(f"Output: {CD / f} ({(CD / f).stat().st_size / 1e6:.1f} MB)")

# ── QA ───────────────────────────────────────────────────────────────────────
prov_np = T[~poly].assign(p=lambda d: d.unit_id.map(kec_of).str[:2]).p.value_counts()
ex = G[G.how.isin(["name_kec"]) | G.how.str.startswith("code_lenient")].sample(20, random_state=42)
ex = ex.assign(pod=[next((by_code[w].at[c, "nm"] for w in WAVES if c in by_code[w].index), "")
                    for c in ex.code])
q = [f"# QA 03a: peta satuan dari HDX COD-AB 2020 ({date.today()})", "",
     f"- Poligon desa HDX: {len(G):,}; bukan desa (hutan, danau, pulau kosong; kode 999/888/555): "
     f"{int(nonv.sum()):,}.",
     "- Poligon menurut cara penautan:", "",
     md(pd.DataFrame({"n": hw.value_counts(), "km2": G.groupby(hw).area_km2.sum().round(0)}).rename_axis("how")), "",
     f"- Desa yang tidak tertaut: {int(una.sum()):,} ({una.sum() / vill.sum():.2%} desa, "
     f"{G.area_km2[una].sum() / G.area_km2[vill].sum():.2%} luas desa). Menurut provinsi (10 teratas): "
     f"{G[una].adm1_pcode.value_counts().head(10).to_dict()}.",
     f"- Satuan: {len(T):,}; berpoligon {int(poly.sum()):,} ({poly.mean():.2%}; HDX "
     f"{int((T.geo_src == 'hdx').sum()):,}, BPS 2014 {int((T.geo_src == 'bps2014').sum()):,}); titik pusat kecamatan {int((T.geo_src == 'kec_centroid').sum()):,}; "
     f"tanpa lokasi {int((T.geo_src == 'none').sum()):,}.",
     f"- Satuan tanpa poligon (titik pusat kecamatan atau tanpa lokasi) menurut provinsi (kode PODES terbaru): {prov_np.to_dict()}.",
     f"- Satuan tanpa poligon tetapi punya PODES 2005: {int((~poly & T.has_podes05).sum()):,}.",
     f"- Tumpang tindih antarsatuan: {n_ov:,} pasangan di atas 0,01 km2; total {ov_total:,.1f} km2 "
     f"({ov_total / D.area_km2.sum():.4%} luas satuan).",
     f"- Satuan yang poligonnya melintasi lebih dari satu provinsi: {int((D.n_adm1 > 1).sum()):,}; "
     f"lebih dari satu kabupaten: {int((D.n_adm2 > 1).sum()):,}.",
     f"- Luas satuan (km2): median {D.area_km2.median():.2f}, p99 {D.area_km2.quantile(.99):,.0f}, "
     f"maks {D.area_km2.max():,.0f}.", "",
     "## Contoh penautan lewat nama di kecamatan dan nama longgar (20 acak)", "",
     md(ex[["code", "adm4_name", "pod", "how", "unit_id"]], index=False), ""]
QA.write_text("\n".join(q))
log.info(f"QA written: {QA}")
