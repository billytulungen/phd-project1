"""
84a_rain_mde_sim.py
-------------------
Minimum detectable effect of the rainfall positive control (PAP v3, H2) from PLACEBO rainfall: each wave is assigned the
wet-season z-scores of a randomly drawn 1982-2004 base year (same year for every unit in that wave, so the spatial
pattern of a real season is kept). The real rainfall shocks of the panel waves are not used.

Input:  4. cleandata/panel_poly2005_a3.dta, rain_baseyear_z_a3.dta, rain_shock_wave_a3.dta (rain_far only),
        rainfed2005_unit_a3.csv, cov2005_poly_a3.dta, unit_treat_v3_a3.csv
Output: 4. cleandata/rain_mde_sim_a3.csv (rep, base years, b_int, b_main, g_prov) and 4. cleandata/rain_mde_draw1_a3.csv
        (data of replication 1, for the reghdfe check in 84b_rain_mde_check.do)

Specifications (fixed in PAP v3):
  primary   : y = unit FE + district x wave FE + g*z + b*(z x rainfed_sh05); sample agri05 == 1, rainfed_sh05 observed.
              H2 coefficient = b (prediction b < 0: less rain raises fights where farmland depends on rain).
  secondary : y = unit FE + province x wave FE + g*z, all main-sample units. Coefficient g.
  y = conflict_gate; main sample = no Aceh, no contaminated 2005 baseline, rain_far == 0; all seven waves.
  Coefficients by FWL with alternating projections over the two fixed effects; MDE = 2.80 x SD over replications.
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
SEED = 20261020
SEASON = {2005: "novapr", 2008: "novapr", 2011: "novmar", 2014: "novmar", 2018: "novapr", 2021: "novapr", 2024: "novapr"}

pan = pd.read_stata(CD / "panel_poly2005_a3.dta", columns=["id_parent_2005", "year_podes", "prov2", "kab4", "conflict_gate"])
pan["unit"] = pan.id_parent_2005.astype(str).str.zfill(10)
tr = pd.read_csv(CD / "unit_treat_v3_a3.csv", dtype={"unit": str})[["unit", "main_sample"]]
far = pd.read_stata(CD / "rain_shock_wave_a3.dta", columns=["id_parent_2005", "rain_far"]).drop_duplicates("id_parent_2005")
far["unit"] = far.id_parent_2005.astype(str)
rf = pd.read_csv(CD / "rainfed2005_unit_a3.csv", dtype={"id_parent_2005": str}).rename(columns={"id_parent_2005": "unit"})
cov = pd.read_stata(CD / "cov2005_poly_a3.dta", columns=["id_parent_2005", "agri05"])
cov["unit"] = cov.id_parent_2005.astype(str)
D = (pan.merge(tr, on="unit", how="left", validate="m:1").merge(far[["unit", "rain_far"]], on="unit", how="left", validate="m:1")
     .merge(rf[["unit", "rainfed_sh05"]], on="unit", how="left", validate="m:1")
     .merge(cov[["unit", "agri05"]], on="unit", how="left", validate="m:1"))
assert D.main_sample.notna().all() and D.rain_far.notna().all()
D = D[(D.main_sample == 1) & (D.rain_far == 0)].reset_index(drop=True)
D["season_type"] = D.year_podes.map(SEASON)
log.info(f"secondary sample: {len(D):,} unit-waves, {D.unit.nunique():,} units")
P = D[(D.agri05 == 1) & D.rainfed_sh05.notna()].reset_index(drop=True)
log.info(f"primary sample (agri05 == 1, rainfed_sh05 observed): {len(P):,} unit-waves, {P.unit.nunique():,} units; "
         f"baseline (2005) conflict_gate mean {P[P.year_podes == 2005].conflict_gate.mean():.4f}")

Z = pd.read_stata(CD / "rain_baseyear_z_a3.dta")
Z["unit"] = Z.id_parent_2005.astype(str)
ZW = {st: g.pivot(index="unit", columns="base_year", values="z_sim") for st, g in Z.groupby("season_type")}
BASE = sorted(Z.base_year.unique())


def demean2(x, a, b, iters=500, tol=1e-12):
    """Residual of x on two sets of fixed effects (integer codes a, b) by alternating projections."""
    x = x.astype(float).copy()
    na, nb = np.bincount(a), np.bincount(b)
    for _ in range(iters):
        x0 = x.copy()
        x -= (np.bincount(a, x) / na)[a]
        x -= (np.bincount(b, x) / nb)[b]
        if np.max(np.abs(x - x0)) < tol:
            break
    return x


def fwl(y, X, a, b):
    yt = demean2(y, a, b)
    Xt = np.column_stack([demean2(X[:, j], a, b) for j in range(X.shape[1])])
    return np.linalg.lstsq(Xt, yt, rcond=None)[0]


def zsim(df, years):
    return np.array([ZW[st].at[u, years[y]] for u, st, y in zip(df.unit, df.season_type, df.year_podes)])


aP = pd.factorize(P.unit)[0]
bP = pd.factorize(P.kab4.astype(str) + "_" + P.year_podes.astype(str))[0]
aD = pd.factorize(D.unit)[0]
bD = pd.factorize(D.prov2.astype(str) + "_" + D.year_podes.astype(str))[0]
yP, yD = P.conflict_gate.to_numpy(float), D.conflict_gate.to_numpy(float)
rng = np.random.default_rng(SEED)
out = []
for r in range(1, N_REPS + 1):
    years = {t: int(rng.choice(BASE)) for t in SEASON}
    zp = zsim(P, years)
    b = fwl(yP, np.column_stack([zp, zp * P.rainfed_sh05.to_numpy()]), aP, bP)
    zd = zsim(D, years)
    g = fwl(yD, zd[:, None], aD, bD)
    out.append({"rep": r, **{f"by{t}": years[t] for t in SEASON}, "b_main": b[0], "b_int": b[1], "g_prov": g[0]})
    if r == 1:
        P.assign(z_sim=zp)[["unit", "year_podes", "kab4", "prov2", "conflict_gate", "rainfed_sh05", "z_sim"]].to_csv(
            CD / "rain_mde_draw1_a3.csv", index=False)
    if r % 100 == 0:
        o = pd.DataFrame(out)
        log.info(f"  rep {r}: SD b_int {o.b_int.std():.5f}, SD g_prov {o.g_prov.std():.5f}")
O = pd.DataFrame(out)
O.to_csv(CD / "rain_mde_sim_a3.csv", index=False)
for c in ["b_int", "b_main", "g_prov"]:
    sd = O[c].std(ddof=1)
    log.info(f"{c}: mean {O[c].mean():+.5f}, SD {sd:.5f}, 2.5/97.5 pct {O[c].quantile(.025):+.5f} / {O[c].quantile(.975):+.5f}, "
             f"MDE(80%, 5%) = {2.8 * sd:.5f}")
log.info(f"replication 1 base years: {O.iloc[0][[f'by{t}' for t in SEASON]].to_dict()}; b_main {O.b_main[0]:.9f}, "
         f"b_int {O.b_int[0]:.9f}")
