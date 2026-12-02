"""
q48b_sulteng_v8.py  (v2_fable; deviation D175a, logged BEFORE this code; DESCRIPTIVE)
------------------
How much of the v8 main estimate comes from Central Sulawesi (province 72)? On the v8 estimation sample
(SP2010-matched units of PU040 / PU025; unit + province x wave FE and ln(pop 2010) x wave partialled out, as q48),
with residualised exposure g and outcome y: b = sum(g*y) / sum(g^2); the province's share of units, of sum(g^2)
(identifying variation) and of sum(g*y) (its contribution to b); wave means of y and G inside and outside the province.
Gate: sum(g*y) / sum(g^2) = q40 b.
Output: 5. output/tables/q48/q48b_{pangsa,gelombang,cek}.csv; 2. log/q48b_sulteng_v8.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/q48b_sulteng_v8.py"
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
ROOT = V2.parent
CLEAN, TAB = V2 / "4. cleandata", V2 / "5. output/tables"
OUT = TAB / "q48"
log = K.get_log("q48b_sulteng_v8")
log.info("# q48b started (D175a)")
W5 = [2011, 2014, 2018, 2021, 2024]
IDX = ["MMI_SM", "PGA_SM"]
POPS = {"PU040": "q30_pop_pu040_v2.parquet", "PU025": "q30_pop_pu025_v2.parquet"}
CEK = []


def cek(nama, nilai, lolos):
    CEK.append(dict(cek=nama, nilai=str(nilai), lolos=bool(lolos)))
    log.info(f"CHECK {nama}: {nilai} -> {'OK' if lolos else 'FAILED'}")
    pd.DataFrame(CEK).to_csv(OUT / "q48b_cek.csv", index=False)
    assert lolos, nama


def demean(A, ui, gi, tol=1e-12, it=10000):
    nu, ng = np.bincount(ui), np.bincount(gi)
    R = A.copy()
    for _ in range(it):
        prev = R.copy()
        R = R - np.vstack([np.bincount(ui, R[:, j], minlength=len(nu)) / nu for j in range(R.shape[1])]).T[ui]
        R = R - np.vstack([np.bincount(gi, R[:, j], minlength=len(ng)) / ng for j in range(R.shape[1])]).T[gi]
        if np.abs(R - prev).max() < tol:
            break
    return R


SP = pd.read_stata(ROOT / "00. input/cassidy/extracted/census/pop_village_2010.dta", columns=["id_sp2010", "pop_2010"])
SP["code"] = SP.id_sp2010.astype("int64").astype(str)
CW = pd.read_parquet(CLEAN / "q01_crosswalk_2011.parquet", columns=["wave", "code", "unit11_id", "has_podes"])
CW = CW[CW.has_podes & (CW.wave == 2011)].copy()
CW["code"] = CW.code.astype(str).str.zfill(10)
MEM = CW[["code", "unit11_id"]].merge(SP[["code", "pop_2010"]], on="code", how="left")
UP = MEM.groupby("unit11_id").agg(n_desa=("code", "size"), n_cocok=("pop_2010", "count"), pop=("pop_2010", "sum"))
UP["lengkap"] = UP.n_desa == UP.n_cocok
SAT = pd.read_parquet(CLEAN / "q01_satuan_2011.parquet", columns=["unit11_id", "prov"]).set_index("unit11_id")
Q40 = pd.read_csv(TAB / "q40/q40_twfe.csv")
Q40 = Q40[(Q40.sampel == "sp2010") & Q40.kontrol_pend2010 & (Q40.spek == 2)]

RP, RW = [], []
for pop, fn in POPS.items():
    Q = pd.read_parquet(CLEAN / fn, columns=["unit11_id", "wave", "y"] + [f"G_{k}" for k in IDX])
    units = Q.unit11_id.drop_duplicates()
    units = units[UP.reindex(units).lengkap.to_numpy(bool)].to_numpy()
    Q = Q[Q.unit11_id.isin(units)].join(SAT, on="unit11_id")
    Q["prov"] = Q.prov.astype(str)
    Q["lnpop"] = np.log(UP.reindex(Q.unit11_id)["pop"].to_numpy(float))
    s72 = (Q.prov == "72").to_numpy()
    ui = np.unique(Q.unit11_id, return_inverse=True)[1]
    gi = np.unique(Q.prov + "_" + Q.wave.astype(str), return_inverse=True)[1]
    Zc = np.column_stack([(Q.wave == w).to_numpy(float) * Q.lnpop.to_numpy(float) for w in W5[1:]])
    for k in IDX:
        SD = Q[f"G_{k}"].std(ddof=1)
        A = demean(np.column_stack([Q.y.to_numpy(float), Q[f"G_{k}"].to_numpy(float) / SD, Zc]), ui, gi)
        P = np.linalg.lstsq(A[:, 2:], A[:, :2], rcond=None)[0]
        R = A[:, :2] - A[:, 2:] @ P
        y, g = R[:, 0], R[:, 1]
        b = (g * y).sum() / (g * g).sum()
        r = Q40[(Q40.populasi == pop) & (Q40.indeks == k)].iloc[0]
        cek(f"G0 {pop} {k} b = q40", f"{b:.8f} vs {r.b:.8f}", abs(b - r.b) < 1e-7)
        RP.append(dict(populasi=pop, indeks=k, b=b, n_satuan=len(units), n_satuan_72=int(Q[s72].unit11_id.nunique()),
                       pangsa_satuan_72=Q[s72].unit11_id.nunique() / len(units),
                       pangsa_var_72=(g[s72] ** 2).sum() / (g ** 2).sum(),
                       pangsa_kov_72=(g[s72] * y[s72]).sum() / (g * y).sum(),
                       b_kontribusi_72=(g[s72] * y[s72]).sum() / (g * g).sum(),
                       b_kontribusi_lain=(g[~s72] * y[~s72]).sum() / (g * g).sum()))
    for grp, m in (("Sulawesi Tengah", s72), ("lain", ~s72)):
        w = Q[m].groupby("wave").agg(y=("y", "mean"), G_MMI=("G_MMI_SM", "mean"), G_PGA=("G_PGA_SM", "mean"), n=("unit11_id", "nunique"))
        for wv, rr in w.iterrows():
            RW.append(dict(populasi=pop, kelompok=grp, wave=wv, **rr.to_dict()))

pd.DataFrame(RP).to_csv(OUT / "q48b_pangsa.csv", index=False)
pd.DataFrame(RW).to_csv(OUT / "q48b_gelombang.csv", index=False)
with pd.option_context("display.width", 220, "display.max_columns", 20):
    log.info("shares:\n" + pd.DataFrame(RP).round(4).to_string(index=False))
    log.info("wave means:\n" + pd.DataFrame(RW).round(3).to_string(index=False))
log.info(f"checks: {len(CEK)} passed\n# done (D175a)")
