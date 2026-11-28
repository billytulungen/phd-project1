"""
p40_rekentering_bh.py  (v2_fable; deviation D82, logged in log_deviasi_v3.md before this code)
---------------------
Full Borusyak-Hull (2023) recentring of the report exposure index (D80):
  z_it = sum_{t'} exp(-theta (t - t')) sum_k M_k / r_ik^2 * 1{e_ik <= 100 km},
  monthly blocks (theta = ln2/72, 180 months), hypocentral r, ComCat M >= 5 since 2000-01-01.
Counterfactual catalogues: start dates of Gardner-Knopoff sequences permuted within Slab2 zone (members keep their
offset to the sequence start); a quake moved before 2000 gets weight zero (as in p29).
  mu_it   = mean of z over 2,000 counterfactual catalogues (seed 20261210, the p29 draws);
  z~_it   = z_it - mu_it, scaled by the SD of observed z in the panel (units of Table 1 of the report).
Estimates (unit + wave = N, unit + province x wave = P; kabupaten clusters for reference SEs):
  (a) y on z~ (B11, B08, B05; B11 + 2005 characteristics x wave; B11 without wave 2021);
  (b) y on z controlling for mu; (c) y on z instrumented by z~ (just-identified IV);
  (d) distributed lag of the recentred new component (F1 placebo, L0, L1, L2), B11.
Inference: randomization inference over 2,000 fresh draws (seed 20261211); statistic = coefficient on z^b - mu;
two-sided p; 95% set by test inversion under a constant effect (grid -3 to 2, step 0.005).
Balance: per-unit slope of z~ (and of raw z) over B11 waves vs pre-panel outcomes (2005, 2008, change) and 2005
characteristics; correlation and joint R^2, RI p from the same draws.
Leave one out: the five sequences with the largest contribution to z in the B11 panel are dropped from the
catalogue (observed and counterfactual; 500 + 500 draws each).
Input : 4. cleandata/{p17_kernel_tiga_v4.npz, p14_gempa_rangkaian.csv, p04_ide3_krb_B{05,08,11}.dta,
        d24_kovariat2005_v3.dta}
Output: 5. output/tables/p40_{rekentering,dl,keseimbangan,buangsatu}.csv; 4. cleandata/p40_mu_B11.parquet;
        2. log/p40_rekentering_bh.log
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import sparse, stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

import os  # noqa: E402
TANPA_ACEH = os.environ.get("P40_TANPA_ACEH", "0") == "1"   # D82a: drop Aceh (internal prov 1)
SPEK_K = os.environ.get("P40_SPEK_K", "0") == "1"           # D82a: add B11 N with k05, k08 x wave only
SFX = ("_tanpaaceh" if TANPA_ACEH else "") + ("_k" if SPEK_K else "")
log = K.get_log(f"p40_rekentering_bh{SFX}")
import os  # noqa: E402
_N = int(os.environ.get("P40_N", "2000"))   # smoke test only; full run uses 2000
NMU, NRI, NLOO = _N, _N, max(_N // 4, 20)
SEED_MU, SEED_RI = 20261210, 20261211
BLEN, MBLK, THETA = 30.4375, 180, np.log(2) / 72
T_MULAI = float((pd.Timestamp("2000-01-01") - pd.Timestamp("1990-01-01")).days)
RADIUS = 100.0
GRID = np.round(np.arange(-3.0, 2.0 + 1e-9, 0.005), 3)
COV = ["multi_ethnic", "coastal", "agri_main", "st_kel", "urban", "fac_pusk", "fac_market", "fac_sd_n",
       "log_pop", "n_vil", "conf_any", "crime_theft", "crime_assault"]

Z = np.load(K.CLEAN / "p17_kernel_tiga_v4.npz", allow_pickle=True)
UID, tq, zones, seq, mag = Z["uid"], Z["tq"], Z["zone"], Z["seq"], Z["mag"]
EN, WAVES = Z["enum_days"], list(Z["waves"])
NW = len(WAVES)
C = pd.read_csv(K.CLEAN / "p14_gempa_rangkaian.csv")
assert len(C) == len(tq) and np.allclose(C.mag.to_numpy(), mag) and (C.seq.to_numpy() == seq).all()
depth = C.depth.to_numpy(float)

SETS = {}
for s in ("B11", "B08", "B05"):
    S = pd.read_stata(K.CLEAN / f"p04_ide3_krb_{s}.dta", columns=["uid", "wave", "prov", "kabn", "y"])
    Yw = S.pivot(index="uid", columns="wave", values="y")
    Yw = Yw[Yw.notna().all(axis=1)]
    U1 = S.drop_duplicates("uid").set_index("uid").reindex(Yw.index)
    if TANPA_ACEH:                                   # D82a: internal prov 1 = Aceh (median unit 5.0N, 96.8E)
        keep_u = (U1.prov != 1).to_numpy()
        Yw, U1 = Yw[keep_u], U1[keep_u]
    SETS[s] = dict(uid=Yw.index.to_numpy(), Y=Yw.to_numpy(float), prov=U1.prov.to_numpy(), kab=U1.kabn.to_numpy(),
                   cols=[WAVES.index(w) for w in Yw.columns], years=list(Yw.columns))
    log.info(f"{s}: units {len(Yw):,}, waves {list(Yw.columns)}")
units = np.union1d(SETS["B05"]["uid"], SETS["B11"]["uid"])
rows = pd.Index(UID).get_indexer(units)
assert (rows >= 0).all()
upos = pd.Index(units)
for P in SETS.values():
    P["r"] = upos.get_indexer(P["uid"])

X = pd.read_stata(K.CLEAN / "d24_kovariat2005_v3.dta").set_index("uid")[COV]
B05 = pd.read_stata(K.CLEAN / "p04_ide3_krb_B05.dta", columns=["uid", "wave", "y"])
pre = B05[B05.wave.isin([2005, 2008])].pivot(index="uid", columns="wave", values="y")
X["k05"], X["k08"] = pre[2005], pre[2008]

# ── kernel: M / r^2, hypocentral, epicentral distance <= 100 km (sparse) ───────────────────────────────────
qlat, qlon = np.radians(Z["qlat"]), np.radians(Z["qlon"])
ulat, ulon = np.radians(Z["ulat"][rows]), np.radians(Z["ulon"][rows])
ii_, jj_, vv_ = [], [], []
for i0 in range(0, len(units), 2000):
    sl = slice(i0, min(i0 + 2000, len(units)))
    h = (np.sin((qlat[None, :] - ulat[sl, None]) / 2) ** 2
         + np.cos(ulat[sl, None]) * np.cos(qlat[None, :]) * np.sin((qlon[None, :] - ulon[sl, None]) / 2) ** 2)
    d = 2 * 6371.0088 * np.arcsin(np.sqrt(np.clip(h, 0, 1)))
    a, b = np.nonzero(d <= RADIUS)
    ii_.append(a + i0), jj_.append(b), vv_.append(mag[b] / (d[a, b] ** 2 + depth[b] ** 2))
KM = sparse.csr_matrix((np.concatenate(vv_), (np.concatenate(ii_), np.concatenate(jj_))), shape=(len(units), len(tq)))
del h, d
log.info(f"kernel: unit-quake pairs within {RADIUS:.0f} km {KM.nnz:,}")


def weights(t: np.ndarray) -> np.ndarray:
    """Quake x (total, new) x waves: monthly blocks back from the enumeration start, weight exp(-theta * age)."""
    W = np.zeros((len(t), 2 * NW))
    for c in range(NW):
        days = EN[c] - t
        a = np.floor(days / BLEN)
        ok = (days > 0) & (a <= MBLK) & (t >= T_MULAI)
        g = np.where(ok, np.exp(-THETA * np.where(ok, a, 0.0)), 0.0)
        prev = EN[c - 1] if c > 0 else EN[c] - 3 * 365.25
        W[:, c] = g
        W[:, NW + c] = np.where(t > prev, g, 0.0)
    return W


def expo(t: np.ndarray, Km=KM) -> tuple:
    A = np.asarray(Km @ weights(t))
    return A[:, :NW], A[:, NW:]


class Perm:
    """Counterfactual timing: sequence start dates permuted within Slab2 zone (p29 scheme)."""

    def __init__(self, keep: np.ndarray):
        self.keep = keep
        heads = np.unique(seq[keep])
        self.heads = heads
        self.offset = tq - tq[seq]
        pos = {hh: n for n, hh in enumerate(heads)}
        self.member = np.array([pos.get(hh, -1) for hh in seq])
        hz = zones[heads]
        self.byzone = [np.flatnonzero(hz == z) for z in np.unique(hz)]

    def draw(self, rng) -> np.ndarray:
        hs = tq[self.heads].copy()
        for idx in self.byzone:
            hs[idx] = tq[self.heads][rng.permutation(idx)]
        t = np.full(len(tq), -1e9)                      # dropped quakes: before 2000, weight zero
        k = self.keep
        t[k] = hs[self.member[k]] + self.offset[k]
        return t


def demean(A: np.ndarray, prov: np.ndarray, fe: str) -> np.ndarray:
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
    gs = g[order]
    cut = np.flatnonzero(np.diff(gs)) + 1
    for blk in np.split(order, cut):
        v = A[blk].T @ e[blk]
        S_ += np.outer(v, v)
    G = len(np.unique(g))
    V = XtX_inv @ S_ @ XtX_inv * G / (G - 1)
    return np.sqrt(np.diag(V)[:k]), G


# ── observed exposure and mu ─────────────────────────────────────────────────────────────────────────────
ALL = np.ones(len(tq), bool)
G0, B0 = expo(tq)
perm_all = Perm(ALL)
rng = np.random.default_rng(SEED_MU)
muG, muB = np.zeros_like(G0), np.zeros_like(B0)
for bb in range(NMU):
    g_, b_ = expo(perm_all.draw(rng))
    muG += g_
    muB += b_
    if (bb + 1) % 500 == 0:
        log.info(f"  mu: {bb + 1}/{NMU} draws")
muG /= NMU
muB /= NMU

P11 = SETS["B11"]
c11 = P11["cols"]
r11 = P11["r"]
g11, m11 = G0[r11][:, c11], muG[r11][:, c11]
log.info(f"B11 panel: mean z {g11.mean():.5f}, mean mu {m11.mean():.5f}, corr(z, mu) levels "
         f"{np.corrcoef(g11.ravel(), m11.ravel())[0, 1]:.3f}")
zt = demean(g11, None, "N").ravel()
mt = demean(m11, None, "N").ravel()
log.info(f"within (two-way demeaned): var z {zt.var():.4e}, var mu {mt.var():.4e}, corr(z, mu) "
         f"{np.corrcoef(zt, mt)[0, 1]:.3f}; share of within variance of z explained by mu "
         f"{np.corrcoef(zt, mt)[0, 1] ** 2:.3f}")
pd.DataFrame({"uid": np.repeat(P11["uid"], len(c11)), "wave": np.tile(P11["years"], len(r11)),
              "z": g11.ravel(), "mu": m11.ravel()}).to_parquet(K.CLEAN / f"p40_mu_B11{SFX}.parquet", index=False)

# ── specifications ───────────────────────────────────────────────────────────────────────────────────────
WV = list(range(2, NW - 1))


def xctrl(P: dict, fe: str, cols: list | None = None) -> tuple:
    Xs = X.reindex(P["uid"]) if cols is None else X.reindex(P["uid"])[cols]
    okx = Xs.notna().all(axis=1).to_numpy()
    Yk = P["Y"][okx]
    ctrl = []
    for c_ in Xs.columns:
        xv = Xs.loc[okx, c_].to_numpy()
        for w in range(1, Yk.shape[1]):
            mm = np.zeros_like(Yk)
            mm[:, w] = xv
            ctrl.append(demean(mm, P["prov"][okx], fe).ravel())
    Q, _ = np.linalg.qr(np.column_stack(ctrl))
    return okx, Q


SPECS = []
for s, P in SETS.items():
    sdz = G0[P["r"]][:, P["cols"]].std(ddof=1)
    for fe in ("N", "P"):
        SPECS.append(dict(nama=f"{s}_{fe}", set=s, fe=fe, cols=P["cols"], sel=np.ones(len(P["uid"]), bool),
                          Q=None, sd=sdz))
for fe in ("N", "P"):
    okx, Q = xctrl(P11, fe)
    SPECS.append(dict(nama=f"B11_{fe}_X", set="B11", fe=fe, cols=c11, sel=okx, Q=Q,
                      sd=G0[r11][:, c11].std(ddof=1)))
if SPEK_K:
    okx, Q = xctrl(P11, "N", ["k05", "k08"])
    SPECS.append(dict(nama="B11_N_k0508", set="B11", fe="N", cols=c11, sel=okx, Q=Q, sd=G0[r11][:, c11].std(ddof=1)))
c_no21 = [c for c in c11 if WAVES[c] != 2021]
SPECS.append(dict(nama="B11_N_tanpa2021", set="B11", fe="N", cols=c_no21, sel=np.ones(len(r11), bool), Q=None,
                  sd=G0[r11][:, c11].std(ddof=1)))
for S_ in SPECS:
    P = SETS[S_["set"]]
    sel, cols = S_["sel"], S_["cols"]
    S_["prov"] = P["prov"][sel]
    S_["kab"] = P["kab"][sel]
    S_["rr"] = P["r"][sel]
    Ysub = P["Y"][sel][:, [P["cols"].index(c) for c in cols]]
    yt = demean(Ysub, S_["prov"], S_["fe"]).ravel()
    S_["ybar"] = Ysub.mean()
    S_["yt"] = yt if S_["Q"] is None else yt - S_["Q"] @ (S_["Q"].T @ yt)


def prep(S_: dict, A: np.ndarray) -> np.ndarray:
    """Panel slice, scale, two-way demean, partial out controls."""
    x = demean(A[S_["rr"]][:, S_["cols"]] / S_["sd"], S_["prov"], S_["fe"]).ravel()
    return x if S_["Q"] is None else x - S_["Q"] @ (S_["Q"].T @ x)


for S_ in SPECS:
    S_["zo"] = prep(S_, G0)                    # raw z, demeaned
    S_["mo"] = prep(S_, muG)                   # mu, demeaned
    S_["xo"] = S_["zo"] - S_["mo"]             # recentred
    S_["mo_n"] = S_["mo"] / np.sqrt(S_["mo"] @ S_["mo"])


def stats_draw(S_: dict, zb: np.ndarray) -> tuple:
    """Statistic pieces for one counterfactual exposure (prepared z^b): recentred and mu-controlled."""
    x = zb - S_["mo"]
    a, c_, d_ = x @ S_["yt"], x @ S_["zo"], x @ x
    zr = zb - S_["mo_n"] * (S_["mo_n"] @ zb)   # z^b net of mu
    return a / d_, c_ / d_, (zr @ S_["yt"]) / (zr @ zr)


OBS = {}
for S_ in SPECS:
    yt, x, z = S_["yt"], S_["xo"], S_["zo"]
    g = np.repeat(S_["kab"], len(S_["cols"]))
    b_rc = (x @ yt) / (x @ x)
    se_rc, G_ = cl_se(x[:, None], yt - b_rc * x, g, 1)
    A = np.column_stack([z, S_["mo"]])
    bm = np.linalg.lstsq(A, yt, rcond=None)[0]
    se_m, _ = cl_se(A, yt - A @ bm, g, 1)
    b_iv = (x @ yt) / (x @ z)
    e_iv = yt - b_iv * z
    se_iv = np.sqrt(sum(((x[g == k] @ e_iv[g == k]) ** 2) for k in np.unique(g)) * G_ / (G_ - 1)) / abs(x @ z)
    b_raw = (z @ yt) / (z @ z)
    OBS[S_["nama"]] = dict(b_mentah=b_raw, b_rc=b_rc, se_rc=se_rc[0], b_mu=bm[0], se_mu=se_m[0], b_iv=b_iv,
                           se_iv=se_iv, G=G_, a=b_rc, c=(x @ z) / (x @ x),
                           mu_raw=(S_["zo"] @ S_["mo"]) / (S_["zo"] @ S_["zo"]))

# DL: recentred new components (B11; F1 = next wave's new component)
sdB = B0[r11][:, c11].std(ddof=1)
DLS = {}
for fe in ("N", "P"):
    yc = demean(P11["Y"][:, [c11.index(c) for c in WV]], P11["prov"], fe).ravel()
    mreg = [demean((muB[r11] / sdB)[:, [c + k for c in WV]], P11["prov"], fe).ravel() for k in (1, 0, -1, -2)]
    DLS[fe] = dict(yc=yc, mreg=mreg, g=np.repeat(P11["kab"], len(WV)))


def dl_coef(fe: str, Bb: np.ndarray) -> np.ndarray:
    D = DLS[fe]
    A = np.column_stack([demean((Bb[r11] / sdB)[:, [c + k for c in WV]], P11["prov"], fe).ravel() - m
                         for k, m in zip((1, 0, -1, -2), D["mreg"])])
    return np.linalg.lstsq(A, D["yc"], rcond=None)[0], A


DLO = {}
for fe in ("N", "P"):
    b, A = dl_coef(fe, B0)
    se, G_ = cl_se(A, DLS[fe]["yc"] - A @ b, DLS[fe]["g"], 4)
    DLO[fe] = (b, se, G_)

# balance: per-unit slope over B11 waves
yrs = np.array(P11["years"], float)
yc_ = (yrs - yrs.mean()) / ((yrs - yrs.mean()) ** 2).sum()
BAL_VARS = ["k05", "k08", "dk"] + COV
Xb = X.reindex(P11["uid"]).copy()
Xb["dk"] = Xb.k08 - Xb.k05
okb = Xb[BAL_VARS].notna().all(axis=1).to_numpy()
Xm = Xb.loc[okb, BAL_VARS].to_numpy(float)
Xm = (Xm - Xm.mean(0)) / Xm.std(0)
Xm1 = np.column_stack([np.ones(okb.sum()), Xm])
XmQ, _ = np.linalg.qr(Xm1)
slope_mu = (muG[r11][:, c11][okb] @ yc_)


def bal_stats(Gb: np.ndarray, recentre: bool) -> np.ndarray:
    s_ = Gb[r11][:, c11][okb] @ yc_ - (slope_mu if recentre else 0.0)
    s_ = (s_ - s_.mean()) / s_.std()
    corr = Xm.T @ s_ / len(s_)
    fit = XmQ @ (XmQ.T @ s_)
    return np.append(corr, (fit @ fit) / (s_ @ s_))


BAL0 = {True: bal_stats(G0, True), False: bal_stats(G0, False)}

# ── randomization inference ──────────────────────────────────────────────────────────────────────────────
rng = np.random.default_rng(SEED_RI)
RS = {S_["nama"]: [] for S_ in SPECS}
RDL = {fe: [] for fe in ("N", "P")}
RBAL = {True: [], False: []}
for bb in range(NRI):
    Gb, Bb = expo(perm_all.draw(rng))
    for S_ in SPECS:
        RS[S_["nama"]].append(stats_draw(S_, prep(S_, Gb)))
    for fe in ("N", "P"):
        RDL[fe].append(dl_coef(fe, Bb)[0])
    RBAL[True].append(bal_stats(Gb, True))
    RBAL[False].append(bal_stats(Gb, False))
    if (bb + 1) % 250 == 0:
        log.info(f"  RI: {bb + 1}/{NRI} draws")

TQ = lambda G_: stats.t.ppf(0.975, G_ - 1)  # noqa: E731
OUT = []
for S_ in SPECS:
    o, R = OBS[S_["nama"]], np.array(RS[S_["nama"]])
    ab, cb, mb = R[:, 0], R[:, 1], R[:, 2]
    # test inversion: T(beta0) = a - beta0 c (observed) vs a_b - beta0 c_b
    Tobs = o["a"] - GRID * o["c"]
    Tb = ab[:, None] - GRID[None, :] * cb[:, None]
    pg = (np.abs(Tb) >= np.abs(Tobs)[None, :] - 1e-15).mean(0)
    acc = GRID[pg >= 0.05]
    p_rc = float((np.abs(ab) >= abs(o["a"]) - 1e-15).mean())
    p_mu = float((np.abs(mb - mb.mean()) >= abs(o["b_mu"] - mb.mean()) - 1e-15).mean())
    t_ = TQ(o["G"])
    OUT.append(dict(spek=S_["nama"], rerata_y=S_["ybar"], sd_z=S_["sd"], b_mentah=o["b_mentah"],
                    b_rekentering=o["b_rc"], se_kab=o["se_rc"], lo_kab=o["b_rc"] - t_ * o["se_rc"],
                    hi_kab=o["b_rc"] + t_ * o["se_rc"], p_ri=p_rc, lo_ri=acc.min() if acc.size else np.nan,
                    hi_ri=acc.max() if acc.size else np.nan,
                    ri_di_tepi=bool(acc.size and (acc.min() <= GRID[0] or acc.max() >= GRID[-1])),
                    rata_tarikan_nol=ab.mean(), sd_tarikan_nol=ab.std(ddof=1), b_kontrol_mu=o["b_mu"], se_kontrol_mu=o["se_mu"], p_ri_kontrol_mu=p_mu,
                    b_iv=o["b_iv"], se_iv=o["se_iv"], pct_dasar=100 * o["b_rc"] / S_["ybar"], n_kab=o["G"],
                    n_satuan=int(S_["sel"].sum()), n_gelombang=len(S_["cols"])))
OUTdf = pd.DataFrame(OUT)

DLout = []
for fe in ("N", "P"):
    b, se, G_ = DLO[fe]
    R = np.array(RDL[fe])
    for k, nm in enumerate(("F1", "L0", "L1", "L2")):
        d = R[:, k]
        DLout.append(dict(spek=fe, koef=nm, b=b[k], se_kab=se[k], lo_kab=b[k] - TQ(G_) * se[k],
                          hi_kab=b[k] + TQ(G_) * se[k], rata_tarikan=d.mean(),
                          p_ri=float((np.abs(d - d.mean()) >= abs(b[k] - d.mean()) - 1e-15).mean())))
DLdf = pd.DataFrame(DLout)

BALout = []
for rc in (False, True):
    R = np.array(RBAL[rc])
    for k, nm in enumerate(BAL_VARS + ["R2_gabungan"]):
        d, v = R[:, k], BAL0[rc][k]
        p = float((d >= v - 1e-15).mean()) if nm == "R2_gabungan" else \
            float((np.abs(d - d.mean()) >= abs(v - d.mean()) - 1e-15).mean())
        BALout.append(dict(paparan="terekentering" if rc else "mentah", variabel=nm, statistik=v,
                           rata_tarikan=d.mean(), sd_tarikan=d.std(ddof=1), p_ri=p))
BALdf = pd.DataFrame(BALout)
BALdf["n_satuan"] = int(okb.sum())

with pd.option_context("display.width", 260, "display.max_columns", 40):
    log.info("recentred estimates (per SD of observed z):\n" + OUTdf.round(4).to_string(index=False))
    log.info("distributed lag, recentred new component (B11):\n" + DLdf.round(4).to_string(index=False))
    log.info("balance: correlation of per-unit slope with baseline (standardised), joint R2:\n"
             + BALdf.round(4).to_string(index=False))
OUTdf.to_csv(K.TAB / f"p40_rekentering{SFX}.csv", index=False)
DLdf.to_csv(K.TAB / f"p40_dl{SFX}.csv", index=False)
BALdf.to_csv(K.TAB / f"p40_keseimbangan{SFX}.csv", index=False)

# ── leave one sequence out (B11 N) ───────────────────────────────────────────────────────────────────────
contrib = np.asarray(KM[r11].sum(0)).ravel() * weights(tq)[:, c11].sum(1)
cs = pd.Series(contrib).groupby(seq).sum().sort_values(ascending=False)
top = cs.index[:5].to_numpy()
log.info("top 5 sequences by contribution to z (B11): " + "; ".join(
    f"seq {q}: M{mag[q]:.1f} {C.time.iloc[q] if 'time' in C.columns else ''} share {cs[q] / cs.sum():.3f}" for q in top))
S0 = SPECS[0]
assert S0["nama"] == "B11_N"
LOO = []
for q in top:
    keep = seq != q
    tq_q = tq.copy()
    tq_q[~keep] = -1e9

    def expo_q(t: np.ndarray) -> np.ndarray:
        A = np.asarray(KM @ weights(t)[:, :NW])
        return A

    pq = Perm(keep)
    rng = np.random.default_rng(SEED_MU)
    mu_q = np.zeros_like(G0)
    for bb in range(NLOO):
        mu_q += expo_q(pq.draw(rng))
    mu_q /= NLOO
    Gq = expo_q(tq_q)
    zo = prep(S0, Gq)
    mo = prep(S0, mu_q)
    x = zo - mo
    a_obs = (x @ S0["yt"]) / (x @ x)
    rng = np.random.default_rng(SEED_RI)
    ab = []
    for bb in range(NLOO):
        xb = prep(S0, expo_q(pq.draw(rng))) - mo
        ab.append((xb @ S0["yt"]) / (xb @ xb))
    ab = np.array(ab)
    se_, G_ = cl_se(x[:, None], S0["yt"] - a_obs * x, np.repeat(S0["kab"], len(S0["cols"])), 1)
    LOO.append(dict(rangkaian=int(q), magnitudo=float(mag[q]), waktu=str(C.time.iloc[q]) if "time" in C.columns else "",
                    porsi_sumbangan=float(cs[q] / cs.sum()), b_rekentering=a_obs, se_kab=se_[0],
                    p_ri=float((np.abs(ab) >= abs(a_obs) - 1e-15).mean())))
    log.info(f"  leave out seq {q}: b {a_obs:.4f}, p_ri {LOO[-1]['p_ri']:.3f}")
LOOdf = pd.DataFrame(LOO)
with pd.option_context("display.width", 200):
    log.info("leave one sequence out (B11 N, recentred):\n" + LOOdf.round(4).to_string(index=False))
LOOdf.to_csv(K.TAB / f"p40_buangsatu{SFX}.csv", index=False)
log.info("# done")
