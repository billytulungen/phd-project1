"""
p54_g2_berulang.py  (v2_fable; deviation D90, logged before this code; gate G2 of draft PAP v6, no observed
exposure-outcome pairing)
------------------
Recurrence decomposition of the promotor index at PODES enumeration starts (B11 waves), p49 sample (15,304 KRB 4
units with C00): z_max = largest Gardner-Knopoff sequence contribution, z_ulang = z - z_max. mu of each from 2,000
counterfactual catalogues (seed 20261210). Descriptives use exposures only. MDE of beta_ulang: 5,000 catalogues
(seed 20261212); observed y residualised on unit + wave effects and C00 x wave, regressed on COUNTERFACTUAL recentred
(z_max, z_ulang) only (D87 rule); MDE = 2.8 x SD of the null coefficients.
Output: 5. output/tables/p54_g2.csv; 2. log/p54_g2_berulang.log
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import sparse, stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

import os
PANEL = os.environ.get("P54_PANEL", "B11")                 # D90b: B08/B05 variants (G2 only)
SUF = "" if PANEL == "B11" else f"_{PANEL}"
log = K.get_log(f"p54_g2_berulang{SUF}")
NMU, NRI, KEEP = int(os.environ.get("P54_NMU", 2000)), int(os.environ.get("P54_NRI", 5000)), 0.10   # smoke test only via env
SEED_MU, SEED_RI = 20261210, 20261212
BLEN, MBLK, THETA = 30.4375, 180, np.log(2) / 72
T_MULAI = float((pd.Timestamp("2000-01-01") - pd.Timestamp("1990-01-01")).days)
GRID = np.round(np.arange(-3.0, 2.0 + 1e-9, 0.005), 3)
CVARS = ["k00", "lpop00", "urb00"]
OTHER = ["multi_ethnic", "coastal", "agri_main", "st_kel", "fac_pusk", "fac_market", "fac_sd_n", "n_vil",
         "crime_theft", "crime_assault", "k05", "k08", "log_pop", "urban"]
IMB = ["k00", "lpop00"]
RAW00 = Path("/Users/billytulungen/PhD Project/0. dataset/podes/PODES/PODES 2000/podes99.dta")
UMAP = K.CLEAN_OLD.parent / "3. temp" / "cw" / "unit_map_isi2.parquet"


def strict_mean(g):
    return g.mean().where(g.count() == g.size())


def bangun_c00() -> pd.DataFrame:
    V = pd.read_stata(RAW00, columns=["prop", "kab", "kec", "desa", "drh", "b4ar2a", "b12r1f2"])
    z = lambda s, n: s.astype(int).astype(str).str.zfill(n)
    V["code"] = z(V.prop, 2) + z(V.kab, 2) + z(V.kec, 3) + z(V.desa, 3)
    dup = V.code.duplicated(keep=False)
    log.info(f"PODES 2000 villages {len(V):,}; duplicated codes dropped (all copies) {int(dup.sum())}")
    V = V[~dup].copy()
    V["k"] = V.b12r1f2.map({1: 1.0, 2: 0.0})
    V["pop"] = V.b4ar2a.astype(float).where(V.b4ar2a > 0)
    V["urb"] = V.drh.map({1: 1.0, 2: 0.0})
    log.info(f"missing: k {int(V.k.isna().sum())}, pop (incl. 0) {int(V['pop'].isna().sum())}, urb {int(V.urb.isna().sum())}; "
             f"urban share {V.urb.mean():.4f}")
    umap = pd.read_parquet(UMAP).set_index("unit_id_01c").unit_id
    CW = pd.read_parquet(K.CROSSWALK_CW2, columns=["wave", "code", "unit_id", "in_2005_unit", "keluar_papua05"])
    ids = set(CW[(CW.wave >= 2005)].unit_id.where(~CW[(CW.wave >= 2005)].keluar_papua05).dropna())
    X = pd.read_parquet(K.CLEAN_OLD / "crosswalk_unit_2000_2003.parquet", columns=["wave", "code", "unit_id"]).dropna()
    X = X[X.wave == 2000].copy()
    X["unit_id"] = X.unit_id.map(lambda u: umap.get(u, u))
    X = X[X.unit_id.isin(ids)].drop_duplicates()
    M = X.merge(V[["code", "k", "pop", "urb"]], on="code", how="left")
    g = M.groupby("unit_id")
    A = pd.DataFrame({"k": g.k.agg(lambda s: s.max() if s.notna().all() else np.nan),
                      "lpop": np.log(strict_mean(g["pop"])), "urb": strict_mean(g.urb)})
    P03 = pd.read_parquet(K.CLEAN_OLD / "podes_satuan_2000_2003_induk2005.parquet")
    ref = P03[P03.wave == 2000].set_index("unit_id").conf_any
    cmp_ = pd.concat([A.k, ref], axis=1, keys=["a", "r"])
    bad = ~((cmp_.a == cmp_.r) | (cmp_.a.isna() & cmp_.r.isna()))
    log.info(f"CW2 units 2000: {len(A):,}; identity k vs podes_satuan_2000_2003_induk2005: mismatches {int(bad.sum())}")
    assert bad.sum() == 0, "k00 on CW2 units does not reproduce the 01j file"
    X3 = K.muat_crosswalk_v3(log)
    C2 = CW[(CW.wave == 2005) & CW.in_2005_unit & CW.unit_id.notna() & ~CW.keluar_papua05][["code", "unit_id"]]
    L = X3[X3.wave == 2005][["code", "unit_id"]].merge(C2, on="code", suffixes=("", "_cw2"))[["unit_id", "unit_id_cw2"]]
    L = L.drop_duplicates().merge(A.rename_axis("unit_id_cw2").reset_index(), on="unit_id_cw2", how="left")
    g = L.groupby("unit_id")
    U = pd.DataFrame({"k00": strict_mean(g.k), "lpop00": strict_mean(g.lpop), "urb00": strict_mean(g.urb)})
    d01 = pd.read_parquet(K.CLEAN / "d01_panel_2000_2003_v3.parquet")
    r1 = d01[d01.wave == 2000].set_index("unit_id").conf_any
    both = U.k00.dropna().index.intersection(r1.index)
    mism = int((~np.isclose(U.k00.reindex(both), r1.reindex(both))).sum())
    log.info(f"CAS26-R units with k00 {int(U.k00.notna().sum()):,} (d01 file {len(r1):,}); common {len(both):,}; mismatches {mism}; "
             f"only here {int(U.k00.notna().sum() - len(both))}, only d01 {len(r1) - len(both)}")
    assert mism == 0 and U.k00.notna().sum() == len(both) == len(r1), "k00 on CAS26-R units does not reproduce d01"
    ID = pd.read_stata(K.CLEAN / "d10_panel_paparan_v3_vi.dta", columns=["uid", "unit_id"]).drop_duplicates("uid")
    out = ID.merge(U.reset_index(), on="unit_id", how="left").drop(columns="unit_id").set_index("uid")
    return out


C00 = bangun_c00()

Z = np.load(K.CLEAN / "p17_kernel_tiga_v4.npz", allow_pickle=True)
UID, tq, zones, seq, mag = Z["uid"], Z["tq"], Z["zone"], Z["seq"], Z["mag"]
EN, WAVES = Z["enum_days"], list(Z["waves"])
NW = len(WAVES)
Cq = pd.read_csv(K.CLEAN / "p14_gempa_rangkaian.csv")
assert len(Cq) == len(tq) and (Cq.seq.to_numpy() == seq).all()
depth = Cq.depth.to_numpy(float)

S = pd.read_stata(K.CLEAN / f"p04_ide3_krb_{PANEL}.dta", columns=["uid", "wave", "prov", "kabn", "y"])
Yw = S.pivot(index="uid", columns="wave", values="y")
Yw = Yw[Yw.notna().all(axis=1)]
U1 = S.drop_duplicates("uid").set_index("uid").reindex(Yw.index)
X = pd.read_stata(K.CLEAN / "d24_kovariat2005_v3.dta").set_index("uid")
B05 = pd.read_stata(K.CLEAN / "p04_ide3_krb_B05.dta", columns=["uid", "wave", "y"])
pre = B05[B05.wave.isin([2005, 2008])].pivot(index="uid", columns="wave", values="y")
X["k05"], X["k08"] = pre[2005], pre[2008]
X = X.join(C00, how="left")
nb = X.reindex(Yw.index)
log.info("B11 units missing: " + ", ".join(f"{c} {int(nb[c].isna().sum())}" for c in CVARS + ["k05", "k08", "log_pop", "urban"]))
Xu = X.reindex(Yw.index)[CVARS + OTHER]
ok = Xu.notna().all(axis=1).to_numpy()
log.info(f"B11 units {len(Yw):,}; with complete C00, the D83 set and other 2005 characteristics {ok.sum():,} (used throughout)")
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




def part(x: np.ndarray, Q) -> np.ndarray:
    return x if Q is None else x - Q @ (Q.T @ x)


nw = len(cols)
sq_codes, sq_idx = np.unique(seq, return_inverse=True)
SQ = sparse.csr_matrix((np.ones(len(seq)), (np.arange(len(seq)), sq_idx)), shape=(len(seq), len(sq_codes)))


def decomp(t: np.ndarray) -> tuple:
    """z, z_max, effective number of sequences (units x B11 waves) for catalogue dates t."""
    W = weights(t)[:, :NW]
    z, zm, ne = np.zeros((len(uid), nw)), np.zeros((len(uid), nw)), np.zeros((len(uid), nw))
    for j, c in enumerate(cols):
        Zs = (KM @ sparse.diags(W[:, c]) @ SQ).tocsr()
        z[:, j] = np.asarray(Zs.sum(1)).ravel()
        zm[:, j] = Zs.max(axis=1).toarray().ravel()
        s2 = np.asarray(Zs.multiply(Zs).sum(1)).ravel()
        with np.errstate(invalid="ignore", divide="ignore"):
            ne[:, j] = np.where(s2 > 0, z[:, j] ** 2 / s2, 0.0)
    return z, zm, ne


z0, zm0, ne0 = decomp(tq)
G0chk = expo(tq)[0][:, cols]
log.info(f"CHECK z (sum over sequences) = p49 index: max |diff| {np.abs(z0 - G0chk).max():.2e}")
assert np.abs(z0 - G0chk).max() < 1e-12
zu0 = z0 - zm0
rng = np.random.default_rng(SEED_MU)
muM, muU = np.zeros_like(zm0), np.zeros_like(zu0)
for b_ in range(NMU):
    zb, zmb, _ = decomp(draw(rng))
    muM += zmb
    muU += zb - zmb
    if (b_ + 1) % 500 == 0:
        log.info(f"  mu: {b_ + 1}/{NMU}")
muM /= NMU
muU /= NMU
sdM, sdU = zm0.std(ddof=1), zu0.std(ddof=1)
xm0, xu0 = (zm0 - muM) / sdM, (zu0 - muU) / sdU
pos = zu0 > 0
log.info(f"exposure-only descriptives: share unit-waves z_ulang > 0 {pos.mean():.4f}; share of summed index from z_ulang "
         f"{zu0.sum() / z0.sum():.4f}; corr(z~max, z~ulang) {np.corrcoef(xm0.ravel(), xu0.ravel())[0, 1]:.4f}; "
         f"effective sequences median {np.median(ne0[z0 > 0]):.2f}, p90 {np.quantile(ne0[z0 > 0], 0.9):.2f}; "
         f"SD z_max {sdM:.5f}, SD z_ulang {sdU:.5f}")
Q = ctrlQ(nw, "N")
yt = part(demean(Y, "N").ravel(), Q)
mo = np.column_stack([part(demean(muM / sdM, "N").ravel(), Q), part(demean(muU / sdU, "N").ravel(), Q)])
rng = np.random.default_rng(SEED_RI)
NULL = []
for b_ in range(NRI):
    zb, zmb, _ = decomp(draw(rng))
    A = np.column_stack([part(demean(zmb / sdM, "N").ravel(), Q), part(demean((zb - zmb) / sdU, "N").ravel(), Q)]) - mo
    NULL.append(np.linalg.lstsq(A, yt, rcond=None)[0])
    if (b_ + 1) % 500 == 0:
        log.info(f"  null: {b_ + 1}/{NRI}")
NULL = np.array(NULL)
sd_nol = NULL.std(axis=0, ddof=1)
ybar = Y.mean()
out = pd.DataFrame(dict(koef=["beta_max", "beta_ulang"], sd_nol=sd_nol, mde_pp=2.8 * sd_nol, rata_y=ybar,
                        mde_pct=100 * 2.8 * sd_nol / ybar, n_satuan=len(uid), n_gelombang=nw))
out["pangsa_zulang_pos"] = pos.mean()
out["pangsa_indeks_zulang"] = zu0.sum() / z0.sum()
out["kor_xmax_xulang"] = np.corrcoef(xm0.ravel(), xu0.ravel())[0, 1]
log.info("G2 power (null distribution only):\n" + out.round(4).to_string(index=False))
out.to_csv(K.TAB / f"p54_g2{SUF}.csv", index=False)
log.info("# done")
