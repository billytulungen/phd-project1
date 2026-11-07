# Asal: /Users/billytulungen/GDrive/01. Arsip/PhD Project/15. gempa konflik (gabungan)/12. paper 1 baru/1. code/03_peta/03b_validasi_bps2014.py, diubah: path saja
"""
03b_validasi_bps2014.py
-----------------------
Stage 3 check: independent test of the code -> unit -> HDX polygon chain against the BPS 2014 village map. Each BPS
2014 village (unique ID2013 code, matched to the PODES 2014 code with a similar name) is placed at its
representative point; the test is whether that point lies inside (or near) the HDX polygon of its unit.

Input:  00. input/billy/Map Indonesia (village)/Batas Desa BPS 2014/; 4. cleandata/crosswalk_unit_induk2005.parquet,
        units_peta.gpkg (03a)
Output: appends a section to quality_reports/qa/03a_peta_satuan_qa.md
"""
import ast, difflib, re
from pathlib import Path
import geopandas as gpd, numpy as np, pandas as pd, shapely
out = []
def log(*a): out.append(" ".join(map(str, a))); print(*a)
P = Path("/Users/billytulungen/PhD Project/2. paper 1")
tree = ast.parse((P / "1. dofiles/indonesia/01_crosswalk/01c_satuan_stabil.py").read_text())
keep = [n for n in tree.body if (isinstance(n, ast.FunctionDef) and n.name in {"norm", "core", "similar"}) or
        (isinstance(n, ast.Assign) and any(getattr(t, "id", "") in {"PREFIX", "NAME_MIN"} for t in n.targets))]
ns = {"difflib": difflib, "re": re, "pd": pd, "np": np}; exec(compile(ast.Module(body=keep, type_ignores=[]), "x", "exec"), ns)
norm, similar = ns["norm"], ns["similar"]
B = gpd.read_file(P / "00. input/Map Indonesia (village)/Batas Desa BPS 2014/Batas_Desa_Terbaru_2014_BPS.shp")
B["code"] = B.ID2013.astype(str).str.strip(); B["nm"] = norm(B.DESA)
B = B[~B.code.duplicated(keep=False)]
C = pd.read_parquet(P / "4. cleandata/crosswalk_unit_induk2005.parquet").query("wave == 2014").dropna(subset=["unit_id"])
c = C.assign(nm=norm(C.name)).drop_duplicates("code").set_index("code")[["unit_id", "nm"]]
B = B.join(c, on="code", rsuffix="_c"); B = B[B.unit_id.notna()]
B = B[[similar(a, b) for a, b in zip(B.nm, B.nm_c)]]
B["geometry"] = shapely.make_valid(B.geometry.values)
pt = B.to_crs(6933).representative_point()
D = gpd.read_file(P / "4. cleandata/units_peta.gpkg").query("src == 'hdx'").set_index("unit_id").to_crs(6933)
B = B[B.unit_id.isin(D.index)]; pt = pt.loc[B.index]
g = D.geometry.loc[B.unit_id].values
dist = shapely.distance(pt.values, g) / 1000
B["d_km"] = dist
log("BPS 2014 villages checked:", len(B))
for t in (0, 1, 5, 20):
    log(f"  point inside or within {t} km of its HDX unit polygon: {(dist <= t).mean():.4f}")
# by assignment route of the unit's HDX polygons (units holding a name_kec or code_lenient polygon vs code only)
h = pd.read_parquet(P / "4. cleandata/hdx_desa_satuan.parquet").dropna(subset=["unit_id"])
h["m"] = h.how.str.split(":").str[0].isin(["name_kec", "code_lenient"])
B["route"] = B.unit_id.map(h.groupby("unit_id").m.any().map({True: "name_kec/code_lenient", False: "code only"}))
log("by assignment route of the unit's polygons:\n" + B.groupby("route").d_km.agg(
    n="size", inside=lambda s: round((s == 0).mean(), 4), within_1km=lambda s: round((s <= 1).mean(), 4),
    over_5km=lambda s: int((s > 5).sum())).to_string())
far = B[B.d_km > 20]
log("far > 20 km by prov:", far.code.str[:2].value_counts().head(8).to_dict())
log(far.sort_values("d_km", ascending=False)[["code", "DESA", "KABKOT", "unit_id", "d_km"]].head(15).to_string())

qa = P / "quality_reports" / "qa" / "03a_peta_satuan_qa.md"
s = qa.read_text().split("\n## Uji independen")[0]
qa.write_text(s.rstrip() + "\n\n## Uji independen terhadap peta BPS 2014 (03b)\n\n```\n" + "\n".join(out) + "\n```\n")
