"""
p59_twfe_2011.py  (v2_fable; deviation D93, logged in log_deviasi_v3.md BEFORE this code; EXPLORATORY, outside any
frozen PAP; Billy's scenario of 23 Nov 2026: "only PODES 2011-2024 exist")
----------------
TWFE of PODES perkelahian massal (y = 100 x indicator), waves 2011-2024, on three exposure stocks, one regression per
stock, using NO PODES data from before 2011 (no C00, no 2005/2008 characteristics, no pre-2011 outcome).
Sample: the balanced B11 KRB 4 panel (y observed in all five waves), nothing else required.
Stocks (as p58): mmi (ShakeMap, 2^(-a/6) on max(0, MMI - 5)), prom (promotor index of p54), usulan (PAP v6 main
cell: 2^(-a/6) PGA 1{MMI_hat >= V}); quakes since 2000-01-01; recentred by mu from 2,000 counterfactual catalogues
(seed 20261210, draw() of p41) and divided by the SD on this sample. ShakeMap events handled as in p58 (matched
events follow their catalogue quake; unmatched events drawn within the zone of the nearest epicentre with a separate
generator, seed [seed, 58]).
Specifications: (1) unit + wave effects; (2) unit + province x wave effects. No PODES-based controls: 2011
characteristics are measured after the 2000-2010 quakes in the stock.
Per cell: beta (pp per SD), % of mean y, district-clustered SE (G/(G-1)), t(G-1) 95% interval, two-sided RI p and 95%
RI set by test inversion under a constant effect (5,000 catalogues, seed 20261212; formulas of p41); MDE by the D87
rule = 2.8 x SD of the coefficient of observed y on the COUNTERFACTUAL recentred stock.
Placebo (both specifications, wave 2024 dropped): component of quakes after enumeration t up to the next (weight 1),
recentred, entered with the stock; RI p centred as p41 DL.
The z_max / z_ulang decomposition is not paired with the outcome.
Kernels, weights and draw() are those of p56 (its code up to the kernel block is executed, not copied).
Input : as p56; 4. cleandata/{p04_ide3_krb_B11.dta, p56_indeks_v6.parquet (check)}
Output: 5. output/tables/p59_twfe_2011.csv (aggregates only); 3. temp/p59_twfe.dta (temporary input of
        p59_reghdfe.do, deleted by the caller); 2. log/p59_twfe_2011.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/p59_twfe_2011.py"   (smoke: P59_SMOKE=1 P59_OUT=dir)
"""
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import sparse, stats

HERE = Path(__file__).resolve().parent
src = (HERE / "p56_indeks_v6_g2.py").read_text()
head = src[src.index("import os\n"):src.index("OBS = {k: kern.waves(wf(tq))")]
for a, b in (('"p56_indeks_v6_g2" + ("_smoke" if SMOKE else "")', '"p59_twfe_2011" + ("_smoke" if SMOKE else "")'),
             ('os.environ.get("P56_SMOKE", "0")', 'os.environ.get("P59_SMOKE", "0")')):
    assert head.count(a) == 1, a
    head = head.replace(a, b)
assert head.count('os.environ["P56_OUT"]') == 2
head = head.replace('os.environ["P56_OUT"]', 'os.environ["P59_OUT"]')
ns: dict = {"__name__": "p56_head", "__file__": str(HERE / "p56_indeks_v6_g2.py")}
exec(compile(head, "p56_head", "exec"), ns)
log, K, cek, CEK, SMOKE = ns["log"], ns["K"], ns["cek"], ns["CEK"], ns["SMOKE"]
UID, tq, zones, EN, WAVES, NW, NU, NQ, NR = (ns[k] for k in ("UID", "tq", "zones", "EN", "WAVES", "NW", "NU", "NQ", "NR"))
heads, draw, w_gmpe, w_prom, Z, T_MULAI = (ns[k] for k in ("heads", "draw", "w_gmpe", "w_prom", "Z", "T_MULAI"))
NMU, NRI, SEED_MU, SEED_RI, OUT_TAB = (ns[k] for k in ("NMU", "NRI", "SEED_MU", "SEED_RI", "OUT_TAB"))
H_MAIN, MAIN = ns["H_MAIN"], ns["MAIN"]
log.info("p59: p56 code executed up to the kernel block (kernels, weights, draw(), toy and identity checks above)")
GRID = np.round(np.arange(-8.0, 8.0 + 1e-9, 0.005), 3)
IDX = ["mmi", "prom", "usulan"]
SPECS = {"1_FE": "N", "2_ProvGel": "P"}

# ── sample: balanced B11 panel, no pre-2011 PODES information ────────────────────────────────────────────────
S = pd.read_stata(K.CLEAN / "p04_ide3_krb_B11.dta", columns=["uid", "wave", "prov", "kabn", "y"])
Yw = S.pivot(index="uid", columns="wave", values="y")
n_file = len(Yw)
Yw = Yw[Yw.notna().all(axis=1)]
U1 = S.drop_duplicates("uid").set_index("uid").reindex(Yw.index)
uid, Y, kab = Yw.index.to_numpy(), Yw.to_numpy(float), U1.kabn.to_numpy()
years = [int(y) for y in Yw.columns]
assert years == [2011, 2014, 2018, 2021, 2024]
cols = [WAVES.index(w) for w in years]
N, nw = len(uid), len(cols)
ROWS = pd.Index(UID).get_indexer(uid)
assert (ROWS >= 0).all()
prov_i = np.unique(U1.prov.to_numpy(), return_inverse=True)[1]
prov_n = np.bincount(prov_i).astype(float)
ybar = Y.mean()
log.info(f"sample: units in the B11 file {n_file:,}; balanced y 2011-2024 {N:,} (used; no C00, no 2005/2008 variables "
         f"required); districts {len(np.unique(kab))}; provinces {len(prov_n)}; waves {years}; mean y {ybar:.4f}; "
         f"mean y by wave {dict(zip(years, Y.mean(0).round(3)))}")

csr = lambda kern: sparse.csr_matrix((kern.v, (kern.u, kern.q)), shape=(NU, NQ))[ROWS]
KK = {"usulan": csr(ns["KV"][5.0]), "prom": csr(ns["KPROM"]), "mmi": ns["KMM"][ROWS]}
r_t, r_j, r_zone = Z["r_t"].astype(float), Z["r_j"].astype(int), Z["r_zone"].astype(str)
unm = np.flatnonzero(r_j < 0)
POOL = {z_: tq[heads][zones[heads] == z_] for z_ in np.unique(r_zone[unm])}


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
    """Stock and future component (N x 5 each, B11 waves) of the three indices for one catalogue."""
    te = ev_times(t, rng2)
    Wg, Wf = w_gmpe(t, H_MAIN)[:, cols], w_fut(t)[:, cols]
    return {"usulan": (np.asarray(KK["usulan"] @ Wg), np.asarray(KK["usulan"] @ Wf)),
            "prom": (np.asarray(KK["prom"] @ w_prom(t)[:, cols]), np.asarray(KK["prom"] @ Wf)),
            "mmi": (np.asarray(KK["mmi"] @ w_gmpe(te, H_MAIN)[:, cols]), np.asarray(KK["mmi"] @ w_fut(te)[:, cols]))}


OBS = expo(tq)
rng, rng2 = np.random.default_rng(SEED_MU), np.random.default_rng([SEED_MU, 58])
MU = {k: [np.zeros((N, nw)), np.zeros((N, nw))] for k in IDX}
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
    piv = lambda c: P56.pivot(index="uid", columns="wave", values=c).reindex(index=uid, columns=years).to_numpy()
    dz = np.abs(OBS[k][0] - piv(f"z_{col}")).max()
    dm = np.abs(MU[k][0] - piv(f"mu_max_{col}") - piv(f"mu_ulang_{col}")).max()
    cek(f"E1 {k}: stock = p56_indeks_v6.parquet (max |diff|); mu = p56 (max |diff|; full run only)", f"{dz:.2e}; {dm:.2e}",
        dz < 1e-10 and (SMOKE or dm < 1e-10))
del P56
log.info("exposure only: share of unit-waves with a positive stock " + ", ".join(
    f"{k} {np.mean(OBS[k][0] > 0):.3f}" for k in IDX) + "; SD " + ", ".join(f"{k} {OBS[k][0].std(ddof=1):.4f}" for k in IDX))


def demean(A: np.ndarray, fe: str) -> np.ndarray:
    Ai = A - A.mean(-1, keepdims=True)
    if fe == "N":
        return (Ai - Ai.mean(0, keepdims=True)).ravel()
    out = np.empty_like(Ai)
    for j in range(Ai.shape[1]):
        out[:, j] = Ai[:, j] - (np.bincount(prov_i, Ai[:, j]) / prov_n)[prov_i]
    return out.ravel()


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
for sp, fe in SPECS.items():
    for k in IDX:
        sd = OBS[k][0].std(ddof=1)
        CELLS[sp, k] = dict(fe=fe, sd=sd, yt=demean(Y, fe), mo=demean(MU[k][0] / sd, fe), zo=demean(OBS[k][0] / sd, fe))
        sdz, sdf = OBS[k][0][:, :-1].std(ddof=1), OBS[k][1][:, :-1].std(ddof=1)
        PLAC[sp, k] = dict(fe=fe, sdz=sdz, sdf=sdf, yt=demean(Y[:, :-1], fe),
                           mo=np.column_stack([demean(MU[k][0][:, :-1] / sdz, fe), demean(MU[k][1][:, :-1] / sdf, fe)]))


def stat(S_: dict, G: np.ndarray) -> tuple:
    x = demean(G / S_["sd"], S_["fe"]) - S_["mo"]
    dd = x @ x
    return (x @ S_["yt"]) / dd, (x @ S_["zo"]) / dd


def plac(S_: dict, G: np.ndarray, F: np.ndarray) -> tuple:
    A = np.column_stack([demean(G[:, :-1] / S_["sdz"], S_["fe"]), demean(F[:, :-1] / S_["sdf"], S_["fe"])]) - S_["mo"]
    return np.linalg.lstsq(A, S_["yt"], rcond=None)[0], A


rng, rng2 = np.random.default_rng(SEED_RI), np.random.default_rng([SEED_RI, 58])
RS = {key: [] for key in CELLS}
RP = {key: [] for key in PLAC}
for b in range(NRI):
    E_ = expo(draw(rng), rng2)
    for key, S_ in CELLS.items():
        RS[key].append(stat(S_, E_[key[1]][0]))
    for key, S_ in PLAC.items():
        RP[key].append(plac(S_, *E_[key[1]])[0])
    if (b + 1) % 500 == 0:
        log.info(f"  RI: {b + 1}/{NRI} draws")

OUT = []
for (sp, k), S_ in CELLS.items():
    a, c = stat(S_, OBS[k][0])
    R = np.array(RS[sp, k])
    x = S_["zo"] - S_["mo"]
    se, G_ = cl_se(x[:, None], S_["yt"] - a * x, np.repeat(kab, nw))
    t_ = stats.t.ppf(0.975, G_ - 1)
    lo, hi = inv_ci(a, c, R[:, 0], R[:, 1])
    sd0 = R[:, 0].std(ddof=1)
    OUT.append(dict(jenis="utama", indeks=k, spek=sp, b=a, pct_rata=100 * a / ybar, se_kab=se[0], lo_kab=a - t_ * se[0],
                    hi_kab=a + t_ * se[0], p_ri=float((np.abs(R[:, 0]) >= abs(a) - 1e-15).mean()), lo_ri=lo, hi_ri=hi,
                    ri_tepi_grid=int(lo <= GRID.min() + 1e-9 or hi >= GRID.max() - 1e-9), sd_nol=sd0, mde_pp=2.8 * sd0,
                    mde_pct=100 * 2.8 * sd0 / ybar, n_satuan=N, n_gelombang=nw, n_kab=G_, rata_y=ybar,
                    sd_indeks=S_["sd"], n_tarikan=NRI))
ybar_p = Y[:, :-1].mean()
for (sp, k), S_ in PLAC.items():
    bb, A = plac(S_, *OBS[k])
    se, G_ = cl_se(A, S_["yt"] - A @ bb, np.repeat(kab, nw - 1))
    d = np.array(RP[sp, k])[:, 1]
    t_ = stats.t.ppf(0.975, G_ - 1)
    OUT.append(dict(jenis="plasebo_F", indeks=k, spek=sp, b=bb[1], pct_rata=100 * bb[1] / ybar_p, se_kab=se[1],
                    lo_kab=bb[1] - t_ * se[1], hi_kab=bb[1] + t_ * se[1],
                    p_ri=float((np.abs(d - d.mean()) >= abs(bb[1] - d.mean()) - 1e-15).mean()), sd_nol=d.std(ddof=1),
                    n_satuan=N, n_gelombang=nw - 1, n_kab=G_, rata_y=ybar_p, sd_indeks=S_["sdf"], n_tarikan=NRI))
OUTdf = pd.DataFrame(OUT)
with pd.option_context("display.width", 320, "display.max_columns", 40):
    log.info("TWFE 2011-2024 without pre-2011 PODES data, per SD of each recentred stock (EXPLORATORY, D93):\n"
             + OUTdf[OUTdf.jenis == "utama"].drop(columns="jenis").round(4).to_string(index=False))
    log.info("placebo: future component, last wave dropped:\n" + OUTdf[OUTdf.jenis == "plasebo_F"].drop(
        columns=["jenis", "lo_ri", "hi_ri", "ri_tepi_grid", "mde_pp", "mde_pct"]).round(4).to_string(index=False))
OUTdf.to_csv(OUT_TAB / "p59_twfe_2011.csv", index=False)

if not SMOKE:                                   # temporary file for reghdfe: internal numeric unit id only
    fr = []
    for j, w in enumerate(years):
        df = pd.DataFrame({"uid": uid, "wave": w, "prov": prov_i, "kab": kab, "y": Y[:, j]})
        for k in IDX:
            df[f"z_{k}"], df[f"mu_{k}"] = OBS[k][0][:, j], MU[k][0][:, j]
        fr.append(df)
    tmp = K.V2 / "3. temp" / "p59_twfe.dta"
    pd.concat(fr, ignore_index=True).to_stata(tmp, write_index=False, version=118)
    log.info(f"temporary file for reghdfe written: {tmp.name} ({N * nw:,} rows)")
pd.DataFrame(CEK).to_csv(OUT_TAB / "p59_cek.csv", index=False)
log.info(f"output p59_twfe_2011.csv  sha256 {K.sha256(OUT_TAB / 'p59_twfe_2011.csv')}")
log.info("# done")
