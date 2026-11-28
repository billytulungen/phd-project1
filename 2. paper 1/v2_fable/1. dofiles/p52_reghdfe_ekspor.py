"""
p52_reghdfe_ekspor.py  (v2_fable; replication check with reghdfe, requested by Billy 22 Nov 2026; no new estimand)
---------------------
Writes temporary long files for p52_reghdfe.do, which re-estimates the point estimates and district-clustered SEs of
(i) PODES B11, p41 sample (D83 set C) and p49 sample (C00), and (ii) K0 SNPK kecamatan (p47) with reghdfe.
PODES part: p49 code and seeds (mu 2,000 draws, seed 20261210); raw index G and mu are exported, the SD is taken in Stata
over each estimation sample (as p41/p49). K0 part: z and mu at SNPK dates from p46_paparan_kecamatan.parquet, sample
rules of p47 (cakupan = 1, 1998-2014, kecamatan with >= 1 kernel unit), cluster kab2011 = first 4 digits of kec2011,
1998-2000 baseline of the outcome for sensitivity 4. Files hold numeric unit ids and public kecamatan codes only.
Output: 3. temp/p52_podes.dta, 3. temp/p52_k0.dta (deleted after the Stata run); 2. log/p52_reghdfe_ekspor.log
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import sparse, stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

log = K.get_log("p52_reghdfe_ekspor")
NMU, NRI, KEEP = 2000, 5000, 0.10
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

S = pd.read_stata(K.CLEAN / "p04_ide3_krb_B11.dta", columns=["uid", "wave", "prov", "kabn", "y"])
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
ok = Xu[OTHER].notna().all(axis=1).to_numpy()          # p41 sample (D83 set + other 2005 characteristics)
log.info(f"B11 units {len(Yw):,}; with the D83 set and other 2005 characteristics (p41 sample) {ok.sum():,} (used throughout)")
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


s49 = Xu[CVARS].notna().all(axis=1).to_numpy()
log.info(f"PODES export: p41 sample {len(uid):,} units; of which with C00 (p49 sample) {int(s49.sum()):,}")
nw = len(cols)
P = pd.DataFrame({"uid": np.repeat(uid, nw).astype("int32"), "wave": np.tile(years, len(uid)).astype("int16"),
                  "y": Y.ravel(), "G": G0[:, cols].ravel(), "mu": muG[:, cols].ravel(),
                  "kab": np.repeat(kab, nw).astype("int32"), "prov": np.repeat(prov, nw).astype("int32"),
                  "s49": np.repeat(s49, nw).astype("int8")})
for c_ in ["k00", "lpop00", "urb00", "k05", "k08", "log_pop", "urban"]:
    P[c_] = np.repeat(Xu[c_].to_numpy(float), nw)
TMP = K.CLEAN.parent / "3. temp"
TMP.mkdir(exist_ok=True)
P.to_stata(TMP / "p52_podes.dta", write_index=False, version=118)

# ── K0 ──
E = pd.read_parquet(K.CLEAN / "p46_paparan_kecamatan.parquet")
E = E[E.tingkat == "snpk_kec2011"].copy()
E["tahun"] = E.kolom.str.replace("snpk_", "").astype(int)
D = pd.read_parquet(K.CLEAN / "k01_snpk_kecamatan_tahun.parquet", columns=["kec2011", "tahun", "cakupan", "a_komunal"])
D = D[D.tahun.between(1998, 2014) & (D.cakupan == 1)]
D = D.merge(E[["kecamatan", "tahun", "z", "mu"]].rename(columns={"kecamatan": "kec2011"}), on=["kec2011", "tahun"], how="inner")
assert D.a_komunal.notna().all()
D["y"] = 100.0 * (D.a_komunal >= 1)
D["kec"] = D.kec2011.astype("int64")
D["kab4"] = D.kec2011.str[:4].astype(int)
D["prov2"] = D.kec2011.str[:2].astype(int)
pre = D[D.tahun.isin([1998, 1999, 2000])].groupby("kec").y.mean()
D["pre9800"] = D.kec.map(pre)
log.info(f"K0 export: {len(D):,} kecamatan-years, {D.kec.nunique():,} kecamatan, {D.kab4.nunique()} kab, mean y {D.y.mean():.4f}")
D[["kec", "tahun", "y", "z", "mu", "kab4", "prov2", "pre9800"]].to_stata(TMP / "p52_k0.dta", write_index=False, version=118)
log.info("# done")
