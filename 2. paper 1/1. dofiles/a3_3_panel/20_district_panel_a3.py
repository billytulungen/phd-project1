"""20_district_panel_a3.py (2026-10-06)
District-year panel for the reconstruction and aid channels (70_district_reconstruction.do), on 2005 district
boundaries so that it nests the 2005 village panel and is stable over 2000-2025.

Districts: the 2005 district (`kab05`, the 2005 BPS code). Outcome sources report districts as they existed each year;
they are matched to `did` with district_match.match and summed over the children of each 2005 district. A 2005
district-year is kept only if every child that reports the variable in the year or in an adjacent year reports it
in that year (otherwise a split district would show a spurious fall).
Exposure, built from the village (unit) exposure of the main design: unit = 2005 polygon unit of
crosswalk_trace2005_a3, placed in its 2005 district; weight = unit population in PODES 2005 (r401a + r401b, summed
over member villages). For every year t:
  sh_any   population share of the district in units with any MMI >= VI event in t (repeat shocks included)
  sh_first population share in units whose first MMI >= VI shaking is in t
  sh_ever  population share in units shaken at MMI >= VI in or before t
  mmi_pop  population-weighted mean of the unit's highest event MMI in t (0 where no ShakeMap event)
  first_year = first year in which sh_first reaches T_SHARE of the population in one year
Outcomes:
  INDO-DAPOER (World Bank; labour from Sakernas August, 2007-2015 and 2017-2020): employed, employed in construction,
    unemployed, labour force, underemployed; GRDP construction and total, constant prices (2000-2013 old base;
    2010-2020 SNA 2008).
  SIKD clean file (realised, 2004-2015): total, capital, housing-and-settlement and public-order expenditure, grant
    revenue, emergency fund.
  DJPK portal (realised, 2011-2025, if parsed by 07d_djpk_apbd_download.py): total, capital, unforeseen
    expenditure, social assistance, grants given, grant revenue, emergency fund revenue (2020+).
Output: 4. cleandata/district_year_a3.dta (kab05, year, exposure, summed outcomes, n_child)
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

ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
IN = ROOT / "00. input"
CD = ROOT / "4. cleandata"
T_SHARE = 0.2
YEARS = range(2000, 2026)


def conv(n: str) -> str:
    """'Banggai Kepulauan, Kab.' -> 'Kab. Banggai Kepulauan'; 'Kendari City' -> 'Kota Kendari'."""
    n = str(n).strip()
    for suf, pre in [(", Kab.", "Kab. "), (", Kab", "Kab. "), (", Kota", "Kota "), (" City", "Kota ")]:
        if n.endswith(suf):
            n = pre + n[: -len(suf)].strip()
            break
    return n.replace("Kepulauan Tidore", "Tidore Kepulauan")


# ── exposure (2005 districts) ───────────────────────────────────────────────
C = pd.read_csv(CD / "crosswalk_trace2005_a3.csv", dtype=str)
c05 = C[C.wave == "2005"].assign(k=lambda x: x.id_raw.str.zfill(10))
pp = pd.read_stata(IN / "PODES" / "PODES 2005" / "podes05.dta", columns=["id", "r401a", "r401b"],
                   convert_categoricals=False)
pp["k"] = pp.id.astype(str).str.strip().str.replace(r"\.0$", "", regex=True).str.zfill(10)
pp = pp.drop_duplicates("k", keep=False)
pp["pop"] = pd.to_numeric(pp.r401a, errors="coerce").fillna(0) + pd.to_numeric(pp.r401b, errors="coerce").fillna(0)
c05 = c05.merge(pp[["k", "pop"]], on="k", how="left")
U = c05.groupby("unit_id2005").agg(kab05=("k", lambda s: s.str[:4].mode().iloc[0]), pop=("pop", "sum"))
U["kab05"] = U.kab05.astype(int)
bad = U[U.kab05 < 1100]
log.info(f"units with an invalid 2005 district code (the two Paberiwai units 0530203010, 0053020309, dropped from the "
         f"main panel as wrong-province polygons): {sorted(bad.index)}")
U = U[U.kab05 >= 1100]
log.info(f"units {len(U):,}; 2005 districts {U.kab05.nunique()}; units with zero population {int((U['pop'] <= 0).sum())}")
U.loc[U["pop"] <= 0, "pop"] = U["pop"][U["pop"] > 0].median()     # villages without a 2005 population record

ev = pd.read_csv(CD / "mmi_event_native_a3.csv", dtype={"unit_id2005": str})
ev["unit_id2005"] = ev.unit_id2005.str.zfill(10)
ev["year"] = pd.to_datetime(ev.event_date).dt.year
mmi_y = ev.groupby(["unit_id2005", "year"]).mmi_mean_event.max()
first = ev[ev.mmi_mean_event >= 6].groupby("unit_id2005").year.min()
M = mmi_y.unstack().reindex(index=U.index, columns=list(YEARS)).fillna(0)
U["fy"] = first.reindex(U.index)
rows = []
for d, g in U.groupby("kab05"):
    w = g["pop"] / g["pop"].sum()
    m = M.loc[g.index]
    for t in YEARS:
        rows.append((d, t, len(g), g["pop"].sum(), float((w * (m[t] >= 6)).sum()), float((w * (g.fy == t)).sum()),
                     float((w * (g.fy <= t)).sum()), float((w * m[t]).sum())))
P = pd.DataFrame(rows, columns=["kab05", "year", "n_units", "pop05", "sh_any", "sh_first", "sh_ever", "mmi_pop"])
fy = P[P.sh_first >= T_SHARE].groupby("kab05").year.min()
P["first_year"] = P.kab05.map(fy)
log.info(f"2005 districts {P.kab05.nunique()}; first year with >= {T_SHARE:.0%} of the population first shaken: "
         f"{fy.value_counts().sort_index().to_dict()}")

# ── outcomes at reporting-district level ────────────────────────────────────
O = []
d = pd.read_csv(IN / "indo_dapoer" / "Econ_Data_Update2020.csv", encoding="latin-1")
SER = {"Number of people employed": "emp", "Number of people employed in construction sector": "emp_con",
       "Number of people unemployed": "unemp", "Number of people in labor force": "lf",
       "Number of people underemployed": "underemp",
       "GDP on Construction Sector (in IDR Million), Constant Price": "grdp_con_old",
       "GDP on Construction Sector (in IDR Million), SNA 2008, Constant Price": "grdp_con",
       "Total GDP including Oil and Gas (in IDR Million), Constant Price": "grdp_old",
       "Total GDP including Oil and Gas (in IDR Million), SNA 2008, Constant Price": "grdp"}
d = d[d["Series Name"].isin(SER)]
nm = {n: match(conv(n)) for n in d["Provinces Name"].unique()}
log.info(f"INDO-DAPOER unmatched: {sorted(n for n, v in nm.items() if v is None)}")
d["did"] = d["Provinces Name"].map(nm)
yc = [c for c in d.columns if "[YR" in c]
L = d.dropna(subset=["did"]).melt(id_vars=["did", "Series Name"], value_vars=yc, var_name="y", value_name="v")
L["year"] = L.y.str[:4].astype(int)
L["v"] = pd.to_numeric(L.v, errors="coerce")
O.append(L.assign(var=L["Series Name"].map(SER))[["did", "year", "var", "v"]])

s = pd.read_stata(IN / "sikd" / "fiscal_sikd.dta")
s = s[s.region_type.isin(["Kab.", "Kota"])]
s["did"] = [match(n, "kab" if t == "Kab." else "kota") for n, t in zip(s.region, s.region_type)]
log.info(f"SIKD unmatched: {sorted(set(s.loc[s.did.isna(), 'region']))}")
SV = {"exp_tot_sikd": "sikd_exp_tot", "exp_cap_sikd": "sikd_exp_cap", "exp_hous_sikd": "sikd_exp_hous",
      "exp_publ_sikd": "sikd_exp_publ", "rev_grnt_sikd": "sikd_rev_grant", "fund_emer_sikd": "sikd_fund_emer"}
s = s.dropna(subset=["did"]).melt(id_vars=["did", "year"], value_vars=list(SV), var_name="var", value_name="v")
s["var"] = s["var"].map(SV)
O.append(s[["did", "year", "var", "v"]])

f = IN / "djpk_apbd" / "djpk_apbd_long.csv"
if f.exists():
    j = pd.read_csv(f)
    j = j[~j.name.str.startswith("Prov")]
    AC = {"Belanja Daerah": "djpk_exp_tot", "Belanja": "djpk_exp_tot", "Belanja Modal": "djpk_exp_cap",
          "Belanja Tidak Terduga": "djpk_btt", "Belanja Bantuan Sosial": "djpk_bansos",
          "Belanja Hibah": "djpk_hibah_out", "Pendapatan Hibah": "djpk_rev_grant", "Dana Darurat": "djpk_dana_darurat"}
    j = j[j.account.isin(AC)].drop_duplicates(["year", "prov", "pemda", "account"])
    nmj = {n: match(n) for n in j.name.unique()}
    log.info(f"DJPK unmatched: {sorted(n for n, v in nmj.items() if v is None)}")
    j["did"] = j.name.map(nmj)
    O.append(j.assign(var=j.account.map(AC)).rename(columns={"realised": "v"})[["did", "year", "var", "v"]])
else:
    log.warning("DJPK long file not found; DJPK columns omitted")

O = pd.concat(O).dropna(subset=["did", "v"])
O["did"] = O.did.astype(int)
O["year"] = O.year.astype(int)
O = O.groupby(["did", "year", "var"]).v.first().reset_index()

# ── sum to 2005 districts with the completeness rule ────────────────────────
O["kab05"] = O.did.map(X.set_index("did").bps_2005.astype(int))
assert O.kab05.notna().all()
have = O.assign(h=1).pivot_table(index=["kab05", "var", "did"], columns="year", values="h", fill_value=0)
rows = []
for (k5, var), g in O.groupby(["kab05", "var"]):
    h = have.loc[(k5, var)]
    yrs = sorted(g.year.unique())
    for t in yrs:
        exp_ = [c for c in h.index if any(h.loc[c].get(y, 0) for y in (t - 1, t, t + 1))]
        pres = set(g.loc[g.year == t, "did"])
        if set(exp_) <= pres:
            rows.append((k5, t, var, g.loc[g.year == t, "v"].sum(), len(pres)))
A = pd.DataFrame(rows, columns=["kab05", "year", "var", "v", "n_child"])
W = A.pivot_table(index=["kab05", "year"], columns="var", values="v").reset_index()
NC = A.groupby(["kab05", "year"]).n_child.max().reset_index()
P = P.merge(W, on=["kab05", "year"], how="left").merge(NC, on=["kab05", "year"], how="left")
P["prov2"] = P.kab05.astype(str).str.zfill(4).str[:2]
for v in [c for c in W.columns if c not in ("kab05", "year")]:
    log.info(f"  {v}: 2005 district-years {int(P[v].notna().sum()):,}, years "
             f"{int(P.loc[P[v].notna(), 'year'].min())}-{int(P.loc[P[v].notna(), 'year'].max())}")
assert not P.duplicated(["kab05", "year"]).any()
op = CD / "district_year_a3.dta"
P.to_stata(op, write_index=False, version=118)
log.info(f"saved {op}: {len(P):,} district-years, {P.kab05.nunique()} 2005 districts")
