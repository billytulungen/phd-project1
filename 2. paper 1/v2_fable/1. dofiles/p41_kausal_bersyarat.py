"""
p41_kausal_bersyarat.py  (v2_fable; deviation D83, logged in log_deviasi_v3.md before this code; exploratory)
-----------------------
Conditional-causal check of the report exposure index (D80, recentred as in D82, z~ = z - mu).
Conditioning set C (pre-panel): conflict 2005 (k05), conflict 2008 (k08), log population 2005, urban 2005; each x wave.
(1) TWFE B11: unit + wave + C x wave (N); unit + province x wave + C x wave (P); N without wave 2021;
    distributed lag of the recentred new component + C (F1 placebo, L0, L1, L2).
(2) Balance after conditioning: per-unit slope (over B11 waves) of exposure net of C x wave vs the other 2005
    characteristics; joint R^2; randomization p.
(3) Conditional randomization inference: 5,000 counterfactual catalogues (seed 20261212; sequence start dates
    permuted within Slab2 zone); only the 10% of draws closest (Mahalanobis) to the observed catalogue on the
    imbalance vector (correlation of the exposure slope with k05, k08, log_pop) are used.
Label rule (D83): "conditionally causal" only if placebo F1 (with C) RI p >= 0.10 AND joint balance after C RI p >= 0.10.
Input : 4. cleandata/{p17_kernel_tiga_v4.npz, p14_gempa_rangkaian.csv, p04_ide3_krb_B{05,11}.dta, d24_kovariat2005_v3.dta}
Output: 5. output/tables/p41_{estimasi,dl,keseimbangan}.csv; 2. log/p41_kausal_bersyarat.log
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import sparse, stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

log = K.get_log("p41_kausal_bersyarat")
NMU, NRI, KEEP = 2000, 5000, 0.10
SEED_MU, SEED_RI = 20261210, 20261212
BLEN, MBLK, THETA = 30.4375, 180, np.log(2) / 72
T_MULAI = float((pd.Timestamp("2000-01-01") - pd.Timestamp("1990-01-01")).days)
GRID = np.round(np.arange(-3.0, 2.0 + 1e-9, 0.005), 3)
CVARS = ["k05", "k08", "log_pop", "urban"]
OTHER = ["multi_ethnic", "coastal", "agri_main", "st_kel", "fac_pusk", "fac_market", "fac_sd_n", "n_vil",
         "crime_theft", "crime_assault"]
IMB = ["k05", "k08", "log_pop"]

Z = np.load(K.CLEAN / "p17_kernel_tiga_v4.npz", allow_pickle=True)
UID, tq, zones, seq, mag = Z["uid"], Z["tq"], Z["zone"], Z["seq"], Z["mag"]
EN, WAVES = Z["enum_days"], list(Z["waves"])
NW = len(WAVES)
Cq = pd.read_csv(K.CLEAN / "p14_gempa_rangkaian.csv")
assert len(Cq) == len(tq) and (Cq.seq.to_numpy() == seq).all()
depth = Cq.depth.to_numpy(float)

S = pd.read_stata(K.CLEAN / "p04_ide3_krb_B11.dta", columns=["uid", "wave", "prov", "kabn", "y"])
Yw = S.pivot(index="uid", columns="wave", values="y")
Yw = Yw[Yw.notna().all(axis=1)]
U1 = S.drop_duplicates("uid").set_index("uid").reindex(Yw.index)
X = pd.read_stata(K.CLEAN / "d24_kovariat2005_v3.dta").set_index("uid")
B05 = pd.read_stata(K.CLEAN / "p04_ide3_krb_B05.dta", columns=["uid", "wave", "y"])
pre = B05[B05.wave.isin([2005, 2008])].pivot(index="uid", columns="wave", values="y")
X["k05"], X["k08"] = pre[2005], pre[2008]
Xu = X.reindex(Yw.index)[CVARS + OTHER]
ok = Xu.notna().all(axis=1).to_numpy()
log.info(f"B11 units {len(Yw):,}; with complete C and other 2005 characteristics {ok.sum():,} (used throughout)")
Yw, U1, Xu = Yw[ok], U1[ok], Xu[ok]
uid, Y, prov, kab = Yw.index.to_numpy(), Yw.to_numpy(float), U1.prov.to_numpy(), U1.kabn.to_numpy()
years = list(Yw.columns)
cols = [WAVES.index(w) for w in years]
rows = pd.Index(UID).get_indexer(uid)
assert (rows >= 0).all()
log.info(f"waves {years}; baseline mean y {Y.mean():.4f}")

qlat, qlon = np.radians(Z["qlat"]), np.radians(Z["qlon"])
ulat, ulon = np.radians(Z["ulat"][rows]), np.radians(Z["ulon"][rows])
ii_, jj_, vv_ = [], [], []
for i0 in range(0, len(uid), 2000):
    sl = slice(i0, min(i0 + 2000, len(uid)))
    h = (np.sin((qlat[None, :] - ulat[sl, None]) / 2) ** 2
         + np.cos(ulat[sl, None]) * np.cos(qlat[None, :]) * np.sin((qlon[None, :] - ulon[sl, None]) / 2) ** 2)
    d = 2 * 6371.0088 * np.arcsin(np.sqrt(np.clip(h, 0, 1)))
    a, b = np.nonzero(d <= 100.0)
    ii_.append(a + i0), jj_.append(b), vv_.append(mag[b] / (d[a, b] ** 2 + depth[b] ** 2))
KM = sparse.csr_matrix((np.concatenate(vv_), (np.concatenate(ii_), np.concatenate(jj_))), shape=(len(uid), len(tq)))
del h, d


def weights(t: np.ndarray) -> np.ndarray:
    W = np.zeros((len(t), 2 * NW))
    for c in range(NW):
        days = EN[c] - t
        a = np.floor(days / BLEN)
        okk = (days > 0) & (a <= MBLK) & (t >= T_MULAI)
        g = np.where(okk, np.exp(-THETA * np.where(okk, a, 0.0)), 0.0)
        prev = EN[c - 1] if c > 0 else EN[c] - 3 * 365.25
        W[:, c] = g
        W[:, NW + c] = np.where(t > prev, g, 0.0)
    return W


def expo(t: np.ndarray) -> tuple:
    A = np.asarray(KM @ weights(t))
    return A[:, :NW], A[:, NW:]


heads = np.unique(seq)
offset = tq - tq[seq]
pos = {hh: n for n, hh in enumerate(heads)}
member = np.array([pos[hh] for hh in seq])
byzone = [np.flatnonzero(zones[heads] == z) for z in np.unique(zones[heads])]


def draw(rng) -> np.ndarray:
    hs = tq[heads].copy()
    for idx in byzone:
        hs[idx] = tq[heads][rng.permutation(idx)]
    return hs[member] + offset


def demean(A: np.ndarray, fe: str) -> np.ndarray:
    Ai = A - A.mean(-1, keepdims=True)
    if fe == "N":
        return Ai - Ai.mean(0, keepdims=True)
    out = np.empty_like(Ai)
    for p in np.unique(prov):
        m = prov == p
        out[m] = Ai[m] - Ai[m].mean(0, keepdims=True)
    return out


def cl_se(A: np.ndarray, e: np.ndarray, g: np.ndarray, k: int) -> tuple:
    XtX_inv = np.linalg.pinv(A.T @ A)
    S_ = np.zeros((A.shape[1], A.shape[1]))
    order = np.argsort(g, kind="stable")
    for blk in np.split(order, np.flatnonzero(np.diff(g[order])) + 1):
        v = A[blk].T @ e[blk]
        S_ += np.outer(v, v)
    G = len(np.unique(g))
    return np.sqrt(np.diag(XtX_inv @ S_ @ XtX_inv * G / (G - 1))[:k]), G


def ctrlQ(nw: int, fe: str) -> np.ndarray:
    ctrl = []
    for c_ in CVARS:
        xv = Xu[c_].to_numpy(float)
        for w in range(1, nw):
            mm = np.zeros((len(uid), nw))
            mm[:, w] = xv
            ctrl.append(demean(mm, fe).ravel())
    return np.linalg.qr(np.column_stack(ctrl))[0]


G0, B0 = expo(tq)
rng = np.random.default_rng(SEED_MU)
muG, muB = np.zeros_like(G0), np.zeros_like(B0)
for _ in range(NMU):
    g_, b_ = expo(draw(rng))
    muG += g_
    muB += b_
muG /= NMU
muB /= NMU
sdz = G0[:, cols].std(ddof=1)
sdB = B0[:, cols].std(ddof=1)
log.info(f"mu from {NMU} draws; SD z {sdz:.5f}; SD new component {sdB:.5f}")

# ── static specifications ───────────────────────────────────────────────────────────────────────────────────
no21 = [c for c in cols if WAVES[c] != 2021]
SPECS = [dict(nama="B11_N", fe="N", cc=cols, Q=None), dict(nama="B11_N_C", fe="N", cc=cols, Q=ctrlQ(len(cols), "N")),
         dict(nama="B11_P_C", fe="P", cc=cols, Q=ctrlQ(len(cols), "P")),
         dict(nama="B11_N_C_tanpa2021", fe="N", cc=no21, Q=ctrlQ(len(no21), "N"))]


def part(x: np.ndarray, Q) -> np.ndarray:
    return x if Q is None else x - Q @ (Q.T @ x)


for S_ in SPECS:
    yy = Y[:, [cols.index(c) for c in S_["cc"]]]
    S_["ybar"] = yy.mean()
    S_["yt"] = part(demean(yy, S_["fe"]).ravel(), S_["Q"])
    S_["mo"] = part(demean(muG[:, S_["cc"]] / sdz, S_["fe"]).ravel(), S_["Q"])
    S_["zo"] = part(demean(G0[:, S_["cc"]] / sdz, S_["fe"]).ravel(), S_["Q"])


def stat(S_: dict, Gb: np.ndarray) -> tuple:
    x = part(demean(Gb[:, S_["cc"]] / sdz, S_["fe"]).ravel(), S_["Q"]) - S_["mo"]
    dd = x @ x
    return (x @ S_["yt"]) / dd, (x @ S_["zo"]) / dd


# ── distributed lag with C ──────────────────────────────────────────────────────────────────────────────────
WV = list(range(2, NW - 1))
assert all(c in cols for c in WV)
DL = {}
for fe in ("N", "P"):
    Q = ctrlQ(len(WV), fe)
    yc = part(demean(Y[:, [cols.index(c) for c in WV]], fe).ravel(), Q)
    mreg = [part(demean((muB / sdB)[:, [c + k for c in WV]], fe).ravel(), Q) for k in (1, 0, -1, -2)]
    DL[fe] = dict(Q=Q, yc=yc, mreg=mreg)


def dl(fe: str, Bb: np.ndarray) -> tuple:
    D = DL[fe]
    A = np.column_stack([part(demean((Bb / sdB)[:, [c + k for c in WV]], fe).ravel(), D["Q"]) - m
                         for k, m in zip((1, 0, -1, -2), D["mreg"])])
    return np.linalg.lstsq(A, D["yc"], rcond=None)[0], A


# ── balance after conditioning, imbalance vector ────────────────────────────────────────────────────────────
yr = np.array(years, float)
ycoef = (yr - yr.mean()) / ((yr - yr.mean()) ** 2).sum()
QB = ctrlQ(len(cols), "N")
Om = Xu[OTHER].to_numpy(float)
Om = (Om - Om.mean(0)) / Om.std(0)
OQ = np.linalg.qr(np.column_stack([np.ones(len(uid)), Om]))[0]
Im = Xu[IMB].to_numpy(float)
Im = (Im - Im.mean(0)) / Im.std(0)
mu_slope = muG[:, cols] @ ycoef
mu_res = part(demean(muG[:, cols], "N").ravel(), QB).reshape(len(uid), len(cols)) @ ycoef


def balance(Gb: np.ndarray) -> tuple:
    s_raw = Gb[:, cols] @ ycoef - mu_slope
    s_raw = (s_raw - s_raw.mean()) / s_raw.std()
    imb = Im.T @ s_raw / len(s_raw)
    r = part(demean(Gb[:, cols], "N").ravel(), QB).reshape(len(uid), len(cols)) @ ycoef - mu_res
    r = (r - r.mean()) / r.std()
    corr = Om.T @ r / len(r)
    fit = OQ @ (OQ.T @ r)
    return imb, np.append(corr, (fit @ fit) / (r @ r))


OBS = {S_["nama"]: stat(S_, G0) for S_ in SPECS}
DLO = {fe: dl(fe, B0) for fe in ("N", "P")}
IMB0, BAL0 = balance(G0)
log.info("observed imbalance (corr of exposure slope with k05, k08, log_pop): " + ", ".join(f"{v:.4f}" for v in IMB0))

rng = np.random.default_rng(SEED_RI)
RS = {S_["nama"]: [] for S_ in SPECS}
RDL = {"N": [], "P": []}
RIMB, RBAL = [], []
for bb in range(NRI):
    Gb, Bb = expo(draw(rng))
    for S_ in SPECS:
        RS[S_["nama"]].append(stat(S_, Gb))
    for fe in ("N", "P"):
        RDL[fe].append(dl(fe, Bb)[0])
    im, ba = balance(Gb)
    RIMB.append(im)
    RBAL.append(ba)
    if (bb + 1) % 500 == 0:
        log.info(f"  RI: {bb + 1}/{NRI} draws")
RIMB, RBAL = np.array(RIMB), np.array(RBAL)
Vi = np.linalg.inv(np.cov(RIMB.T))
dist = np.einsum("ij,jk,ik->i", RIMB - IMB0, Vi, RIMB - IMB0)
keep = dist <= np.quantile(dist, KEEP)
log.info(f"conditional RI: kept {keep.sum()} of {NRI} draws; mean imbalance kept "
         + ", ".join(f"{v:.4f}" for v in RIMB[keep].mean(0)) + " (observed " + ", ".join(f"{v:.4f}" for v in IMB0) + ")")


def inv_ci(a: float, c: float, ab: np.ndarray, cb: np.ndarray) -> tuple:
    Tobs = a - GRID * c
    Tb = ab[:, None] - GRID[None, :] * cb[:, None]
    acc = GRID[(np.abs(Tb) >= np.abs(Tobs)[None, :] - 1e-15).mean(0) >= 0.05]
    return (acc.min(), acc.max()) if acc.size else (np.nan, np.nan)


OUT = []
for S_ in SPECS:
    a, c = OBS[S_["nama"]]
    R = np.array(RS[S_["nama"]])
    x = part(demean(G0[:, S_["cc"]] / sdz, S_["fe"]).ravel(), S_["Q"]) - S_["mo"]
    se, G_ = cl_se(x[:, None], S_["yt"] - a * x, np.repeat(kab, len(S_["cc"])), 1)
    t_ = stats.t.ppf(0.975, G_ - 1)
    lo, hi = inv_ci(a, c, R[:, 0], R[:, 1])
    loc, hic = inv_ci(a, c, R[keep, 0], R[keep, 1])
    OUT.append(dict(spek=S_["nama"], b=a, pct_dasar=100 * a / S_["ybar"], se_kab=se[0], lo_kab=a - t_ * se[0],
                    hi_kab=a + t_ * se[0], p_ri=float((np.abs(R[:, 0]) >= abs(a) - 1e-15).mean()), lo_ri=lo, hi_ri=hi,
                    p_ri_bersyarat=float((np.abs(R[keep, 0]) >= abs(a) - 1e-15).mean()), lo_ri_bersyarat=loc,
                    hi_ri_bersyarat=hic, rata_tarikan_bersyarat=R[keep, 0].mean(), n_satuan=len(uid),
                    n_gelombang=len(S_["cc"]), n_kab=G_))
OUTdf = pd.DataFrame(OUT)
DLout = []
for fe in ("N", "P"):
    b, A = DLO[fe]
    se, G_ = cl_se(A, DL[fe]["yc"] - A @ b, np.repeat(kab, len(WV)), 4)
    R = np.array(RDL[fe])
    for k, nm in enumerate(("F1", "L0", "L1", "L2")):
        d = R[:, k]
        DLout.append(dict(spek=f"{fe}_C", koef=nm, b=b[k], se_kab=se[k],
                          p_ri=float((np.abs(d - d.mean()) >= abs(b[k] - d.mean()) - 1e-15).mean()),
                          p_ri_bersyarat=float((np.abs(d[keep] - d[keep].mean()) >= abs(b[k] - d[keep].mean()) - 1e-15).mean())))
DLdf = pd.DataFrame(DLout)
BALout = []
for k, nm in enumerate(OTHER + ["R2_gabungan"]):
    d, v = RBAL[:, k], BAL0[k]
    p = float((d >= v - 1e-15).mean()) if nm == "R2_gabungan" else float((np.abs(d - d.mean()) >= abs(v - d.mean()) - 1e-15).mean())
    BALout.append(dict(variabel=nm, statistik=v, rata_tarikan=d.mean(), sd_tarikan=d.std(ddof=1), p_ri=p))
for k, nm in enumerate(IMB):
    d = RIMB[:, k]
    BALout.append(dict(variabel=f"tanpa_C_{nm}", statistik=IMB0[k], rata_tarikan=d.mean(), sd_tarikan=d.std(ddof=1),
                       p_ri=float((np.abs(d - d.mean()) >= abs(IMB0[k] - d.mean()) - 1e-15).mean())))
BALdf = pd.DataFrame(BALout)
pF1 = DLdf[(DLdf.spek == "N_C") & (DLdf.koef == "F1")].p_ri.iloc[0]
pBal = BALdf[BALdf.variabel == "R2_gabungan"].p_ri.iloc[0]
with pd.option_context("display.width", 260, "display.max_columns", 30):
    log.info("estimates (per SD of z, recentred):\n" + OUTdf.round(4).to_string(index=False))
    log.info("distributed lag with C:\n" + DLdf.round(4).to_string(index=False))
    log.info("balance after C (slope of exposure net of C x wave vs other 2005 characteristics):\n"
             + BALdf.round(4).to_string(index=False))
log.info(f"LABEL RULE: placebo F1 (N, C) p {pF1:.3f} (>= 0.10 needed); joint balance after C p {pBal:.3f} (>= 0.10 needed) "
         f"-> {'conditionally causal (exploratory)' if (pF1 >= 0.10 and pBal >= 0.10) else 'NOT met'}")
OUTdf.to_csv(K.TAB / "p41_estimasi.csv", index=False)
DLdf.to_csv(K.TAB / "p41_dl.csv", index=False)
BALdf.to_csv(K.TAB / "p41_keseimbangan.csv", index=False)
log.info("# done")
