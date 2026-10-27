"""16_diversity_unit_a3.py (2026-10-05)
Pre-quake (PODES 2005) group divisions at the unit level, for the common-threat heterogeneity test (66_*.do):
  multi_eth05   village inhabited by more than one ethnic group (r710 == 1; any member village)
  n_rel05       number of religions with a place of worship in the unit (Islam: masjid or surau, Protestant church,
                Catholic church, pura, vihara/klenteng; r703a-f)
  maj_eth05     majority ethnic group (r711, BPS code; for units of several 2005 villages, the most common code)
  nb_diff_eth   share of touching units whose majority ethnic group differs from the unit's own
  nb_n          number of touching units with a known majority ethnic group
  kec_F, kec_P  fractionalisation / polarisation of village majority groups within the 2005 subdistrict (unweighted);
  kec_Fw, kec_Pw  same, villages weighted by 2005 population
Input : 00. input/PODES/PODES 2005/podes05.dta, 4. cleandata/crosswalk_trace2005_a3.csv, peta_satuan_a3.gpkg
Output: 4. cleandata/diversity2005_unit_a3.csv
"""
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
d = pd.read_stata(ROOT / "00. input" / "PODES" / "PODES 2005" / "podes05.dta",
                  columns=["id", "r710", "r711", "r703a", "r703b", "r703c", "r703d", "r703e", "r703f"],
                  convert_categoricals=False)
d["k"] = d.id.astype(str).str.strip().str.replace(r"\.0$", "", regex=True).str.zfill(10)
d = d.drop_duplicates("k", keep=False)
num = lambda s: pd.to_numeric(s, errors="coerce")
d["multi"] = (num(d.r710) == 1).astype(float)
rel = pd.DataFrame({"islam": num(d.r703a).fillna(0) + num(d.r703b).fillna(0), "prot": num(d.r703c), "cath": num(d.r703d),
                    "hindu": num(d.r703e), "budd": num(d.r703f)}).fillna(0)
d[["islam", "prot", "cath", "hindu", "budd"]] = (rel > 0).astype(int).values
d["eth"] = d.r711.astype(str).str.strip().replace({"": np.nan, "nan": np.nan})

C = pd.read_csv(ROOT / "4. cleandata" / "crosswalk_trace2005_a3.csv", dtype=str)
C = C[C.wave == "2005"].assign(k=lambda x: x.id_raw.str.zfill(10))[["unit_id2005", "k"]]
m = C.merge(d, on="k", how="left")
g = m.groupby("unit_id2005")
U = pd.DataFrame({"multi_eth05": g.multi.max(),
                  "n_rel05": g[["islam", "prot", "cath", "hindu", "budd"]].max().sum(axis=1),
                  "maj_eth05": g.eth.agg(lambda s: s.dropna().mode().iloc[0] if s.notna().any() else np.nan)}).reset_index()

P = gpd.read_file(ROOT / "4. cleandata" / "peta_satuan_a3.gpkg")[["unit_id2005", "geometry"]].to_crs(6933)
P["geometry"] = P.geometry.buffer(0)
t = gpd.sjoin(P, P, predicate="intersects", how="inner")
t = t[t.unit_id2005_left != t.unit_id2005_right][["unit_id2005_left", "unit_id2005_right"]]
eth = U.set_index("unit_id2005").maj_eth05
t["e_own"] = t.unit_id2005_left.map(eth)
t["e_nb"] = t.unit_id2005_right.map(eth)
t = t[t.e_own.notna() & t.e_nb.notna()]
t["diff"] = (t.e_own != t.e_nb).astype(float)
nb = t.groupby("unit_id2005_left").agg(nb_diff_eth=("diff", "mean"), nb_n=("diff", "size"))
U = U.merge(nb, left_on="unit_id2005", right_index=True, how="left")
# between-village division within the subdistrict (Bazzi et al. 2019: villages self-segregate along ethnic lines, so
# local diversity shows up ACROSS villages): shares of 2005 villages by majority group in each 2005 subdistrict,
# unweighted and weighted by village population; F = 1 - sum s^2, P = 4 sum s^2 (1 - s)
d["kec"] = d.k.str[:7]
pp = pd.read_stata(ROOT / "00. input" / "PODES" / "PODES 2005" / "podes05.dta", columns=["id", "r401a", "r401b"],
                   convert_categoricals=False)
pp["k"] = pp.id.astype(str).str.strip().str.replace(r"\.0$", "", regex=True).str.zfill(10)
d = d.merge(pp.drop_duplicates("k", keep=False).assign(pop=lambda x: num(x.r401a) + num(x.r401b))[["k", "pop"]],
                                on="k", how="left")
def fp(sh):
    s2 = (sh ** 2)
    return 1 - s2.sum(), 4 * (s2 * (1 - sh)).sum()
rows = []
for kec, x in d[d.eth.notna()].groupby("kec"):
    s_u = x.eth.value_counts(normalize=True)
    w = x.groupby("eth")["pop"].sum()
    s_w = w / w.sum() if w.sum() > 0 else s_u
    fu, pu = fp(s_u)
    fw, pw = fp(s_w)
    rows.append((kec, len(x), fu, pu, fw, pw))
K = pd.DataFrame(rows, columns=["kec", "kec_nvil", "kec_F", "kec_P", "kec_Fw", "kec_Pw"])
U["kec"] = U.unit_id2005.str[:7]
U = U.merge(K, on="kec", how="left").drop(columns="kec")
print(K[["kec_nvil", "kec_F", "kec_P", "kec_Fw", "kec_Pw"]].describe().round(3).to_string())
print("subdistricts where all villages share one majority group:", round(float((K.kec_F == 0).mean()), 3))
op = ROOT / "4. cleandata" / "diversity2005_unit_a3.csv"
U.to_csv(op, index=False)
print(U[["multi_eth05", "n_rel05", "nb_diff_eth", "nb_n"]].describe().round(3).to_string())
print("share of units with any ethnically different touching neighbour:", round(float((U.nb_diff_eth > 0).mean()), 3))
print(f"saved {op}: {len(U):,} units")
