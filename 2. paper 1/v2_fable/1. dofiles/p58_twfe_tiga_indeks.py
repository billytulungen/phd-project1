"""
p58_twfe_tiga_indeks.py  (v2_fable; deviation D92, logged in log_deviasi_v3.md BEFORE this code; EXPLORATORY, outside
any frozen PAP; requested by Billy on 23 Nov 2026 for the promotor report)
-----------------------
TWFE of PODES perkelahian massal (y = 100 x indicator) on three exposure stocks, one regression per stock:
  mmi    : ShakeMap stock  sum 2^(-a/6) max(0, MMI_ShakeMap - 5), events since 2000-01-01;
  prom   : promotor index of p54/p41 (M / r_hypo^2, epicentre <= 100 km, monthly blocks, theta = ln2/72, 180 blocks);
  usulan : proposed PAP v6 index  sum 2^(-a/6) PGA 1{MMI_hat >= V}, quakes since 2000-01-01, no window (p56 main cell).
Each stock is recentred by mu = mean over 2,000 counterfactual catalogues (seed 20261210; draw() of p41: sequence
start dates permuted within Slab2 zone) and divided by its SD on the estimation sample.
ShakeMap events (as p17): an event matched to a catalogue quake takes that quake's (counterfactual) date; an
unmatched event is its own sequence in the zone of the nearest catalogue epicentre, and its counterfactual date is
drawn uniformly from that zone's sequence start dates plus its own date. These draws use a separate generator
(seed [seed, 58]) so that the catalogue stream stays identical to p41/p54/p56.
Sample: the p49/p56 sample (15,304 units), panels B11 (main), B08, B05.
Specifications: (1) unit + wave effects; (2) + C00 x wave; (3) unit + province x wave + C00 x wave.
Per cell: beta (pp per SD), % of mean y, district-clustered SE (G/(G-1)), t(G-1) 95% interval, two-sided RI p and
95% RI set by test inversion under a constant effect (5,000 catalogues, seed 20261212; formulas of p41).
Placebo (spec 2, last wave dropped): exposure from quakes after enumeration t up to the next enumeration (weight 1),
recentred, entered together with the stock; coefficient on the future component with RI p (centred, as p41 DL).
The z_max / z_ulang decomposition is NOT paired with the outcome here.
Kernels, weights and draw() are those of p56 (its code up to the kernel block is executed, not copied).
Identity checks: z and mu of usulan and prom equal p56_indeks_v6.parquet.
Input : as p56; 4. cleandata/p56_indeks_v6.parquet (check)
Output: 5. output/tables/p58_twfe.csv (aggregates only); 3. temp/p58_twfe.dta (temporary input of p58_reghdfe.do,
        deleted by the caller after the Stata run); 2. log/p58_twfe_tiga_indeks.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/p58_twfe_tiga_indeks.py"   (smoke: P58_SMOKE=1 P58_OUT=dir)
"""
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import sparse, stats

HERE = Path(__file__).resolve().parent
src = (HERE / "p56_indeks_v6_g2.py").read_text()
head = src[src.index("import os\n"):src.index("OBS = {k: kern.waves(wf(tq))")]
for a, b in (('"p56_indeks_v6_g2" + ("_smoke" if SMOKE else "")', '"p58_twfe_tiga_indeks" + ("_smoke" if SMOKE else "")'),
             ('os.environ.get("P56_SMOKE", "0")', 'os.environ.get("P58_SMOKE", "0")')):
    assert head.count(a) == 1, a
    head = head.replace(a, b)
assert head.count('os.environ["P56_OUT"]') == 2
head = head.replace('os.environ["P56_OUT"]', 'os.environ["P58_OUT"]')
ns: dict = {"__name__": "p56_head", "__file__": str(HERE / "p56_indeks_v6_g2.py")}
exec(compile(head, "p56_head", "exec"), ns)
log, K, cek, CEK, SMOKE = ns["log"], ns["K"], ns["cek"], ns["CEK"], ns["SMOKE"]
UID, tq, zones, EN, WAVES, NW, NU, NQ, NR = (ns[k] for k in ("UID", "tq", "zones", "EN", "WAVES", "NW", "NU", "NQ", "NR"))
heads, draw, w_gmpe, w_prom, Z, T_MULAI = (ns[k] for k in ("heads", "draw", "w_gmpe", "w_prom", "Z", "T_MULAI"))
NMU, NRI, SEED_MU, SEED_RI, OUT_TAB = (ns[k] for k in ("NMU", "NRI", "SEED_MU", "SEED_RI", "OUT_TAB"))
CVARS, OTHER, PANELS, H_MAIN, MAIN = (ns[k] for k in ("CVARS", "OTHER", "PANELS", "H_MAIN", "MAIN"))
log.info("p58: p56 code executed up to the kernel block (kernels, weights, draw(), toy and identity checks above)")
GRID = np.round(np.arange(-8.0, 8.0 + 1e-9, 0.005), 3)
IDX = ["mmi", "prom", "usulan"]
SPECS = {"1_FE": ("N", False), "2_FE_C00": ("N", True), "3_ProvGel_C00": ("P", True)}

# ── sample (rule of p49/p56) ─────────────────────────────────────────────────────────────────────────────────
X = pd.read_stata(K.CLEAN / "d24_kovariat2005_v3.dta").set_index("uid")
B05f = pd.read_stata(K.CLEAN / "p04_ide3_krb_B05.dta", columns=["uid", "wave", "y"])
pre = B05f[B05f.wave.isin([2005, 2008])].pivot(index="uid", columns="wave", values="y")
X["k05"], X["k08"] = pre[2005], pre[2008]
X = X.join(pd.read_parquet(K.CLEAN / "p49_kontrol2000.parquet").set_index("uid"), how="left")
PN = {}
for nm in PANELS:
    S = pd.read_stata(K.CLEAN / f"p04_ide3_krb_{nm}.dta", columns=["uid", "wave", "prov", "kabn", "y"])
    Yw = S.pivot(index="uid", columns="wave", values="y")
    Yw = Yw[Yw.notna().all(axis=1)]
    Xu = X.reindex(Yw.index)[CVARS + OTHER]
    ok = Xu.notna().all(axis=1).to_numpy()
    Yw, Xu = Yw[ok], Xu[ok]
    U1 = S.drop_duplicates("uid").set_index("uid").reindex(Yw.index)
    PN[nm] = dict(uid=Yw.index.to_numpy(), years=[int(y) for y in Yw.columns], Y=Yw.to_numpy(float),
                  C=Xu[CVARS].to_numpy(float), prov=U1.prov.to_numpy(), kab=U1.kabn.to_numpy())
    PN[nm]["cols"] = [WAVES.index(w) for w in PN[nm]["years"]]
    log.info(f"{nm}: units {len(Yw):,}; waves {PN[nm]['years']}; mean y {PN[nm]['Y'].mean():.4f}; districts "
             f"{len(np.unique(PN[nm]['kab']))}; provinces {len(np.unique(PN[nm]['prov']))}")
uid = PN["B11"]["uid"]
assert all((p["uid"] == uid).all() and (p["prov"] == PN["B11"]["prov"]).all() and (p["kab"] == PN["B11"]["kab"]).all()
           for p in PN.values()), "the three panels must share one unit sample"
N = len(uid)
for nm_ in ("B08", "B11"):                                  # one outcome matrix serves the three panels
    assert (PN[nm_]["Y"] == PN["B05"]["Y"][:, PN[nm_]["cols"]]).all()
ROWS = pd.Index(UID).get_indexer(uid)
assert (ROWS >= 0).all() and N == 15304, N
prov_i = np.unique(PN["B11"]["prov"], return_inverse=True)[1]
prov_n = np.bincount(prov_i).astype(float)
kab = PN["B11"]["kab"]

# ── kernels on the sample rows (from p56's objects) ──────────────────────────────────────────────────────────
csr = lambda kern: sparse.csr_matrix((kern.v, (kern.u, kern.q)), shape=(NU, NQ))[ROWS]
KK = {"usulan": csr(ns["KV"][5.0]), "prom": csr(ns["KPROM"]), "mmi": ns["KMM"][ROWS]}
r_t, r_j, r_zone = Z["r_t"].astype(float), Z["r_j"].astype(int), Z["r_zone"].astype(str)
unm = np.flatnonzero(r_j < 0)
POOL = {z_: tq[heads][zones[heads] == z_] for z_ in np.unique(r_zone[unm])}
assert all(len(v) > 0 for v in POOL.values())
log.info(f"ShakeMap events {NR:,}: matched to a catalogue quake {int((r_j >= 0).sum()):,}; unmatched (own sequence) "
         f"{len(unm):,}, of which since 2000 {int((r_t[unm] >= T_MULAI).sum()):,}; max |ShakeMap time - catalogue time| of "
         f"matched events {np.abs(r_t[r_j >= 0] - tq[r_j[r_j >= 0]]).max() * 86400:.0f} s")


def ev_times(t: np.ndarray, rng2=None) -> np.ndarray:
    """ShakeMap event dates for catalogue dates t; unmatched events observed (rng2 None) or drawn within zone."""
    te = np.where(r_j >= 0, t[np.maximum(r_j, 0)], r_t)
    if rng2 is not None:
        for r in unm:
            pool = POOL[r_zone[r]]
            k = int(rng2.integers(0, len(pool) + 1))
            te[r] = pool[k] if k < len(pool) else r_t[r]
    return te


def w_fut(t: np.ndarray) -> np.ndarray:
    """Weight 1 for quakes after the wave-t enumeration start up to the next one (last wave: zero, not used)."""
    W = np.zeros((len(t), NW))
    for c in range(NW - 1):
        W[:, c] = ((t > EN[c]) & (t <= EN[c + 1]) & (t >= T_MULAI)).astype(float)
    return W


def expo(t: np.ndarray, rng2=None) -> dict:
    """Stock and future component (N x 7 each) of the three indices for one catalogue."""
    te = ev_times(t, rng2)
    Wg, Wf = w_gmpe(t, H_MAIN), w_fut(t)
    return {"usulan": (np.asarray(KK["usulan"] @ Wg), np.asarray(KK["usulan"] @ Wf)),
            "prom": (np.asarray(KK["prom"] @ w_prom(t)), np.asarray(KK["prom"] @ Wf)),
            "mmi": (np.asarray(KK["mmi"] @ w_gmpe(te, H_MAIN)), np.asarray(KK["mmi"] @ w_fut(te)))}


OBS = expo(tq)
rng, rng2 = np.random.default_rng(SEED_MU), np.random.default_rng([SEED_MU, 58])
MU = {k: [np.zeros((N, NW)), np.zeros((N, NW))] for k in IDX}
for b in range(NMU):
    E_ = expo(draw(rng), rng2)
    for k in IDX:
        MU[k][0] += E_[k][0]
        MU[k][1] += E_[k][1]
    if (b + 1) % 500 == 0:
        log.info(f"  mu: {b + 1}/{NMU}")
for k in IDX:
    MU[k][0] /= NMU
    MU[k][1] /= NMU
P56 = pd.read_parquet(K.CLEAN / "p56_indeks_v6.parquet")
P56 = P56[P56.uid.isin(uid)]
for k, col in (("usulan", MAIN), ("prom", "prom")):
    piv = lambda c: P56.pivot(index="uid", columns="wave", values=c).reindex(index=uid, columns=WAVES).to_numpy()
    dz = np.abs(OBS[k][0] - piv(f"z_{col}")).max()
    dm = np.abs(MU[k][0] - piv(f"mu_max_{col}") - piv(f"mu_ulang_{col}")).max()
    cek(f"D1 {k}: stock = p56_indeks_v6.parquet (max |diff|); mu = p56 (max |diff|; full run only)", f"{dz:.2e}; {dm:.2e}",
        dz < 1e-10 and (SMOKE or dm < 1e-10))
smp = P56.pivot(index="uid", columns="wave", values="shakemap_h6").reindex(index=uid, columns=WAVES).to_numpy()
log.info(f"mmi stock vs the p56 ShakeMap column (p56 used ShakeMap times, here matched events use catalogue times): max "
         f"|diff| {np.abs(OBS['mmi'][0] - smp).max():.2e}; corr(mmi, mu_mmi) {np.corrcoef(OBS['mmi'][0].ravel(), MU['mmi'][0].ravel())[0, 1]:.3f}")
del P56


# ── regression machinery (p41) ───────────────────────────────────────────────────────────────────────────────
def demean(A: np.ndarray, fe: str) -> np.ndarray:
    Ai = A - A.mean(-1, keepdims=True)
    if fe == "N":
        return Ai - Ai.mean(0, keepdims=True)
    out = np.empty_like(Ai)
    for j in range(Ai.shape[1]):
        out[:, j] = Ai[:, j] - (np.bincount(prov_i, Ai[:, j]) / prov_n)[prov_i]
    return out


def ctrlQ(C: np.ndarray, nw: int, fe: str) -> np.ndarray:
    ctrl = []
    for k_ in range(C.shape[1]):
        for w in range(1, nw):
            mm = np.zeros((N, nw))
            mm[:, w] = C[:, k_]
            ctrl.append(demean(mm, fe).ravel())
    return np.linalg.qr(np.column_stack(ctrl))[0]


def cl_se(A: np.ndarray, e: np.ndarray, g: np.ndarray) -> tuple:
    XtX_inv = np.linalg.pinv(A.T @ A)
    S_ = np.zeros((A.shape[1], A.shape[1]))
    order = np.argsort(g, kind="stable")
    for blk in np.split(order, np.flatnonzero(np.diff(g[order])) + 1):
        v = A[blk].T @ e[blk]
        S_ += np.outer(v, v)
    G = len(np.unique(g))
    return np.sqrt(np.diag(XtX_inv @ S_ @ XtX_inv * G / (G - 1))), G


def inv_ci(a: float, c: float, ab: np.ndarray, cb: np.ndarray) -> tuple:
    Tobs = a - GRID * c
    Tb = ab[:, None] - GRID[None, :] * cb[:, None]
    acc = GRID[(np.abs(Tb) >= np.abs(Tobs)[None, :] - 1e-15).mean(0) >= 0.05]
    return (acc.min(), acc.max()) if acc.size else (np.nan, np.nan)


CELLS, PLAC = {}, {}
for nm, p in PN.items():
    c_ = p["cols"]
    for sp, (fe, withc) in SPECS.items():
        Q = ctrlQ(p["C"], len(c_), fe) if withc else None
        res = (lambda A, fe=fe, Q=Q: demean(A, fe).ravel() if Q is None else
               (lambda v: v - Q @ (Q.T @ v))(demean(A, fe).ravel()))
        for k in IDX:
            sd = OBS[k][0][:, c_].std(ddof=1)
            CELLS[nm, sp, k] = dict(res=res, sd=sd, yt=res(p["Y"]), mo=res(MU[k][0][:, c_] / sd),
                                    zo=res(OBS[k][0][:, c_] / sd), c=c_, ybar=p["Y"].mean())
    cp = c_[:-1]                                           # placebo: last wave (2024) dropped
    Qp = ctrlQ(p["C"], len(cp), "N")
    resp = lambda A, Qp=Qp: (lambda v: v - Qp @ (Qp.T @ v))(demean(A, "N").ravel())
    for k in IDX:
        sdz, sdf = OBS[k][0][:, cp].std(ddof=1), OBS[k][1][:, cp].std(ddof=1)
        PLAC[nm, k] = dict(res=resp, sdz=sdz, sdf=sdf, c=cp, yt=resp(p["Y"][:, :-1]),
                           mo=np.column_stack([resp(MU[k][0][:, cp] / sdz), resp(MU[k][1][:, cp] / sdf)]))


def stat(S_: dict, G: np.ndarray) -> tuple:
    x = S_["res"](G[:, S_["c"]] / S_["sd"]) - S_["mo"]
    dd = x @ x
    return (x @ S_["yt"]) / dd, (x @ S_["zo"]) / dd


def plac(S_: dict, G: np.ndarray, F: np.ndarray) -> tuple:
    A = np.column_stack([S_["res"](G[:, S_["c"]] / S_["sdz"]), S_["res"](F[:, S_["c"]] / S_["sdf"])]) - S_["mo"]
    return np.linalg.lstsq(A, S_["yt"], rcond=None)[0], A


# ── randomization draws (nothing observed is printed before the loop ends) ───────────────────────────────────
rng, rng2 = np.random.default_rng(SEED_RI), np.random.default_rng([SEED_RI, 58])
RS = {key: [] for key in CELLS}
RP = {key: [] for key in PLAC}
for b in range(NRI):
    E_ = expo(draw(rng), rng2)
    for key, S_ in CELLS.items():
        RS[key].append(stat(S_, E_[key[2]][0]))
    for key, S_ in PLAC.items():
        RP[key].append(plac(S_, *E_[key[1]])[0])
    if (b + 1) % 500 == 0:
        log.info(f"  RI: {b + 1}/{NRI} draws")

OUT = []
for (nm, sp, k), S_ in CELLS.items():
    a, c = stat(S_, OBS[k][0])
    R = np.array(RS[nm, sp, k])
    x = S_["zo"] - S_["mo"]
    se, G_ = cl_se(x[:, None], S_["yt"] - a * x, np.repeat(kab, len(S_["c"])))
    t_ = stats.t.ppf(0.975, G_ - 1)
    lo, hi = inv_ci(a, c, R[:, 0], R[:, 1])
    OUT.append(dict(jenis="utama", panel=nm, indeks=k, spek=sp, b=a, pct_rata=100 * a / S_["ybar"], se_kab=se[0],
                    lo_kab=a - t_ * se[0], hi_kab=a + t_ * se[0], p_ri=float((np.abs(R[:, 0]) >= abs(a) - 1e-15).mean()),
                    lo_ri=lo, hi_ri=hi, ri_tepi_grid=int(lo <= GRID.min() + 1e-9 or hi >= GRID.max() - 1e-9),
                    n_satuan=N, n_gelombang=len(S_["c"]), n_kab=G_, rata_y=S_["ybar"], sd_indeks=S_["sd"],
                    sd_nol=R[:, 0].std(ddof=1), n_tarikan=NRI))
for (nm, k), S_ in PLAC.items():
    bb, A = plac(S_, *OBS[k])
    se, G_ = cl_se(A, S_["yt"] - A @ bb, np.repeat(kab, len(S_["c"])))
    d = np.array(RP[nm, k])[:, 1]
    t_ = stats.t.ppf(0.975, G_ - 1)
    OUT.append(dict(jenis="plasebo_F", panel=nm, indeks=k, spek="2_FE_C00", b=bb[1],
                    pct_rata=100 * bb[1] / PN[nm]["Y"][:, :-1].mean(), se_kab=se[1], lo_kab=bb[1] - t_ * se[1],
                    hi_kab=bb[1] + t_ * se[1], p_ri=float((np.abs(d - d.mean()) >= abs(bb[1] - d.mean()) - 1e-15).mean()),
                    n_satuan=N, n_gelombang=len(S_["c"]), n_kab=G_, rata_y=PN[nm]["Y"][:, :-1].mean(), sd_indeks=S_["sdf"],
                    sd_nol=d.std(ddof=1), n_tarikan=NRI))
OUTdf = pd.DataFrame(OUT)
with pd.option_context("display.width", 300, "display.max_columns", 40, "display.max_rows", 200):
    log.info("TWFE, y = 100 x perkelahian massal, per SD of each recentred stock (EXPLORATORY, D92):\n"
             + OUTdf[OUTdf.jenis == "utama"].drop(columns="jenis").round(4).to_string(index=False))
    log.info("placebo: future component (quakes after enumeration t up to the next), spec 2, last wave dropped:\n"
             + OUTdf[OUTdf.jenis == "plasebo_F"].drop(columns=["jenis", "lo_ri", "hi_ri", "ri_tepi_grid"]).round(4).to_string(index=False))
OUTdf.to_csv(OUT_TAB / "p58_twfe.csv", index=False)

# ── temporary file for the reghdfe replication (numeric internal unit id only; deleted after the Stata run) ──
if not SMOKE:
    fr = []
    for c, w in enumerate(WAVES):
        df = pd.DataFrame({"uid": uid, "wave": w, "prov": prov_i, "kab": kab, "k00": PN["B11"]["C"][:, 0],
                           "lpop00": PN["B11"]["C"][:, 1], "urb00": PN["B11"]["C"][:, 2]})
        df["y"] = PN["B05"]["Y"][:, c]
        for k in IDX:
            df[f"z_{k}"], df[f"mu_{k}"] = OBS[k][0][:, c], MU[k][0][:, c]
        fr.append(df)
    tmp = K.V2 / "3. temp" / "p58_twfe.dta"
    pd.concat(fr, ignore_index=True).to_stata(tmp, write_index=False, version=118)
    log.info(f"temporary file for reghdfe written: {tmp.name} ({N * NW:,} rows)")
pd.DataFrame(CEK).to_csv(OUT_TAB / "p58_cek.csv", index=False)
log.info(f"output p58_twfe.csv  sha256 {K.sha256(OUT_TAB / 'p58_twfe.csv')}")
log.info("# done")
