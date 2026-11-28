"""
d41_keseimbangan_kolom2_v4.py  (v2_fable; deviation D25(a), logged in log_deviasi_v3.md before this code)
-----------------------------
Balance of the 13 2005 covariates inside the comparison cells of Table T7, column (2): province x outcome status at
F-2, overlap 30, on the 45,980 units with all covariates. Statistic: dCdH-weighted (switchers per cell) mean of x among
switchers minus comparators of their (cell, F) in the l = 0 sample, in SD of x. Observed vs the d34 time redraws
(conditional on +-25% of observed switchers, and all draws); p per covariate and joint sum of z^2. No post-shock
outcome is used (the cells use the outcome two waves before the shock).
Input : 4. cleandata/{d10_panel_paparan_v3_vi.dta, d21b_krb_satuan_v3.dta, d34_tarikan_waktu_v4.npz, d34_mu_v4.parquet,
        d24_kovariat2005_v3.dta}
Output: 5. output/tables/d41_keseimbangan_kolom2_v4.csv ; log 2. log/d41_keseimbangan_kolom2_v4.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/d41_keseimbangan_kolom2_v4.py"
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

log = K.get_log("d41_keseimbangan_kolom2_v4")
T, MINC, SEED = 7, 30, 20261115
COV = ["multi_ethnic", "coastal", "agri_main", "st_kel", "urban", "fac_pusk", "fac_market", "fac_sd_n",
       "log_pop", "n_vil", "conf_any", "crime_theft", "crime_assault"]
L = pd.read_stata(K.CLEAN / "d10_panel_paparan_v3_vi.dta")
KRB = pd.read_stata(K.CLEAN / "d21b_krb_satuan_v3.dta").set_index("uid").krb_sedang_tinggi
L = L[L.uid.isin(KRB[KRB == 1].index)].sort_values(["uid", "t"])
uids = np.sort(L.uid.unique())
n = len(uids)
U1 = L[L.t == 1].set_index("uid").reindex(uids)
prov = U1.prov.to_numpy(int)
Yraw = L.pivot(index="uid", columns="t", values="y").reindex(index=uids, columns=range(1, T + 1)).to_numpy(float)
Yfe = L.pivot(index="uid", columns="t", values="y_fe").reindex(index=uids, columns=range(1, T + 1)).to_numpy(float)
Dfe = L.pivot(index="uid", columns="t", values="d_fe").reindex(index=uids, columns=range(1, T + 1)).to_numpy(int)
X = pd.read_stata(K.CLEAN / "d24_kovariat2005_v3.dta").set_index("uid").reindex(uids)[COV].to_numpy(float)
xok = np.isfinite(X).all(1)
assert int(xok.sum()) == 45980
sdx = X[xok].std(axis=0, ddof=1)
ti = np.arange(T)[None, :]


def cell_fm2(Y):
    s = np.full(Y.shape, 2, int)
    prev = Y[:, :-1]
    s[:, 1:] = np.where(np.isfinite(prev), (prev > 0).astype(int), 2)
    return prov[:, None] * 3 + s


def gap(Y, D):
    """weighted switcher - comparator gap in x within (cell, F), l = 0 sample, overlap MINC, units with full X."""
    Y = np.where(xok[:, None], Y, np.nan)
    cell = cell_fm2(Y)
    D1 = D[:, 0]
    chg = D != D1[:, None]
    F = np.where(chg.any(1), chg.argmax(1), T + 99)
    sw = (D1 == 0) & (F < T) & (F >= 1)
    base0 = D1 == 0
    num = np.zeros(len(COV))
    den = 0
    for f in np.unique(F[sw]):
        a = f - 1
        ok = np.isfinite(Y[:, f]) & np.isfinite(Y[:, a])
        ca = cell[:, a]
        s_i, c_i = sw & (F == f) & ok, base0 & (F > f) & ok
        for c in np.unique(ca[s_i]):
            s, cc = s_i & (ca == c), c_i & (ca == c)
            if cc.sum() < MINC:
                continue
            num += s.sum() * (X[s].mean(0) - X[cc].mean(0))
            den += int(s.sum())
    return num / den / sdx, den


g0, n0 = gap(Yfe, Dfe)
log.info(f"observed: switchers in balanced cells {n0}")
Z = np.load(K.CLEAN / "d34_tarikan_waktu_v4.npz")
assert np.array_equal(Z["uids"], uids) and int(Z["seed"]) == SEED
Gb, Cb, Db = Z["G"].astype(int), Z["C"].astype(int), Z["D"]
OBS_SW = int(pd.read_parquet(K.CLEAN / "d34_mu_v4.parquet").switcher.sum())
nsw = ((Gb > 0) & ~Db).sum(1)
sel = (nsw >= 0.75 * OBS_SW) & (nsw <= 1.25 * OBS_SW)
G = np.zeros((len(Gb), len(COV)))
for b in range(len(Gb)):
    Y = np.where((ti < Cb[b][:, None]) & ~Db[b][:, None], Yraw, np.nan)
    D = ((Gb[b][:, None] > 0) & (ti >= Gb[b][:, None])).astype(int)
    G[b] = gap(Y, D)[0]
    if (b + 1) % 250 == 0:
        log.info(f"  {b + 1}/{len(Gb)} draws")
rows = []
for nm, s in (("bersyarat", sel), ("semua", np.ones(len(Gb), bool))):
    d = G[s]
    m, sd = d.mean(0), d.std(0, ddof=1)
    z = (g0 - m) / sd
    zb = (d - m) / sd
    for j, c in enumerate(COV):
        rows.append(dict(ri=nm, kovariat=c, teramati=g0[j], rata_tarikan=m[j], sd_tarikan=sd[j], z=z[j],
                         p_ri=float((np.abs(d[:, j] - m[j]) >= abs(g0[j] - m[j]) - 1e-12).mean())))
    jo = float((z ** 2).sum())
    rows.append(dict(ri=nm, kovariat="gabungan (jumlah z^2)", teramati=jo,
                     p_ri=float(((zb ** 2).sum(1) >= jo - 1e-12).mean())))
R = pd.DataFrame(rows)
R.to_csv(K.TAB / "d41_keseimbangan_kolom2_v4.csv", index=False)
log.info("balance in column (2) cells (SD of x):\n" + R.round(3).to_string(index=False))
log.info("# done")
