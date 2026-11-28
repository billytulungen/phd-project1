"""
p76_umum.py  (v2_fable; deviations D107 and D107a, logged BEFORE this code; EXPLORATORY, outside any frozen PAP)
-----------
Shared engine of p76a_utama.py and p76b_sensitivitas.py: the chain on the wide catalogue (p73_umum / p74), the draws
S3 (p56) and S4 (p71), exposure terms for any (kernel, half-life, date vector), sample objects with their fixed
effects, and the Est class of p71 (fit, district-clustered SE, RI methods A and B, D87 null) executed from its source.
Importing this module builds the chain (about 15 s) and reads the outcome; it writes nothing.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import sparse, stats

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import p73_umum as U  # noqa: E402

K = U.K
EN, cB, cP, HALF, NW5, B11, T0, T_MULAI = U.EN, U.cB, U.cP, U.HALF, U.NW5, U.B11, U.T0, U.T_MULAI
P56, P63, P66, P71, P74 = (U.P56, (HERE / "p63_twfe_allen.py").read_text(), U.P66, (HERE / "p71_koreksi.py").read_text(),
                           (HERE / "p74_indeks_lebar.py").read_text())
GRID = np.round(np.arange(-8.0, 8.0 + 1e-9, 0.005), 3)
STEP = 0.005
SPECS = {"1_FE": "N", "2_ProvGel": "P"}

# ── chain on the wide catalogue, candidate A ─────────────────────────────────────────────────────────────────
S = U.satuan()
N = len(S["uid"])
ipe = U.allen_ipe()
EL = U.kernel_katalog(U.katalog(K.INPUT / "usgs_comcat_m45_lebar"))
ML = U.mesin(EL)
NQ, tq, w_gmpe, heads, zones, seq = len(EL), ML["tq"], ML["w_gmpe"], ML["heads"], ML["zones"], ML["seq"]
KA = U.kernel_allen(S["lat_r"], S["lon_r"], EL, ipe)
_coo = KA.tocoo()
kern = ML["Kern"](_coo.row.astype(np.int64), _coo.col.astype(np.int64), _coo.data, N)
GST = np.flatnonzero(np.r_[True, np.diff(kern.gid) > 0])
member, offset = np.searchsorted(heads, seq), tq - tq[seq]
byzone = [np.flatnonzero(zones[heads] == z_) for z_ in np.unique(zones[heads])]
_g71 = dict(np=np, tq=tq, heads=heads, byzone=byzone, EN=EN, T_MULAI=T_MULAI, member=member, offset=offset)
exec(compile(P71[P71.index("def draw4(rng)"):P71.index("def mu_loop(drawer")], "p71_draw4", "exec"), _g71)
DRAW = {"S3": ML["draw"], "S4": _g71["draw4"]}
_g63 = dict(np=np, GRID=GRID)
exec(compile(P63[P63.index("def cl_se(A"):P63.index("CELLS, PLAC = {}, {}")], "p63_inf", "exec"), _g63)
inv_ci = _g63["inv_ci"]
WIN = np.array([float((pd.Timestamp(U.INJ.JADWAL_V2[w]) - pd.DateOffset(months=12) - T0).days) for w in B11])

# ── sample frame, province, district, outcome ────────────────────────────────────────────────────────────────
_sy = pd.read_stata(K.CLEAN / "p04_ide3_krb_B11.dta", columns=["uid", "wave", "prov", "kabn", "y"])
_yw = _sy.pivot(index="uid", columns="wave", values="y").reindex(index=S["uid"], columns=B11)
assert _yw.notna().all().all()
Y = _yw.to_numpy(float)
_u1 = _sy.drop_duplicates("uid").set_index("uid").reindex(S["uid"])
PROV, KAB = _u1.prov.to_numpy(), _u1.kabn.to_numpy()
ID = pd.read_stata(K.CLEAN / "d10_panel_paparan_v3_vi.dta", columns=["uid", "unit_id"]).drop_duplicates("uid").set_index("uid").unit_id.reindex(S["uid"])


class Paparan:
    """Exposure terms for one (kernel, half-life, enumeration dates)."""

    def __init__(self, KK, h: float = HALF, en: np.ndarray = EN, lengkap: bool = False):
        self.K, self.h, self.en, self.lengkap = KK, h, en, lengkap
        self.dec = 2.0 ** (-(en[cB] - en[cP]) / 365.25 / h)
        ns = dict(np=np, NW5=NW5, cB=cB, EN=en, T_MULAI=T_MULAI)
        exec(compile(P66[P66.index("def w_new(t"):P66.index("def w_all(t")], "p66_w_new", "exec"), ns)
        self.w_new = ns["w_new"]
        ng = dict(np=np, cB=cB, cP=cP, DEC=self.dec)
        exec(compile(P74[P74.index("def gnl(KK"):P74.index("OLD = gnl(KO")], "p74_gnl", "exec"), ng)
        self.gnl = ng["gnl"]
        if lengkap:
            nf = dict(np=np, cB=cB, N=N, NW5=NW5, kern=kern, GST=GST)
            exec(compile(P74[P74.index("def frek(Wg"):P74.index("def ukur(t")], "p74_frek", "exec"), nf)
            self.frek = nf["frek"]

    def bobot(self, t: np.ndarray) -> tuple:
        Wg = w_gmpe(t, self.h, self.en)
        return Wg, self.w_new(t)

    def ukur(self, t: np.ndarray) -> dict:
        """Raw G, N, L (and, for the main configuration, K, F, S, F12, Fa, P), N x 5 each."""
        Wg, Wn = self.bobot(t)
        d = self.gnl(self.K, Wg, Wn)
        if self.lengkap:
            W12 = np.column_stack([((t >= WIN[j]) & (t < self.en[c]) & (t >= T_MULAI)).astype(float) for j, c in enumerate(cB)])
            A = np.asarray(self.K @ np.hstack([Wn, W12]))
            d["F"], d["F12"], d["S"] = A[:, :5], A[:, 5:], d["L"] / self.dec[None, :]
            d["Fa"] = d["F"] - d["F12"]
            d["K"] = self.frek(Wg)
            d["P"] = np.column_stack([d["N"][:, 1:], np.zeros(N)])   # placebo: N of the next wave; last column unused
        return d


PROD = {"NL": ("N", "L"), "FS": ("F", "S")}                        # products whose mean is needed for the centred interactions


def mu_loop(pap: Paparan, drawer, seed: int, n: int, log=None, tag: str = "") -> dict:
    rng, acc = np.random.default_rng(seed), {}
    for b in range(n):
        D = pap.ukur(drawer(rng))
        for p_, (a_, b_) in PROD.items():
            if a_ in D:
                D[p_] = D[a_] * D[b_]
        for k, v in D.items():
            acc[k] = acc.get(k, 0.0) + v
        if log is not None and (b + 1) % 500 == 0:
            log.info(f"  mu {tag}: {b + 1}/{n}")
    return {k: v / n for k, v in acc.items()}


def skala(D: dict) -> dict:
    """SD of every observed raw term (placebo: first four waves); products of SDs for the interactions."""
    sd = {k: (D[k][:, :-1] if k == "P" else D[k]).std(ddof=1) for k in D}
    sd["H"] = sd["N"] * sd["L"]
    if "F" in D:
        sd["HFS"] = sd["F"] * sd["S"]
    return sd


def suku(D: dict, mu: dict, sd: dict) -> dict:
    """Scaled terms of a catalogue; H and HFS are products of deviations from the fixed expectations."""
    T = {k: D[k] / sd[k] for k in D}
    T["H"] = (D["N"] - mu["N"]) * (D["L"] - mu["L"]) / sd["H"]
    if "F" in D:
        T["HFS"] = (D["F"] - mu["F"]) * (D["S"] - mu["S"]) / sd["HFS"]
    return T


def harap(mu: dict, sd: dict) -> dict:
    E = {k: mu[k] / sd[k] for k in mu if k not in PROD}
    E["H"] = (mu["NL"] - mu["N"] * mu["L"]) / sd["H"]
    if "FS" in mu:
        E["HFS"] = (mu["FS"] - mu["F"] * mu["S"]) / sd["HFS"]
    return E


class Sampel:
    """Units x waves (optionally an unbalanced set of unit-waves) with fixed effects, clusters and its own Est class."""

    def __init__(self, nama: str, rows: np.ndarray | None = None, cols: list | None = None, obs: np.ndarray | None = None, y: np.ndarray | None = None):
        self.nama = nama
        self.rows = np.ones(N, bool) if rows is None else rows
        self.cols = list(range(NW5)) if cols is None else cols
        Yf = Y if y is None else y
        self.n, self.w = int(self.rows.sum()), len(self.cols)
        pi = np.unique(PROV[self.rows], return_inverse=True)[1]
        ki = np.unique(KAB[self.rows], return_inverse=True)[1]
        if obs is None:
            self.obs = None
            nd = dict(np=np, prov_i=pi, prov_n=np.bincount(pi).astype(float))
            exec(compile(P63[P63.index("def demean(A"):P63.index("def cl_se(A")], "p63_demean", "exec"), nd)
            self._dm = nd["demean"]
            GI, self.nobs = np.repeat(ki, self.w), self.n * self.w
        else:
            self.obs = obs[np.ix_(self.rows, self.cols)]
            ui, wi = np.nonzero(self.obs)
            self._ui, self._gN, self._gP = ui, wi, pi[ui] * self.w + wi
            GI, self.nobs = ki[ui], len(ui)
            assert np.bincount(ui, minlength=self.n).min() >= 1
        self.ybar = float(Yf[np.ix_(self.rows, self.cols)].mean() if obs is None else Yf[np.ix_(self.rows, self.cols)][self.obs].mean())
        ne = dict(np=np, stats=stats, GI=GI, NG=int(GI.max()) + 1, N=self.n, ybar=self.ybar, inv_ci=inv_ci, GRID=GRID, NSTORE=0)
        exec(compile(P71[P71.index("def csum(v"):P71.index("# ── observed fits, S3")], "p71_est", "exec"), ne)
        self.Est, self.NG = ne["Est"], ne["NG"]
        self.yt = {fe: self.dm(Yf, fe) for fe in SPECS.values()}

    def dm(self, A: np.ndarray, fe: str) -> np.ndarray:
        A = A[np.ix_(self.rows, self.cols)]
        if self.obs is None:
            return self._dm(A, fe)
        v, g = A[self.obs].astype(float), (self._gN if fe == "N" else self._gP)
        for _ in range(500):                                       # alternating projections: unit effects, then wave or province x wave
            m1 = (np.bincount(self._ui, v) / np.bincount(self._ui))[self._ui]
            v = v - m1
            m2 = (np.bincount(g, v) / np.maximum(np.bincount(g), 1))[g]
            v = v - m2
            if max(np.abs(m1).max(), np.abs(m2).max()) < 1e-11:
                break
        return v

    def dms(self, T: dict, fe: str, keys) -> dict:
        return {k: self.dm(T[k], fe) for k in keys}


def bintang(p: float) -> str:
    return "" if not np.isfinite(p) else "***" if p < 0.01 else "**" if p < 0.05 else "*" if p < 0.10 else ""


def rapikan(rows: list, pakai: str = "A") -> list:
    """Outward rounding of the RI sets by one grid step and the stars column from the RI p-value."""
    for r in rows:
        for m_ in ("A", "B"):
            if f"lo_ri_{m_}" in r and np.isfinite(r[f"lo_ri_{m_}"]):
                r[f"lo_ri_{m_}"], r[f"hi_ri_{m_}"] = max(r[f"lo_ri_{m_}"] - STEP, GRID.min()), min(r[f"hi_ri_{m_}"] + STEP, GRID.max())
        r["p_ri"] = r[f"p_ri_{pakai}"]
        r["bintang"] = bintang(r["p_ri"])
    return rows


LAB = dict(G="beta_G", N="gamma_N", L="gamma_L", H="gamma_H (N x L terpusat)", K="beta_K", F="beta_F", S="beta_S", HFS="beta_H (F x S terpusat)",
           F12="beta_F12", Fa="beta_Fawal", P="plasebo (guncangan masa depan)")
UNI = dict(G="per SD(G)", N="per SD(N)", L="per SD(L)", H="per SD(N) x SD(L)", K="per SD(K)", F="per SD(F)", S="per SD(S)",
           HFS="per SD(F) x SD(S)", F12="per SD(F12)", Fa="per SD(Fawal)", P="per SD(plasebo)")


def a_sama(sd: dict) -> np.ndarray:
    """Reparametrisation of (N, L): coefficient 0 = gamma_N/SD(N) - gamma_L/SD(L), coefficient 1 = common beta per raw unit."""
    return np.array([[sd["N"], sd["N"]], [0.0, sd["L"]]])
