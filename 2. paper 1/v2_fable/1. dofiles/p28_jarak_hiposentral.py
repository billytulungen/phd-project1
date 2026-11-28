"""
p28_jarak_hiposentral.py  (v2_fable; deviation D66, logged in log_deviasi_v3.md before this code)
------------------------
Distance in the promotor's exposure index. Until now d_ik = epicentral great-circle distance from the ComCat
epicentre to the representative point of the unit polygon (HDX 2020), depth ignored, floored at 10 km. Here the
hypocentral distance r_ik = sqrt(d_ik^2 + depth_k^2) is used instead. Variants (all: ComCat M >= 5 since 1990,
0 < age <= 15, weight 2^(-age/6)):
  (a) epicentral, max(d, 10)        reference, must equal p19 B11
  (b) hypocentral, max(r, 10)
  (c) hypocentral, no floor (r >= depth >= 0.8 km)
  (d) hypocentral, only quakes with r <= 50 km, max(r, 10)
Panel B11 (17,505 units). Static TWFE per SD of the index, unit + wave (N) and unit + province x wave (P);
distributed lag on the new component (F1 = quakes after the enumeration, placebo; L0; L1; L2) on waves 2011-2021, N;
kabupaten clusters. Randomization inference: 2,000 S3 draws (sequence start dates permuted within Slab2 zone,
seed 20261209) for the static N coefficient and F1.
Input : 4. cleandata/{p17_kernel_tiga_v4.npz, p14_gempa_rangkaian.csv, p04_ide3_krb_B11.dta},
        5. output/tables/p19_ri_twfe_promotor.csv (check)
Output: 5. output/tables/p28_jarak_hiposentral.csv; 2. log/p28_jarak_hiposentral.log
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

log = K.get_log("p28_jarak_hiposentral")
NDRAW, SEED = 2000, 20261209
TQ16 = stats.t.ppf(0.975, 16)

Z = np.load(K.CLEAN / "p17_kernel_tiga_v4.npz", allow_pickle=True)
UID, tq, zones, seq, mag = Z["uid"], Z["tq"], Z["zone"], Z["seq"], Z["mag"]
EN, WAVES = Z["enum_days"], list(Z["waves"])
NW = len(WAVES)
C = pd.read_csv(K.CLEAN / "p14_gempa_rangkaian.csv")
assert len(C) == len(tq) and np.allclose(C.mag.to_numpy(), mag) and (C.seq.to_numpy() == seq).all()
depth = C.depth.to_numpy(float)
assert np.isfinite(depth).all()
log.info(f"catalogue: {len(C):,} quakes; depth median {np.median(depth):.1f} km, share > 70 km {np.mean(depth > 70):.3f}")

S = pd.read_stata(K.CLEAN / "p04_ide3_krb_B11.dta", columns=["uid", "wave", "prov", "kabn", "y"])
Yw = S.pivot(index="uid", columns="wave", values="y")
U1 = S.drop_duplicates("uid").set_index("uid").reindex(Yw.index)
units, Y, prov, kab = Yw.index.to_numpy(), Yw.to_numpy(float), U1.prov.to_numpy(), U1.kabn.to_numpy()
cols = [WAVES.index(w) for w in Yw.columns]
rows = pd.Index(UID).get_indexer(units)
assert (rows >= 0).all()
qlat, qlon = np.radians(Z["qlat"]), np.radians(Z["qlon"])
ulat, ulon = np.radians(Z["ulat"][rows]), np.radians(Z["ulon"][rows])
log.info(f"B11: units {len(units):,}, waves {list(Yw.columns)}")

VAR = ["a_episentral_lantai10", "b_hiposentral_lantai10", "c_hiposentral_tanpa_lantai", "d_hiposentral_r50"]
KD = {v: np.empty((len(units), len(tq)), np.float32) for v in VAR}
for i0 in range(0, len(units), 2000):
    sl = slice(i0, min(i0 + 2000, len(units)))
    h = (np.sin((qlat[None, :] - ulat[sl, None]) / 2) ** 2
         + np.cos(ulat[sl, None]) * np.cos(qlat[None, :]) * np.sin((qlon[None, :] - ulon[sl, None]) / 2) ** 2)
    d = 2 * 6371.0088 * np.arcsin(np.sqrt(np.clip(h, 0, 1)))
    r = np.sqrt(d ** 2 + depth[None, :] ** 2)
    KD[VAR[0]][sl] = mag[None, :] / np.maximum(d, 10.0) ** 2
    KD[VAR[1]][sl] = mag[None, :] / np.maximum(r, 10.0) ** 2
    KD[VAR[2]][sl] = mag[None, :] / r ** 2
    KD[VAR[3]][sl] = np.where(r <= 50, mag[None, :] / np.maximum(r, 10.0) ** 2, 0.0)
del h, d, r


def weights(t: np.ndarray) -> np.ndarray:
    """Quake x (total, new) x waves, as p19."""
    W = np.zeros((len(t), 2 * NW), np.float32)
    for c in range(NW):
        age = (EN[c] - t) / 365.25
        ok = (age > 0) & (age <= 15)
        g = np.where(ok, 2.0 ** (-np.where(ok, age, 0.0) / 6), 0.0)
        prev = EN[c - 1] if c > 0 else EN[c] - 3 * 365.25
        W[:, c] = g
        W[:, NW + c] = np.where(ok & (t > prev), g, 0.0)
    return W


def demean(A: np.ndarray, fe: str) -> np.ndarray:
    Ai = A - A.mean(1, keepdims=True)
    if fe == "N":
        return Ai - Ai.mean(0, keepdims=True)
    out = np.empty_like(Ai)
    for p in np.unique(prov):
        m = prov == p
        out[m] = Ai[m] - Ai[m].mean(0, keepdims=True)
    return out


GK = np.repeat(kab, 1)
KABS = np.unique(kab)


def ols_cl(yt: np.ndarray, regs: list) -> tuple:
    A = np.column_stack([r.ravel() for r in regs])
    b = np.linalg.lstsq(A, yt.ravel(), rcond=None)[0]
    e = (yt.ravel() - A @ b)
    g = np.repeat(kab, yt.shape[1])
    Ai = np.linalg.pinv(A.T @ A)
    Sm = np.zeros((A.shape[1], A.shape[1]))
    for c in KABS:
        s = A[g == c].T @ e[g == c]
        Sm += np.outer(s, s)
    n = len(KABS)
    return b, np.sqrt(np.diag(Ai @ Sm @ Ai * n / (n - 1))), n


WV = list(range(2, NW - 1))
assert all(c in cols for c in WV)
YDL = Y[:, [cols.index(c) for c in WV]]


def coefs(G: np.ndarray, B: np.ndarray, sd: tuple, with_se: bool = False) -> dict:
    out = {}
    g = G[:, cols] / sd[0]
    for fe in ("N", "P") if with_se else ("N",):
        yt, x = demean(Y, fe), demean(g, fe)
        if with_se:
            b, se, n = ols_cl(yt, [x])
            out[("statis", fe)] = (b[0], se[0], n)
        else:
            out[("statis", fe)] = float((yt * x).sum() / (x * x).sum())
    bb = B / sd[1]
    regs = [bb[:, [c + 1 for c in WV]], bb[:, WV], bb[:, [c - 1 for c in WV]], bb[:, [c - 2 for c in WV]]]
    yt = demean(YDL, "N")
    X = [demean(x, "N") for x in regs]
    if with_se:
        b, se, n = ols_cl(yt, X)
        for k, nm in enumerate(("F1", "L0", "L1", "L2")):
            out[(nm, "N")] = (b[k], se[k], n)
    else:
        A = np.column_stack([x.ravel() for x in X])
        b = np.linalg.lstsq(A, yt.ravel(), rcond=None)[0]
        out[("F1", "N")] = float(b[0])
    return out


W0 = weights(tq)
OBS, SDS, DESC = {}, {}, {}
for v in VAR:
    X = (KD[v] @ W0).astype(float)
    G, B = X[:, :NW], X[:, NW:]
    sd = (float(np.std(G[:, cols], ddof=1)), float(np.std(B[:, cols], ddof=1)))
    SDS[v] = sd
    OBS[v] = coefs(G, B, sd, with_se=True)
    g = G[:, cols]
    DESC[v] = dict(pct_nol=100 * float(np.mean(g == 0)), maks_per_median=float(g.max() / np.median(g[g > 0])),
                   porsi_1pct=float(np.sort(g.ravel())[-g.size // 100:].sum() / g.sum()),
                   kor_dengan_a=np.nan)
    log.info(f"{v}: SD {sd[0]:.4g}; zero {DESC[v]['pct_nol']:.1f}%; max/median {DESC[v]['maks_per_median']:.1f}; "
             f"top 1% share {DESC[v]['porsi_1pct']:.3f}; static N {OBS[v][('statis', 'N')][0]:.4f}")
    if v == VAR[0]:
        GA = g.ravel().copy()
    DESC[v]["kor_dengan_a"] = float(np.corrcoef(GA, g.ravel())[0, 1])

P19 = pd.read_csv(K.TAB / "p19_ri_twfe_promotor.csv")
ref = P19[(P19.set == "B11") & (P19.spek == "N") & (P19.koef == "statis")].b_teramati.iloc[0]
dd = abs(OBS[VAR[0]][("statis", "N")][0] - ref)
log.info(f"check: variant a static N {OBS[VAR[0]][('statis', 'N')][0]:.6f} vs p19 {ref:.6f} (diff {dd:.1e})")
assert dd < 1e-3

heads = np.unique(seq)
head_zone = zones[heads]
offset = tq - tq[seq]
pos_of_head = {h: n for n, h in enumerate(heads)}
member_head = np.array([pos_of_head[h] for h in seq])
head_by_zone = {z: np.flatnonzero(head_zone == z) for z in np.unique(head_zone)}
rng = np.random.default_rng(SEED)
DR = {v: [] for v in VAR}
for b in range(NDRAW):
    hstart = tq[heads].copy()
    for idx in head_by_zone.values():
        hstart[idx] = tq[heads][rng.permutation(idx)]
    W = weights(hstart[member_head] + offset)
    for v in VAR:
        X = (KD[v] @ W).astype(float)
        DR[v].append(coefs(X[:, :NW], X[:, NW:], SDS[v]))
    if (b + 1) % 250 == 0:
        log.info(f"  {b + 1}/{NDRAW} draws")

out = []
for v in VAR:
    for (k, fe), (bb, se, n) in OBS[v].items():
        rec = dict(varian=v, koef=k, fe=fe, b=bb, se=se, lo=bb - stats.t.ppf(0.975, n - 1) * se,
                   hi=bb + stats.t.ppf(0.975, n - 1) * se, sd_indeks=SDS[v][0], **DESC[v])
        if fe == "N" and k in ("statis", "F1"):
            d = np.array([r[(k, "N")] for r in DR[v]])
            m = d.mean()
            rec.update(ri_rata=m, ri_rekentering=bb - m, ri_sd=d.std(ddof=1),
                       ri_lo=bb - m - TQ16 * d.std(ddof=1), ri_hi=bb - m + TQ16 * d.std(ddof=1),
                       ri_p=float((np.abs(d - m) >= abs(bb - m) - 1e-15).mean()))
        out.append(rec)
R = pd.DataFrame(out)
R.to_csv(K.TAB / "p28_jarak_hiposentral.csv", index=False)
with pd.option_context("display.width", 250, "display.max_columns", 30):
    log.info("results:\n" + R.round(4).to_string(index=False))
log.info("# done")
