"""
q18_populasi_predetermined.py  (v2_fable; deviations D136 + D136a, logged BEFORE this code; EXPLORATORY until the PAP
-----------------------------   is amended)
Predetermined-population design: identification only from the timing of earthquakes after the start of the PODES
2011 enumeration (process P6 of D134: within-zone permutation of sequence start dates among sequences that start on
or after the 2011 enumeration; earlier history fixed, so the 2011 stock equals its expectation and the decayed
pre-2011 stock drops out of G - mu), with populations defined by the 2010 national hazard map (Kementerian PU, July
2010, catalogue 1900-2009; digitised in q12/D128), which predates every P6 shock.

Index 3 (GMPE-ensemble PGA, reference rock, rupture distance <= 300 km), 2011-anchored units, model M1.
Populations (one set of draws; fixed effects computed within each population):
  U0      all balanced 2011 units with a location (D135/D135a)
  PU020, PU025, PU030, PU040   PU 2010 PGA >= 0.20 / 0.25 / 0.30 / 0.40 g (q12 majority rule); PU040 = MAIN (D131)
  KRB     PVMBG KRB high (comparator; must reproduce P6 of D134)
Per population (D136): recentred reduced form and IV (RI confidence set by test inversion); spec 1 unit + wave FE,
spec 2 unit + province x wave FE (MAIN), spec 3 unit + district x wave FE (D136a); samples 2011-2024 and without
2021; variants: base, gamma_t S_i0 (2011 stock x wave), 2011 traits x wave (D136a), partialled out after the FE;
lead F (undecayed PGA of quakes in the window after enumeration t, recentred with its own exact P6 mu) added to the
model, waves 2011-2021, joint RI.
Design checks without outcomes (D136a): balance of recentred exposure on 2011 traits (BH Assumption 1); process test
(mean G - mu by wave vs draws); share of sum z^2 by wave; ex post identifying weights by wave and province;
per-sequence decomposition (variance share, reduced-form contribution, effective number, leave-one-out for the five
largest; LOO without RI); attrition counts.
RI: 2,000 P6 draws, seed 20261303 (the P6 stream of D134).

Usage : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/q18_populasi_predetermined.py"
        Q18_SMOKE=1 for a 10-draw smoke run (separate log and output folder).
Output: 5. output/tables/q18[_smoke]/q18_{1_hasil,2_lead,3_deskripsi,4_seimbang,5_proses,6_rangkaian,7_bobot,cek}.csv;
        2. log/q18_populasi_predetermined[_smoke].log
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
SMOKE = os.environ.get("Q18_SMOKE", "0") == "1"
SUF = "_smoke" if SMOKE else ""
log = K.get_log("q18_populasi_predetermined" + SUF)
NRI = 10 if SMOKE else 2000
SEED_P6 = 20261303
OUT = TAB / f"q18{SUF}"
OUT.mkdir(parents=True, exist_ok=True)
B11 = [2011, 2014, 2018, 2021, 2024]
GRID = np.round(np.arange(-12.0, 8.0 + 1e-9, 0.005), 3)
SPECS = (1, 2, 3)
SAMP = {"2011-2024": [0, 1, 2, 3, 4], "tanpa 2021": [0, 1, 2, 4]}
LEADC = [0, 1, 2, 3]
VAR = ("dasar", "gamma_t S0", "kovariat2011_t")
N_LOO = 5
CEK = []
T_START = time.time()


def cek(nama, nilai, lolos, ket=""):
    """Record a check and stop if it fails."""
    CEK.append(dict(cek=nama, nilai=str(nilai), lolos=bool(lolos), keterangan=ket))
    log.info(f"CHECK {nama}: {nilai} -> {'OK' if lolos else 'FAILED'} {ket}")
    pd.DataFrame(CEK).to_csv(OUT / "q18_cek.csv", index=False)
    assert lolos, nama


def note(butir, nilai, ket=""):
    """Log a note."""
    log.info(f"NOTE {butir}: {nilai} {ket}")


# ═════ (0) units (D135/D135a population), p82 chain (q06 segment), rock-ensemble kernel ════════════════════════
Q6 = (HERE / "q06_indeks_bertahap_2011.py").read_text()
seg = Q6[Q6.index("# ═════ (1) units, population, outcome"):Q6.index('KP = g["KER"]["P"]')]
POP_OLD = 'POP = SAT[(SAT.balanced == 1) & (SAT.krb_tinggi == 1)]'
POP_NEW = ('_loc = set(MAP.code2011) | set(AT.loc[AT.lon.notna() & AT.lat.notna(), "code2011"])\n'
           '_hasloc = set(mem.loc[mem.code2011.isin(_loc), "unit11_id"])\n'
           'POP = SAT[(SAT.balanced == 1) & SAT.unit11_id.isin(_hasloc)]')
assert seg.count(POP_OLD) == 1
seg = seg.replace(POP_OLD, POP_NEW)
ns = dict(globals())
exec(compile(seg, "q06_segment_q18", "exec"), ns)
g, ME, EM, N, POP, Y = ns["g"], ns["ME"], ns["EM"], ns["N"], ns["POP"], ns["Y"]
SAT, mem, AT = ns["SAT"], ns["mem"], ns["AT"]
ulon, ulat = ns["ulon"], ns["ulat"]
NQ = len(EM)
cB = g["cB"]
nbal = int((SAT.balanced == 1).sum())
note("atrisi", f"satuan 2011 {len(SAT):,}; seimbang {nbal:,} (tak seimbang {len(SAT) - nbal:,}, "
     f"{100 * (len(SAT) - nbal) / len(SAT):.2f}%); seimbang berlokasi {N:,} (tanpa lokasi {nbal - N:,})")


def loop(cm_for, sites):
    """GMPE-ensemble ln PGA for every unit x quake pair (as q16)."""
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
KER = sparse.csr_matrix((np.exp(lv).astype(np.float32), (ri, cj)), shape=(N, NQ))
del ri, cj, lv
log.info(f"kernel pairs {KER.nnz:,}")

# ── time machinery (P6 only) ──────────────────────────────────────────────────────────────────────────────────
tq, seq, zones, heads = ME["tq"], ME["seq"], ME["zones"], ME["heads"]
hpos = np.searchsorted(heads, seq)
offset = tq - tq[seq]
th = tq[heads]
hz = zones[heads]
hmag = EM.mag.to_numpy()[heads]
EN = U.EN
EN11 = EN[U.WAVES.index(2011)]


def wf(t):
    """Decayed weights (half-life 6 years) of each quake at the five enumerations."""
    return ME["w_gmpe"](t, 6.0)[:, cB]


def wlead(t):
    """Undecayed indicator of quakes in the window after enumeration t (quake x 5; 2024 column zero)."""
    out = np.zeros((len(t), 5))
    for j, c in enumerate(cB):
        if c + 1 >= len(EN):
            continue
        out[:, j] = (t >= max(EN[c], U.T_MULAI)) & (t < EN[c + 1])
    return out


GRP0 = [np.flatnonzero(hz == z_) for z_ in np.unique(hz)]
GRP6 = [ix[th[ix] >= EN11] for ix in GRP0]
GRP6 = [ix for ix in GRP6 if len(ix) > 1]
H6 = np.sort(np.concatenate(GRP6))
note("P6", f"{len(H6):,} post-2011 sequences permuted in {len(GRP6)} zones", f"(sequences in all zones since 1990: {len(heads):,})")


def draw_p6(rng):
    """One P6 counterfactual history (as q16 draw_perm(GRP6))."""
    hs = th.copy()
    for ix in GRP6:
        hs[ix] = th[rng.permutation(ix)]
    return hs[hpos] + offset


def ew_perm(groups, wfun):
    """Exact E[w(t*)] when head dates are permuted within groups (as q16)."""
    E = wfun(tq).copy()
    for ix in groups:
        dates = th[ix]
        qj = np.flatnonzero(np.isin(hpos, ix))
        for ch in np.array_split(qj, max(1, int(np.ceil(len(qj) * len(dates) / 2e6)))):
            T = (dates[:, None] + offset[ch][None, :]).ravel()
            E[ch] = wfun(T).reshape(len(dates), len(ch), -1).mean(0)
    return E


EW6 = ew_perm(GRP6, wf)
G = np.asarray(KER @ wf(tq), float)
MU = np.asarray(KER @ EW6, float)
FL = np.asarray(KER @ wlead(tq), float)
MUF = np.asarray(KER @ ew_perm(GRP6, wlead), float)
e6 = float(np.abs(MU[:, 0] - G[:, 0]).max())
cek("C1 P6: 2011 stock fixed (mu = G in 2011)", f"{e6:.1e}", e6 < 1e-9)
P17 = CLEAN / "q17_indeks_semua.parquet"
if P17.exists() and not SMOKE:
    q17 = pd.read_parquet(P17)
    g17 = q17.pivot(index="unit11_id", columns="wave", values="G_PGA_R").reindex(index=POP.unit11_id, columns=B11).to_numpy()
    e_ = float(np.nanmax(np.abs(G - g17)))
    cek("C2 observed G = q17 G (index 3, D135 population)", f"{e_:.1e}", e_ < 1e-6)
else:
    note("C2", "q17 parquet not used", "(smoke or missing)")

# ── 2011 traits (as q10) ─────────────────────────────────────────────────────────────────────────────────────
PD = pd.read_parquet(V2.parent / "4. cleandata/podes_desa_gelombang.parquet", columns=["code", "wave", "pop_m", "pop_f"])
p11 = PD[PD.wave == 2011].assign(pop=lambda d: d.pop_m + d.pop_f)
mm = mem[mem.unit11_id.isin(POP.unit11_id)].merge(p11[["code", "pop"]], left_on="code2011", right_on="code", how="left") \
    .merge(AT[["code2011", "area_km2"]], on="code2011", how="left")
ag = mm.groupby("unit11_id").agg(pop=("pop", lambda s: s.sum(min_count=len(s))),
                                 area=("area_km2", lambda s: s.sum(min_count=len(s)))).reindex(POP.unit11_id)
TRAIT = {"log penduduk 2011": np.log(ag["pop"].where(ag["pop"] > 0)).to_numpy(),
         "log kepadatan 2011": np.log((ag["pop"] / ag["area"]).where((ag["pop"] > 0) & (ag["area"] > 0))).to_numpy(),
         "konflik 2011": (Y[:, 0] > 0).astype(float), "lintang": ulat, "bujur": ulon}

# ── populations ──────────────────────────────────────────────────────────────────────────────────────────────
HZ = pd.read_parquet(CLEAN / "q12_hazard_pu2010_satuan.parquet")
PP = POP[["unit11_id", "prov", "kab", "krb_tinggi"]].merge(HZ, on="unit11_id", how="left", validate="1:1")
assert len(PP) == N and (PP.unit11_id.to_numpy() == POP.unit11_id.to_numpy()).all()
K_U0, K_MAIN, K_KRB = "U0 seluruh Indonesia", "PU040 PU 2010 >= 0,40 g (UTAMA)", "KRB PVMBG tinggi (pembanding)"
MASK = {K_U0: np.ones(N, bool)}
for a in ("020", "025", "030", "040"):
    MASK[K_MAIN if a == "040" else f"PU{a} PU 2010 >= 0,{a[1:]} g"] = (PP[f"hz_ge{a}"] == 1).to_numpy()
MASK[K_KRB] = (PP.krb_tinggi == 1).to_numpy()
for k, m in MASK.items():
    note("populasi", f"{k}: {int(m.sum()):,} satuan")
cek("C3 KRB population size = q06/q16 (18,819)", int(MASK[K_KRB].sum()), int(MASK[K_KRB].sum()) == 18819)
cek("C4 PU 0.40 population size = q15 (7,409)", int(MASK[K_MAIN].sum()), int(MASK[K_MAIN].sum()) == 7409)


class Pop:
    """Fixed effects, outcome, covariates and observed regressors within one population."""

    def __init__(self, m):
        self.m = m
        self.n = int(m.sum())
        self.prov = PP.prov.astype(str).to_numpy()[m]
        self.pidx = np.unique(self.prov, return_inverse=True)[1]
        self.npv = np.bincount(self.pidx)
        self.gi = np.unique(PP.kab.astype(str).to_numpy()[m], return_inverse=True)[1]
        self.ngi = np.bincount(self.gi)
        self.sd = G[m].std(ddof=1)
        self.sdf = FL[m][:, LEADC].std(ddof=1)
        self.y = Y[m]
        self.s0 = G[m][:, 0] / self.sd                                   # 2011 stock S_i0, per SD
        cols, names = [], []
        for nm_, v in list(TRAIT.items()) + [("stok 2011 (S_i0)", G[m][:, 0])]:
            v = v[m] if len(v) == N else v
            miss = np.isnan(v)
            vv = np.where(miss, np.nanmean(v), v)
            cols.append((vv - vv.mean()) / vv.std())
            names.append(nm_)
            if miss.any() and not miss.all():
                cols.append(miss.astype(float) - miss.mean())
                names.append(f"{nm_}: kosong")
        self.cov, self.covn = cols, names

    def grp(self, A, idx, cnt):
        return np.vstack([np.bincount(idx, A[:, j], minlength=len(cnt)) / cnt for j in range(A.shape[1])]).T[idx]

    def fe(self, A, sp):
        """sp 1: unit + wave; sp 2: unit + province x wave; sp 3: unit + district x wave (balanced, exact)."""
        r = A - A.mean(1, keepdims=True)
        if sp == 1:
            return r - r.mean(0, keepdims=True)
        return r - (self.grp(r, self.pidx, self.npv) if sp == 2 else self.grp(r, self.gi, self.ngi))

    def ctrl(self, vecs, sp, cols):
        """Time-invariant vectors x wave dummies (first wave of cols omitted), FE-transformed; projection pieces."""
        blocks = []
        for v in vecs:
            for j in range(1, len(cols)):
                C = np.zeros((self.n, len(cols)))
                C[:, j] = v
                blocks.append(self.fe(C, sp).ravel())
        Ct = np.column_stack(blocks)
        return Ct, np.linalg.inv(Ct.T @ Ct)

    def pwd(self, A):
        """Province x wave demeaning without unit FE (balance test, as q10)."""
        return (A - self.grp(A, self.pidx, self.npv)).ravel()


PO = {k: Pop(m) for k, m in MASK.items()}
PRE = {}
for k, p in PO.items():
    for sp in SPECS:
        for sn, c in SAMP.items():
            PJ = {"gamma_t S0": p.ctrl([p.s0], sp, c), "kovariat2011_t": p.ctrl(p.cov, sp, c)}
            for v in VAR:
                def res(a, v=v, PJ=PJ):
                    if v == "dasar":
                        return a
                    Ct, Mi = PJ[v]
                    return a - Ct @ (Mi @ (Ct.T @ a))
                PRE[k, sp, sn, v] = dict(y=res(p.fe(p.y[:, c], sp).ravel()), x=res(p.fe(G[p.m][:, c] / p.sd, sp).ravel()),
                                         z=res(p.fe((G[p.m] - MU[p.m])[:, c] / p.sd, sp).ravel()), res=res)
        PRE[k, sp, "lead"] = dict(y=p.fe(p.y[:, LEADC], sp).ravel(),
                                  z=np.column_stack([p.fe((G[p.m] - MU[p.m])[:, LEADC] / p.sd, sp).ravel(),
                                                     p.fe((FL[p.m] - MUF[p.m])[:, LEADC] / p.sdf, sp).ravel()]))
    RR = np.column_stack([p.pwd(np.column_stack([cv] * 4)) for cv in p.cov])
    p.RR, p.RRi = RR, np.linalg.inv(RR.T @ RR)


def bal(p, zp):
    """Balance regression of recentred exposure on 2011 traits: coefficients and explained sum of squares."""
    c_ = p.RRi @ (p.RR.T @ zp)
    return c_, float(zp @ (p.RR @ c_))


# ── descriptives without outcomes ────────────────────────────────────────────────────────────────────────────
RD = []
for k, p in PO.items():
    for sp in SPECS:
        z2 = p.fe((G[p.m] - MU[p.m]) / p.sd, sp) ** 2
        sh = z2.sum(0) / z2.sum()
        RD.append(dict(populasi=k, spek=sp, n_satuan=p.n, n_kab=int(p.gi.max() + 1), n_prov=int(p.pidx.max() + 1), sd_g=p.sd,
                       **{f"pangsa_z2_{w}": sh[j] for j, w in enumerate(B11)},
                       kor_mu_G=float(np.corrcoef(G[p.m].ravel(), MU[p.m].ravel())[0, 1])))
DD = pd.DataFrame(RD)
DD.to_csv(OUT / "q18_3_deskripsi.csv", index=False)
log.info("descriptives (no outcome):\n" + DD.round(4).to_string(index=False))

RW = []
for k, p in PO.items():
    om = p.fe((G[p.m] - MU[p.m]) / p.sd, 2) * p.fe(G[p.m] / p.sd, 2)
    tot = om.sum()
    pv_ = pd.Series(om.sum(1)).groupby(p.prov).sum().sort_values(ascending=False) / tot
    RW.append(dict(populasi=k, pangsa_bobot_negatif=float(-om[om < 0].sum() / np.abs(om).sum()),
                   **{f"pangsa_{w}": float(om[:, j].sum() / tot) for j, w in enumerate(B11)},
                   provinsi_teratas="; ".join(f"{a}: {b:.3f}" for a, b in pv_.head(6).items()),
                   n_provinsi_untuk_80pct=int(np.searchsorted(np.cumsum(pv_.to_numpy()), .8)) + 1))
DW = pd.DataFrame(RW)
DW.to_csv(OUT / "q18_7_bobot.csv", index=False)
log.info("identifying weights (ex post, spec 2, no outcome):\n" + DW.to_string(index=False))

# ═════ draws ═══════════════════════════════════════════════════════════════════════════════════════════════════
ST, STL, STB, STP = {}, {}, {}, {}
rng = np.random.default_rng(SEED_P6)
for b in range(NRI):
    t = draw_p6(rng)
    Gs = np.asarray(KER @ wf(t), float)
    Fs = np.asarray(KER @ wlead(t), float)
    for k, p in PO.items():
        Zd = (Gs[p.m] - MU[p.m]) / p.sd
        Fd = (Fs[p.m] - MUF[p.m]) / p.sdf
        cb_, ssb_ = bal(p, p.pwd(Zd[:, 1:]))
        STB.setdefault(k, []).append(np.r_[cb_, ssb_])
        STP.setdefault(k, []).append(Zd[:, 1:].mean(0))
        for sp in SPECS:
            for sn, c in SAMP.items():
                zb = p.fe(Zd[:, c], sp).ravel()
                for v in VAR:
                    d = PRE[k, sp, sn, v]
                    zr = d["res"](zb)
                    ST.setdefault((k, sp, sn, v), []).append((zr @ d["y"], zr @ d["x"], zr @ zr))
            Zl = np.column_stack([p.fe(Zd[:, LEADC], sp).ravel(), p.fe(Fd[:, LEADC], sp).ravel()])
            STL.setdefault((k, sp), []).append(np.linalg.lstsq(Zl, PRE[k, sp, "lead"]["y"], rcond=None)[0])
    if (b + 1) % 100 == 0 or SMOKE:
        log.info(f"  draws P6: {b + 1}/{NRI}, {time.time() - T_START:.0f} s")
ST, STL, STB, STP = ({kk: np.array(v) for kk, v in D_.items()} for D_ in (ST, STL, STB, STP))


def cl_se(X, e, gi):
    """Cluster-robust SE (district), CR1 (as q16)."""
    X = np.atleast_2d(X.T).T
    n, k = X.shape
    XtXi = np.linalg.inv(X.T @ X)
    sc = np.zeros((gi.max() + 1, k))
    np.add.at(sc, gi, X * e[:, None])
    S = sc.T @ sc
    G_ = gi.max() + 1
    V = XtXi @ S @ XtXi * G_ / (G_ - 1) * (n - 1) / (n - k)
    return np.sqrt(np.diag(V))


def ptwo(d, o, tol=1e-15):
    """Two-sided RI p: share of draws at least as large in absolute value."""
    return float((np.abs(d) >= np.abs(o) - tol).mean())


def ci_inv(A0, B0, A, B):
    """IV confidence set by test inversion over GRID (as q16)."""
    T0 = A0 - GRID * B0
    Ts = A[:, None] - GRID[None, :] * B[:, None]
    pv = (np.abs(Ts) >= np.abs(T0)[None, :] - 1e-12).mean(0)
    acc = np.flatnonzero(pv > 0.05)
    if len(acc) == 0:
        return pv, np.nan, np.nan, False, False
    return pv, GRID[acc[0]], GRID[acc[-1]], bool((np.diff(acc) == 1).all()), bool(acc[0] == 0 or acc[-1] == len(GRID) - 1)


# ═════ design checks: balance and process ════════════════════════════════════════════════════════════════════
RB, RP = [], []
for k, p in PO.items():
    zp = p.pwd(((G[p.m] - MU[p.m]) / p.sd)[:, 1:])
    c_, ssf = bal(p, zp)
    e = zp - p.RR @ c_
    gi4 = np.repeat(p.gi, 4)  # D136b: rows are unit-major (unit 1 waves 2014-2024, unit 2, ...), as pwd() ravels
    ng = gi4.max() + 1
    Sg = np.column_stack([np.bincount(gi4, p.RR[:, j] * e, minlength=ng) for j in range(p.RR.shape[1])])
    se = np.sqrt(np.diag(p.RRi @ (Sg.T @ Sg) @ p.RRi * ng / (ng - 1)))
    bd = STB[k]
    for j, nm_ in enumerate(p.covn):
        RB.append(dict(populasi=k, kovariat=nm_, koef=c_[j], se_kab=se[j], p_ri=ptwo(bd[:, j], c_[j]),
                       r2=ssf / (zp @ zp), p_ri_gabungan=float((bd[:, -1] >= ssf - 1e-12).mean())))
    mo = ((G[p.m] - MU[p.m]) / p.sd)[:, 1:].mean(0)
    dp = STP[k]
    zs = (dp - dp.mean(0)) / dp.std(0, ddof=1)
    jo = float((((mo - dp.mean(0)) / dp.std(0, ddof=1)) ** 2).sum())
    for j, w in enumerate(B11[1:]):
        RP.append(dict(populasi=k, gelombang=w, rata_z_teramati=mo[j], rata_z_tarikan=dp[:, j].mean(), sd_tarikan=dp[:, j].std(ddof=1),
                       p_ri=ptwo(dp[:, j] - dp[:, j].mean(), mo[j] - dp[:, j].mean()),
                       p_ri_gabungan=float(((zs ** 2).sum(1) >= jo - 1e-12).mean())))
DBAL = pd.DataFrame(RB)
DBAL.to_csv(OUT / "q18_4_seimbang.csv", index=False)
log.info("BALANCE (P6, recentred exposure 2014-2024 on 2011 traits):\n" + DBAL.round(4).to_string(index=False))
DPR = pd.DataFrame(RP)
DPR.to_csv(OUT / "q18_5_proses.csv", index=False)
log.info("PROCESS TEST (mean G - mu per SD by wave vs P6 draws):\n" + DPR.round(4).to_string(index=False))

# ═════ results ═════════════════════════════════════════════════════════════════════════════════════════════════
RA = []
for k, p in PO.items():
    for sp in SPECS:
        for sn, c in SAMP.items():
            for v in VAR:
                d = PRE[k, sp, sn, v]
                z, y, x = d["z"], d["y"], d["x"]
                A = ST[k, sp, sn, v]
                b_rf, b_iv = (z @ y) / (z @ z), (z @ y) / (z @ x)
                se_rf = cl_se(z, y - b_rf * z, np.repeat(p.gi, len(c)))[0]
                pv, lo, hi, conn, edge = ci_inv(z @ y, z @ x, A[:, 0], A[:, 1])
                RA.append(dict(populasi=k, spek=sp, sampel=sn, varian=v, b_rf=b_rf, se_rf_kab=se_rf,
                               p_ri_rf=ptwo(A[:, 0] / A[:, 2], b_rf), ri_q95=float(np.quantile(np.abs(A[:, 0] / A[:, 2]), 0.95)),
                               b_iv=b_iv, pi=(z @ x) / (z @ z), p_ri_iv_b0=float(pv[np.argmin(np.abs(GRID))]),
                               ci_iv_bawah=lo, ci_iv_atas=hi, ci_tersambung=conn, ci_batas_grid=edge,
                               sd_g=p.sd, b_rf_per_g=b_rf / p.sd, rata_y=p.y[:, c].mean(), pct_rata=100 * b_rf / p.y[:, c].mean(),
                               n_satuan=p.n, n_kab=int(p.gi.max() + 1), n_tarikan=NRI))
DA = pd.DataFrame(RA)
DA.to_csv(OUT / "q18_1_hasil.csv", index=False)
log.info("RESULTS (P6, recentred):\n" + DA.round(4).to_string(index=False))

RL = []
for k, p in PO.items():
    for sp in SPECS:
        dl = PRE[k, sp, "lead"]
        bo = np.linalg.lstsq(dl["z"], dl["y"], rcond=None)[0]
        se = cl_se(dl["z"], dl["y"] - dl["z"] @ bo, np.repeat(p.gi, len(LEADC)))
        D_ = STL[k, sp]
        for j, nm in enumerate(("G (stok)", "F (lead)")):
            RL.append(dict(populasi=k, spek=sp, regresor=nm, b_per_sd=bo[j], se_kab=se[j], p_ri=ptwo(D_[:, j], bo[j]),
                           sd_g=(p.sd if j == 0 else p.sdf), b_per_g=bo[j] / (p.sd if j == 0 else p.sdf),
                           rata_y=p.y[:, LEADC].mean(), n_satuan=p.n))
DL = pd.DataFrame(RL)
DL.to_csv(OUT / "q18_2_lead.csv", index=False)
log.info("LEAD (P6, waves 2011-2021):\n" + DL.round(4).to_string(index=False))

# ═════ per-sequence decomposition (P6, exact mu, spec 2, 2011-2024) ═══════════════════════════════════════════
DEL = wf(tq) - EW6
order = np.argsort(hpos, kind="stable")
bounds = np.searchsorted(hpos[order], np.arange(len(heads) + 1))
RE = []
for k in (K_MAIN, K_U0, K_KRB):
    p = PO[k]
    KC = KER[p.m].tocsc()
    zt = p.fe((G[p.m] - MU[p.m]) / p.sd, 2)
    yt = p.fe(p.y, 2)
    zz = float((zt * zt).sum())
    b_ex = float((zt * yt).sum()) / zz
    rows = []

    def zseq(h, KC=KC, p=p):
        """FE-transformed recentred exposure contributed by sequence h (None if it reaches no unit)."""
        cols = order[bounds[h]:bounds[h + 1]]
        Kc = KC[:, cols]
        return None if Kc.nnz == 0 else (p.fe(np.asarray(Kc @ DEL[cols], float) / p.sd, 2), len(cols))

    for h in H6:
        out_ = zseq(h)
        if out_ is None:
            continue
        zk, ncols = out_
        rows.append(dict(populasi=k, kepala=int(h), label=ME["label"][h], zona=str(hz[h]), mw_kepala=hmag[h], n_gempa=ncols,
                         pangsa_variansi=float((zk * zt).sum()) / zz, sumbangan_rf=float((zk * yt).sum()) / zz,
                         pangsa_var_mandiri=float((zk * zk).sum()) / zz))
    df = pd.DataFrame(rows).sort_values("pangsa_variansi", ascending=False).reset_index(drop=True)
    cek(f"C6 decomposition sums ({k}): sum s = 1, sum rf = RF", f"{df.pangsa_variansi.sum():.6f}; {df.sumbangan_rf.sum():.6f} vs {b_ex:.6f}",
        abs(df.pangsa_variansi.sum() - 1) < 1e-6 and abs(df.sumbangan_rf.sum() - b_ex) < 1e-6)
    s = df.pangsa_variansi.to_numpy()
    df["efektif_1_per_sum_s2"] = 1 / (s ** 2).sum()
    df["rf_eksak"] = b_ex
    df["b_tanpa_rangkaian"], df["se_tanpa_rangkaian"] = np.nan, np.nan
    for i in range(min(N_LOO, len(df))):
        zl = (zt - zseq(int(df.kepala[i]))[0]).ravel()
        bl = float(zl @ yt.ravel()) / float(zl @ zl)
        df.loc[i, "b_tanpa_rangkaian"] = bl
        df.loc[i, "se_tanpa_rangkaian"] = cl_se(zl, yt.ravel() - bl * zl, np.repeat(p.gi, 5))[0]
    note(f"rangkaian {k}", f"berkontribusi {len(df):,}; efektif 1/sum s^2 = {1 / (s ** 2).sum():.1f}; RF eksak {b_ex:.4f}")
    RE.append(df)
    del KC
DE = pd.concat(RE, ignore_index=True)
DE.to_csv(OUT / "q18_6_rangkaian.csv", index=False)
log.info("SEQUENCES (top 10 per population):\n" + DE.groupby("populasi").head(10).round(4).to_string(index=False))

# reproduction of D134 P6 (KRB) in the full run
if not SMOKE:
    Q16 = pd.read_csv(TAB / "q16_1_proses.csv")
    for sp in (1, 2):
        for sn in SAMP:
            r16 = Q16[(Q16.proses == "P6") & (Q16.spek == sp) & (Q16.sampel == sn)].iloc[0]
            r18 = DA[(DA.populasi == K_KRB) & (DA.spek == sp) & (DA.sampel == sn) & (DA.varian == "dasar")].iloc[0]
            cek(f"C5 KRB P6 = q16 P6 (spek {sp}, {sn})", f"b {r18.b_rf:.6f} vs {r16.b_rf:.6f}; p {r18.p_ri_rf:.4f} vs {r16.p_ri_rf:.4f}",
                abs(r18.b_rf - r16.b_rf) < 1e-6 and abs(r18.p_ri_rf - r16.p_ri_rf) <= 0.001)
log.info(f"# done (D136/D136a) in {time.time() - T_START:.0f} s")
