"""
q07_dekomposisi_indeks3.py  (v2_fable; deviation D121, logged BEFORE this code; EXPLORATORY)
--------------------------
Splits index 3 (GMPE-predicted PGA, reference rock, no threshold) into its strong part (pairs with MMI >= V = index 5)
and its weak part (MMI < V), and estimates both jointly: plain TWFE (district-clustered t) and recentred (RI).
The q06 source is executed from its unit block to the end of the kernel block (no q06 output is written).
Output: 5. output/tables/q07_{1_dekomposisi,cek}.csv; 2. log/q07_dekomposisi_indeks3.log
"""
import os
import sys
import tempfile
import time
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
from scipy import sparse, stats

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import p73_umum as U  # noqa: E402

K = U.K
V2 = HERE.parent
CLEAN, TAB = V2 / "4. cleandata", V2 / "5. output/tables"
log = K.get_log("q07_dekomposisi_indeks3")
NMU, NRI, SEED_MU, SEED_RI = 2000, 2000, 20261210, 20261212
OUT = TAB
B11 = [2011, 2014, 2018, 2021, 2024]
CEK = []
T_START = time.time()
SMOKE = False


def cek(nama, nilai, lolos, ket=""):
    CEK.append(dict(cek=nama, nilai=str(nilai), lolos=bool(lolos), keterangan=ket))
    log.info(f"CHECK {nama}: {nilai} -> {'OK' if lolos else 'FAILED'} {ket}")
    pd.DataFrame(CEK).to_csv(OUT / "q07_cek.csv", index=False)
    assert lolos, nama


def note(butir, nilai, ket=""):
    log.info(f"NOTE {butir}: {nilai} {ket}")


Q6 = (HERE / "q06_indeks_bertahap_2011.py").read_text()
seg = Q6[Q6.index("# ═════ (1) units, population, outcome"):Q6.index("# ═════ (3) mu, validation")]
ns = dict(globals())
exec(compile(seg, "q06_segment", "exec"), ns)
N, ME, OBS6 = ns["N"], ns["ME"], ns["OBS"]
KS, KW = ns["K_PGA_RT"], (ns["K_PGA_R"] - ns["K_PGA_RT"]).tocsr()
KW.eliminate_zeros()
log.info(f"strong kernel {KS.nnz:,} pairs; weak kernel {KW.nnz:,} pairs")
cB = ns["g"]["cB"]


def ukur(t):
    Wg, Wn = ME["w_gmpe"](t, 6.0)[:, cB], ME["w_new"](t)
    return {"S": np.asarray(KS @ Wg, float), "W": np.asarray(KW @ Wg, float)}


OBS = ukur(ME["tq"])
e_ = float(np.abs(OBS["S"] + OBS["W"] - OBS6["G_PGA_R"]).max())
cek("C1 strong + weak = G of index 3 (q06 chain)", f"{e_:.1e}", e_ < 1e-8)
MU = {k: np.zeros_like(v) for k, v in OBS.items()}
rng = np.random.default_rng(SEED_MU)
for b in range(NMU):
    D = ukur(ME["draw"](rng))
    for k in MU:
        MU[k] += D[k]
    if (b + 1) % 250 == 0:
        log.info(f"  mu {b + 1}/{NMU}, {time.time() - T_START:.0f} s")
for k in MU:
    MU[k] /= NMU
Q6P = pd.read_parquet(CLEAN / "q06_indeks_2011.parquet")
piv = lambda c: Q6P.pivot(index="unit11_id", columns="wave", values=c).reindex(index=ns["POP"].unit11_id, columns=B11).to_numpy()  # noqa: E731
e_ = max(float(np.abs(MU["S"] - piv("mu_G_PGA_RT")).max()), float(np.abs(MU["S"] + MU["W"] - piv("mu_G_PGA_R")).max()))
cek("C2 mu strong = mu of index 5 and mu strong + weak = mu of index 3 (q06 parquet)", f"{e_:.1e}", e_ < 1e-8)
Y, POP = ns["Y"], ns["POP"]
pidx = np.unique(POP.prov.astype(str).to_numpy(), return_inverse=True)[1]
GI_u = np.unique(POP.kab.astype(str).to_numpy(), return_inverse=True)[1]
SD = {k: OBS[k].std(ddof=1) for k in OBS}


def fe(A, sp):
    r = A - A.mean(1, keepdims=True)
    if sp == 1:
        return r - r.mean(0, keepdims=True)
    npv = np.bincount(pidx)
    pm = np.vstack([np.bincount(pidx, r[:, j]) / npv for j in range(A.shape[1])]).T
    return r - pm[pidx]


def X_(D, form, cols, sp):
    return np.column_stack([fe(((D[k] - (MU[k] if form == "recentered" else 0.0)) / SD[k])[:, cols], sp).ravel() for k in ("S", "W")])


SAMP = {"2011-2024": [0, 1, 2, 3, 4], "tanpa 2021": [0, 1, 2, 4]}
RES, RI = [], {}
for sn, cols in SAMP.items():
    GI = np.repeat(GI_u, len(cols))
    NG = GI.max() + 1
    for sp in (1, 2):
        yt = fe(Y[:, cols], sp).ravel()
        for form in ("biasa", "recentered"):
            X = X_(OBS, form, cols, sp)
            XtXi = np.linalg.inv(X.T @ X)
            b = XtXi @ X.T @ yt
            e = yt - X @ b
            Sg = np.column_stack([np.bincount(GI, X[:, j] * e, minlength=NG) for j in range(2)])
            se = np.sqrt(np.diag(XtXi @ (Sg.T @ Sg) @ XtXi * NG / (NG - 1)))
            p = 2 * stats.t.sf(np.abs(b / se), NG - 1)
            for j, nm in enumerate(("kuat (MMI >= V)", "lemah (MMI < V)")):
                RES.append(dict(sampel=sn, spek=sp, bentuk=form, koef=nm, b=b[j], se_kab=se[j], p_t_kab=p[j], sd_x=SD["SW"[j]],
                                kor_xs=float(np.corrcoef(X[:, 0], X[:, 1])[0, 1]), rata_y=Y[:, cols].mean(), n_kab=NG))
            if form == "recentered":
                RI[sn, sp] = dict(b=b, cols=cols, yA=[yt - X[:, 1] * b[1], yt - X[:, 0] * b[0]], st=[])
                # D121a: equality in the same unit (g): y on total and weak (raw, recentred); 2nd coefficient = beta_weak - beta_strong
                Xr = np.column_stack([fe((OBS["S"] + OBS["W"] - MU["S"] - MU["W"])[:, cols], sp).ravel(), fe((OBS["W"] - MU["W"])[:, cols], sp).ravel()])
                br = np.linalg.solve(Xr.T @ Xr, Xr.T @ yt)
                RI[sn, sp, "selisih"] = dict(b=br, cols=cols, yA=[yt - Xr[:, 1] * br[1], yt - Xr[:, 0] * br[0]], st=[])
                for j, nm in enumerate(("kuat (MMI >= V)", "lemah (MMI < V)")):
                    RES.append(dict(sampel=sn, spek=sp, bentuk="recentered, per 1 g", koef=nm, b=b[j] / SD["SW"[j]], rata_y=Y[:, cols].mean(), n_kab=NG))
                RES.append(dict(sampel=sn, spek=sp, bentuk="recentered, per 1 g", koef="selisih lemah - kuat", b=br[1], rata_y=Y[:, cols].mean(), n_kab=NG))
rng = np.random.default_rng(SEED_RI)
for bb in range(NRI):
    D = ukur(ME["draw"](rng))
    for key, r in RI.items():
        sn, sp = key[0], key[1]
        if len(key) == 3:
            Xb = np.column_stack([fe((D["S"] + D["W"] - MU["S"] - MU["W"])[:, r["cols"]], sp).ravel(), fe((D["W"] - MU["W"])[:, r["cols"]], sp).ravel()])
        else:
            Xb = X_(D, "recentered", r["cols"], sp)
        Gb = Xb.T @ Xb
        r["st"].append([np.linalg.solve(Gb, Xb.T @ r["yA"][j])[j] for j in range(2)])
    if (bb + 1) % 250 == 0:
        log.info(f"  RI {bb + 1}/{NRI}, {time.time() - T_START:.0f} s")
RD = pd.DataFrame(RES)
RD["p_ri"] = np.nan
for key, r in RI.items():
    st = np.array(r["st"])
    sn, sp = key[0], key[1]
    if len(key) == 3:
        m = (RD.sampel == sn) & (RD.spek == sp) & (RD.koef == "selisih lemah - kuat")
        RD.loc[m, "p_ri"] = float((np.abs(st[:, 1]) >= abs(r["b"][1]) - 1e-15).mean())
        continue
    for j, nm in enumerate(("kuat (MMI >= V)", "lemah (MMI < V)")):
        m = (RD.sampel == sn) & (RD.spek == sp) & (RD.bentuk == "recentered") & (RD.koef == nm)
        RD.loc[m, "p_ri"] = float((np.abs(st[:, j]) >= abs(r["b"][j]) - 1e-15).mean())
        RD.loc[m, "ri_sd_nol"] = float(st[:, j].std(ddof=1))
RD.to_csv(OUT / "q07_1_dekomposisi.csv", index=False)
log.info("decomposition:\n" + RD.round(4).to_string(index=False))
ns["TD"].cleanup()
for f in ("1_dekomposisi", "cek"):
    log.info(f"output q07_{f}.csv sha256 {K.sha256(OUT / f'q07_{f}.csv')}")
log.info(f"# done (D121) in {time.time() - T_START:.0f} s")
