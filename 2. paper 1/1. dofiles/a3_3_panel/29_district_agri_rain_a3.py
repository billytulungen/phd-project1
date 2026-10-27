"""
29_district_agri_rain_a3.py
---------------------------
District-year panel (2005 districts) of agricultural output and wet-season rainfall, for the common-scale first stage of
PAP v3 (H3): does each shock move current agricultural production?

Input:  00. input/indo_dapoer/Econ_Data_Update2020.csv (GDP on agriculture, constant prices: old base 2000-2013, SNA 2008
        2010-2020), 4. cleandata/crosswalk_trace2005_a3.csv, 00. input/PODES/PODES 2005/podes05.dta (unit population),
        4. cleandata/chirps_unit_month_a3.parquet, 4. cleandata/district_year_a3.dta (earthquake exposure, 20_)
Output: 4. cleandata/district_agri_rain_a3.dta (kab05, year, agri_old, agri_sna, z_ws_d, n_units_rain, sh_any, sh_first,
        sh_ever, prov2); 4. cleandata/unit_year_rainz_a3.dta (id_parent_2005, year, z_ws_y) for the NDVI first stage

Definitions:
  - agri_old / agri_sna: summed over the reporting districts that make up each 2005 district, with the completeness
    rule of 20_district_panel_a3.py (a district-year is kept only if every child reporting in t-1, t or t+1 reports in t).
  - z_ws_d: population-weighted (PODES 2005) district mean of unit wet-season rainfall z for the season Nov(y-1)-Apr(y),
    each unit against its own 1982-2004 seasons. Only panel units (medium/high seismic hazard zones) have rainfall, so
    the district mean covers those units; n_units_rain counts them.
"""
import logging
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from district_match import X, match  # noqa: E402

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S")
log = logging.getLogger(__name__)

PROJECT_ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
IN = PROJECT_ROOT / "00. input"
CD = PROJECT_ROOT / "4. cleandata"
YEARS = range(2000, 2021)
BASE = range(1982, 2005)


def conv(n: str) -> str:
    """Same as 20_district_panel_a3.py: 'Banggai Kepulauan, Kab.' -> 'Kab. Banggai Kepulauan'; 'Kendari City' -> 'Kota Kendari'."""
    n = str(n).strip()
    for suf, pre in [(", Kab.", "Kab. "), (", Kab", "Kab. "), (", Kota", "Kota "), (" City", "Kota ")]:
        if n.endswith(suf):
            n = pre + n[: -len(suf)].strip()
            break
    return n.replace("Kepulauan Tidore", "Tidore Kepulauan")


# ── agricultural GDP to 2005 districts ───────────────────────────────────────
d = pd.read_csv(IN / "indo_dapoer" / "Econ_Data_Update2020.csv", encoding="latin-1")
SER = {"GDP on Agriculture Sector (in IDR Million), Constant Price": "agri_old",
       "GDP on Agriculture, Forestry & Fisheries Sector (in IDR Million), SNA 2008, Constant Price": "agri_sna"}
d = d[d["Series Name"].isin(SER)]
nm = {n: match(conv(n)) for n in d["Provinces Name"].unique()}
log.info(f"INDO-DAPOER names unmatched (provinces and others): {sum(v is None for v in nm.values())} of {len(nm)}")
d["did"] = d["Provinces Name"].map(nm)
yc = [c for c in d.columns if "[YR" in c]
O = d.dropna(subset=["did"]).melt(id_vars=["did", "Series Name"], value_vars=yc, var_name="y", value_name="v")
O["year"] = O.y.str[:4].astype(int)
O["v"] = pd.to_numeric(O.v, errors="coerce")
O["var"] = O["Series Name"].map(SER)
O = O.dropna(subset=["v"])
O["did"] = O.did.astype(int)
O = O.groupby(["did", "year", "var"]).v.first().reset_index()
O["kab05"] = O.did.map(X.set_index("did").bps_2005.astype(int))
assert O.kab05.notna().all()
have = O.assign(h=1).pivot_table(index=["kab05", "var", "did"], columns="year", values="h", fill_value=0)
rows = []
for (k5, var), g in O.groupby(["kab05", "var"]):
    h = have.loc[(k5, var)]
    for t in sorted(g.year.unique()):
        exp_ = [c for c in h.index if any(h.loc[c].get(y, 0) for y in (t - 1, t, t + 1))]
        pres = set(g.loc[g.year == t, "did"])
        if set(exp_) <= pres:
            rows.append((k5, t, var, g.loc[g.year == t, "v"].sum()))
A = pd.DataFrame(rows, columns=["kab05", "year", "var", "v"]).pivot_table(index=["kab05", "year"], columns="var",
                                                                         values="v").reset_index()
log.info(f"agricultural GDP: {A.agri_old.notna().sum():,} district-years (old base), {A.agri_sna.notna().sum():,} (SNA 2008)")

# ── unit -> 2005 district and population weight (as in 20_) ──────────────────
C = pd.read_csv(CD / "crosswalk_trace2005_a3.csv", dtype=str)
c05 = C[C.wave == "2005"].assign(k=lambda x: x.id_raw.str.zfill(10))
pp = pd.read_stata(IN / "PODES" / "PODES 2005" / "podes05.dta", columns=["id", "r401a", "r401b"], convert_categoricals=False)
pp["k"] = pp.id.astype(str).str.strip().str.replace(r"\.0$", "", regex=True).str.zfill(10)
pp = pp.drop_duplicates("k", keep=False)
pp["pop"] = pd.to_numeric(pp.r401a, errors="coerce").fillna(0) + pd.to_numeric(pp.r401b, errors="coerce").fillna(0)
c05 = c05.merge(pp[["k", "pop"]], on="k", how="left")
U = c05.groupby("unit_id2005").agg(kab05=("k", lambda s: s.str[:4].mode().iloc[0]), pop=("pop", "sum"))
U["kab05"] = U.kab05.astype(int)
U = U[U.kab05 >= 1100]
U.loc[U["pop"] <= 0, "pop"] = U["pop"][U["pop"] > 0].median()

# ── unit wet-season z by calendar year ───────────────────────────────────────
r = pd.read_parquet(CD / "chirps_unit_month_a3.parquet")
r["unit_id2005"] = r.unit_id2005.astype(str)
M = r.pivot(index="unit_id2005", columns="ym", values="prcp")
M = M[M.index.isin(U.index)]
log.info(f"units with rainfall and a 2005 district: {len(M):,}")


def season(y: int) -> pd.Series:
    cols = [(yy - 1960) * 12 + mm - 1 for yy, mm in [(y - 1, 11), (y - 1, 12), (y, 1), (y, 2), (y, 3), (y, 4)]]
    return M[cols].sum(axis=1)


clim = pd.concat([season(b) for b in BASE], axis=1)
mu, sd = clim.mean(axis=1), clim.std(axis=1, ddof=1)
Z = pd.DataFrame({y: (season(y) - mu) / sd for y in YEARS})
Z["kab05"] = U.kab05.reindex(Z.index).values
Z["pop"] = U["pop"].reindex(Z.index).values
R = []
for k5, g in Z.groupby("kab05"):
    w = g["pop"] / g["pop"].sum()
    for y in YEARS:
        R.append((k5, y, float((w * g[y]).sum()), len(g)))
R = pd.DataFrame(R, columns=["kab05", "year", "z_ws_d", "n_units_rain"])
UZ = Z[list(YEARS)].rename_axis("id_parent_2005").reset_index().melt(id_vars="id_parent_2005", var_name="year",
                                                                    value_name="z_ws_y")
UZ["year"] = UZ.year.astype(int)
UZ.to_stata(CD / "unit_year_rainz_a3.dta", write_index=False, version=118,
            variable_labels={"z_ws_y": "unit wet-season rain z, Nov(y-1)-Apr(y), vs 1982-2004"})
log.info(f"saved unit_year_rainz_a3.dta: {len(UZ):,} unit-years")

E = pd.read_stata(CD / "district_year_a3.dta", columns=["kab05", "year", "sh_any", "sh_first", "sh_ever", "prov2"])
E = E[E.year.isin(YEARS)]
P = E.merge(A, on=["kab05", "year"], how="left", validate="1:1").merge(R, on=["kab05", "year"], how="left", validate="1:1")
assert not P.duplicated(["kab05", "year"]).any()
log.info(f"district-years {len(P):,}; with agri_old {P.agri_old.notna().sum():,}; with rainfall {P.z_ws_d.notna().sum():,}; "
         f"both (old base) {(P.agri_old.notna() & P.z_ws_d.notna()).sum():,}")
op = CD / "district_agri_rain_a3.dta"
P.to_stata(op, write_index=False, version=118,
           variable_labels={"z_ws_d": "district mean wet-season rain z, Nov(y-1)-Apr(y), vs 1982-2004",
                            "agri_old": "GDP agriculture, constant prices (old base), IDR million",
                            "agri_sna": "GDP agriculture, forestry, fisheries, SNA 2008, constant prices, IDR million"})
log.info(f"saved {op}")
