"""
q16_desain_kausal.py  (v2_fable; deviation D134, logged BEFORE this code; EXPLORATORY)
--------------------
Additional causal designs for index 3 (GMPE-ensemble PGA, reference rock, rupture distance <= 300 km), 2011-anchored
units in KRB high (18,819 x 5 waves), model M1, spec 1 (unit + wave FE) and spec 2 (unit + province x wave FE).
 (A) assignment processes that keep the temporal clustering of sequences (Borusyak-Hull 2023 Sec. 3.3/3.5):
     P0  within-zone permutation of sequence start dates (q06/q10; simulated mu of q06, RI stream 20261212 -> must
         reproduce q06)
     P4  circular shift of the whole history of each Slab2 zone by one uniform offset on [1990-01-01, 2024 enumeration)
         (keeps clustering within a zone); exact mu over a 2,000-point offset grid
     P5  one common circular offset for all zones (keeps clustering across zones); its mu equals the P4 mu
     P6  within-zone permutation only among sequences that start after the 2011 enumeration began (history before
         fixed; identification from post-2011 timing only); exact mu
     For each: recentred OLS (reduced form), recentred IV, OLS controlling for mu; RI p (coefficient statistic) with
     2,000 draws; IV confidence set by test inversion (BH Lemma 2 statistic).
 (B) recentred distributed lags (Schmidheiny-Siegloch 2023 with BH recentring): undecayed PGA sums of quakes in
     W0 (since the previous enumeration start), W1 (the window before), W2 (2000 to the start of W1), entered jointly,
     each recentred with its own exact mu (P0 and P4); per SD and per 1 g; RI test of W0 = W1 per g; version with the
     lead F (window after the census; waves 2011-2021).
 (C) data for the dCdH estimator (q16b_dcdh.do): D_it = 1{a pair in W0 with predicted rock PGA >= 0.115 g (~MMI VI)}.
Seeds: P0 20261212, P4 20261301, P5 20261302, P6 20261303.
Output: 5. output/tables/q16_{1_proses,2_lag,3_dcdh_deskripsi,cek}.csv; 4. cleandata/q16_dcdh.dta (restricted);
        2. log/q16_desain_kausal.log
"""
import os
import sys
import tempfile  # noqa: F401  (used by the executed q06 segment)
import time
from pathlib import Path

import geopandas as gpd  # noqa: F401  (used by the executed q06 segment)
import numpy as np
import pandas as pd
from scipy import sparse

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import p73_umum as U  # noqa: E402

K = U.K
V2 = HERE.parent
CLEAN, TAB = V2 / "4. cleandata", V2 / "5. output/tables"
SMOKE = os.environ.get("Q16_SMOKE", "0") == "1"
log = K.get_log("q16_desain_kausal" + ("_smoke" if SMOKE else ""))
NRI = 10 if SMOKE else 2000
NGRID = 50 if SMOKE else 2000
SEEDS = {"P0": 20261212, "P4": 20261301, "P5": 20261302, "P6": 20261303}
OUT = Path(os.environ["Q16_OUT"]) if SMOKE else TAB
B11 = [2011, 2014, 2018, 2021, 2024]
GRID = np.round(np.arange(-8.0, 6.0 + 1e-9, 0.005), 3)
CEK = []
T_START = time.time()


def cek(nama, nilai, lolos, ket=""):
    CEK.append(dict(cek=nama, nilai=str(nilai), lolos=bool(lolos), keterangan=ket))
    log.info(f"CHECK {nama}: {nilai} -> {'OK' if lolos else 'FAILED'} {ket}")
    pd.DataFrame(CEK).to_csv(OUT / "q16_cek.csv", index=False)
    assert lolos, nama


def note(butir, nilai, ket=""):
    log.info(f"NOTE {butir}: {nilai} {ket}")


# ═════ (0) units, outcome, p82 chain (q06 segment), rock-ensemble kernel ════════════════════════════════════════
Q6 = (HERE / "q06_indeks_bertahap_2011.py").read_text()
seg = Q6[Q6.index("# ═════ (1) units, population, outcome"):Q6.index('KP = g["KER"]["P"]')]
ns = dict(globals())
exec(compile(seg, "q06_segment", "exec"), ns)
g, ME, EM, N, POP, Y = ns["g"], ns["ME"], ns["EM"], ns["N"], ns["POP"], ns["Y"]
ulon, ulat = ns["ulon"], ns["ulat"]
NQ = len(EM)
cB = g["cB"]


def loop(cm_for, sites):
    sc, inv, nu = sites
    ri, cj, lv = [], [], []
    for j in range(NQ):
        r = g["RP"].loc[EM.id.iloc[j]]
        cm = cm_for(int(r.gset))
        ctxs = list(cm.genctxs([g["rupture"](r)], sc, -1))
        if not ctxs or len(ctxs[0]) == 0:
            continue
        lp = cm.get_mean_stds(ctxs)[0, :, 0, :].mean(0)
        pos = np.full(nu, -1)
        pos[ctxs[0].sids.astype(int)] = np.arange(len(ctxs[0].sids))
        pp = pos[inv]
        m_ = np.flatnonzero(pp >= 0)
        ri.append(m_.astype(np.int32)), cj.append(np.full(len(m_), j, np.int32)), lv.append(lp[pp[m_]].astype(np.float32))
    return np.concatenate(ri), np.concatenate(cj), np.concatenate(lv)


log.info("rock ensemble kernel (index 3)")
ri, cj, lv = loop(lambda reg: g["CM"][reg], g["uniq_sites"](ulon, ulat, np.full(N, 760.0)))
pga = np.exp(lv).astype(np.float32)
KER = sparse.csr_matrix((pga, (ri, cj)), shape=(N, NQ))
m6 = pga >= 0.115
KVI = sparse.csr_matrix((np.ones(int(m6.sum()), np.float32), (ri[m6], cj[m6])), shape=(N, NQ))   # pairs >= ~MMI VI
del ri, cj, lv, pga, m6
log.info(f"kernel pairs {KER.nnz:,}; pairs >= 0.115 g {KVI.nnz:,}")

# ── time machinery ────────────────────────────────────────────────────────────────────────────────────────────
tq, seq, zones, heads = ME["tq"], ME["seq"], ME["zones"], ME["heads"]
hpos = np.searchsorted(heads, seq)
offset = tq - tq[seq]
th = tq[heads]
hz = zones[heads]
qz = zones[seq]                                                        # zone of each quake = zone of its sequence head
EN = U.EN
EN11 = EN[U.WAVES.index(2011)]
T_END = EN[U.WAVES.index(2024)]
L_CIRC = T_END - 0.0                                                    # 1990-01-01 (t = 0) to the 2024 enumeration start
cek("C0 catalogue within the circular support", f"min {tq.min():.0f}, max {tq.max():.0f}, end {T_END:.0f}", (tq.min() >= 0) & (tq.max() < T_END))


def wf(t):
    return ME["w_gmpe"](t, 6.0)[:, cB]


def wwin(t, kind):
    """Undecayed window indicators (quake x 5 waves), quakes since 2000 only."""
    out = np.zeros((len(t), 5))
    for j, c in enumerate(cB):
        if kind == "W0":
            lo, hi = EN[c - 1], EN[c]
        elif kind == "W1":
            lo, hi = EN[c - 2], EN[c - 1]
        elif kind == "W2":
            lo, hi = U.T_MULAI, EN[c - 2]
        elif kind == "F":
            if c + 1 >= len(EN):
                continue
            lo, hi = EN[c], EN[c + 1]
        out[:, j] = (t >= max(lo, U.T_MULAI)) & (t < hi)
    return out


GRP0 = [np.flatnonzero(hz == z_) for z_ in np.unique(hz)]
GRP6 = [ix[th[ix] >= EN11] for ix in GRP0]
GRP6 = [ix for ix in GRP6 if len(ix) > 1]
ZON = np.unique(qz)
zidx = np.searchsorted(ZON, qz)


def draw_perm(groups):
    def d(rng):
        hs = th.copy()
        for ix in groups:
            hs[ix] = th[rng.permutation(ix)]
        return hs[hpos] + offset
    return d


def draw_p4(rng):
    u = rng.uniform(0, L_CIRC, len(ZON))
    return np.mod(tq + u[zidx], L_CIRC)


def draw_p5(rng):
    return np.mod(tq + rng.uniform(0, L_CIRC), L_CIRC)


DRAW = {"P0": ME["draw"], "P4": draw_p4, "P5": draw_p5, "P6": draw_perm(GRP6)}
r1, r2 = np.random.default_rng(3), np.random.default_rng(3)
cek("C1 P0 draw = q06 draw (same function)", "", np.array_equal(DRAW["P0"](r1), ME["draw"](r2)))


def ew_perm(groups, wfun):
    """Exact E[w(t*)] when head dates are permuted within groups (fixed heads keep their date)."""
    E = wfun(tq).copy()
    for ix in groups:
        dates = th[ix]
        qj = np.flatnonzero(np.isin(hpos, ix))
        for ch in np.array_split(qj, max(1, int(np.ceil(len(qj) * len(dates) / 2e6)))):
            T = (dates[:, None] + offset[ch][None, :]).ravel()
            E[ch] = wfun(T).reshape(len(dates), len(ch), -1).mean(0)
    return E


def ew_circ(wfun):
    """Exact (grid) E[w(t*)] under a uniform circular offset: identical for P4 and P5."""
    us = (np.arange(NGRID) + 0.5) / NGRID * L_CIRC
    acc = np.zeros_like(wfun(tq))
    for u in us:
        acc += wfun(np.mod(tq + u, L_CIRC))
    return acc / NGRID


Q6P = pd.read_parquet(CLEAN / "q06_indeks_2011.parquet")
piv = lambda c: Q6P.pivot(index="unit11_id", columns="wave", values=c).reindex(index=POP.unit11_id, columns=B11).to_numpy()  # noqa: E731
G = np.asarray(KER @ wf(tq), float)
e_ = float(np.abs(G - piv("G_PGA_R")).max())
cek("C2 observed G = q06 G (index 3)", f"{e_:.1e}", e_ < 1e-6)
SD = G.std(ddof=1)
MU = {"P0": piv("mu_G_PGA_R"), "P4": np.asarray(KER @ ew_circ(wf), float), "P6": np.asarray(KER @ ew_perm(GRP6, wf), float)}
MU["P5"] = MU["P4"]
MU["P0x"] = np.asarray(KER @ ew_perm(GRP0, wf), float)
cek("C3 exact P0 mu ~ simulated q06 mu", f"corr {np.corrcoef(MU['P0x'].ravel(), MU['P0'].ravel())[0, 1]:.5f}",
    np.corrcoef(MU["P0x"].ravel(), MU["P0"].ravel())[0, 1] > (0.99 if not SMOKE else 0.9))
e6 = float(np.abs(MU["P6"][:, 0] - G[:, 0]).max())
cek("C4 P6: 2011 stock fixed (mu = G in 2011)", f"{e6:.1e}", e6 < 1e-9)
for p in ("P4", "P6"):
    log.info(f"mu {p}: mean {MU[p].mean():.4f} (G {G.mean():.4f}); corr(G, mu) {np.corrcoef(G.ravel(), MU[p].ravel())[0, 1]:.3f}; "
             f"by wave G {np.round(G.mean(0), 3)} mu {np.round(MU[p].mean(0), 3)}")

# ── FE, outcome ──────────────────────────────────────────────────────────────────────────────────────────────
prov = POP.prov.astype(str).to_numpy()
pidx = np.unique(prov, return_inverse=True)[1]
GI = np.unique(POP.kab.astype(str).to_numpy(), return_inverse=True)[1]
NPV = np.bincount(pidx)


def pw(A):
    return np.vstack([np.bincount(pidx, A[:, j], minlength=len(NPV)) / NPV for j in range(A.shape[1])]).T[pidx]


def fe(A, sp):
    r = A - A.mean(1, keepdims=True)
    return r - r.mean(0, keepdims=True) if sp == 1 else r - pw(r)


SAMP = {"2011-2024": [0, 1, 2, 3, 4], "tanpa 2021": [0, 1, 2, 4]}
YT = {(sp, sn): fe(Y[:, c], sp).ravel() for sp in (1, 2) for sn, c in SAMP.items()}
XT = {(sp, sn): fe(G[:, c] / SD, sp).ravel() for sp in (1, 2) for sn, c in SAMP.items()}


def gidx(ncols):
    return np.repeat(GI, ncols)


def cl_se(X, e, gi):
    """Cluster-robust SE (district), CR1."""
    X = np.atleast_2d(X.T).T
    n, k = X.shape
    XtXi = np.linalg.inv(X.T @ X)
    S = np.zeros((k, k))
    sc = np.zeros((gi.max() + 1, k))
    np.add.at(sc, gi, X * e[:, None])
    S = sc.T @ sc
    G_ = gi.max() + 1
    V = XtXi @ S @ XtXi * G_ / (G_ - 1) * (n - 1) / (n - k)
    return np.sqrt(np.diag(V))


def ptwo(d, o, tol=1e-15):
    return float((np.abs(d) >= np.abs(o) - tol).mean())


def ci_inv(A0, B0, A, B):
    T0 = A0 - GRID * B0
    Ts = A[:, None] - GRID[None, :] * B[:, None]
    pv = (np.abs(Ts) >= np.abs(T0)[None, :] - 1e-12).mean(0)
    acc = np.flatnonzero(pv > 0.05)
    if len(acc) == 0:
        return pv, np.nan, np.nan, False, False
    return pv, GRID[acc[0]], GRID[acc[-1]], bool((np.diff(acc) == 1).all()), bool(acc[0] == 0 or acc[-1] == len(GRID) - 1)


def ctrl_coef(x, m, y):
    xr_ = x - m * (m @ x) / (m @ m)
    return (xr_ @ y) / (xr_ @ xr_)


# ── (B) window stocks and their expectations ─────────────────────────────────────────────────────────────────
WK = ["W0", "W1", "W2"]
WIN = {k: np.asarray(KER @ wwin(tq, k), float) for k in WK + ["F"]}
e_ = float(np.abs(WIN["W0"] + WIN["W1"] + WIN["W2"] - np.asarray(KER @ ((tq >= U.T_MULAI)[:, None] & (tq[:, None] < EN[cB][None, :])).astype(float), float)).max())
cek("C5 W0 + W1 + W2 = undecayed stock since 2000", f"{e_:.1e}", e_ < 1e-6)
MUW = {(k, p): np.asarray(KER @ (ew_perm(GRP0, lambda t, k=k: wwin(t, k)) if p == "P0" else ew_circ(lambda t, k=k: wwin(t, k))), float)
       for k in WK + ["F"] for p in ("P0", "P4")}
SDW = {k: WIN[k][:, :4].std(ddof=1) if k == "F" else WIN[k].std(ddof=1) for k in WK + ["F"]}
log.info("window SD (g): " + ", ".join(f"{k} {SDW[k]:.4f}" for k in SDW))
LAGSPEC = {"tanpa lead": (WK, [0, 1, 2, 3, 4]), "dengan lead": (WK + ["F"], [0, 1, 2, 3])}


def lag_design(Wd, p, sp, keys, cols):
    Z = np.column_stack([fe((Wd[k] - MUW[k, p])[:, cols] / SDW[k], sp).ravel() for k in keys])
    return Z


YL = {(sp, tuple(c)): fe(Y[:, c], sp).ravel() for sp in (1, 2) for _, (_, c) in LAGSPEC.items()}
ZL_OBS = {(p, sp, nm): lag_design(WIN, p, sp, keys, cols) for p in ("P0", "P4") for sp in (1, 2) for nm, (keys, cols) in LAGSPEC.items()}

# ═════ draws ═══════════════════════════════════════════════════════════════════════════════════════════════════
ZOBS = {(p, sp, sn): fe((G - MU[p])[:, c] / SD, sp).ravel() for p in ("P0", "P4", "P5", "P6") for sp in (1, 2) for sn, c in SAMP.items()}
MUC = {(p, sp, sn): fe(MU[p][:, c] / SD, sp).ravel() for p in ("P0", "P4", "P5", "P6") for sp in (1, 2) for sn, c in SAMP.items()}
ST = {}
for p in ("P0", "P4", "P5", "P6"):
    rng = np.random.default_rng(SEEDS[p])
    for b in range(NRI):
        t = DRAW[p](rng)
        Gs = np.asarray(KER @ wf(t), float)
        for sp in (1, 2):
            for sn, c in SAMP.items():
                zr = fe((Gs - MU[p])[:, c] / SD, sp).ravel()
                xs = fe(Gs[:, c] / SD, sp).ravel()
                ST.setdefault((p, sp, sn), []).append((zr @ YT[sp, sn], zr @ XT[sp, sn], zr @ zr, ctrl_coef(xs, MUC[p, sp, sn], YT[sp, sn])))
        if p in ("P0", "P4"):
            Wd = {k: np.asarray(KER @ wwin(t, k), float) for k in WK + ["F"]}
            for sp in (1, 2):
                for nm, (keys, cols) in LAGSPEC.items():
                    Z = lag_design(Wd, p, sp, keys, cols)
                    ST.setdefault((p, sp, "lag", nm), []).append(np.linalg.lstsq(Z, YL[sp, tuple(cols)], rcond=None)[0])
        if (b + 1) % 250 == 0:
            log.info(f"  draws {p}: {b + 1}/{NRI}, {time.time() - T_START:.0f} s")
ST = {kk: np.array(v) for kk, v in ST.items()}

# ═════ (A) results by process ══════════════════════════════════════════════════════════════════════════════════
Q6M = pd.read_csv(TAB / "q06_1_model.csv")
Q6L = pd.read_csv(TAB / "q06_3_lowo.csv")
DESK = {"P0": "permutasi tanggal awal rangkaian di dalam zona (dasar q06)", "P4": "geser melingkar sejarah tiap zona (pengelompokan di dalam zona dipertahankan)",
        "P5": "satu geser melingkar bersama untuk semua zona", "P6": "permutasi di dalam zona hanya rangkaian sesudah awal pencacahan 2011"}
RA = []
for p in ("P0", "P4", "P5", "P6"):
    for sp in (1, 2):
        for sn, c in SAMP.items():
            z, y, x = ZOBS[p, sp, sn], YT[sp, sn], XT[sp, sn]
            A = ST[p, sp, sn]
            b_rf, b_iv = (z @ y) / (z @ z), (z @ y) / (z @ x)
            se_rf = cl_se(z, y - b_rf * z, gidx(len(c)))[0]
            p_rf = ptwo(A[:, 0] / A[:, 2], b_rf)
            pv, lo, hi, conn, edge = ci_inv(z @ y, z @ x, A[:, 0], A[:, 1])
            b_c = ctrl_coef(fe(G[:, c] / SD, sp).ravel(), MUC[p, sp, sn], y)
            p_c = ptwo(A[:, 3], b_c) if p != "P0" else ptwo(A[:, 3] - 0, b_c)
            if p == "P0":
                q = Q6L if sn == "tanpa 2021" else Q6M
                r6 = q[(q.sampel == sn) & (q.spek == sp) & (q.kode == "PGA_R") & (q.model == "M1") & (q.bentuk == "recentered")].iloc[0]
                cek(f"C6 P0 RF b, RI p = q06 (spek {sp}, {sn})", f"b {b_rf:.6f} vs {r6.b:.6f}; p {p_rf:.4f} vs {r6.p_ri:.4f}",
                    abs(b_rf - r6.b) < 1e-9 and (SMOKE or abs(p_rf - r6.p_ri) < 1e-12))
            RA.append(dict(proses=p, deskripsi=DESK[p], spek=sp, sampel=sn, b_rf=b_rf, se_rf_kab=se_rf, p_ri_rf=p_rf,
                           ri_q95=float(np.quantile(np.abs(A[:, 0] / A[:, 2]), 0.95)), b_iv=b_iv, pi=(z @ x) / (z @ z),
                           p_ri_iv_b0=float(pv[np.argmin(np.abs(GRID))]), ci_iv_bawah=lo, ci_iv_atas=hi, ci_tersambung=conn, ci_batas_grid=edge,
                           b_kontrol_mu=b_c, p_ri_kontrol_mu=p_c, kor_mu_G=float(np.corrcoef(G[:, c].ravel(), MU[p][:, c].ravel())[0, 1]),
                           rata_y=Y[:, c].mean(), n_satuan=N, n_kab=GI.max() + 1, n_tarikan=NRI))
DA = pd.DataFrame(RA)
DA.to_csv(OUT / "q16_1_proses.csv", index=False)
log.info("(A) processes:\n" + DA.drop(columns=["deskripsi"]).round(3).to_string(index=False))

# ═════ (B) distributed lags ══════════════════════════════════════════════════════════════════════════════════
RB = []
for p in ("P0", "P4"):
    for sp in (1, 2):
        for nm, (keys, cols) in LAGSPEC.items():
            Z, y = ZL_OBS[p, sp, nm], YL[sp, tuple(cols)]
            bo = np.linalg.lstsq(Z, y, rcond=None)[0]
            se = cl_se(Z, y - Z @ bo, gidx(len(cols)))
            D = ST[p, sp, "lag", nm]
            for j, k in enumerate(keys):
                RB.append(dict(proses=p, spek=sp, model=nm, jendela=k, b_per_sd=bo[j], se_kab=se[j], p_ri=ptwo(D[:, j], bo[j]),
                               sd_g=SDW[k], b_per_g=bo[j] / SDW[k], rata_y=Y[:, cols].mean(), n_gelombang=len(cols)))
            d01 = bo[0] / SDW["W0"] - bo[1] / SDW["W1"]
            dd = D[:, 0] / SDW["W0"] - D[:, 1] / SDW["W1"]
            RB.append(dict(proses=p, spek=sp, model=nm, jendela="W0 - W1 per g", b_per_g=d01, p_ri=ptwo(dd, d01), rata_y=Y[:, cols].mean(), n_gelombang=len(cols)))
            s_ = sum(bo[j] / SDW[k] for j, k in enumerate(WK))
            ds = sum(D[:, j] / SDW[k] for j, k in enumerate(WK))
            RB.append(dict(proses=p, spek=sp, model=nm, jendela="jumlah W0+W1+W2 per g", b_per_g=s_, p_ri=ptwo(ds, s_), rata_y=Y[:, cols].mean(), n_gelombang=len(cols)))
DB = pd.DataFrame(RB)
DB.to_csv(OUT / "q16_2_lag.csv", index=False)
log.info("(B) distributed lags:\n" + DB.round(4).to_string(index=False))

# ═════ (C) dCdH data ═════════════════════════════════════════════════════════════════════════════════════════
D = (np.asarray(KVI @ wwin(tq, "W0"), float) > 0).astype(int)
W0g = WIN["W0"]
rows = []
for j, w in enumerate(B11):
    rows.append(pd.DataFrame(dict(unit=np.arange(N) + 1, wave=w, t=j + 1, y=Y[:, j], D=D[:, j], w0_pga=W0g[:, j],
                                  kab=GI + 1, prov=pidx + 1)))
PDC = pd.concat(rows, ignore_index=True)
PDC.to_stata(CLEAN / ("q16_dcdh" + ("_smoke" if SMOKE else "") + ".dta"), write_index=False)
sw = pd.DataFrame(dict(wave=B11, pangsa_D=D.mean(0), n_D=D.sum(0), pangsa_berpindah_dari_sebelumnya=[np.nan] + list((D[:, 1:] != D[:, :-1]).mean(0))))
sw.to_csv(OUT / "q16_3_dcdh_deskripsi.csv", index=False)
log.info("(C) dCdH treatment D (pairs >= 0.115 g in W0):\n" + sw.round(4).to_string(index=False))
log.info(f"# done (D134) in {time.time() - T_START:.0f} s")
