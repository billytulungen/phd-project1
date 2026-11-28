"""
p53_k0_krb4.py  (v2_fable; deviation D89, logged in log_deviasi_v3.md before this code; exploratory, outside PAP v5)
--------------
K0 (SNPK kecamatan, >= 1 communal incident x 100) with exposure built from KRB class 4 units only.
Exposure: promotor index (p41/p46 formula: M / (epicentral^2 + depth^2), epicentre <= 100 km, monthly blocks, half-life
72 months, 180 blocks, quakes since 2000-01-01) on 1 January of each year 1998-2014, kecamatan mean over its KRB 4 units
(krb_kelas_maks = 4). mu: 2,000 counterfactual catalogues (seed 20261210), RI: 5,000 (seed 20261212); sequence start
dates permuted within Slab2 zone (p41 draw()). Identity check: unit z and mu = p46_paparan_satuan (rel. tol 1e-6).
Samples: (a) kecamatan with >= 80% of their units (k01_satuan_wilayah) in KRB 4; (b) kecamatan with >= 1 KRB 4 unit.
Kecamatan-years with SNPK coverage (cakupan = 1), 1998-2014; singletons dropped; kecamatan + year effects (exact FWL on
the unbalanced panel); district (kab2011) clustered SE; RI p (two-sided) and RI set by test inversion under a constant
effect (p41 inv_ci logic, grid estimate +/- 12 SD of the null).
Balance: per-kecamatan OLS slope over its observed years of the recentred index, standardised, on kecamatan means
(over KRB 4 units) of the 10 other 2005 characteristics (R2, PAP definition) and of all 13 (+ k05, k08, log_pop);
RI p = share of draws with R2 >= observed; correlations with k05, k08, log_pop with RI p.
Placebo: static model with z~ and F~, F = index contribution of quakes in year t+1 (no decay; recentred on its own mu,
per its SD), years 1998-2013; RI p of the F coefficient (centred on the draw mean, as p41).
Input : 4. cleandata/{p17_kernel_tiga_v4.npz, p14_gempa_rangkaian.csv, d21b_krb_satuan_v3.dta,
        d10_panel_paparan_v3_vi.dta, k01_satuan_wilayah.parquet, k01_snpk_kecamatan_tahun.parquet,
        p46_paparan_satuan.parquet, d24_kovariat2005_v3.dta, p04_ide3_krb_B05.dta}
Output: 5. output/tables/p53_{estimasi,keseimbangan}.csv; 2. log/p53_k0_krb4.log
"""
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import sparse, stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

log = K.get_log("p53_k0_krb4")
NMU, NRI = 2000, 5000
SEED_MU, SEED_RI = 20261210, 20261212
BLEN, MBLK, THETA = 30.4375, 180, np.log(2) / 72
T0 = pd.Timestamp("1990-01-01")
T_MULAI = float((pd.Timestamp("2000-01-01") - T0).days)
YRS = np.arange(1998, 2015)
OTHER = ["multi_ethnic", "coastal", "agri_main", "st_kel", "fac_pusk", "fac_market", "fac_sd_n", "n_vil",
         "crime_theft", "crime_assault"]
IMB = ["k05", "k08", "log_pop"]
t_start = time.time()

# ── catalogue and KRB 4 units ──────────────────────────────────────────────────────────────────────────────
Z = np.load(K.CLEAN / "p17_kernel_tiga_v4.npz", allow_pickle=True)
UID, tq, zones, seq, mag = Z["uid"], Z["tq"], Z["zone"], Z["seq"], Z["mag"]
Cq = pd.read_csv(K.CLEAN / "p14_gempa_rangkaian.csv")
assert len(Cq) == len(tq) and (Cq.seq.to_numpy() == seq).all()
depth = Cq.depth.to_numpy(float)
KRB = pd.read_stata(K.CLEAN / "d21b_krb_satuan_v3.dta")
u4 = set(KRB.loc[KRB.krb_kelas_maks == 4, "uid"].astype(int))
rows4 = np.flatnonzero(np.isin(UID, list(u4)))
uid4 = UID[rows4]
log.info(f"kernel units {len(UID):,}; KRB 4 units {len(u4):,}; of which in kernel {len(rows4):,}")

qlat, qlon = np.radians(Z["qlat"]), np.radians(Z["qlon"])
ulat, ulon = np.radians(Z["ulat"][rows4]), np.radians(Z["ulon"][rows4])
ii_, jj_, vv_ = [], [], []
for i0 in range(0, len(rows4), 2000):
    sl = slice(i0, min(i0 + 2000, len(rows4)))
    h = (np.sin((qlat[None, :] - ulat[sl, None]) / 2) ** 2
         + np.cos(ulat[sl, None]) * np.cos(qlat[None, :]) * np.sin((qlon[None, :] - ulon[sl, None]) / 2) ** 2)
    d = 2 * 6371.0088 * np.arcsin(np.sqrt(np.clip(h, 0, 1)))
    a, b = np.nonzero(d <= 100.0)
    ii_.append(a + i0), jj_.append(b), vv_.append(mag[b] / (d[a, b] ** 2 + depth[b] ** 2))
KM = sparse.csr_matrix((np.concatenate(vv_), (np.concatenate(ii_), np.concatenate(jj_))), shape=(len(rows4), len(tq)))
del h, d

DR = np.array([float((pd.Timestamp(f"{y}-01-01") - T0).days) for y in YRS])
FA = np.array([float((pd.Timestamp(f"{y + 1}-01-01") - T0).days) for y in YRS])     # year t+1 window start
FB = np.array([float((pd.Timestamp(f"{y + 2}-01-01") - T0).days) for y in YRS])     # year t+1 window end


def expo(t: np.ndarray) -> tuple:
    dd = DR[None, :] - t[:, None]
    a_ = np.floor(dd / BLEN)
    ok = (dd > 0) & (a_ <= MBLK) & (t[:, None] >= T_MULAI)
    W = np.where(ok, np.exp(-THETA * np.where(ok, a_, 0.0)), 0.0)
    F = ((t[:, None] >= FA[None, :]) & (t[:, None] < FB[None, :])).astype(float)
    return np.asarray(KM @ W), np.asarray(KM @ F)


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


G0, F0 = expo(tq)
rng = np.random.default_rng(SEED_MU)
muG, muF = np.zeros_like(G0), np.zeros_like(F0)
for _ in range(NMU):
    g_, f_ = expo(draw(rng))
    muG += g_
    muF += f_
muG /= NMU
muF /= NMU
P46 = pd.read_parquet(K.CLEAN / "p46_paparan_satuan.parquet")
P46 = P46[P46.kolom.str.startswith("snpk_")]
P46["y"] = P46.kolom.str[5:].astype(int)
zr = P46.pivot(index="uid", columns="y", values="z").reindex(uid4)[list(YRS)].to_numpy()
mr = P46.pivot(index="uid", columns="y", values="mu").reindex(uid4)[list(YRS)].to_numpy()
dz = np.abs(G0 - zr).max() / max(np.abs(zr).max(), 1e-300)
dm = np.abs(muG - mr).max() / max(np.abs(mr).max(), 1e-300)
log.info(f"CHECK identity vs p46_paparan_satuan (KRB 4 units, SNPK dates): rel max |diff| z {dz:.2e}, mu {dm:.2e}")
assert dz < 1e-6 and dm < 1e-6, "index or mu differs from p46"

# ── kecamatan aggregation over KRB 4 units ─────────────────────────────────────────────────────────────────
IDM = pd.read_stata(K.CLEAN / "d10_panel_paparan_v3_vi.dta", columns=["uid", "unit_id"]).drop_duplicates("uid")
WIL = pd.read_parquet(K.CLEAN / "k01_satuan_wilayah.parquet", columns=["unit_id", "kec2011"])
kec4 = pd.Series(uid4).map(IDM.set_index("uid").unit_id).map(WIL.set_index("unit_id").kec2011)
log.info(f"KRB 4 kernel units without kec2011: {int(kec4.isna().sum())}")
ok4 = kec4.notna().to_numpy()
cats = pd.Index(np.sort(kec4[ok4].unique()))
r_ = cats.get_indexer(kec4[ok4])
Mk = sparse.csr_matrix((np.ones(ok4.sum()), (r_, np.flatnonzero(ok4))), shape=(len(cats), len(uid4)))
n4 = np.asarray(Mk.sum(1)).ravel()
AGG = sparse.diags(1.0 / n4) @ Mk
ntot = WIL.groupby("kec2011").size().reindex(cats).to_numpy()
share4 = n4 / ntot
log.info(f"kecamatan with >= 1 KRB 4 unit {len(cats):,}; with >= 80% of units in KRB 4 {int((share4 >= 0.8).sum()):,}")

# covariates (kecamatan means over KRB 4 units with data)
X = pd.read_stata(K.CLEAN / "d24_kovariat2005_v3.dta").set_index("uid")
B05 = pd.read_stata(K.CLEAN / "p04_ide3_krb_B05.dta", columns=["uid", "wave", "y"])
pre = B05[B05.wave.isin([2005, 2008])].pivot(index="uid", columns="wave", values="y")
X["k05"], X["k08"] = pre[2005], pre[2008]
XV = X.reindex(uid4)[OTHER + IMB].to_numpy(float)


def kmean(V: np.ndarray) -> np.ndarray:
    M = (Mk > 0).astype(float)
    okv = ~np.isnan(V)
    num, cnt = M @ np.where(okv, V, 0.0), M @ okv.astype(float)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(cnt > 0, num / np.maximum(cnt, 1), np.nan)


XK = kmean(XV)

# ── outcome panel ──────────────────────────────────────────────────────────────────────────────────────────
D = pd.read_parquet(K.CLEAN / "k01_snpk_kecamatan_tahun.parquet", columns=["kec2011", "tahun", "cakupan", "a_komunal"])
D = D[D.tahun.isin(YRS) & (D.cakupan == 1)].copy()
D["row"] = cats.get_indexer(D.kec2011)
D = D[D.row >= 0].copy()
assert D.a_komunal.notna().all()
D["y"] = 100.0 * (D.a_komunal >= 1)
D["t"] = D.tahun - YRS[0]


class Panel:
    """Exact FWL for unit + year effects on an unbalanced panel (p47 Panel, unweighted)."""

    def __init__(self, u, t):
        self.u = pd.factorize(u)[0]
        self.n, self.nu = len(self.u), int(self.u.max()) + 1
        self.cnt = np.bincount(self.u, minlength=self.nu).astype(float)
        T = int(t.max()) + 1
        cols = [np.flatnonzero(t == s) for s in range(1, T) if (t == s).any()]
        Dm = sparse.csr_matrix((np.ones(sum(len(c) for c in cols)),
                                (np.concatenate(cols), np.concatenate([np.full(len(c), j) for j, c in enumerate(cols)]))),
                               shape=(self.n, len(cols)))
        Pu = sparse.csr_matrix((np.ones(self.n), (self.u, np.arange(self.n))), shape=(self.nu, self.n))
        Mu = (sparse.diags(1.0 / self.cnt) @ (Pu @ Dm)).tocsr()
        self.Dt = (Dm - Mu[self.u]).tocsc()
        self.DtT = self.Dt.T.tocsr()
        self.Ainv = np.linalg.pinv((self.DtT @ self.Dt).toarray())

    def mu_(self, v):
        if v.ndim == 1:
            return v - (np.bincount(self.u, v, self.nu) / self.cnt)[self.u]
        return np.column_stack([self.mu_(v[:, j]) for j in range(v.shape[1])])

    def resid(self, v):
        vt = self.mu_(v)
        return vt - self.Dt @ (self.Ainv @ (self.DtT @ vt))


def cl_se(A, e, g, k):
    XtX_inv = np.linalg.pinv(A.T @ A)
    S_ = np.zeros((A.shape[1], A.shape[1]))
    order = np.argsort(g, kind="stable")
    for blk in np.split(order, np.flatnonzero(np.diff(g[order])) + 1):
        v = A[blk].T @ e[blk]
        S_ += np.outer(v, v)
    G = len(np.unique(g))
    return np.sqrt(np.diag(XtX_inv @ S_ @ XtX_inv * G / (G - 1))[:k]), G


class Sample:
    def __init__(self, name, keep_kec):
        d = D[keep_kec[D.row.to_numpy()]]
        c = d.groupby("row").row.transform("size")
        d = d[c >= 2]
        self.name, self.d = name, d
        self.r, self.t = d.row.to_numpy(), d.t.to_numpy()
        self.kab = d.kec2011.str[:4].astype(int).to_numpy()
        self.P = Panel(self.r, self.t)
        self.y = d.y.to_numpy()
        self.yt = self.P.resid(self.y)
        self.sd = None
        pl = self.t <= len(YRS) - 2                                       # 1998-2013 for the placebo model
        self.pl = pl
        self.Ppl = Panel(self.r[pl], self.t[pl])
        self.ytpl = self.Ppl.resid(self.y[pl])
        self.kecs = np.unique(self.r)

    def setup(self, Gk, Fk, mGk, mFk):
        self.sd = Gk[self.r, self.t].std(ddof=1)
        g, mg = Gk[self.r, self.t] / self.sd, mGk[self.r, self.t] / self.sd
        self.zo, self.mo = self.P.resid(g), self.P.resid(mg)
        self.sdF = Fk[self.r, self.t][self.pl].std(ddof=1)
        gp = g[self.pl]
        self.mpl = np.column_stack([self.Ppl.resid(mg[self.pl]),
                                    self.Ppl.resid(mFk[self.r, self.t][self.pl] / self.sdF)])
        # balance: per-kecamatan slope of the recentred index over observed years
        tt = self.t.astype(float)
        tm = (np.bincount(self.r, tt, len(cats)) / np.maximum(np.bincount(self.r, minlength=len(cats)), 1))[self.r]
        self.tc = tt - tm
        self.den = np.bincount(self.r, self.tc ** 2, len(cats))
        good = self.den[self.kecs] > 0
        self.bk = self.kecs[good]
        Xb = XK[self.bk]
        self.bok = ~np.isnan(Xb).any(axis=1)
        self.bk = self.bk[self.bok]
        Om = XK[self.bk][:, :len(OTHER)]
        Al = XK[self.bk]
        Om = (Om - Om.mean(0)) / Om.std(0)
        Al = (Al - Al.mean(0)) / Al.std(0)
        self.Im = Al[:, len(OTHER):]
        self.Q10 = np.linalg.qr(np.column_stack([np.ones(len(self.bk)), Om]))[0]
        self.Q13 = np.linalg.qr(np.column_stack([np.ones(len(self.bk)), Al]))[0]
        self.mslope = self._slope(mGk[self.r, self.t])

    def _slope(self, v):
        return np.bincount(self.r, self.tc * v, len(cats))[self.bk] / self.den[self.bk]

    def stat(self, Gk, Fk):
        g = Gk[self.r, self.t] / self.sd
        x = self.P.resid(g) - self.mo
        dd = x @ x
        a, c = (x @ self.yt) / dd, (x @ self.zo) / dd
        A = np.column_stack([self.Ppl.resid(g[self.pl]), self.Ppl.resid(Fk[self.r, self.t][self.pl] / self.sdF)]) - self.mpl
        bpl = np.linalg.lstsq(A, self.ytpl, rcond=None)[0]
        s = self._slope(Gk[self.r, self.t]) - self.mslope
        s = (s - s.mean()) / s.std()
        f10, f13 = self.Q10 @ (self.Q10.T @ s), self.Q13 @ (self.Q13.T @ s)
        return a, c, bpl[1], (f10 @ f10) / (s @ s), (f13 @ f13) / (s @ s), self.Im.T @ s / len(s), x, A, bpl


def kec(Gu):
    return np.asarray(AGG @ Gu)


S = [Sample("a_krb4_80pct", share4 >= 0.8), Sample("b_krb4_any", np.ones(len(cats), bool))]
Gk0, Fk0, mGk, mFk = kec(G0), kec(F0), kec(muG), kec(muF)
OBS = {}
for s in S:
    s.setup(Gk0, Fk0, mGk, mFk)
    OBS[s.name] = s.stat(Gk0, Fk0)
    log.info(f"{s.name}: {len(s.y):,} kecamatan-years, {len(s.kecs):,} kecamatan, {len(np.unique(s.kab))} kab, mean y "
             f"{s.y.mean():.3f}; SD index {s.sd:.5f}; balance sample {len(s.bk):,} kecamatan; observed b {OBS[s.name][0]:.4f}")

rng = np.random.default_rng(SEED_RI)
R = {s.name: [] for s in S}
for bb in range(NRI):
    g_, f_ = expo(draw(rng))
    gk, fk = kec(g_), kec(f_)
    for s in S:
        o = s.stat(gk, fk)
        R[s.name].append(np.concatenate([o[:5], o[5]]))
    if (bb + 1) % 500 == 0:
        log.info(f"  RI: {bb + 1}/{NRI} draws ({time.time() - t_start:.0f} s)")

EST, BAL = [], []
for s in S:
    a, c, bF, r10, r13, imb, x, A, bpl = OBS[s.name]
    Rm = np.array(R[s.name])
    ra, rc = Rm[:, 0], Rm[:, 1]
    se, G_ = cl_se(x[:, None], s.yt - a * x, s.kab, 1)
    sepl, _ = cl_se(A, s.ytpl - A @ bpl, s.kab[s.pl], 2)
    sdn = ra.std(ddof=1)
    grid = a + sdn * np.linspace(-12, 12, 1201)
    Tobs = a - grid * c
    Tb = ra[:, None] - grid[None, :] * rc[:, None]
    acc = grid[(np.abs(Tb) >= np.abs(Tobs)[None, :] - 1e-15).mean(0) >= 0.05]
    lo, hi = (acc.min(), acc.max()) if acc.size else (np.nan, np.nan)
    t_ = stats.t.ppf(0.975, G_ - 1)
    ybar = s.y.mean()
    pF = float((np.abs(Rm[:, 2] - Rm[:, 2].mean()) >= abs(bF - Rm[:, 2].mean()) - 1e-15).mean())
    EST.append(dict(sampel=s.name, b=a, se_kab=se[0], lo_kab=a - t_ * se[0], hi_kab=a + t_ * se[0],
                    p_ri=float((np.abs(ra) >= abs(a) - 1e-15).mean()), lo_ri=lo, hi_ri=hi,
                    ri_batas_grid=bool(acc.size and (acc.min() <= grid[0] or acc.max() >= grid[-1])),
                    rata_y=ybar, pct_rata=100 * a / ybar, lo_pct=100 * lo / ybar, hi_pct=100 * hi / ybar,
                    sd_nol=sdn, mde=2.8 * sdn, mde_pct=100 * 2.8 * sdn / ybar,
                    plasebo_F_b=bF, plasebo_F_se=sepl[1], plasebo_F_p_ri=pF,
                    n_obs=len(s.y), n_kec=len(s.kecs), n_kab=G_, sd_paparan=s.sd))
    BAL.append(dict(sampel=s.name, variabel="R2_10_lain", statistik=r10, rata_tarikan=Rm[:, 3].mean(),
                    p_ri=float((Rm[:, 3] >= r10 - 1e-15).mean()), n_kec=len(s.bk)))
    BAL.append(dict(sampel=s.name, variabel="R2_13_semua", statistik=r13, rata_tarikan=Rm[:, 4].mean(),
                    p_ri=float((Rm[:, 4] >= r13 - 1e-15).mean()), n_kec=len(s.bk)))
    for k, nm in enumerate(IMB):
        dk = Rm[:, 5 + k]
        BAL.append(dict(sampel=s.name, variabel=f"korelasi_{nm}", statistik=imb[k], rata_tarikan=dk.mean(),
                        p_ri=float((np.abs(dk - dk.mean()) >= abs(imb[k] - dk.mean()) - 1e-15).mean()), n_kec=len(s.bk)))
EST, BAL = pd.DataFrame(EST), pd.DataFrame(BAL)
with pd.option_context("display.width", 250, "display.max_columns", 40):
    log.info("estimates (pp per SD of the KRB 4 kecamatan index, recentred):\n" + EST.round(4).to_string(index=False))
    log.info("balance:\n" + BAL.round(4).to_string(index=False))
EST.to_csv(K.TAB / "p53_estimasi.csv", index=False)
BAL.to_csv(K.TAB / "p53_keseimbangan.csv", index=False)
log.info(f"# done ({time.time() - t_start:.0f} s)")
