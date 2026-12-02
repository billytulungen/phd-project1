"""
q23_kontrol_mu_pulau.py  (v2_fable; deviations D143 and D144 (ShakeMap indices), logged BEFORE this code; EXPLORATORY)
-----------------------
Index chosen by Q23_IDX: PGA_R = index 3 (GMPE-ensemble PGA, reference rock, rupture distance <= 300 km; default, D143),
PGA_SM = index 9 (ShakeMap PGA) or MMI_SM = index 10 (max(0, ShakeMap MMI - 5)); ShakeMap kernels from the q06 block (D144).
Waves 2011-2024, model M1, one population per run
(Q23_POP = KRB | SEMUA | PU025 | PU040; definitions of q06 / q17 / q15).

Fixed effects (Borusyak and Hull 2023: FE are not required for identification once mu is adjusted for, fn. 19):
  F1  unit + wave              F3  unit + island x wave              F2  unit + province x wave
  island = first digit of the 2011 BPS province code (1 and 2 Sumatra, 3 Java, 5 Bali-Nusa Tenggara, 6 Kalimantan,
  7 Sulawesi, 8 Maluku, 9 Papua).
Estimators (per FE):
  E0  plain TWFE                       E1  recentred reduced form (simulated P0 mu of the population's parquet, = q06)
  E2  recentred IV                     E3  OLS controlling for exact mu P0
  E4  OLS controlling jointly for exact mu P0, P1, P2, P3 (q10 definitions)
  E5  OLS controlling jointly for exact mu P0-P3 and mu P4/P5 (circular shift; mu P4 = mu P5, q16 definition)
  E1b recentred reduced form on mu P4/P5 (= q16 P5 row)
Inference: district-clustered SE (CR1); randomization inference with 2,000 draws under P0 (seed 20261212 = q06 stream) for
E1-E5 and under P5 (seed 20261302 = q16 stream) for E1b, E3-E5. E1/E2 (and E1b under P5) also: BH (2023, Sec. 3.5)
statistic T(b) = sum z~ (y - b x) inverted over b in [-8, 6] step 0.005 (p at b = 0 and 95% set).
Diagnostics per FE under P0: r = mu test (BH Sec. 3.5) and joint balance of 2011 covariates on the recentred post-2011
stock, waves 2014-2024 (q10 definitions; covariates demeaned by the FE groups without unit effects).
Usage : Q23_POP=KRB /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/q23_kontrol_mu_pulau.py"
        Q23_SMOKE=1 Q23_OUT=<folder> for a 20-draw smoke run.
Output: 5. output/tables/q23_<POP>[_<IDX>]/q23_{1_hasil,2_diagnostik,cek}.csv; 2. log/q23_kontrol_mu_pulau_<POP>[_<IDX>].log
        (suffix only for the ShakeMap indices; Q23_IDX=PGA_SM / MMI_SM)
"""
import os
import sys
import tempfile  # noqa: F401  (used by the executed q06 segment)
import time
from pathlib import Path

import geopandas as gpd  # noqa: F401  (used by the executed q06 segment)
import numpy as np
import pandas as pd
from scipy import sparse, stats

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import p73_umum as U  # noqa: E402

K = U.K
V2 = HERE.parent
CLEAN, TAB = V2 / "4. cleandata", V2 / "5. output/tables"
POPN = os.environ.get("Q23_POP", "KRB")
assert POPN in ("KRB", "SEMUA", "PU025", "PU040"), POPN
SMOKE = os.environ.get("Q23_SMOKE", "0") == "1"
IDX = os.environ.get("Q23_IDX", "PGA_R")
assert IDX in ("PGA_R", "PGA_SM", "MMI_SM"), IDX
SUF = "" if IDX == "PGA_R" else f"_{IDX}"
ILAB = {"PGA_R": "index 3", "PGA_SM": "index 9", "MMI_SM": "index 10"}[IDX]
log = K.get_log(f"q23_kontrol_mu_pulau_{POPN}{SUF}" + ("_smoke" if SMOKE else ""))
NRI = 20 if SMOKE else 2000
NGRID = 50 if SMOKE else 2000
SEEDS = {"P0": 20261212, "P5": 20261302}
OUT = Path(os.environ["Q23_OUT"]) / f"{POPN}{SUF}" if SMOKE else TAB / f"q23_{POPN}{SUF}"
OUT.mkdir(parents=True, exist_ok=True)
B11 = [2011, 2014, 2018, 2021, 2024]
GRID = np.round(np.arange(-8.0, 6.0 + 1e-9, 0.005), 3)
SPECS = {1: "desa + gelombang", 3: "desa + pulau x gelombang", 2: "desa + provinsi x gelombang"}
PULAU = {"1": "Sumatra", "2": "Sumatra", "3": "Jawa", "5": "Bali-Nusa Tenggara", "6": "Kalimantan", "7": "Sulawesi",
         "8": "Maluku", "9": "Papua"}
REF = {"KRB": (TAB, "q06_indeks_2011.parquet"), "SEMUA": (TAB / "q17_semua", "q17_indeks_semua.parquet"),
       "PU025": (TAB / "q15_pu2010_ge025", "q15_indeks_pu2010_ge025.parquet"),
       "PU040": (TAB / "q15_pu2010_ge040", "q15_indeks_pu2010_ge040.parquet")}
CEK = []
T_START = time.time()
log.info(f"# q23 started, population {POPN}, kernel {IDX} ({ILAB}), draws {NRI}, smoke {SMOKE}")


def cek(nama, nilai, lolos, ket=""):
    CEK.append(dict(cek=nama, nilai=str(nilai), lolos=bool(lolos), keterangan=ket))
    log.info(f"CHECK {nama}: {nilai} -> {'OK' if lolos else 'FAILED'} {ket}")
    pd.DataFrame(CEK).to_csv(OUT / "q23_cek.csv", index=False)
    assert lolos, nama


def note(butir, nilai, ket=""):
    log.info(f"NOTE {butir}: {nilai} {ket}")


# ═════ (0) units, population, outcome, p82 chain (q06 segment with the q15/q17 population swap) ══════════════════
POPKEY = 'POP = SAT[(SAT.balanced == 1) & (SAT.krb_tinggi == 1)]'
POPSWAP = {
    "SEMUA": ('log.info("D135 population: ALL balanced 2011 units with a location, no hazard restriction")\n'
              '_loc = set(MAP.code2011) | set(AT.loc[AT.lon.notna() & AT.lat.notna(), "code2011"])\n'
              '_hasloc = set(mem.loc[mem.code2011.isin(_loc), "unit11_id"])\n'
              '_nol = SAT[(SAT.balanced == 1) & ~SAT.unit11_id.isin(_hasloc)]\n'
              'note("D135a tanpa lokasi", f"{len(_nol):,} satuan seimbang dibuang (tanpa poligon dan titik q03)", '
              '"per provinsi: " + "; ".join(f"{k}: {v}" for k, v in _nol.prov.astype(str).value_counts().items()))\n'
              'POP = SAT[(SAT.balanced == 1) & SAT.unit11_id.isin(_hasloc)]'),
}
for amb in ("025", "040"):
    POPSWAP[f"PU{amb}"] = (f'SAT = SAT.merge(pd.read_parquet(CLEAN / "q12_hazard_pu2010_satuan.parquet")[["unit11_id", "hz_ge{amb}"]], '
                           f'on="unit11_id", how="left", validate="1:1")\n'
                           f'log.info("D131 population: balanced units with PU 2010 PGA >= 0.{amb[1:]} g (majority of classified villages)")\n'
                           f'POP = SAT[(SAT.balanced == 1) & (SAT["hz_ge{amb}"] == 1)]')
Q6 = (HERE / "q06_indeks_bertahap_2011.py").read_text()
seg = Q6[Q6.index("# ═════ (1) units, population, outcome"):Q6.index('KP = g["KER"]["P"]')]
assert seg.count(POPKEY) == 1
if POPN in POPSWAP:
    seg = seg.replace(POPKEY, POPSWAP[POPN])
ns = dict(globals())
exec(compile(seg, f"q06_segment_{POPN}", "exec"), ns)
g, ME, EM, N, POP, Y, mem, AT = ns["g"], ns["ME"], ns["EM"], ns["N"], ns["POP"], ns["Y"], ns["mem"], ns["AT"]
ulon, ulat = ns["ulon"], ns["ulat"]
NQ = len(EM)
cB = g["cB"]
log.info(f"population {POPN}: {N:,} units; mean y {Y.mean():.4f}")


def loop(cm_for, sites):
    """Unit x quake kernel of the rock GMPE ensemble (q16)."""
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
        if (j + 1) % 5000 == 0:
            log.info(f"  kernel {j + 1:,}/{NQ:,} quakes, {time.time() - T_START:.0f} s")
    return np.concatenate(ri), np.concatenate(cj), np.concatenate(lv)


if IDX == "PGA_R":
    log.info("rock ensemble kernel (index 3)")
    ri, cj, lv = loop(lambda reg: g["CM"][reg], g["uniq_sites"](ulon, ulat, np.full(N, 760.0)))
    KER = sparse.csr_matrix((np.exp(lv).astype(np.float32), (ri, cj)), shape=(N, NQ))
    del ri, cj, lv
else:
    log.info(f"ShakeMap kernel ({ILAB}, q06 block, D144)")
    smseg = Q6[Q6.index("# ShakeMap-based kernels"):Q6.index("K_MMI_SM.eliminate_zeros(), K_PGA_SM.eliminate_zeros()")]
    ns.update(NQ=NQ, qlat=EM.latitude.to_numpy(), qlon=EM.longitude.to_numpy())
    exec(compile(smseg, f"q06_shakemap_{POPN}", "exec"), ns)
    KER = ns[f"K_{IDX}"].tocsr()
    KER.eliminate_zeros()
log.info(f"kernel pairs {KER.nnz:,}, {time.time() - T_START:.0f} s")

# ── time machinery, processes (q10, q16) ──────────────────────────────────────────────────────────────────────
tq, seq, zones, heads = ME["tq"], ME["seq"], ME["zones"], ME["heads"]
hpos = np.searchsorted(heads, seq)
offset = tq - tq[seq]
th = tq[heads]
hz = zones[heads]
hreg = EM.regime.to_numpy()[heads]
qz = zones[seq]
EN = U.EN
EN11 = EN[U.WAVES.index(2011)]
T_END = EN[U.WAVES.index(2024)]
L_CIRC = T_END - 0.0
ZON = np.unique(qz)


def wf(t):
    return ME["w_gmpe"](t, 6.0)[:, cB]


def wpost(t):
    return wf(t) * (t > EN11)[:, None]


GRP = {"P0": [np.flatnonzero(hz == z_) for z_ in np.unique(hz)]}
GRP["P1"] = [ix[th[ix] >= U.T_MULAI] for ix in GRP["P0"]]
GRP["P2"] = [ix for ix in (np.flatnonzero((hz == z_) & (hreg == r_)) for z_ in np.unique(hz) for r_ in np.unique(hreg)) if len(ix)]
GRP["P3"] = [np.arange(len(heads))]


def draw_p5(rng):
    return np.mod(tq + rng.uniform(0, L_CIRC), L_CIRC)


DRAW = {"P0": ME["draw"], "P5": draw_p5}


def ew_exact(groups, wfun):
    """Exact E[W(t*)] per quake when head dates are permuted within groups (q10)."""
    E = wfun(tq).copy()
    for ix in groups:
        dates = th[ix]
        qj = np.flatnonzero(np.isin(hpos, ix))
        for ch in np.array_split(qj, max(1, int(np.ceil(len(qj) * len(dates) / 2e6)))):
            T = (dates[:, None] + offset[ch][None, :]).ravel()
            E[ch] = wfun(T).reshape(len(dates), len(ch), -1).mean(0)
    return E


def ew_circ(wfun):
    """Exact (grid) E[W(t*)] under a uniform circular offset (q16; identical for P4 and P5)."""
    us = (np.arange(NGRID) + 0.5) / NGRID * L_CIRC
    acc = np.zeros_like(wfun(tq))
    for u in us:
        acc += wfun(np.mod(tq + u, L_CIRC))
    return acc / NGRID


RD, RF = REF[POPN]
QP = pd.read_parquet(CLEAN / RF, columns=["unit11_id", "wave", f"G_{IDX}", f"mu_G_{IDX}"])
piv = lambda c: QP.pivot(index="unit11_id", columns="wave", values=c).reindex(index=POP.unit11_id, columns=B11).to_numpy()  # noqa: E731
G = np.asarray(KER @ wf(tq), float)
e_ = float(np.abs(G - piv(f"G_{IDX}")).max())
cek(f"C2 observed G = population parquet G ({ILAB})", f"{e_:.1e}", e_ < 1e-6)
SD = G.std(ddof=1)
MUS = piv(f"mu_G_{IDX}")
MUX = {p: np.asarray(KER @ ew_exact(gr, wf), float) for p, gr in GRP.items()}
MUX["P45"] = np.asarray(KER @ ew_circ(wf), float)
log.info(f"exact mu done, {time.time() - T_START:.0f} s")
c_ = np.corrcoef(MUX["P0"].ravel(), MUS.ravel())[0, 1]
cek("C3 exact P0 mu ~ simulated mu of the parquet", f"corr {c_:.5f}", c_ > (0.99 if not SMOKE else 0.9))
for p in MUX:
    log.info(f"mu {p}: mean by wave {np.round(MUX[p].mean(0), 4)}; corr with P0 {np.corrcoef(MUX[p].ravel(), MUX['P0'].ravel())[0, 1]:.4f}")
GP = np.asarray(KER @ wpost(tq), float)
MUP = np.asarray(KER @ ew_exact(GRP["P0"], wpost), float)
SDP = GP[:, 1:].std(ddof=1)

# ── FE ─────────────────────────────────────────────────────────────────────────────────────────────────────────
prov = POP.prov.astype(str).to_numpy()
pidx = np.unique(prov, return_inverse=True)[1]
isl = np.array([PULAU[s_[0]] for s_ in prov])
iidx = np.unique(isl, return_inverse=True)[1]
GI = np.unique(POP.kab.astype(str).to_numpy(), return_inverse=True)[1]
GIDX = {2: pidx, 3: iidx}
note("pulau", "; ".join(f"{k}: {v}" for k, v in pd.Series(isl).value_counts().items()),
     f"{len(np.unique(iidx))} pulau; satuan tunggal per pulau: {int((np.bincount(iidx) == 1).sum())}")
note("provinsi", f"{len(np.unique(pidx))} provinsi; kabupaten {GI.max() + 1}")


def gw(A, gi):
    n_ = np.bincount(gi)
    return np.vstack([np.bincount(gi, A[:, j], minlength=len(n_)) / n_ for j in range(A.shape[1])]).T[gi]


def fe(A, sp):
    r = A - A.mean(1, keepdims=True)
    return r - r.mean(0, keepdims=True) if sp == 1 else r - gw(r, GIDX[sp])


def dm(A, sp):
    """Demeaning by the FE groups without unit effects (balance test, q10 pwd)."""
    return (A - A.mean(0, keepdims=True) if sp == 1 else A - gw(A, GIDX[sp])).ravel()


def cl_se(X, e, gi):
    """District-clustered SE (CR1), q16."""
    X = np.atleast_2d(X.T).T
    n, k = X.shape
    XtXi = np.linalg.inv(X.T @ X)
    sc = np.zeros((gi.max() + 1, k))
    np.add.at(sc, gi, X * e[:, None])
    G_ = gi.max() + 1
    V = XtXi @ (sc.T @ sc) @ XtXi * G_ / (G_ - 1) * (n - 1) / (n - k)
    return np.sqrt(np.diag(V))


def ptwo(d, o, tol=1e-15):
    return float((np.abs(d) >= np.abs(o) - tol).mean())


def ci_inv(A0, B0, A, B):
    """BH Sec. 3.5 statistic T(b) = sum z~ (y - b x); A = z*.y and B = z*.x over draws (q16)."""
    T0 = A0 - GRID * B0
    Ts = A[:, None] - GRID[None, :] * B[:, None]
    pv = (np.abs(Ts) >= np.abs(T0)[None, :] - 1e-12).mean(0)
    acc = np.flatnonzero(pv > 0.05)
    p0 = float(pv[np.argmin(np.abs(GRID))])
    if len(acc) == 0:
        return p0, np.nan, np.nan, False, False
    return p0, GRID[acc[0]], GRID[acc[-1]], bool((np.diff(acc) == 1).all()), bool(acc[0] == 0 or acc[-1] == len(GRID) - 1)


def ctrl(x, Mc, y):
    """Coefficient on x after partialling out the columns of Mc (all FE-residualised); also returns x residual."""
    xr_ = x - Mc @ np.linalg.lstsq(Mc, x, rcond=None)[0]
    return (xr_ @ y) / (xr_ @ xr_), xr_


def bt(pv):
    return "" if not np.isfinite(pv) else "***" if pv < 0.01 else "**" if pv < 0.05 else "*" if pv < 0.10 else ""


# covariates (q10)
PD = pd.read_parquet(V2.parent / "4. cleandata/podes_desa_gelombang.parquet", columns=["code", "wave", "pop_m", "pop_f"])
p11 = PD[PD.wave == 2011].assign(pop=lambda d: d.pop_m + d.pop_f)
mm = (mem[mem.unit11_id.isin(POP.unit11_id)].merge(p11[["code", "pop"]], left_on="code2011", right_on="code", how="left")
      .merge(AT[["code2011", "area_km2"]], on="code2011", how="left"))
ag = mm.groupby("unit11_id").agg(pop=("pop", lambda s: s.sum(min_count=len(s))), area=("area_km2", lambda s: s.sum(min_count=len(s)))).reindex(POP.unit11_id)
lpop = np.log(ag["pop"].where(ag["pop"] > 0)).to_numpy()
lden = np.log((ag["pop"] / ag["area"]).where((ag["pop"] > 0) & (ag["area"] > 0))).to_numpy()
COV = {"log penduduk 2011": lpop, "log kepadatan 2011": lden, "konflik 2011": (Y[:, 0] > 0).astype(float), "lintang": ulat, "bujur": ulon}
RCV = []
for nm_, v in COV.items():
    miss = np.isnan(v)
    vv = np.where(miss, np.nanmean(v), v)
    RCV.append((vv - vv.mean()) / vv.std())
    if miss.any():
        RCV.append(miss.astype(float))
        note("kovariat kosong", f"{nm_}: {int(miss.sum())} satuan", "diisi rata-rata + dummy kosong")
RR = {sp: np.column_stack([dm(np.column_stack([c] * 4), sp) for c in RCV]) for sp in SPECS}
RRinv = {sp: np.linalg.pinv(RR[sp].T @ RR[sp]) for sp in SPECS}


def bal(z, sp):
    c_ = RRinv[sp] @ RR[sp].T @ z
    return float(z @ RR[sp] @ c_)


# ── observed objects ───────────────────────────────────────────────────────────────────────────────────────────
YT = {sp: fe(Y, sp).ravel() for sp in SPECS}
XT = {sp: fe(G / SD, sp).ravel() for sp in SPECS}
ZT = {sp: fe((G - MUS) / SD, sp).ravel() for sp in SPECS}
ZT5 = {sp: fe((G - MUX["P45"]) / SD, sp).ravel() for sp in SPECS}
MC = {(sp, p): fe(MUX[p] / SD, sp).ravel() for sp in SPECS for p in MUX}
MSET = {"E3": ["P0"], "E4": ["P0", "P1", "P2", "P3"], "E5": ["P0", "P1", "P2", "P3", "P45"]}
MM = {(sp, e): np.column_stack([MC[sp, p] for p in MSET[e]]) for sp in SPECS for e in MSET}
MR = {sp: fe(MUS / SD, sp).ravel() for sp in SPECS}
ZP = {sp: dm(((GP - MUP) / SDP)[:, 1:], sp) for sp in SPECS}
GIr = np.repeat(GI, 5)

# ═════ draws ═══════════════════════════════════════════════════════════════════════════════════════════════════
ST = {}
for p in ("P0", "P5"):
    rng = np.random.default_rng(SEEDS[p])
    for b in range(NRI):
        t = DRAW[p](rng)
        W = wf(t)
        Gs = np.asarray(KER @ W, float)
        if p == "P0":
            Gps = np.asarray(KER @ (W * (t > EN11)[:, None]), float)
        for sp in SPECS:
            xs = fe(Gs / SD, sp).ravel()
            for e in MSET:
                ST.setdefault((p, sp, e), []).append(ctrl(xs, MM[sp, e], YT[sp])[0])
            if p == "P0":
                zr = fe((Gs - MUS) / SD, sp).ravel()
                ST.setdefault((p, sp, "E1"), []).append((zr @ YT[sp], zr @ XT[sp], zr @ zr))
                ST.setdefault((p, sp, "rmu"), []).append(zr @ MR[sp])
                ST.setdefault((p, sp, "bal"), []).append(bal(dm(((Gps - MUP) / SDP)[:, 1:], sp), sp))
            else:
                zr = fe((Gs - MUX["P45"]) / SD, sp).ravel()
                ST.setdefault((p, sp, "E1b"), []).append((zr @ YT[sp], zr @ XT[sp], zr @ zr))
        if (b + 1) % 250 == 0 or (SMOKE and b + 1 == NRI):
            log.info(f"  draws {p}: {b + 1}/{NRI}, {time.time() - T_START:.0f} s")
ST = {kk: np.array(v) for kk, v in ST.items()}

# ═════ results ═════════════════════════════════════════════════════════════════════════════════════════════════
NAMA_E = {"E0": "TWFE biasa", "E1": "terekentering (mu P0)", "E2": "IV terekentering (mu P0)", "E3": "kontrol mu P0",
          "E4": "kontrol mu P0-P3", "E5": "kontrol mu P0-P3 + P4/P5", "E1b": "terekentering (mu P4/P5)"}
R = []
base = dict(populasi=POPN, n_satuan=N, n_kab=int(GI.max() + 1), rata_y=float(Y.mean()), sd_g=float(SD), n_tarikan=NRI)
NG = GI.max() + 1
for sp in SPECS:
    y, x, z, z5 = YT[sp], XT[sp], ZT[sp], ZT5[sp]
    row = lambda e, **kw: R.append(dict(base, efek_tetap=SPECS[sp], spek=sp, estimator=e, nama=NAMA_E[e], **kw))  # noqa: E731
    b0 = (x @ y) / (x @ x)
    se0 = cl_se(x, y - b0 * x, GIr)[0]
    row("E0", b=b0, se_kab=se0, p_t_kab=float(2 * stats.t.sf(abs(b0 / se0), NG - 1)))
    A = ST["P0", sp, "E1"]
    b1 = (z @ y) / (z @ z)
    p0T, lo, hi, conn, edge = ci_inv(z @ y, z @ x, A[:, 0], A[:, 1])
    se1 = cl_se(z, y - b1 * z, GIr)[0]
    row("E1", b=b1, se_kab=se1, p_t_kab=float(2 * stats.t.sf(abs(b1 / se1), NG - 1)), p_ri_P0=ptwo(A[:, 0] / A[:, 2], b1),
        p_T_P0=p0T, ci_T_bawah_P0=lo, ci_T_atas_P0=hi, ci_T_tersambung=conn, ci_T_tepi_grid=edge)
    pi = (z @ x) / (z @ z)
    biv = (z @ y) / (z @ x)
    se_pi = np.sqrt((np.bincount(GIr, z * (x - pi * z)) ** 2).sum() / (z @ z) ** 2 * NG / (NG - 1))
    se_iv = np.sqrt((np.bincount(GIr, z * (y - biv * x)) ** 2).sum() / (z @ x) ** 2 * NG / (NG - 1))
    row("E2", b=biv, se_kab=se_iv, pi=pi, F_kab=(pi / se_pi) ** 2, p_ri_P0=ptwo(A[:, 0] / A[:, 2], b1), p_T_P0=p0T,
        ci_T_bawah_P0=lo, ci_T_atas_P0=hi, ci_T_tersambung=conn, ci_T_tepi_grid=edge)
    for e in MSET:
        be, xr_ = ctrl(x, MM[sp, e], y)
        se_e = cl_se(xr_, y - be * xr_, GIr)[0]
        row(e, b=be, se_kab=se_e, p_t_kab=float(2 * stats.t.sf(abs(be / se_e), NG - 1)), p_ri_P0=ptwo(ST["P0", sp, e], be),
            p_ri_P5=ptwo(ST["P5", sp, e], be))
    A5 = ST["P5", sp, "E1b"]
    b5 = (z5 @ y) / (z5 @ z5)
    p5T, lo5, hi5, c5, e5 = ci_inv(z5 @ y, z5 @ x, A5[:, 0], A5[:, 1])
    se5 = cl_se(z5, y - b5 * z5, GIr)[0]
    row("E1b", b=b5, se_kab=se5, p_t_kab=float(2 * stats.t.sf(abs(b5 / se5), NG - 1)), p_ri_P5=ptwo(A5[:, 0] / A5[:, 2], b5),
        p_T_P5=p5T, ci_T_bawah_P5=lo5, ci_T_atas_P5=hi5, ci_T_tersambung=c5, ci_T_tepi_grid=e5)
D1 = pd.DataFrame(R)
D1["pct_rata"] = 100 * D1.b / D1.rata_y
D1["p_bintang"] = np.where(D1.estimator == "E0", D1.p_t_kab, np.where(D1.estimator == "E1b", D1.p_ri_P5, D1.p_ri_P0))
D1["bintang"] = D1.p_bintang.map(bt)
D1.to_csv(OUT / "q23_1_hasil.csv", index=False)

R2 = []
for sp in SPECS:
    o = float(ZT[sp] @ MR[sp])
    dd = ST["P0", sp, "rmu"]
    R2.append(dict(populasi=POPN, efek_tetap=SPECS[sp], spek=sp, uji="r = mu: kovarians z~ dan mu (sesudah FE)", teramati=o,
                   z=(o - dd.mean()) / dd.std(ddof=1), p_ri=ptwo(dd - dd.mean(), o - dd.mean())))
    ssf = bal(ZP[sp], sp)
    R2.append(dict(populasi=POPN, efek_tetap=SPECS[sp], spek=sp, uji="keseimbangan kovariat 2011 (gabungan, gelombang 2014-2024)",
                   teramati=ssf, p_ri=float((ST["P0", sp, "bal"] >= ssf - 1e-12).mean())))
D2 = pd.DataFrame(R2)
D2.to_csv(OUT / "q23_2_diagnostik.csv", index=False)

# ═════ checks against earlier runs ══════════════════════════════════════════════════════════════════════════════
M6 = pd.read_csv(RD / "q06_1_model.csv")
for sp in (1, 2):
    r6 = M6[(M6.sampel == "2011-2024") & (M6.spek == sp) & (M6.kode == IDX) & (M6.model == "M1") & (M6.koef == "G")]
    a_ = D1[(D1.spek == sp) & (D1.estimator == "E1")].iloc[0]
    rr = r6[r6.bentuk == "recentered"].iloc[0]
    cek(f"C4 E1 spek {sp}: b and RI p = earlier run", f"b {a_.b:.6f} vs {rr.b:.6f}; p {a_.p_ri_P0:.4f} vs {rr.p_ri:.4f}",
        abs(a_.b - rr.b) < 1e-9 and (SMOKE or abs(a_.p_ri_P0 - rr.p_ri) < 1e-12))
    rb = r6[r6.bentuk == "biasa"].iloc[0]
    a0 = D1[(D1.spek == sp) & (D1.estimator == "E0")].iloc[0]
    cek(f"C4b E0 spek {sp}: b and SE = earlier run", f"b {a0.b:.6f} vs {rb.b:.6f}; se {a0.se_kab:.6f} vs {rb.se_kab:.6f}",
        abs(a0.b - rb.b) < 1e-9 and abs(a0.se_kab - rb.se_kab) < 1e-6)
if POPN == "KRB" and IDX == "PGA_R":
    q10 = pd.read_csv(TAB / "q10_8_alternatif.csv")
    r10 = q10[(q10.kode == "PGA_R") & (q10.proses == "P0-P3")].iloc[0]
    a4 = D1[(D1.spek == 2) & (D1.estimator == "E4")].iloc[0]
    cek("C5 KRB E4 spek 2 = q10 four-mu control", f"b {a4.b:.6f} vs {r10.b_kontrol_mu:.6f}; p {a4.p_ri_P0:.4f} vs {r10.p_ri_kontrol_mu:.4f}",
        abs(a4.b - r10.b_kontrol_mu) < 1e-6 and (SMOKE or abs(a4.p_ri_P0 - r10.p_ri_kontrol_mu) < 1e-12))
    q16 = pd.read_csv(TAB / "q16_1_proses.csv")
    for sp in (1, 2):
        r16 = q16[(q16.proses == "P5") & (q16.spek == sp) & (q16.sampel == "2011-2024")].iloc[0]
        a5 = D1[(D1.spek == sp) & (D1.estimator == "E1b")].iloc[0]
        cek(f"C6 KRB E1b spek {sp} = q16 P5", f"b {a5.b:.6f} vs {r16.b_rf:.6f}; p {a5.p_ri_P5:.4f} vs {r16.p_ri_rf:.4f}",
            abs(a5.b - r16.b_rf) < (1e-6 if not SMOKE else 1e-2) and (SMOKE or abs(a5.p_ri_P5 - r16.p_ri_rf) < 1e-12))
    q10b = pd.read_csv(TAB / "q10_2_proses.csv")
    rm = q10b[(q10b.kode == "PGA_R") & (q10b.bagian == "FE spek 2")].iloc[0]
    d2 = D2[(D2.spek == 2) & D2.uji.str.startswith("r = mu")].iloc[0]
    cek("C7 KRB r = mu spek 2 = q10", f"o {d2.teramati:.4f} vs {rm.teramati:.4f}; p {d2.p_ri:.4f} vs {rm.p_ri:.4f}",
        abs(d2.teramati - rm.teramati) < 1e-6 and (SMOKE or abs(d2.p_ri - rm.p_ri) < 1e-12))
    q10c = pd.read_csv(TAB / "q10_4_seimbang.csv")
    rbq = q10c[(q10c.kode == "PGA_R") & (q10c.bentuk == "recentered")].iloc[0]
    d3 = D2[(D2.spek == 2) & D2.uji.str.startswith("keseimbangan")].iloc[0]
    cek("C8 KRB joint balance spek 2 = q10", f"p {d3.p_ri:.4f} vs {rbq.p_ri_gabungan:.4f}", SMOKE or abs(d3.p_ri - rbq.p_ri_gabungan) < 1e-12)

with pd.option_context("display.width", 260, "display.max_rows", 200, "display.max_columns", 40):
    log.info("results:\n" + D1[["efek_tetap", "estimator", "nama", "b", "bintang", "se_kab", "p_t_kab", "p_ri_P0", "p_ri_P5", "p_T_P0",
                                  "ci_T_bawah_P0", "ci_T_atas_P0", "pi", "F_kab"]].round(4).to_string(index=False))
    log.info("diagnostics:\n" + D2.round(4).to_string(index=False))
for f in ("1_hasil", "2_diagnostik", "cek"):
    log.info(f"output q23_{f}.csv sha256 {K.sha256(OUT / f'q23_{f}.csv')}")
log.info(f"# done (D143/D144, {IDX}) in {time.time() - T_START:.0f} s")
