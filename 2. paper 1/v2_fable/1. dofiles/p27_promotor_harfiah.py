"""
p27_promotor_harfiah.py  (v2_fable; deviation D65, logged before this code)
-----------------------
The promotor's formula taken literally: Gempa_it = sum_{t'=t-m}^{t} [ e^{-theta m} sum_k Richter_kt / d_ik^2 ]. The
bracket does not depend on t', so Gempa_it = (m+1) e^{-theta m} sum_k M_k / d_ik^2 over the quakes of "year t", a
constant times the current-year sum (the constant cancels per SD). Year t = the 12 months before the start of the
wave-t enumeration. Placebo: the same sum over the 12 months after the start of the enumeration. ComCat M >= 5 since
1990, all quakes, epicentral distance without a floor (literal) and with a 10 km floor. Panel B11, TWFE per SD,
unit + wave (N) and unit + province x wave (P), kabupaten clusters.
Output: 5. output/tables/p27_promotor_harfiah.csv; 2. log/p27_promotor_harfiah.log
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

log = K.get_log("p27_promotor_harfiah")
Z = np.load(K.CLEAN / "p17_kernel_tiga_v4.npz", allow_pickle=True)
UID, tq, mag, EN, WAVES = Z["uid"], Z["tq"], Z["mag"], Z["enum_days"], list(Z["waves"])
S = pd.read_stata(K.CLEAN / "p04_ide3_krb_B11.dta", columns=["uid", "wave", "prov", "kabn", "y"])
Yw = S.pivot(index="uid", columns="wave", values="y")
U1 = S.drop_duplicates("uid").set_index("uid").reindex(Yw.index)
units, Y, prov, kab = Yw.index.to_numpy(), Yw.to_numpy(float), U1.prov.to_numpy(), U1.kabn.to_numpy()
cols = [WAVES.index(w) for w in Yw.columns]
rows = pd.Index(UID).get_indexer(units)
qlat, qlon = np.radians(Z["qlat"]), np.radians(Z["qlon"])
ulat, ulon = np.radians(Z["ulat"][rows]), np.radians(Z["ulon"][rows])
Wy = np.zeros((len(tq), len(cols)))
Wp = np.zeros((len(tq), len(cols)))
for j, c in enumerate(cols):
    Wy[:, j] = ((tq > EN[c] - 365.25) & (tq <= EN[c])).astype(float)
    Wp[:, j] = ((tq > EN[c]) & (tq <= EN[c] + 365.25)).astype(float)
G = {f: np.zeros((len(units), len(cols))) for f in ("tanpa_lantai", "lantai10")}
Pl = {f: np.zeros((len(units), len(cols))) for f in G}
dmin = np.full(len(units), np.inf)
for i0 in range(0, len(units), 2000):
    sl = slice(i0, min(i0 + 2000, len(units)))
    h = (np.sin((qlat[None, :] - ulat[sl, None]) / 2) ** 2
         + np.cos(ulat[sl, None]) * np.cos(qlat[None, :]) * np.sin((qlon[None, :] - ulon[sl, None]) / 2) ** 2)
    d = 2 * 6371.0088 * np.arcsin(np.sqrt(np.clip(h, 0, 1)))
    for f, dd in (("tanpa_lantai", np.maximum(d, 1e-3)), ("lantai10", np.maximum(d, 10.0))):
        k = mag[None, :] / dd ** 2
        G[f][sl], Pl[f][sl] = k @ Wy, k @ Wp
    dmin[sl] = np.where(Wy.sum(1)[None, :] > 0, d, np.inf).min(1)


def demean(A, fe):
    Ai = A - A.mean(1, keepdims=True)
    if fe == "N":
        return Ai - Ai.mean(0, keepdims=True)
    out = np.empty_like(Ai)
    for p in np.unique(prov):
        m = prov == p
        out[m] = Ai[m] - Ai[m].mean(0, keepdims=True)
    return out


def ols_cl(yt, regs):
    A = np.column_stack([r.ravel() for r in regs])
    b = np.linalg.lstsq(A, yt.ravel(), rcond=None)[0]
    e = yt.ravel() - A @ b
    g = np.repeat(kab, yt.shape[1])
    Ai = np.linalg.pinv(A.T @ A)
    S_ = sum(np.outer(A[g == c].T @ e[g == c], A[g == c].T @ e[g == c]) for c in np.unique(g))
    n = len(np.unique(g))
    return b, np.sqrt(np.diag(Ai @ S_ @ Ai * n / (n - 1))), n


rows_out = []
for f in G:
    x, pl = G[f], Pl[f]
    sx = x.std(ddof=1)
    log.info(f"{f}: share of unit-waves with value 0 {np.mean(x == 0):.3f}; max/median {x.max() / np.median(x):.1f}; "
             f"top 1% share of total {np.sort(x.ravel())[-len(x.ravel()) // 100:].sum() / x.sum():.3f}")
    for fe in ("N", "P"):
        yt = demean(Y, fe)
        for spec, regs in (("statis", [x / sx]), ("dengan_plasebo", [x / sx, pl / sx])):
            b, se, n = ols_cl(yt, [demean(r, fe) for r in regs])
            tq_ = stats.t.ppf(0.975, n - 1)
            for k, nm in enumerate(["tahun_t", "plasebo_sesudah"][:len(regs)]):
                rows_out.append(dict(jarak=f, fe=fe, spek=spec, koef=nm, b=b[k], se=se[k], lo=b[k] - tq_ * se[k],
                                     hi=b[k] + tq_ * se[k], rerata_y=Y.mean(), sd_x=sx))
R = pd.DataFrame(rows_out)
R.to_csv(K.TAB / "p27_promotor_harfiah.csv", index=False)
log.info("literal promotor formula (per SD):\n" + R.round(4).to_string(index=False))
log.info("# done")
