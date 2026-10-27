"""
84c_price_mde_sim.py
--------------------
Minimum detectable effect of the commodity-price positive control (PAP v3) from PLACEBO price paths: in each replication
the seven wave values of each commodity's demeaned log window price are randomly re-ordered across waves (independently
by commodity), so each commodity keeps its own distribution of shocks but loses its real timing. Real price timing is not
used.

Input:  4. cleandata/panel_poly2005_a3.dta, price_commodity_wave_a3.csv, commodity2005_unit_a3.csv, cov2005_poly_a3.dta,
        unit_treat_v3_a3.csv
Output: 4. cleandata/price_mde_sim_a3.csv (rep, b_tree, b_all) and 4. cleandata/price_mde_draw1_a3.csv (replication 1
        data of the primary sample, for 84d_price_mde_check.do)

Specifications (fixed in PAP v3):
  primary   : y = unit FE + province x wave FE + b * s_win; sample = main sample, agri05 == 1, comm_group in
              {export_tree, unpriced} (s_win = 0 for unpriced). Coefficient b_tree (prediction b < 0? no: a higher world
              price raises the opportunity cost of fighting, so b < 0 means higher prices, fewer brawls).
  secondary : the same with the other priced commodities (rice, maize, sugar, tobacco, tea) added. Coefficient b_all.
  MDE = 2.80 x SD over replications; also expressed per SD of s_win among export-tree unit-waves.
"""
import logging
from pathlib import Path

import numpy as np
import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S")
log = logging.getLogger(__name__)

PROJECT_ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
CD = PROJECT_ROOT / "4. cleandata"
N_REPS = 500
SEED = 20261021

pan = pd.read_stata(CD / "panel_poly2005_a3.dta", columns=["id_parent_2005", "year_podes", "prov2", "kab4", "conflict_gate"])
pan["unit"] = pan.id_parent_2005.astype(str)
U = pd.read_csv(CD / "commodity2005_unit_a3.csv", dtype={"id_parent_2005": str}).rename(columns={"id_parent_2005": "unit"})
tr = pd.read_csv(CD / "unit_treat_v3_a3.csv", dtype={"unit": str})[["unit", "main_sample"]]
cov = pd.read_stata(CD / "cov2005_poly_a3.dta", columns=["id_parent_2005", "agri05"])
cov["unit"] = cov.id_parent_2005.astype(str)
D = (pan.merge(U[["unit", "comm05", "comm_group"]], on="unit", how="left", validate="m:1")
     .merge(tr, on="unit", how="left", validate="m:1").merge(cov[["unit", "agri05"]], on="unit", how="left", validate="m:1"))
D = D[(D.main_sample == 1) & (D.agri05 == 1)].reset_index(drop=True)
P = pd.read_csv(CD / "price_commodity_wave_a3.csv")
S = P.pivot(index="comm05", columns="year_podes", values="s_win")
WAVES = list(S.columns)
log.info(f"price matrix: {S.shape}; waves {WAVES}")


def demean2(x, a, b, iters=500, tol=1e-12):
    x = x.astype(float).copy()
    na, nb = np.bincount(a), np.bincount(b)
    for _ in range(iters):
        x0 = x.copy()
        x -= (np.bincount(a, x) / na)[a]
        x -= (np.bincount(b, x) / nb)[b]
        if np.max(np.abs(x - x0)) < tol:
            break
    return x


def setup(df):
    a = pd.factorize(df.unit)[0]
    b = pd.factorize(df.prov2.astype(str) + "_" + df.year_podes.astype(str))[0]
    yt = demean2(df.conflict_gate.to_numpy(float), a, b)
    return a, b, yt


def shock(df, Smat):
    s = np.zeros(len(df))
    priced = df.comm_group.isin(["export_tree", "other_priced"]).to_numpy()
    s[priced] = [Smat.at[c, t] for c, t in zip(df.comm05[priced], df.year_podes[priced])]
    return s


T = D[D.comm_group.isin(["export_tree", "unpriced"])].reset_index(drop=True)
A = D[D.comm_group.isin(["export_tree", "unpriced", "other_priced"])].reset_index(drop=True)
log.info(f"primary sample: {len(T):,} unit-waves, {T.unit.nunique():,} units ({T[T.comm_group == 'export_tree'].unit.nunique():,} "
         f"export-tree); 2005 mean conflict_gate {T[T.year_podes == 2005].conflict_gate.mean():.4f}")
log.info(f"secondary sample: {len(A):,} unit-waves, {A.unit.nunique():,} units")
sd_tree = float(np.std([S.at[c, t] for c, t in zip(T.comm05[T.comm_group == 'export_tree'],
                                                   T.year_podes[T.comm_group == 'export_tree'])]))
aT, bT, yT = setup(T)
aA, bA, yA = setup(A)
rng = np.random.default_rng(SEED)
out = []
for r in range(1, N_REPS + 1):
    Sp = S.copy()
    for c in Sp.index:
        Sp.loc[c] = rng.permutation(S.loc[c].to_numpy())
    sT = shock(T, Sp)
    xT = demean2(sT, aT, bT)
    b_tree = float(xT @ yT / (xT @ xT))
    sA = shock(A, Sp)
    xA = demean2(sA, aA, bA)
    b_all = float(xA @ yA / (xA @ xA))
    out.append({"rep": r, "b_tree": b_tree, "b_all": b_all})
    if r == 1:
        T.assign(s_sim=sT)[["unit", "year_podes", "prov2", "kab4", "conflict_gate", "s_sim"]].to_csv(
            CD / "price_mde_draw1_a3.csv", index=False)
    if r % 100 == 0:
        o = pd.DataFrame(out)
        log.info(f"  rep {r}: SD b_tree {o.b_tree.std():.5f}, SD b_all {o.b_all.std():.5f}")
O = pd.DataFrame(out)
O.to_csv(CD / "price_mde_sim_a3.csv", index=False)
for c in ["b_tree", "b_all"]:
    sd = O[c].std(ddof=1)
    log.info(f"{c}: mean {O[c].mean():+.5f}, SD {sd:.5f}, 2.5/97.5 pct {O[c].quantile(.025):+.5f} / "
             f"{O[c].quantile(.975):+.5f}, MDE(80%, 5%) = {2.8 * sd:.5f} per log point; per SD of s_win "
             f"({sd_tree:.3f}) = {2.8 * sd * sd_tree:.5f}")
log.info(f"replication 1: b_tree {O.b_tree[0]:.9f}")
