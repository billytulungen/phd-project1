"""
q52_r2_v8.py  (v2_fable; deviation D191, logged BEFORE this code)
------------
Fit statistics for the 18 cells of the v8 main table (Bellemare 2022, table rows N and R2; MHY slide 21, RMSE):
SP2010-matched units, ln(population 2010) x wave controls, populations PU040 / PU025 / SEMUA, ShakeMap indices 10 and 9,
fixed effects F1 wave, F3 island x wave, F2 province x wave. Same engine as q40 (exact within transformation of a
balanced panel, controls partialled out by FWL), so the full-model residual equals the FWL residual.
  N      = units x 5 waves
  R2     = 1 - SSR / sum (y - ybar)^2           (unadjusted, full model including the fixed effects)
  R2_w   = 1 - SSR / sum (y after FE)^2         (within, relative to the fixed effects alone)
  RMSE   = sqrt(SSR / (N - rank)), rank = units + groups x (waves - 1) + 4 controls + 1 regressor
Gate: b equals q40 (|db| < 1e-9) for every cell.
Input : as q40; 5. output/tables/q40/q40_twfe.csv
Output: 5. output/tables/q52/q52_{fit,cek}.csv (aggregates only); 2. log/q52_r2_v8.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/q52_r2_v8.py"
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import p73_umum as U  # noqa: E402

K = U.K
V2 = HERE.parent
CLEAN, TAB = V2 / "4. cleandata", V2 / "5. output/tables"
SP2010 = V2.parent / "00. input/cassidy/extracted/census/pop_village_2010.dta"
OUT = TAB / "q52"
OUT.mkdir(parents=True, exist_ok=True)
log = K.get_log("q52_r2_v8")
log.info("# q52 started (D191)")
B11 = [2011, 2014, 2018, 2021, 2024]
NW = len(B11)
IDX = ["MMI_SM", "PGA_SM"]
SPECS = [1, 3, 2]
PULAU = {"1": "Sumatra", "2": "Sumatra", "3": "Jawa", "5": "Bali-Nusa Tenggara", "6": "Kalimantan", "7": "Sulawesi",
         "8": "Maluku", "9": "Papua"}
POPS = {"PU040": "q30_pop_pu040_v2.parquet", "PU025": "q30_pop_pu025_v2.parquet", "SEMUA": "q17_indeks_semua.parquet"}
CEK = []


def cek(nama, nilai, lolos):
    CEK.append(dict(cek=nama, nilai=str(nilai), lolos=bool(lolos)))
    log.info(f"CHECK {nama}: {nilai} -> {'OK' if lolos else 'FAILED'}")
    pd.DataFrame(CEK).to_csv(OUT / "q52_cek.csv", index=False)
    assert lolos, nama


def gw(A, gi):
    n_ = np.bincount(gi)
    return np.vstack([np.bincount(gi, A[:, j], minlength=len(n_)) / n_ for j in range(A.shape[1])]).T[gi]


def fe(A, gi):
    """q40: unit FE, then group x wave FE (gi None = wave FE), balanced panel."""
    r = A - A.mean(1, keepdims=True)
    return r - r.mean(0, keepdims=True) if gi is None else r - gw(r, gi)


SP = pd.read_stata(SP2010, columns=["id_sp2010", "pop_2010"])
SP["code2011"] = SP.id_sp2010.astype("int64").astype(str)
XW = pd.read_parquet(CLEAN / "q01_crosswalk_2011.parquet")
MEM = XW[(XW.wave == 2011) & XW.has_podes.astype(bool)][["code", "unit11_id"]].rename(columns={"code": "code2011"})
MEM = MEM.merge(SP[["code2011", "pop_2010"]], on="code2011", how="left")
UP = MEM.groupby("unit11_id").agg(n_desa=("code2011", "size"), n_cocok=("pop_2010", "count"), pop=("pop_2010", "sum"))
UP["lengkap"] = UP.n_desa == UP.n_cocok
SAT = pd.read_parquet(CLEAN / "q01_satuan_2011.parquet", columns=["unit11_id", "prov"]).set_index("unit11_id")
Q40 = pd.read_csv(TAB / "q40/q40_twfe.csv")
Q40 = Q40[(Q40.sampel == "sp2010") & Q40.kontrol_pend2010]

R = []
for pop, fn in POPS.items():
    Q = pd.read_parquet(CLEAN / fn, columns=["unit11_id", "wave", "y"] + [f"G_{k}" for k in IDX])
    units_all = Q.unit11_id.drop_duplicates().to_numpy()
    up = UP.reindex(units_all)
    keep = up.lengkap.to_numpy(bool)
    units = units_all[keep]
    piv = lambda c: Q.pivot(index="unit11_id", columns="wave", values=c).reindex(index=units, columns=B11).to_numpy(float)  # noqa: E731
    Y = piv("y")
    prov = SAT.reindex(units).prov.astype(str).to_numpy()
    gidx = {1: None, 2: np.unique(prov, return_inverse=True)[1], 3: np.unique([PULAU[p_[0]] for p_ in prov], return_inverse=True)[1]}
    lp = np.log(up["pop"].to_numpy(float)[keep])
    n = len(units)
    N = n * NW
    tss = float(((Y - Y.mean()) ** 2).sum())
    for k in IDX:
        G = piv(f"G_{k}")
        SD = G.std(ddof=1)
        for sp in SPECS:
            yw, x_ = fe(Y, gidx[sp]).ravel(), fe(G / SD, gidx[sp]).ravel()
            Z = np.column_stack([fe(np.outer(lp, np.eye(NW)[j]), gidx[sp]).ravel() for j in range(1, NW)])
            y_ = yw - Z @ np.linalg.lstsq(Z, yw, rcond=None)[0]
            x_ = x_ - Z @ np.linalg.lstsq(Z, x_, rcond=None)[0]
            b = float(x_ @ y_ / (x_ @ x_))
            ssr = float(((y_ - b * x_) ** 2).sum())
            ng = 1 if gidx[sp] is None else int(gidx[sp].max() + 1)
            rank = n + ng * (NW - 1) + (NW - 1) + 1
            ref = Q40[(Q40.populasi == pop) & (Q40.indeks == k) & (Q40.spek == sp)]
            assert len(ref) == 1
            R.append(dict(populasi=pop, indeks=k, spek=sp, n_satuan=n, n_obs=N, b=b, b_q40=float(ref.b.iloc[0]),
                          r2=1 - ssr / tss, r2_within=1 - ssr / float(yw @ yw), rmse=float(np.sqrt(ssr / (N - rank))),
                          df_resid=N - rank, rata_y=float(Y.mean())))
D = pd.DataFrame(R)
cek("C1 b = q40 main table for all 18 cells", f"{len(D)} cells; max |db| {np.abs(D.b - D.b_q40).max():.1e}",
    len(D) == 18 and np.abs(D.b - D.b_q40).max() < 1e-9)
cek("C2 0 <= R2_within <= R2 <= 1", f"R2 [{D.r2.min():.4f}, {D.r2.max():.4f}]; within [{D.r2_within.min():.5f}, {D.r2_within.max():.5f}]",
    ((D.r2_within >= 0) & (D.r2_within <= D.r2) & (D.r2 <= 1)).all())
D.to_csv(OUT / "q52_fit.csv", index=False)
with pd.option_context("display.width", 220):
    log.info("fit statistics:\n" + D.round(5).to_string(index=False))
log.info(f"checks: {len(CEK)} passed\n# done (D191)")
