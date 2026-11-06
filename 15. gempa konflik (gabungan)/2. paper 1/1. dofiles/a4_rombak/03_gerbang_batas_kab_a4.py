"""03_gerbang_batas_kab_a4.py (2026-10-26)
Power gate for the v4 district-border design (state response after earthquakes), without any conflict item:
how many treated units of the v3 stacks touch a treated unit of ANOTHER district (2005 kabupaten code) with similar
shaking, how many district pairs and episodes supply them, and how different the districts' post-quake unexpected
spending (Belanja Tidak Terduga, DJPK APBD) is across those borders.

Input:  4. cleandata/peta_satuan_a3.gpkg, stack_v3_a3.dta (cls, stack, unit only), unit_episode_mmi_v3_a3.csv,
        episode_map_v3_a3.csv, 00. input/djpk_apbd/djpk_apbd_long.csv (+ pemda_list.csv for names)
Output: 3. temp/a4/gerbang_batas_pairs.csv, 2. log/a4_03_gerbang_batas_stdout.log (printed summary)
Notes:
  - District = first 4 digits of the 2005 unit code (2005 boundaries). Districts split after 2005 are not resolved
    here, so "different district" is a lower bound on the number of responding governments.
  - Similar shaking: |MMI difference| <= 0.5 within the episode.
"""
import logging
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S")
log = logging.getLogger(__name__)
PROJECT_ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
CD = PROJECT_ROOT / "4. cleandata"
TMP = PROJECT_ROOT / "3. temp" / "a4"
TMP.mkdir(parents=True, exist_ok=True)
MMI_TOL = 0.5

U = gpd.read_file(CD / "peta_satuan_a3.gpkg")[["unit_id2005", "geometry"]]
U = U.to_crs(4326) if U.crs and U.crs.to_epsg() != 4326 else U
assert not U.empty and U.unit_id2005.is_unique
st = pd.read_stata(CD / "stack_v3_a3.dta", columns=["unit", "stack", "cls"]).drop_duplicates(["unit", "stack"])
tr = st[st.cls >= 2]
log.info(f"v3 treated unit-stacks: {len(tr):,} in {tr['stack'].nunique()} stacks")
em = pd.read_csv(CD / "episode_map_v3_a3.csv")
log.info(f"episode_map columns: {list(em.columns)}")
mmi = pd.read_csv(CD / "unit_episode_mmi_v3_a3.csv", dtype={"unit": str})

# adjacency among treated units only (touching polygons)
T = U[U.unit_id2005.isin(tr.unit.unique())].copy()
T["geometry"] = T.geometry.buffer(0)
J = gpd.sjoin(T, T, predicate="intersects", how="inner", lsuffix="a", rsuffix="b")
J = J[J.unit_id2005_a < J.unit_id2005_b][["unit_id2005_a", "unit_id2005_b"]]
J = J.rename(columns={"unit_id2005_a": "a", "unit_id2005_b": "b"})
J["kab_a"], J["kab_b"] = J.a.str[:4], J.b.str[:4]
J = J[J.kab_a != J.kab_b]
log.info(f"touching treated pairs across 2005 districts (any stack): {len(J):,}")

# same stack, similar MMI
s_of = tr.groupby("unit")["stack"].apply(set).to_dict()
rows = []
key_ep = "stack" if "stack" in em.columns else None
for r in J.itertuples(index=False):
    for s in s_of.get(r.a, set()) & s_of.get(r.b, set()):
        rows.append((s, r.a, r.b, r.kab_a, r.kab_b))
P = pd.DataFrame(rows, columns=["stack", "a", "b", "kab_a", "kab_b"])
# MMI of each unit in the stack's episode: take the max MMI over the unit's episodes that start within the stack
mmi["ep"] = mmi.ep.astype(str)
mmi_max = mmi.groupby(["unit", "ep"]).mmi.max().reset_index()
st_ep = {}  # v3 stack id = episode id (YYYYMMDD + sequence), see episode_map_v3_a3.csv


def unit_mmi(u: str, s: int) -> float:
    """Max MMI of unit u over the episodes of stack s."""
    eps = st_ep.get(s, {str(s)})
    v = mmi_max[(mmi_max.unit == u) & (mmi_max.ep.isin(eps))].mmi
    return v.max() if len(v) else np.nan


if len(P):
    P["mmi_a"] = [unit_mmi(a, s) for a, s in zip(P.a, P["stack"])]
    P["mmi_b"] = [unit_mmi(b, s) for b, s in zip(P.b, P["stack"])]
    P["similar"] = (P.mmi_a - P.mmi_b).abs() <= MMI_TOL
P.to_csv(TMP / "gerbang_batas_pairs.csv", index=False)

S = P[P.similar] if len(P) else P
log.info(f"same-stack cross-district treated pairs: {len(P):,}; with |dMMI| <= {MMI_TOL}: {len(S):,}")
if len(S):
    g = S.groupby("stack").agg(pairs=("a", "size"),
                               units=("a", lambda x: len(set(x) | set(S.loc[x.index, "b"]))),
                               kab_pairs=("kab_a", lambda x: S.loc[x.index, ["kab_a", "kab_b"]].drop_duplicates().shape[0]))
    log.info("per stack (border pairs, distinct units, distinct district pairs):\n" + g.to_string())
    units = set(S.a) | set(S.b)
    log.info(f"TOTAL: {len(units):,} distinct border units ({len(units) / tr.unit.nunique():.1%} of treated units), "
             f"{S[['kab_a', 'kab_b']].drop_duplicates().shape[0]} district pairs, {S['stack'].nunique()} stacks")

# district response: unexpected spending (BTT) growth around each stack year, DJPK 2011-2025
apbd = PROJECT_ROOT / "00. input" / "djpk_apbd" / "djpk_apbd_long.csv"
if apbd.exists() and len(S):
    d = pd.read_csv(apbd, dtype=str)
    d = d[d.account.isin(["Belanja Tidak Terduga"])].copy()
    d["realised"] = pd.to_numeric(d.realised, errors="coerce")
    d["year"] = d.year.astype(int)
    log.info(f"DJPK BTT rows: {len(d):,}; years {d.year.min()}-{d.year.max()} (DJPK codes; name match to BPS "
             f"codes not done here, so only the spread of the BTT response is summarised)")
    d = d.sort_values(["prov", "pemda", "year"])
    d["dln"] = d.groupby(["prov", "pemda"]).realised.transform(lambda s: np.log1p(s).diff())
    for y in sorted({int(str(s)[:4]) for s in S["stack"]}):
        if y < 2012:
            continue
        x = d[d.year == y + 1].dln.dropna()
        log.info(f"BTT log change year {y}->{y + 1}, all districts: sd {x.std():.2f}, IQR "
                 f"[{x.quantile(.25):.2f}, {x.quantile(.75):.2f}], n {len(x)}")
